/*
 * Forest Lights: a screensaver. A warm evening sky over a forest, with small
 * glowing lights, like pollen and fairy lights, that drift up and from side
 * to side and slowly pulse.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "forest-lights-settings";

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const amountInput = document.getElementById("amountInput");
const speedInput = document.getElementById("speedInput");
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
  const fallback = { amount: 1, speed: 1 };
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

let motes = [];   // the glowing lights

function makeMote(y) {
  return {
    x: Math.random() * width,
    y: y,
    r: 1 + Math.random() * 2.2,
    vy: 6 + Math.random() * 14,          // pixels a second, up
    amp: 10 + Math.random() * 30,        // how far it drifts to the sides
    freq: 0.2 + Math.random() * 0.5,     // how fast it drifts
    phase: Math.random() * Math.PI * 2,
  };
}

function makeScene() {
  motes = [];
  const count = Math.round(Math.max(20, Math.min(70, (width * height) / 20000)) * settings.amount);
  for (let i = 0; i < count; i++) motes.push(makeMote(Math.random() * height));
}

function update(dt) {
  for (const m of motes) {
    m.y -= m.vy * dt;
    // A light that leaves the top comes back at the bottom, somewhere else.
    if (m.y < -10) {
      m.y = height + 10;
      m.x = Math.random() * width;
    }
  }
}

function draw(t) {
  const sky = ctx.createLinearGradient(0, 0, 0, height);
  sky.addColorStop(0, "#2f7f86");
  sky.addColorStop(0.45, "#9fc98a");
  sky.addColorStop(0.7, "#f1d27c");
  sky.addColorStop(1, "#6f9a4c");
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, width, height);

  // Each light is a soft round glow that pulses slowly.
  for (const m of motes) {
    const x = m.x + Math.sin(t * m.freq + m.phase) * m.amp;
    const a = 0.4 + 0.6 * Math.abs(Math.sin(t * 1.3 + m.phase));
    const g = ctx.createRadialGradient(x, m.y, 0, x, m.y, m.r * 4);
    g.addColorStop(0, "rgba(255, 248, 190, " + a + ")");
    g.addColorStop(1, "rgba(255, 248, 190, 0)");
    ctx.fillStyle = g;
    ctx.fillRect(x - m.r * 4, m.y - m.r * 4, m.r * 8, m.r * 8);
  }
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
