/*
 * Falling Stars: a screensaver. A purple to blue sky with soft nebulae and
 * small stars that twinkle, while four-pointed stars fall slowly at an angle.
 *
 * Near stars are bigger and faster, so the sky looks deep. Now and then a
 * shooting star goes across, along the same angle.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "falling-stars-settings";

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const amountInput = document.getElementById("amountInput");
const speedInput = document.getElementById("speedInput");
const shootersInput = document.getElementById("shootersInput");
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
  const fallback = { amount: 1, speed: 1, shooters: true };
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
  shootersInput.checked = settings.shooters;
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

const ANGLE = (30 * Math.PI) / 180;   // the stars fall down and to the left, 30 degrees from straight down
const DIR_X = -Math.sin(ANGLE);
const DIR_Y = Math.cos(ANGLE);
const STAR_COLORS = ["#ffffff", "#fff4c2", "#c9f6ff", "#ffd1f4"];

let sky = null;           // the gradient and the nebulae, which never move
let dots = [];            // small far stars that twinkle
let fallers = [];         // the four-pointed stars
let shooter = null;       // the shooting star, or null
let nextShooter = 2;      // seconds to the next shooting star

function makeFaller(x, y) {
  const depth = Math.random();   // 0 is far away, 1 is near
  return {
    x: x,
    y: y,
    size: 3 + depth * depth * 11,
    speed: 18 + depth * 70,
    rot: Math.random() * Math.PI,
    spin: (Math.random() - 0.5) * 0.8,
    color: STAR_COLORS[Math.floor(Math.random() * STAR_COLORS.length)],
    phase: Math.random() * Math.PI * 2,
  };
}

// A star that leaves the screen comes back along the top or the right edge,
// so the stars stay spread evenly as they drift.
function reenter() {
  const top = Math.random() < width / (width + height);
  return top ? makeFaller(Math.random() * (width + height * 0.6), -20) : makeFaller(width + 20, Math.random() * height);
}

// The gradient and the nebulae never move, so they are drawn once for
// each size, on a canvas of their own.
function paintSky() {
  const ratio = window.devicePixelRatio || 1;
  sky = document.createElement("canvas");
  sky.width = Math.max(1, Math.round(width * ratio));
  sky.height = Math.max(1, Math.round(height * ratio));
  const c = sky.getContext("2d");
  c.scale(ratio, ratio);
  const g = c.createLinearGradient(0, 0, width * 0.3, height);
  g.addColorStop(0, "#3b1470");
  g.addColorStop(0.5, "#24216f");
  g.addColorStop(1, "#0a1b52");
  c.fillStyle = g;
  c.fillRect(0, 0, width, height);
  const m = Math.max(width, height);
  const nebula = function (x, y, r, color) {
    const n = c.createRadialGradient(x, y, 0, x, y, r);
    n.addColorStop(0, color);
    n.addColorStop(1, "rgba(0, 0, 0, 0)");
    c.fillStyle = n;
    c.fillRect(0, 0, width, height);
  };
  nebula(width * 0.2, height * 0.25, m * 0.45, "rgba(255, 90, 217, 0.18)");
  nebula(width * 0.85, height * 0.6, m * 0.5, "rgba(63, 160, 255, 0.16)");
  nebula(width * 0.45, height * 0.95, m * 0.4, "rgba(150, 80, 255, 0.16)");
}

function makeScene() {
  paintSky();
  const area = width * height;
  dots = [];
  for (let i = 0; i < Math.min(260, Math.round(area / 5000)); i++) {
    dots.push({ x: Math.random() * width, y: Math.random() * height, r: 0.4 + Math.random() * 1.1, phase: Math.random() * Math.PI * 2 });
  }
  fallers = [];
  const count = Math.round(Math.max(25, Math.min(110, area / 12000)) * settings.amount);
  for (let i = 0; i < count; i++) fallers.push(makeFaller(Math.random() * width, Math.random() * height));
  shooter = null;
}

function update(dt) {
  for (let i = 0; i < fallers.length; i++) {
    const f = fallers[i];
    f.x += DIR_X * f.speed * dt;
    f.y += DIR_Y * f.speed * dt;
    f.rot += f.spin * dt;
    if (f.y > height + 20 || f.x < -20) fallers[i] = reenter();
  }
  // A shooting star every few seconds, along the same angle.
  nextShooter -= dt;
  if (settings.shooters && !shooter && nextShooter <= 0) {
    shooter = { x: width * (0.3 + Math.random() * 0.8), y: -10 + Math.random() * height * 0.3, age: 0 };
    nextShooter = 3 + Math.random() * 5;
  }
  if (shooter) {
    shooter.age += dt;
    const speed = Math.max(width, height) * 1.1;
    shooter.x += DIR_X * speed * dt;
    shooter.y += DIR_Y * speed * dt;
    if (shooter.age > 0.9) shooter = null;
  }
}

// A four-pointed star: four curves that meet in sharp points.
function sparkle(x, y, s, rot) {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(rot);
  ctx.beginPath();
  ctx.moveTo(0, -s);
  ctx.quadraticCurveTo(s * 0.12, -s * 0.12, s, 0);
  ctx.quadraticCurveTo(s * 0.12, s * 0.12, 0, s);
  ctx.quadraticCurveTo(-s * 0.12, s * 0.12, -s, 0);
  ctx.quadraticCurveTo(-s * 0.12, -s * 0.12, 0, -s);
  ctx.fill();
  ctx.restore();
}

function draw(t) {
  if (sky) ctx.drawImage(sky, 0, 0, width, height);

  ctx.fillStyle = "#ffffff";
  for (const d of dots) {
    ctx.globalAlpha = 0.35 + 0.65 * Math.abs(Math.sin(t * 0.8 + d.phase));
    ctx.beginPath();
    ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
    ctx.fill();
  }

  for (const f of fallers) {
    // A soft glow, then the sharp four-pointed star.
    const glow = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.size * 1.8);
    glow.addColorStop(0, "rgba(255, 255, 255, 0.35)");
    glow.addColorStop(1, "rgba(255, 255, 255, 0)");
    ctx.globalAlpha = 0.7 + 0.3 * Math.sin(t * 3 + f.phase);
    ctx.fillStyle = glow;
    ctx.fillRect(f.x - f.size * 2, f.y - f.size * 2, f.size * 4, f.size * 4);
    ctx.fillStyle = f.color;
    sparkle(f.x, f.y, f.size, f.rot);
  }

  if (shooter) {
    const length = 160;
    const tail = ctx.createLinearGradient(shooter.x, shooter.y, shooter.x - DIR_X * length, shooter.y - DIR_Y * length);
    tail.addColorStop(0, "rgba(255, 255, 255, 0.95)");
    tail.addColorStop(1, "rgba(255, 255, 255, 0)");
    ctx.globalAlpha = Math.max(0, 1 - shooter.age / 0.9);
    ctx.strokeStyle = tail;
    ctx.lineWidth = 2;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(shooter.x, shooter.y);
    ctx.lineTo(shooter.x - DIR_X * length, shooter.y - DIR_Y * length);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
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

shootersInput.addEventListener("change", function () {
  settings.shooters = shootersInput.checked;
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
