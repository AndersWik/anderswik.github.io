/*
 * Bubbles: a screensaver. Bubbles of many sizes and shapes rise through blue
 * water, with soft light rays from the surface.
 *
 * Like real bubbles they drift left and right as they rise, bigger ones
 * faster, and their shape wobbles a little. A bubble that leaves the top
 * comes back at the bottom, now and then as a little cluster.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "bubbles-settings";

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const amountInput = document.getElementById("amountInput");
const speedInput = document.getElementById("speedInput");
const raysInput = document.getElementById("raysInput");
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
  const fallback = { amount: 1, speed: 1, rays: true };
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
  raysInput.checked = settings.rays;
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

let bubbles = [];

function makeBubble(y, x, maxR) {
  if (x === undefined) x = Math.random() * width;
  if (maxR === undefined) maxR = 22;
  const r = 2 + Math.pow(Math.random(), 2.4) * maxR;
  return {
    x: x,
    y: y,
    r: r,
    speed: 22 + r * 2.6 + Math.random() * 14,   // pixels a second: big bubbles rise faster
    amp: 4 + Math.random() * 12 + r * 0.4,       // how far it drifts to the sides
    freq: 0.6 + Math.random() * 1.3,             // how fast it drifts
    phase: Math.random() * Math.PI * 2,
    aspect: 0.82 + Math.random() * 0.36,         // some bubbles are round, some flat
  };
}

// How many bubbles: more on a big screen, and the Amount setting.
function bubbleCount() {
  return Math.round(Math.max(30, Math.min(150, (width * height) / 8000)) * settings.amount);
}

function makeScene() {
  bubbles = [];
  for (let i = 0; i < bubbleCount(); i++) bubbles.push(makeBubble(Math.random() * height));
}

// A bubble that leaves the top comes back at the bottom, sometimes as a
// little cluster of small bubbles.
function respawn() {
  const y = height + 30 + Math.random() * 60;
  if (Math.random() < 0.15) {
    const x = Math.random() * width;
    const cluster = [];
    const count = 3 + Math.floor(Math.random() * 3);
    for (let i = 0; i < count; i++) cluster.push(makeBubble(y + i * 14, x + (Math.random() - 0.5) * 30, 7));
    return cluster;
  }
  return [makeBubble(y)];
}

function update(dt) {
  const next = [];
  for (const b of bubbles) {
    b.y -= b.speed * dt;
    if (b.y < -b.r * 3) next.push.apply(next, respawn());
    else next.push(b);
  }
  // Keep the number steady, also when clusters come back.
  bubbles = next.slice(0, Math.round(bubbleCount() * 1.15));
  while (bubbles.length < bubbleCount()) bubbles.push(makeBubble(height + 30 + Math.random() * 60));
}

function drawBubble(b, t) {
  const x = b.x + Math.sin(t * b.freq + b.phase) * b.amp;
  const wobble = Math.sin(t * 4.2 + b.phase) * 0.07;
  const rx = b.r * b.aspect * (1 + wobble);
  const ry = (b.r / b.aspect) * (1 - wobble);
  // Clear in the middle and brighter at the edge, like a real bubble.
  const fill = ctx.createRadialGradient(x - rx * 0.3, b.y - ry * 0.3, 0, x, b.y, Math.max(rx, ry));
  fill.addColorStop(0, "rgba(255, 255, 255, 0.04)");
  fill.addColorStop(0.75, "rgba(170, 235, 255, 0.10)");
  fill.addColorStop(1, "rgba(230, 250, 255, 0.38)");
  ctx.beginPath();
  ctx.ellipse(x, b.y, rx, ry, 0, 0, Math.PI * 2);
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.lineWidth = Math.max(0.8, b.r * 0.07);
  ctx.strokeStyle = "rgba(235, 252, 255, 0.55)";
  ctx.stroke();
  // A bright highlight where the light hits it.
  ctx.beginPath();
  ctx.ellipse(x - rx * 0.38, b.y - ry * 0.42, rx * 0.26, ry * 0.15, -0.6, 0, Math.PI * 2);
  ctx.fillStyle = "rgba(255, 255, 255, 0.75)";
  ctx.fill();
}

function draw(t) {
  const sea = ctx.createLinearGradient(0, 0, 0, height);
  sea.addColorStop(0, "#1fb0d6");
  sea.addColorStop(0.4, "#0b74a0");
  sea.addColorStop(1, "#03253d");
  ctx.fillStyle = sea;
  ctx.fillRect(0, 0, width, height);

  // Soft light rays from the surface, which sway slowly.
  if (settings.rays) {
    for (let i = 0; i < 6; i++) {
      const top = width * (0.05 + i * 0.18) + Math.sin(t * 0.25 + i * 1.7) * width * 0.04;
      const spread = width * (0.05 + (i % 3) * 0.025);
      const ray = ctx.createLinearGradient(0, 0, 0, height * 0.85);
      ray.addColorStop(0, "rgba(255, 255, 255, 0.13)");
      ray.addColorStop(1, "rgba(255, 255, 255, 0)");
      ctx.fillStyle = ray;
      ctx.beginPath();
      ctx.moveTo(top - spread * 0.3, 0);
      ctx.lineTo(top + spread * 0.3, 0);
      ctx.lineTo(top + spread * 1.6 + width * 0.08, height * 0.85);
      ctx.lineTo(top - spread * 0.4 + width * 0.08, height * 0.85);
      ctx.closePath();
      ctx.fill();
    }
  }

  for (const b of bubbles) drawBubble(b, t);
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

raysInput.addEventListener("change", function () {
  settings.rays = raysInput.checked;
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
