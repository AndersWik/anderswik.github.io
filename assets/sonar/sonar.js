/*
 * Sonar: a screensaver. The round green screen of a submarine's sonar. A
 * sweep line turns round and round. When it passes a contact, the contact
 * lights up, and then fades slowly until the sweep comes round again.
 *
 * The contacts move slowly through the water. Each echo shows where the
 * contact was when the sweep passed it, as on a real screen.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "sonar-settings";

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const amountInput = document.getElementById("amountInput");
const speedInput = document.getElementById("speedInput");
const bearingsInput = document.getElementById("bearingsInput");
const startButton = document.getElementById("startButton");

let width = 400;          // the size of the canvas in CSS pixels
let height = 300;
let settings = loadSettings();
let lastTime = null;
let clock = 0;            // seconds of animation, faster or slower with the speed
let running = false;      // true while the screensaver fills the screen
let startedAt = 0;
let firstMouse = null;
let wakeLock = null;

function loadSettings() {
  const fallback = { amount: 1, speed: 1, bearings: true };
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
  amountInput.value = String(settings.amount);
  speedInput.value = String(settings.speed);
  bearingsInput.checked = settings.bearings;
}

// --- Size ----------------------------------------------------------------

// The canvas has as many pixels as the screen shows, times the pixel ratio
// of the screen, so it is sharp. The code draws in CSS pixels.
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
  makeScene();
}

// --- The scene -------------------------------------------------------------

const TURN = 4;            // seconds for one turn of the sweep, at normal speed
const TRAIL = 70;          // degrees of fading light behind the sweep line
const RISE = 0.12;         // seconds for a contact to light up
const FADE = 1.6;          // seconds for its light to fade to about a third

let contacts = [];         // things in the water: where they are, and their last echo
let sweep = 0;             // the bearing of the sweep line, in degrees: 0 is up, 90 is right
let cx = 0, cy = 0, radius = 0;

// A contact moves slowly in a straight line. Its position is in parts of
// the radius, from -1 to 1, so it stays the same when the size changes.
function makeContact(x, y) {
  const heading = Math.random() * Math.PI * 2;
  const speed = 0.006 + Math.random() * 0.02;      // parts of the radius a second
  return {
    x: x,
    y: y,
    dx: Math.cos(heading) * speed,
    dy: Math.sin(heading) * speed,
    echoX: x,             // where it was when the sweep last passed
    echoY: y,
    lastEcho: -100,       // when that was, in seconds of animation
  };
}

// A random place inside the scope, not too near the middle.
function randomPlace() {
  const angle = Math.random() * Math.PI * 2;
  const distance = 0.2 + Math.random() * 0.7;
  return [Math.cos(angle) * distance, Math.sin(angle) * distance];
}

function makeScene() {
  // The scope fills most of the canvas, with room for the numbers round it.
  cx = width / 2;
  cy = height / 2;
  radius = Math.min(width, height) / 2 * 0.8;
  const count = Math.round(7 * settings.amount);
  if (contacts.length !== count) {
    contacts = [];
    for (let i = 0; i < count; i++) {
      const p = randomPlace();
      const c = makeContact(p[0], p[1]);
      // As if the sweep had already passed it: then the screen does not
      // start empty, and each contact has faded as far as it would have.
      c.lastEcho = clock - ((sweep - bearingOf(c.x, c.y) + 360) % 360) / 360 * TURN;
      contacts.push(c);
    }
  }
}

// The bearing of a point, in degrees: 0 is up, 90 is right, as on a compass.
function bearingOf(x, y) {
  return (Math.atan2(x, -y) * 180 / Math.PI + 360) % 360;
}

function update(dt) {
  const before = sweep;
  sweep = (sweep + 360 / TURN * dt) % 360;
  // The part of the circle that the sweep passed in this step. It can go
  // past 360 and start again at 0.
  const passed = (sweep - before + 360) % 360;
  for (const c of contacts) {
    c.x += c.dx * dt;
    c.y += c.dy * dt;
    // A contact that goes out of the scope comes back at a new place.
    if (Math.hypot(c.x, c.y) > 0.95) {
      const p = randomPlace();
      Object.assign(c, makeContact(p[0], p[1]));
    }
    // The sweep passed the contact: a new echo, where the contact is now.
    if ((bearingOf(c.x, c.y) - before + 360) % 360 < passed) {
      c.echoX = c.x;
      c.echoY = c.y;
      c.lastEcho = clock;
    }
  }
}

// How bright an echo is: it lights up fast, then fades slowly until the
// sweep comes round again.
function brightness(c, t) {
  const age = t - c.lastEcho;
  if (age < 0) return 0;
  if (age < RISE) return age / RISE;
  return Math.exp(-(age - RISE) / FADE);
}

// Radians for the canvas from a bearing: the canvas has 0 to the right.
function toRadians(bearing) {
  return (bearing - 90) * Math.PI / 180;
}

function drawScreen() {
  ctx.fillStyle = "#000000";
  ctx.fillRect(0, 0, width, height);
  // The round screen: dark green, a little lighter in the middle.
  const glass = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
  glass.addColorStop(0, "#0b3d1d");
  glass.addColorStop(0.7, "#04230f");
  glass.addColorStop(1, "#011207");
  ctx.fillStyle = glass;
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.fill();

  // The grid: four rings, and a line every 15 degrees.
  ctx.strokeStyle = "rgba(80, 255, 140, 0.14)";
  ctx.lineWidth = 1;
  for (let i = 1; i <= 4; i++) {
    ctx.beginPath();
    ctx.arc(cx, cy, radius * i / 5, 0, Math.PI * 2);
    ctx.stroke();
  }
  for (let bearing = 0; bearing < 360; bearing += 15) {
    const a = toRadians(bearing);
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(a) * radius, cy + Math.sin(a) * radius);
    ctx.stroke();
  }
}

// The light behind the sweep line: slices of the circle that all start at
// the line, each one a little longer. Where they overlap, near the line, the
// light is strongest. Slices that only touched would show thin dark seams.
function drawSweep() {
  const slices = 30;
  ctx.fillStyle = "rgba(60, 255, 120, 0.012)";
  for (let k = 1; k <= slices; k++) {
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, radius, toRadians(sweep - TRAIL * k / slices), toRadians(sweep));
    ctx.closePath();
    ctx.fill();
  }
  // The line itself, bright, with a soft glow.
  const a = toRadians(sweep);
  ctx.strokeStyle = "rgba(170, 255, 200, 0.95)";
  ctx.lineWidth = 2;
  ctx.shadowColor = "rgba(80, 255, 140, 0.9)";
  ctx.shadowBlur = 10;
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(cx + Math.cos(a) * radius, cy + Math.sin(a) * radius);
  ctx.stroke();
  ctx.shadowBlur = 0;
}

function drawContacts(t) {
  for (const c of contacts) {
    const b = brightness(c, t);
    if (b < 0.01) continue;
    const x = cx + c.echoX * radius;
    const y = cy + c.echoY * radius;
    // A soft glow round the dot, bigger when it is bright.
    const size = radius * (0.03 + 0.03 * b);
    const glow = ctx.createRadialGradient(x, y, 0, x, y, size);
    glow.addColorStop(0, "rgba(150, 255, 180, " + b + ")");
    glow.addColorStop(0.3, "rgba(60, 255, 120, " + (0.6 * b) + ")");
    glow.addColorStop(1, "rgba(60, 255, 120, 0)");
    ctx.fillStyle = glow;
    ctx.fillRect(x - size, y - size, size * 2, size * 2);
    // A ring that grows out from a new echo, and fades.
    const age = t - c.lastEcho;
    if (age < 1) {
      ctx.strokeStyle = "rgba(120, 255, 160, " + (0.6 * (1 - age)) + ")";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(x, y, radius * (0.02 + 0.06 * age), 0, Math.PI * 2);
      ctx.stroke();
    }
  }
}

// The frame round the screen: a ring, a mark every 5 degrees, a number every
// 10 degrees, and four arrows at north, east, south and west.
function drawBezel() {
  ctx.strokeStyle = "#2fd46a";
  ctx.lineWidth = Math.max(2, radius * 0.012);
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = 1;
  for (let bearing = 0; bearing < 360; bearing += 5) {
    const a = toRadians(bearing);
    const inner = radius * 1.03;
    const outer = radius * (bearing % 10 === 0 ? 1.08 : 1.055);
    ctx.strokeStyle = bearing % 10 === 0 ? "rgba(80, 255, 140, 0.8)" : "rgba(80, 255, 140, 0.45)";
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * inner, cy + Math.sin(a) * inner);
    ctx.lineTo(cx + Math.cos(a) * outer, cy + Math.sin(a) * outer);
    ctx.stroke();
  }
  if (settings.bearings) {
    ctx.fillStyle = "rgba(120, 255, 160, 0.85)";
    ctx.font = Math.max(8, Math.round(radius * 0.055)) + 'px "DejaVu Sans Mono", Consolas, Menlo, monospace';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    for (let bearing = 0; bearing < 360; bearing += 10) {
      const a = toRadians(bearing);
      const text = String(bearing).padStart(3, "0");
      ctx.fillText(text, cx + Math.cos(a) * radius * 1.15, cy + Math.sin(a) * radius * 1.15);
    }
  }
  ctx.fillStyle = "#5dff8f";
  for (let bearing = 0; bearing < 360; bearing += 90) {
    const a = toRadians(bearing);
    const tipX = cx + Math.cos(a) * radius * 0.94, tipY = cy + Math.sin(a) * radius * 0.94;
    const side = radius * 0.035;
    ctx.beginPath();
    ctx.moveTo(tipX, tipY);
    ctx.lineTo(cx + Math.cos(a) * radius - Math.sin(a) * side, cy + Math.sin(a) * radius + Math.cos(a) * side);
    ctx.lineTo(cx + Math.cos(a) * radius + Math.sin(a) * side, cy + Math.sin(a) * radius - Math.cos(a) * side);
    ctx.closePath();
    ctx.fill();
  }
}

function draw(t) {
  drawScreen();
  // The sweep and the echoes stay on the round screen.
  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.clip();
  drawSweep();
  drawContacts(t);
  ctx.restore();
  // A small light in the middle, where the submarine is.
  ctx.fillStyle = "#aaffc4";
  ctx.beginPath();
  ctx.arc(cx, cy, Math.max(2, radius * 0.012), 0, Math.PI * 2);
  ctx.fill();
  drawBezel();
}

// --- The loop ------------------------------------------------------------

function frame(now) {
  if (lastTime === null) lastTime = now;
  // After a hidden tab, don't jump far: at most a quarter of a second.
  const dt = Math.min((now - lastTime) / 1000, 0.25) * settings.speed;
  lastTime = now;
  clock += dt;
  update(dt);
  draw(clock);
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
  // Keep the screen on, where the browser can.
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

amountInput.addEventListener("change", function () {
  settings.amount = Number(amountInput.value);
  saveSettings();
  makeScene();
});

speedInput.addEventListener("change", function () {
  settings.speed = Number(speedInput.value);
  saveSettings();
});

bearingsInput.addEventListener("change", function () {
  settings.bearings = bearingsInput.checked;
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

showSettings();
resize();
requestAnimationFrame(frame);

// Installed as an app that opens on the whole screen: start at once. A
// browser only gives fullscreen after a click, so this covers the window.
if (window.matchMedia("(display-mode: fullscreen)").matches) startSaver();
