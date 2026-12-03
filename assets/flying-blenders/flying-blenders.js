/*
 * Flying Blenders: a screensaver. Blenders full of smoothie fly across a
 * night sky with a small rotor on the lid, with pieces of fruit among them.
 *
 * The same canvas is the preview on the page and, after Start screensaver,
 * the whole screen. Everything is drawn in code. The blenders far away are
 * smaller, slower and drawn first, so the near ones fly in front: that
 * makes the sky look deep. A blender that leaves the screen at the left or
 * the bottom comes back at the top or the right.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "flying-blenders-settings";
const DIRECTION = { x: -1, y: 0.55 };   // down and to the left
const BASE_SPEED = 110;                 // pixels a second for a near blender, on a 430 pixel screen
const STAR_COUNT = 90;
const SMOOTHIES = ["#e8426a", "#f2c230", "#7cc242", "#7a4fd0", "#f28a2e", "#e86fb0"];

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const countInput = document.getElementById("countInput");
const countValue = document.getElementById("countValue");
const speedInput = document.getElementById("speedInput");
const fruitInput = document.getElementById("fruitInput");
const startButton = document.getElementById("startButton");

let width = 400;          // the size of the canvas in CSS pixels
let height = 300;
let scale = 1;            // how big things are: 1 on a 430 pixel screen
let flyers = [];          // blenders and fruit: { kind, x, y, depth, phase, spin, color }
let stars = [];
let settings = loadSettings();
let lastTime = null;
let running = false;      // true while the screensaver fills the screen
let startedAt = 0;
let firstMouse = null;
let wakeLock = null;

// --- Settings, saved between visits ---------------------------------------

function loadSettings() {
  const fallback = { count: 12, speed: 1, fruit: true };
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
  fruitInput.checked = settings.fruit;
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
    phase: Math.random() * Math.PI * 2,      // where in its bob and slosh it is
    spin: (Math.random() - 0.5) * 2,         // fruit turns as it flies
    color: SMOOTHIES[Math.floor(Math.random() * SMOOTHIES.length)],
    fruit: ["strawberry", "kiwi", "lemon"][Math.floor(Math.random() * 3)],
  };
}

function makeFlyers() {
  flyers = [];
  for (let i = 0; i < settings.count; i++) flyers.push(newFlyer("blender"));
  if (settings.fruit) {
    const fruitCount = Math.round(settings.count * 0.6);
    for (let i = 0; i < fruitCount; i++) flyers.push(newFlyer("fruit"));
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
    const s = speed * f.depth * (f.kind === "fruit" ? 0.85 : 1);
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

// A blender, drawn round its middle, about 130 units tall.
function drawBlender(f, time) {
  const bob = Math.sin(f.phase) * 4;
  ctx.save();
  ctx.translate(f.x, f.y + bob * scale);
  ctx.scale(scale * f.depth * 0.9, scale * f.depth * 0.9);
  ctx.rotate(-0.12 + Math.sin(f.phase * 0.5) * 0.05);

  // A soft shadow far behind, so it seems to float.
  ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
  ctx.beginPath();
  ctx.ellipse(8, 70, 34, 7, 0, 0, Math.PI * 2);
  ctx.fill();

  // The jar: a glass that is wider at the top.
  const jar = new Path2D();
  jar.moveTo(-28, -48);
  jar.lineTo(28, -48);
  jar.lineTo(22, 26);
  jar.lineTo(-22, 26);
  jar.closePath();

  // The smoothie in the jar, with a surface that sloshes.
  ctx.save();
  ctx.clip(jar);
  const level = -8 + Math.sin(f.phase * 0.7) * 3;
  const tilt = Math.sin(f.phase) * 5;
  const drink = ctx.createLinearGradient(0, level, 0, 26);
  drink.addColorStop(0, f.color);
  drink.addColorStop(1, shade(f.color, -0.35));
  ctx.fillStyle = drink;
  ctx.beginPath();
  ctx.moveTo(-30, level + tilt);
  ctx.quadraticCurveTo(0, level - tilt * 0.4 + 3, 30, level - tilt);
  ctx.lineTo(30, 30);
  ctx.lineTo(-30, 30);
  ctx.closePath();
  ctx.fill();
  // Small bubbles that rise in the smoothie.
  ctx.fillStyle = "rgba(255, 255, 255, 0.35)";
  for (let i = 0; i < 3; i++) {
    const by = 22 - ((time * 18 + i * 11 + f.phase * 7) % 28);
    ctx.beginPath();
    ctx.arc(-10 + i * 10, by, 1.6, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();

  // The glass itself: a light tint, a bright edge and a shine.
  ctx.fillStyle = "rgba(190, 225, 255, 0.18)";
  ctx.fill(jar);
  ctx.strokeStyle = "rgba(230, 245, 255, 0.85)";
  ctx.lineWidth = 2.5;
  ctx.stroke(jar);
  ctx.strokeStyle = "rgba(255, 255, 255, 0.55)";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(-19, -40);
  ctx.lineTo(-15, 14);
  ctx.stroke();

  // The handle, on the right of the jar.
  ctx.strokeStyle = "rgba(230, 245, 255, 0.8)";
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.moveTo(26, -36);
  ctx.quadraticCurveTo(46, -32, 42, -8);
  ctx.quadraticCurveTo(40, 8, 24, 12);
  ctx.stroke();

  // The blade at the bottom of the jar, which turns fast.
  const blade = Math.cos(time * 25 + f.phase) * 14;
  ctx.strokeStyle = "#c9ced6";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(-blade, 20);
  ctx.lineTo(blade, 22);
  ctx.stroke();

  // The base, with a dial and two buttons.
  const base = ctx.createLinearGradient(0, 26, 0, 60);
  base.addColorStop(0, "#5a616d");
  base.addColorStop(1, "#23272e");
  ctx.fillStyle = base;
  roundedRect(-30, 26, 60, 34, 7);
  ctx.fill();
  ctx.fillStyle = "#e8b455";
  ctx.beginPath();
  ctx.arc(0, 43, 7, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#23272e";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(0, 43);
  ctx.lineTo(Math.cos(f.phase) * 5, 43 + Math.sin(f.phase) * 5);
  ctx.stroke();
  ctx.fillStyle = "#7cc242";
  ctx.fillRect(-22, 40, 7, 5);
  ctx.fillStyle = "#e8426a";
  ctx.fillRect(15, 40, 7, 5);

  // The lid, and the rotor on top of it.
  ctx.fillStyle = "#30353d";
  roundedRect(-31, -56, 62, 10, 4);
  ctx.fill();
  ctx.fillStyle = "#4a515c";
  ctx.fillRect(-3, -66, 6, 11);
  drawRotor(time, f);

  ctx.restore();
}

// The rotor turns fast: a pale disk shows the blur, and the two blades get
// shorter and longer as they turn towards you and away.
function drawRotor(time, f) {
  ctx.fillStyle = "rgba(220, 230, 255, 0.18)";
  ctx.beginPath();
  ctx.ellipse(0, -67, 42, 5, 0, 0, Math.PI * 2);
  ctx.fill();
  const reach = Math.cos(time * 22 + f.phase) * 42;
  ctx.strokeStyle = "#d8dde6";
  ctx.lineWidth = 3.5;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(-reach, -67);
  ctx.lineTo(reach, -67);
  ctx.stroke();
  ctx.lineCap = "butt";
  ctx.fillStyle = "#e8b455";
  ctx.beginPath();
  ctx.arc(0, -67, 3.5, 0, Math.PI * 2);
  ctx.fill();
}

// A piece of fruit, turning slowly: a strawberry or a slice of kiwi or lemon.
function drawFruit(f) {
  ctx.save();
  ctx.translate(f.x, f.y);
  ctx.scale(scale * f.depth * 0.8, scale * f.depth * 0.8);
  ctx.rotate(f.phase * f.spin * 0.3);
  if (f.fruit === "strawberry") {
    ctx.fillStyle = "#e23b4e";
    ctx.beginPath();
    ctx.moveTo(0, 18);
    ctx.bezierCurveTo(-18, 6, -16, -12, 0, -10);
    ctx.bezierCurveTo(16, -12, 18, 6, 0, 18);
    ctx.fill();
    ctx.fillStyle = "#ffe08a";
    for (const [x, y] of [[-6, -2], [5, -3], [0, 4], [-4, 9], [5, 8]]) {
      ctx.beginPath();
      ctx.ellipse(x, y, 1.2, 1.8, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = "#4fa83a";
    for (let i = 0; i < 4; i++) {
      ctx.save();
      ctx.translate(0, -11);
      ctx.rotate(-1.2 + i * 0.8);
      ctx.beginPath();
      ctx.ellipse(0, -4, 2.5, 6, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  } else {
    const kiwi = f.fruit === "kiwi";
    ctx.fillStyle = kiwi ? "#8a6a3c" : "#f5d33b";
    ctx.beginPath();
    ctx.arc(0, 0, 16, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = kiwi ? "#8fca3f" : "#fff3a8";
    ctx.beginPath();
    ctx.arc(0, 0, 13, 0, Math.PI * 2);
    ctx.fill();
    if (kiwi) {
      ctx.fillStyle = "#f4f8e8";
      ctx.beginPath();
      ctx.arc(0, 0, 4, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#2b2b20";
      for (let i = 0; i < 10; i++) {
        const a = (i / 10) * Math.PI * 2;
        ctx.beginPath();
        ctx.ellipse(Math.cos(a) * 7, Math.sin(a) * 7, 0.9, 1.6, a, 0, Math.PI * 2);
        ctx.fill();
      }
    } else {
      // The segments of a lemon slice.
      ctx.strokeStyle = "#f5d33b";
      ctx.lineWidth = 1.5;
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2;
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.lineTo(Math.cos(a) * 13, Math.sin(a) * 13);
        ctx.stroke();
      }
    }
  }
  ctx.restore();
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

// A color a little darker (amount below 0) or lighter (above 0).
function shade(hex, amount) {
  const n = parseInt(hex.slice(1), 16);
  const channel = function (c) {
    const v = amount < 0 ? c * (1 + amount) : c + (255 - c) * amount;
    return Math.max(0, Math.min(255, Math.round(v)));
  };
  const r = channel(n >> 16), g = channel((n >> 8) & 255), b = channel(n & 255);
  return "rgb(" + r + "," + g + "," + b + ")";
}

function draw(time) {
  drawSky(time);
  for (const f of flyers) {
    if (f.kind === "blender") drawBlender(f, time);
    else drawFruit(f);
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
  // Keep the screen on while the blenders fly, where the browser can.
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

fruitInput.addEventListener("change", function () {
  settings.fruit = fruitInput.checked;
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
