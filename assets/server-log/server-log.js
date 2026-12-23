/*
 * Server Log: a screensaver. A made-up server log scrolls up the screen, as
 * when you follow a log with tail -f. All the lines are random: no real
 * data. Each IP address has four numbers from 256 to 999, so it is not a
 * valid address and cannot point anywhere.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "server-log-settings";
const FONT = '"DejaVu Sans Mono", Consolas, Menlo, "Courier New", monospace';
const BACKGROUND = "#0c0e10";
const COLORS = {
  time: "#6b7480",
  text: "#d4d7dc",
  dim: "#7d8590",
  tag: "#5fb3d9",
  INFO: "#4ec97a",
  WARN: "#e5c04b",
  ERROR: "#ff5f56",
  DEBUG: "#8d7fd8",
};
const MAX_LINES = 400;
const PADDING = 10;

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const sizeInput = document.getElementById("sizeInput");
const speedInput = document.getElementById("speedInput");
const debugInput = document.getElementById("debugInput");
const startButton = document.getElementById("startButton");

let width = 400;          // the size of the canvas in CSS pixels
let height = 300;
let lines = [];           // each line is a list of parts: { text, color }
let scroll = 0;           // pixels: new lines slide up into place
let nextLineIn = 0;       // seconds to the next line
let pending = [];         // lines that come immediately, like a stack trace
let settings = loadSettings();
let lastTime = null;
let running = false;      // true while the screensaver fills the screen
let startedAt = 0;
let firstMouse = null;
let wakeLock = null;

// --- Settings, saved between visits ---------------------------------------

function loadSettings() {
  const fallback = { size: 15, speed: 1, debug: true };
  try {
    const saved = JSON.parse(localStorage.getItem(SETTINGS_KEY));
    return Object.assign(fallback, saved || {});
  } catch (e) {
    return fallback;
  }
}

function saveSettings() {
  try {
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
  } catch (e) {
    // Private windows can block storage. The screensaver works without it.
  }
}

function showSettings() {
  sizeInput.value = String(settings.size);
  speedInput.value = String(settings.speed);
  debugInput.checked = settings.debug;
}

// --- Size ----------------------------------------------------------------

// The canvas has as many pixels as the screen shows, times the pixel ratio
// of the screen, so the text is sharp. The code draws in CSS pixels.
function resize() {
  const ratio = window.devicePixelRatio || 1;
  if (running) {
    width = window.innerWidth;
    height = window.innerHeight;
  } else {
    width = canvas.clientWidth || 400;
    height = Math.round(width * 0.75);
  }
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  if (!running) canvas.style.height = height + "px";
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
}

// The font is a little smaller in the preview, so more of each line shows.
function fontSize() {
  return running ? settings.size : Math.round(settings.size * 0.8);
}

// --- Random parts --------------------------------------------------------

function pick(list) {
  return list[Math.floor(Math.random() * list.length)];
}

function between(low, high) {
  return low + Math.floor(Math.random() * (high - low + 1));
}

function hex(length) {
  let text = "";
  for (let i = 0; i < length; i++) text += "0123456789abcdef"[between(0, 15)];
  return text;
}

// A made-up IP address. A real one has four numbers from 0 to 255. These
// are all from 256 to 999, so the address is never valid.
function fakeIp() {
  return [between(256, 999), between(256, 999), between(256, 999), between(256, 999)].join(".");
}

// The time of day, like 14:03:27.415. The lines at the start are older,
// so they get a time in the past.
function clock(ms) {
  const now = new Date(ms === undefined ? Date.now() : ms);
  const two = function (n) { return String(n).padStart(2, "0"); };
  return two(now.getHours()) + ":" + two(now.getMinutes()) + ":" + two(now.getSeconds())
    + "." + String(now.getMilliseconds()).padStart(3, "0");
}

// --- The messages --------------------------------------------------------

// Each message is [level, tag, function that makes the text].
const MESSAGES = [
  ["INFO", "http", function () { return "GET /api/v2/orders/" + between(1000, 99999) + " 200 " + between(3, 180) + "ms from " + fakeIp(); }],
  ["INFO", "http", function () { return "POST /api/v2/cart/items 201 " + between(8, 240) + "ms from " + fakeIp(); }],
  ["INFO", "http", function () { return "GET /static/app." + hex(8) + ".js 304 " + between(1, 9) + "ms"; }],
  ["WARN", "http", function () { return "GET /api/v2/search 429 too many requests from " + fakeIp(); }],
  ["INFO", "auth", function () { return "session " + hex(12) + " opened for user u" + between(1000, 99999); }],
  ["INFO", "auth", function () { return "token refreshed for user u" + between(1000, 99999); }],
  ["WARN", "auth", function () { return "3 failed logins from " + fakeIp() + ", wait 60s"; }],
  ["INFO", "db", function () { return "pool active=" + between(2, 40) + " idle=" + between(0, 20) + " waiting=" + between(0, 3); }],
  ["WARN", "db", function () { return "slow query " + between(800, 4000) + "ms on table " + pick(["orders", "invoices", "events", "sessions"]); }],
  ["INFO", "cache", function () { return "hit ratio " + between(82, 99) + "." + between(0, 9) + "% keys=" + between(10000, 90000); }],
  ["DEBUG", "cache", function () { return "evicted " + between(1, 400) + " keys, " + between(1, 60) + " MB freed"; }],
  ["INFO", "queue", function () { return "job " + hex(8) + " done in " + between(20, 3000) + "ms"; }],
  ["INFO", "queue", function () { return "depth=" + between(0, 250) + " workers=" + between(4, 16); }],
  ["DEBUG", "ws", function () { return "ping " + fakeIp() + " " + between(4, 90) + "ms"; }],
  ["DEBUG", "http", function () { return "keep-alive socket " + between(100, 999) + " reused"; }],
  ["INFO", "health", function () { return "cpu " + between(5, 85) + "% mem " + between(30, 90) + "% disk " + between(40, 80) + "%"; }],
  ["INFO", "deploy", function () { return "build " + hex(7) + " is live on node-" + between(1, 12); }],
  ["INFO", "cron", function () { return pick(["nightly-report", "cleanup-temp", "rotate-logs", "send-digest"]) + " started"; }],
  ["WARN", "disk", function () { return "/var/data is " + between(85, 97) + "% full"; }],
  ["ERROR", "http", function () { return "upstream " + fakeIp() + ":" + between(3000, 9000) + " connection refused"; }],
  ["ERROR", "queue", function () { return "job " + hex(8) + " failed: timeout after 30000ms"; }],
];

// How often each level comes: most lines are INFO, few are ERROR.
const WEIGHTS = { INFO: 10, DEBUG: 5, WARN: 2, ERROR: 0.6 };

function randomMessage() {
  const choices = MESSAGES.filter(function (m) { return settings.debug || m[0] !== "DEBUG"; });
  let total = 0;
  for (const m of choices) total += WEIGHTS[m[0]];
  let r = Math.random() * total;
  for (const m of choices) {
    r -= WEIGHTS[m[0]];
    if (r < 0) return m;
  }
  return choices[0];
}

// A line of the log, in colored parts.
function logLine(level, tag, text, ms) {
  return [
    { text: clock(ms) + " ", color: COLORS.time },
    { text: level.padEnd(6), color: COLORS[level] },
    { text: ("[" + tag + "]").padEnd(9), color: COLORS.tag },
    { text: text, color: level === "ERROR" ? COLORS.ERROR : COLORS.text },
  ];
}

// An error has a stack trace under it, in made-up files.
function stackTrace() {
  const frames = [
    "OrderService.process", "QueueWorker.run", "HttpClient.send", "Retry.attempt",
    "Router.handle", "Pool.acquire", "Job.execute",
  ];
  const trace = [];
  for (let i = 0; i < between(3, 6); i++) {
    const name = pick(frames);
    const file = name.split(".")[0].toLowerCase() + ".js";
    trace.push([{ text: "    at " + name + " (" + file + ":" + between(10, 400) + ":" + between(2, 40) + ")", color: COLORS.dim }]);
  }
  return trace;
}

function addLine(parts) {
  lines.push(parts);
  if (lines.length > MAX_LINES) lines.shift();
  scroll += fontSize() * 1.35;
}

function newMessage(ms) {
  const [level, tag, make] = randomMessage();
  addLine(logLine(level, tag, make(), ms));
  if (level === "ERROR") pending = stackTrace();
}

// The time to the next line. Most lines come fast, now and then there is a
// burst, and now and then the server is quiet for a moment.
function nextDelay() {
  const r = Math.random();
  let delay;
  if (r < 0.08) delay = 0.6 + Math.random() * 1.2;     // quiet
  else if (r < 0.25) delay = 0.02;                     // a burst
  else delay = 0.05 + Math.random() * 0.25;
  return delay / settings.speed;
}

// --- Update and draw -----------------------------------------------------

function update(dt) {
  nextLineIn -= dt;
  while (nextLineIn <= 0) {
    if (pending.length > 0) {
      addLine(pending.shift());
      nextLineIn += 0.015;
    } else {
      newMessage();
      nextLineIn += nextDelay();
    }
  }
  // The new lines slide up smoothly. Far behind, they jump closer at once.
  const lineHeight = fontSize() * 1.35;
  if (scroll > lineHeight * 6) scroll = lineHeight * 6;
  scroll *= Math.exp(-dt * 22);
}

function draw(time) {
  const size = fontSize();
  const lineHeight = size * 1.35;
  ctx.fillStyle = BACKGROUND;
  ctx.fillRect(0, 0, width, height);
  ctx.font = size + "px " + FONT;
  ctx.textBaseline = "top";
  ctx.textAlign = "left";

  // The last line is just above the cursor, at the bottom.
  const bottom = height - PADDING - lineHeight;
  for (let i = lines.length - 1; i >= 0; i--) {
    const y = bottom - (lines.length - i) * lineHeight + scroll;
    if (y < -lineHeight) break;
    let x = PADDING;
    for (const part of lines[i]) {
      ctx.fillStyle = part.color;
      ctx.fillText(part.text, x, y);
      x += ctx.measureText(part.text).width;
      if (x > width) break;
    }
  }

  // A cursor that blinks, under the last line.
  if (Math.floor(time * 2) % 2 === 0) {
    ctx.fillStyle = COLORS.text;
    ctx.fillRect(PADDING, bottom + scroll + 2, size * 0.6, size);
  }
}

// --- The loop ------------------------------------------------------------

function frame(now) {
  if (lastTime === null) lastTime = now;
  // After a hidden tab, don't jump far: at most a quarter of a second.
  const dt = Math.min((now - lastTime) / 1000, 0.25);
  lastTime = now;
  update(dt);
  draw(now / 1000);
  requestAnimationFrame(frame);
}

// --- The screensaver -----------------------------------------------------

async function startSaver() {
  running = true;
  startedAt = performance.now();
  firstMouse = null;
  if (canvas.requestFullscreen) {
    try {
      await canvas.requestFullscreen();
    } catch (e) {
      canvas.classList.add("full");   // no fullscreen: cover the window instead
    }
  } else {
    canvas.classList.add("full");
  }
  resize();
  // Keep the screen on while the log scrolls, where the browser can.
  try {
    if ("wakeLock" in navigator) wakeLock = await navigator.wakeLock.request("screen");
  } catch (e) {
    wakeLock = null;
  }
}

function stopSaver() {
  if (!running) return;
  running = false;
  canvas.classList.remove("full");
  if (document.fullscreenElement) document.exitFullscreen().catch(function () {});
  if (wakeLock) wakeLock.release().catch(function () {});
  wakeLock = null;
  resize();
}

// The first half second is for the click on Start and the change to
// fullscreen. After that, any key, click, tap or real mouse movement stops it.
function wakeUp(event) {
  if (!running || performance.now() - startedAt < 500) return;
  if (event.type === "mousemove") {
    if (!firstMouse) {
      firstMouse = { x: event.clientX, y: event.clientY };
      return;
    }
    if (Math.hypot(event.clientX - firstMouse.x, event.clientY - firstMouse.y) < 12) return;
  }
  if (event.type === "keydown") event.preventDefault();
  stopSaver();
}

// --- Events --------------------------------------------------------------

sizeInput.addEventListener("change", function () {
  settings.size = Number(sizeInput.value);
  saveSettings();
});

speedInput.addEventListener("change", function () {
  settings.speed = Number(speedInput.value);
  saveSettings();
});

debugInput.addEventListener("change", function () {
  settings.debug = debugInput.checked;
  saveSettings();
});

startButton.addEventListener("click", startSaver);

for (const type of ["mousemove", "mousedown", "keydown", "touchstart", "wheel"]) {
  document.addEventListener(type, wakeUp, { passive: type !== "keydown" });
}

// The user can also leave fullscreen with Esc, which the browser handles.
document.addEventListener("fullscreenchange", function () {
  if (!document.fullscreenElement && running) stopSaver();
});

window.addEventListener("resize", resize);

// The wake lock goes when the tab is hidden. Ask again when it comes back.
document.addEventListener("visibilitychange", async function () {
  if (running && document.visibilityState === "visible" && "wakeLock" in navigator) {
    try {
      wakeLock = await navigator.wakeLock.request("screen");
    } catch (e) {
      wakeLock = null;
    }
  }
});

// Start with a screen full of log, so it does not begin empty.
showSettings();
resize();
const delays = [];
for (let i = 0; i < 60; i++) delays.push(nextDelay() * 1000);
let past = Date.now() - delays.reduce(function (sum, d) { return sum + d; }, 0);
for (const delay of delays) {
  past += delay;
  newMessage(past);
  while (pending.length > 0) addLine(pending.shift());
}
scroll = 0;
requestAnimationFrame(frame);

// Installed as an app that opens on the whole screen: start at once. A
// browser only gives fullscreen after a click, so this covers the window.
if (window.matchMedia("(display-mode: fullscreen)").matches) startSaver();
