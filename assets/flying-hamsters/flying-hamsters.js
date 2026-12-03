/*
 * Flying Hamsters: a screensaver. Syrian hamsters run in clear hamster balls
 * that fly across a night sky, with seeds and carrot among them.
 *
 * The same canvas is the preview on the page and, after Start screensaver,
 * the whole screen. Everything is drawn in code. The hamsters far away are
 * smaller, slower and drawn first, so the near ones fly in front: that
 * makes the sky look deep. A hamster that leaves the screen at the left or
 * the bottom comes back at the top or the right.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "flying-hamsters-settings";
const DIRECTION = { x: -1, y: 0.55 };   // down and to the left
const BASE_SPEED = 110;                 // pixels a second for a near hamster, on a 430 pixel screen
const STAR_COUNT = 90;
const BALLS = ["#7fd3ff", "#ff9ad5", "#a8f07a", "#ffd36b", "#c3a6ff", "#ffffff"];

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const countInput = document.getElementById("countInput");
const countValue = document.getElementById("countValue");
const speedInput = document.getElementById("speedInput");
const treatInput = document.getElementById("treatInput");
const startButton = document.getElementById("startButton");

let width = 400;          // the size of the canvas in CSS pixels
let height = 300;
let scale = 1;            // how big things are: 1 on a 430 pixel screen
let flyers = [];          // hamsters and treats: { kind, x, y, depth, phase, spin, color }
let stars = [];
let settings = loadSettings();
let lastTime = null;
let running = false;      // true while the screensaver fills the screen
let startedAt = 0;
let firstMouse = null;
let wakeLock = null;

// --- Settings, saved between visits ---------------------------------------

function loadSettings() {
  const fallback = { count: 12, speed: 1, treats: true };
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
  countInput.value = settings.count;
  countValue.textContent = settings.count;
  speedInput.value = String(settings.speed);
  treatInput.checked = settings.treats;
}

// --- Size ----------------------------------------------------------------

// The canvas has as many pixels as the screen shows, times the pixel ratio
// of the screen, so the drawing is sharp. The code draws in CSS pixels.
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
  scale = Math.min(width, height) / 430;
  makeStars();
  makeFlyers();
}

// --- The flyers ----------------------------------------------------------

function makeStars() {
  stars = [];
  for (let i = 0; i < STAR_COUNT; i++) {
    stars.push({ x: Math.random() * width, y: Math.random() * height, r: 0.4 + Math.random() * 1.2, phase: Math.random() * 6.3 });
  }
}

function newFlyer(kind) {
  return {
    kind: kind,
    x: Math.random() * width,
    y: Math.random() * height,
    depth: 0.45 + Math.random() * 0.55,      // 1 is near, smaller is far away
    phase: Math.random() * Math.PI * 2,      // where in its bob and run it is
    spin: (Math.random() - 0.5) * 2,         // a treat turns as it flies
    color: BALLS[Math.floor(Math.random() * BALLS.length)],
    treat: ["sunflower", "pumpkin", "carrot"][Math.floor(Math.random() * 3)],
  };
}

function makeFlyers() {
  flyers = [];
  for (let i = 0; i < settings.count; i++) flyers.push(newFlyer("hamster"));
  if (settings.treats) {
    const treatCount = Math.round(settings.count * 0.6);
    for (let i = 0; i < treatCount; i++) flyers.push(newFlyer("treat"));
  }
  // Far away first, so the near flyers are drawn in front of them.
  flyers.sort(function (a, b) { return a.depth - b.depth; });
}

// A flyer that leaves at the left or the bottom comes back at the top or the
// right, at a random place, so they never fly in a fixed pattern.
function wrap(f) {
  const margin = 90 * scale;
  if (f.x > -margin && f.y < height + margin) return;
  if (Math.random() < width / (width + height)) {
    f.x = Math.random() * (width + margin);
    f.y = -margin;
  } else {
    f.x = width + margin;
    f.y = Math.random() * height - margin;
  }
}

function update(dt) {
  const speed = BASE_SPEED * scale * settings.speed;
  for (const f of flyers) {
    const s = speed * f.depth * (f.kind === "treat" ? 0.85 : 1);
    f.x += DIRECTION.x * s * dt;
    f.y += DIRECTION.y * s * dt;
    f.phase += dt * (2 + settings.speed);
    wrap(f);
  }
}

// --- Drawing -------------------------------------------------------------

function drawSky(time) {
  const sky = ctx.createLinearGradient(0, 0, 0, height);
  sky.addColorStop(0, "#050a1f");
  sky.addColorStop(1, "#1b2b5e");
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, width, height);
  for (const star of stars) {
    // Each star twinkles slowly at its own pace.
    ctx.globalAlpha = 0.45 + 0.4 * Math.sin(time * 1.3 + star.phase);
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(star.x, star.y, star.r, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

// A Syrian hamster in a clear hamster ball, drawn round the middle of the
// ball, which has a radius of 58 units. The hamster runs to the left, the
// way it flies, and the ball turns under its feet.
function drawHamster(f, time) {
  const bob = Math.sin(f.phase) * 4;
  const run = f.phase * 5;                        // the legs move fast
  ctx.save();
  ctx.translate(f.x, f.y + bob * scale);
  ctx.scale(scale * f.depth * 0.85, scale * f.depth * 0.85);

  // A soft shadow far behind, so it seems to float.
  ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
  ctx.beginPath();
  ctx.ellipse(8, 72, 40, 7, 0, 0, Math.PI * 2);
  ctx.fill();

  // The back of the ball: a light tint of its color.
  ctx.fillStyle = tint(f.color, 0.16);
  ctx.beginPath();
  ctx.arc(0, 0, 58, 0, Math.PI * 2);
  ctx.fill();

  // The hamster sits low in the ball and leans forward as it runs.
  ctx.save();
  ctx.translate(2, 16 + Math.abs(Math.sin(run)) * -2);
  ctx.rotate(-0.08);
  drawHamsterBody(run);
  ctx.restore();

  // The front of the ball: air slots that turn as the ball rolls, a rim
  // and a shine.
  const roll = -f.phase * 1.6;
  ctx.strokeStyle = tint(f.color, 0.55);
  ctx.lineWidth = 3;
  ctx.lineCap = "round";
  for (let i = 0; i < 8; i++) {
    const angle = roll + (i / 8) * Math.PI * 2;
    ctx.beginPath();
    ctx.arc(0, 0, 50, angle, angle + 0.28);
    ctx.stroke();
  }
  ctx.lineCap = "butt";
  ctx.strokeStyle = tint(f.color, 0.85);
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(0, 0, 58, 0, Math.PI * 2);
  ctx.stroke();
  ctx.strokeStyle = "rgba(255, 255, 255, 0.6)";
  ctx.lineWidth = 5;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.arc(0, 0, 47, Math.PI * 1.08, Math.PI * 1.38);
  ctx.stroke();
  ctx.lineCap = "butt";

  ctx.restore();
}

// The hamster itself, facing left: golden fur with a cream belly and the
// full cheeks of a Syrian hamster.
function drawHamsterBody(run) {
  const fur = "#d98c3a";
  const cream = "#f7e6c8";
  const pink = "#f0a3a3";
  const step = Math.sin(run) * 7;

  // The legs on the far side, a little darker, behind the body.
  ctx.fillStyle = "#d98585";
  ctx.beginPath();
  ctx.ellipse(-14 - step, 27, 5, 3.5, 0, 0, Math.PI * 2);
  ctx.ellipse(18 + step, 27, 5.5, 3.5, 0, 0, Math.PI * 2);
  ctx.fill();

  // Body: round, darker along the back.
  const body = ctx.createLinearGradient(0, -22, 0, 24);
  body.addColorStop(0, "#b8702b");
  body.addColorStop(0.45, fur);
  body.addColorStop(1, "#e7a85a");
  ctx.fillStyle = body;
  ctx.beginPath();
  ctx.ellipse(6, 4, 32, 24, 0, 0, Math.PI * 2);
  ctx.fill();
  // A short tail, hardly visible.
  ctx.fillStyle = pink;
  ctx.beginPath();
  ctx.ellipse(37, 6, 3.5, 2.5, 0.3, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = cream;
  ctx.beginPath();
  ctx.ellipse(2, 16, 23, 11, 0, 0, Math.PI * 2);
  ctx.fill();

  // Head, with the cheek pouches.
  ctx.fillStyle = fur;
  ctx.beginPath();
  ctx.arc(-22, -4, 19, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = cream;
  ctx.beginPath();
  ctx.ellipse(-28, 6, 13, 10, -0.2, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.ellipse(-37, 0, 7, 6, 0, 0, Math.PI * 2);
  ctx.fill();

  // Ears: round, with pink inside.
  for (const [x, y] of [[-10, -21], [-25, -22]]) {
    ctx.fillStyle = "#c27a32";
    ctx.beginPath();
    ctx.arc(x, y, 7, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = pink;
    ctx.beginPath();
    ctx.arc(x - 0.5, y + 0.5, 4, 0, Math.PI * 2);
    ctx.fill();
  }

  // Eye, with a small light in it, and the nose.
  ctx.fillStyle = "#1c1210";
  ctx.beginPath();
  ctx.arc(-30, -8, 3.6, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#ffffff";
  ctx.beginPath();
  ctx.arc(-31.2, -9.3, 1.2, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#e57f8a";
  ctx.beginPath();
  ctx.arc(-43, -2, 2.4, 0, Math.PI * 2);
  ctx.fill();

  // Whiskers.
  ctx.strokeStyle = "rgba(255, 255, 255, 0.7)";
  ctx.lineWidth = 0.8;
  ctx.beginPath();
  for (const dy of [-4, 0, 4]) {
    ctx.moveTo(-40, -1);
    ctx.lineTo(-54, -1 + dy * 1.6);
  }
  ctx.stroke();

  // The legs on the near side, in front, moving the other way.
  ctx.fillStyle = pink;
  ctx.beginPath();
  ctx.ellipse(-18 + step, 28, 5, 3.5, 0, 0, Math.PI * 2);
  ctx.ellipse(14 - step, 28, 5.5, 3.5, 0, 0, Math.PI * 2);
  ctx.fill();
}

// A treat, turning slowly: a sunflower seed, a pumpkin seed or a slice of carrot.
function drawTreat(f) {
  ctx.save();
  ctx.translate(f.x, f.y);
  ctx.scale(scale * f.depth * 0.8, scale * f.depth * 0.8);
  ctx.rotate(f.phase * f.spin * 0.3);
  if (f.treat === "carrot") {
    ctx.fillStyle = "#f07f22";
    ctx.beginPath();
    ctx.arc(0, 0, 13, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#f8a24c";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(0, 0, 8, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = "#fbc27c";
    ctx.beginPath();
    ctx.arc(0, 0, 3, 0, Math.PI * 2);
    ctx.fill();
  } else if (f.treat === "pumpkin") {
    ctx.fillStyle = "#e9e3c4";
    seedPath(10, 17);
    ctx.fill();
    ctx.fillStyle = "#9fbf6a";
    seedPath(7, 13);
    ctx.fill();
  } else {
    // A sunflower seed: black, with grey stripes along it.
    ctx.fillStyle = "#26231f";
    seedPath(8, 18);
    ctx.fill();
    ctx.save();
    seedPath(8, 18);
    ctx.clip();
    ctx.strokeStyle = "#c9c4b8";
    ctx.lineWidth = 1;
    for (const x of [-3.5, 3.5]) {
      ctx.beginPath();
      ctx.moveTo(x * 0.5, -15);
      ctx.lineTo(x, 15);
      ctx.stroke();
    }
    ctx.restore();
  }
  ctx.restore();
}

// A seed shape: round at the bottom and pointed at the top.
function seedPath(halfWidth, halfLength) {
  ctx.beginPath();
  ctx.moveTo(0, -halfLength);
  ctx.bezierCurveTo(halfWidth, -halfLength * 0.4, halfWidth * 1.1, halfLength, 0, halfLength);
  ctx.bezierCurveTo(-halfWidth * 1.1, halfLength, -halfWidth, -halfLength * 0.4, 0, -halfLength);
  ctx.closePath();
}

function roundedRect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

// A color from the list, with this opacity.
function tint(hex, alpha) {
  const n = parseInt(hex.slice(1), 16);
  return "rgba(" + (n >> 16) + "," + ((n >> 8) & 255) + "," + (n & 255) + "," + alpha + ")";
}

function draw(time) {
  drawSky(time);
  for (const f of flyers) {
    if (f.kind === "hamster") drawHamster(f, time);
    else drawTreat(f);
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
  // Keep the screen on while the hamsters fly, where the browser can.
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

countInput.addEventListener("input", function () {
  settings.count = Number(countInput.value);
  countValue.textContent = settings.count;
  saveSettings();
  makeFlyers();
});

speedInput.addEventListener("change", function () {
  settings.speed = Number(speedInput.value);
  saveSettings();
});

treatInput.addEventListener("change", function () {
  settings.treats = treatInput.checked;
  saveSettings();
  makeFlyers();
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
