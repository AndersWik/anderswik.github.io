/*
 * Test Card: a screensaver. The test card that television stations showed
 * when there were no programmes: a grey grid, colour bars and a circle,
 * with the name of the station at the top. A clock can show the time in the
 * lower box, and a 1000 Hz tone can play, as on a real test card.
 *
 * A picture that does not move can burn into some screens. For this reason
 * the card moves a few pixels, very slowly.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "test-card-settings";

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const lookInput = document.getElementById("lookInput");
const boxInput = document.getElementById("boxInput");
const toneInput = document.getElementById("toneInput");
const startButton = document.getElementById("startButton");

let width = 400;          // the size of the canvas in CSS pixels
let height = 300;
let settings = loadSettings();
let lastTime = null;
let clock = 0;            // seconds of animation
let running = false;      // true while the screensaver fills the screen
let startedAt = 0;
let firstMouse = null;
let wakeLock = null;

function loadSettings() {
  const fallback = { look: "clean", box: "name", tone: true };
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
  lookInput.value = settings.look;
  boxInput.value = settings.box;
  toneInput.checked = settings.tone;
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

// --- The card ------------------------------------------------------------

// The card is drawn on a grid of 768 by 576 points, the 4:3 shape of an old
// television. The code scales it to the canvas.
const CARD_W = 768, CARD_H = 576;
const X0 = 37, X1 = 731;   // the left and right ends of the grid
const Y0 = 16, Y1 = 558;   // the top and bottom of the grid
const COLUMNS = 17, ROWS = 13;
const DX = (X1 - X0) / COLUMNS, DY = (Y1 - Y0) / ROWS;
const CX = 384, CY = 287, R = 252;   // the circle
const GREY = "#7a7a7a";
const NAME = "WIKTV";      // the name of the station, in the top box
const PLACE = "SVERIGE";   // the text in the lower box
const FONT = "Helvetica, Arial, sans-serif";

let cache = null;          // the card, drawn once for each size
let scale = 1;             // CSS pixels for one point of the card
let cardX = 0, cardY = 0; // where the card starts on the canvas

// The x of grid line i and the y of grid line j.
function gx(i) { return X0 + DX * i; }
function gy(j) { return Y0 + DY * j; }

function box(c, x, y, w, h, color) {
  c.fillStyle = color;
  c.fillRect(x, y, w, h);
}

// The grey grid, its border, and the coloured blocks at the sides.
function drawGrid(c) {
  box(c, 0, 0, CARD_W, CARD_H, GREY);
  // The border: black and white blocks, one for each square of the grid.
  for (let i = 0; i < COLUMNS; i++) {
    const color = i % 2 ? "#ffffff" : "#000000";
    box(c, gx(i), 0, DX, Y0, color);
    box(c, gx(i), Y1, DX, CARD_H - Y1, color);
  }
  for (let j = 0; j < ROWS; j++) {
    const color = j % 2 ? "#ffffff" : "#000000";
    box(c, 0, gy(j), X0, DY, color);
    box(c, X1, gy(j), CARD_W - X1, DY, color);
  }
  // The white lines of the grid.
  c.strokeStyle = "#ffffff";
  c.lineWidth = 3;
  c.beginPath();
  for (let i = 0; i <= COLUMNS; i++) {
    c.moveTo(gx(i), Y0);
    c.lineTo(gx(i), Y1);
  }
  for (let j = 0; j <= ROWS; j++) {
    c.moveTo(X0, gy(j));
    c.lineTo(X1, gy(j));
  }
  c.stroke();
  // Next to a black border block, the grey square goes to the black, with
  // no white line between them.
  for (let j = 0; j < ROWS; j += 2) {
    box(c, X0 - 2.5, gy(j) + 1.5, 4.5, DY - 3, GREY);
    box(c, X1 - 2, gy(j) + 1.5, 4.5, DY - 3, GREY);
  }
  // The coloured blocks cover the white lines inside them, but not the
  // lines round them.
  const blocks = [
    [1, gy(1), CY, "#1f9a8a"], [1, CY, gy(12), "#c8507a"],
    [2, gy(1), gy(3), "#3a6ae0"], [2, gy(10), gy(12), "#c87a10"],
    [14, gy(1), gy(3), "#3a6ae0"], [14, gy(10), gy(12), "#c87a10"],
    [15, gy(1), CY, "#8a9a20"], [15, CY, gy(12), "#7a5ae0"],
  ];
  for (const [i, from, to, color] of blocks) {
    const y0 = from === CY ? from : from + 1.5;
    const y1 = to === CY ? to : to - 1.5;
    box(c, gx(i) + 1.5, y0, DX - 3, y1 - y0, color);
  }
}

// Everything in the circle, from the top to the bottom.
function drawCircle(c) {
  const L = CX - R, W = 2 * R;
  c.save();
  c.beginPath();
  c.arc(CX, CY, R, 0, Math.PI * 2);
  c.clip();
  // White at the top, with black at the sides and a thin black line.
  box(c, L, 0, W, gy(3), "#ffffff");
  box(c, L, gy(2), 262 - L, DY, "#000000");
  box(c, 505, gy(2), CX + R - 505, DY, "#000000");
  box(c, 278, gy(2), 4, DY, "#000000");
  // Black and white bars, half a square wide.
  for (let i = -14; i < 14; i++) {
    box(c, CX + i * DX / 2, gy(3), DX / 2, DY, i % 2 ? "#ffffff" : "#000000");
  }
  // Six colour bars, two squares wide. The first and last go to the edge.
  const bars = ["#c8c000", "#10b8c8", "#10b010", "#d010d0", "#d81010", "#1010e0"];
  for (let k = 0; k < bars.length; k++) {
    let x0 = CX + 2 * DX * (k - 3), x1 = x0 + 2 * DX;
    if (k === 0) x0 = L;
    if (k === bars.length - 1) x1 = CX + R;
    box(c, x0, gy(4), x1 - x0, gy(6) - gy(4), bars[k]);
  }
  // A black band, and stripes that get thinner from left to right.
  box(c, L, gy(6), W, gy(9) - gy(6), "#000000");
  let x = 186;
  for (const [period, end] of [[16, 262], [10, 340], [7, 420], [5, 500], [3.4, 585]]) {
    box(c, x, gy(7), end - x, gy(9) - gy(7), "#6a6a6a");
    for (let s = x; s < end; s += period) {
      box(c, s, gy(7), Math.min(period / 2, end - s), gy(9) - gy(7), "#e8e8e8");
    }
    x = end;
  }
  box(c, 585, gy(7), CX + R - 585, gy(9) - gy(7), "#4a4a4a");
  // Eleven steps of grey, from black to white.
  for (let k = 0; k < 11; k++) {
    const v = Math.round(255 * k / 10);
    box(c, L + k * W / 11, gy(9), W / 11 + 0.5, DY, "rgb(" + v + "," + v + "," + v + ")");
  }
  // White behind the lower box, and yellow and red at the bottom.
  box(c, L, gy(10), W, DY, "#ffffff");
  box(c, L, gy(11), W, CARD_H, "#d8c000");
  box(c, CX - 18, gy(11), 36, CARD_H, "#d81010");
  // The white lines across the black band, and the cross in the middle.
  c.strokeStyle = "#ffffff";
  c.lineWidth = 2.5;
  c.beginPath();
  for (let i = 0; i <= COLUMNS; i++) {
    c.moveTo(gx(i), gy(6));
    c.lineTo(gx(i), gy(7));
  }
  c.stroke();
  box(c, CX - 18, gy(5), 36, 350 - gy(5), "#000000");
  c.lineWidth = 3;
  c.beginPath();
  c.moveTo(CX, gy(5) + 4);
  c.lineTo(CX, 346);
  c.stroke();
  c.lineWidth = 2.5;
  c.beginPath();
  c.moveTo(L, CY);
  c.lineTo(CX + R, CY);
  c.stroke();
  c.restore();
}

// A black box with white text in the middle of it.
function drawLabel(c, x, y, w, text, size) {
  box(c, x, y, w, DY, "#000000");
  c.fillStyle = "#ffffff";
  c.font = size + "px " + FONT;
  c.textAlign = "center";
  c.textBaseline = "middle";
  c.fillText(text, x + w / 2, y + DY / 2 + 1);
}

function drawCard(c) {
  drawGrid(c);
  drawCircle(c);
  drawLabel(c, 300, gy(1), 166, NAME, 34);
}

// The lower box: the place, or the time now.
function drawLowerBox(c) {
  let text = PLACE;
  if (settings.box === "clock") {
    const now = new Date();
    text = [now.getHours(), now.getMinutes(), now.getSeconds()]
      .map(function (n) { return String(n).padStart(2, "0"); }).join(":");
  }
  drawLabel(c, 262, gy(10), 243, text, 36);
}

function makeScene() {
  // The card keeps its 4:3 shape. On a wide screen there is black at the
  // sides, as on an old programme on a new television. In the screensaver
  // the card is a little smaller, so that it can move.
  scale = Math.min(width / CARD_W, height / CARD_H) * (running ? 0.98 : 1);
  cardX = (width - CARD_W * scale) / 2;
  cardY = (height - CARD_H * scale) / 2;
  // The card does not change. Draw it once, on a canvas that is not on the
  // page, and copy that canvas in each frame.
  const ratio = window.devicePixelRatio || 1;
  cache = document.createElement("canvas");
  cache.width = Math.round(CARD_W * scale * ratio);
  cache.height = Math.round(CARD_H * scale * ratio);
  const c = cache.getContext("2d");
  c.scale(cache.width / CARD_W, cache.height / CARD_H);
  drawCard(c);
}

// --- Old TV ----------------------------------------------------------------

// Lines across the picture, a band of light that rolls down slowly, and a
// little flicker.
function drawOldTv(x, y, w, h, t) {
  ctx.fillStyle = "rgba(0, 0, 0, 0.18)";
  for (let line = y; line < y + h; line += 3) {
    ctx.fillRect(x, line, w, 1);
  }
  const bandY = y + ((t / 7) % 1.3 - 0.15) * h;
  const band = ctx.createLinearGradient(0, bandY - h * 0.08, 0, bandY + h * 0.08);
  band.addColorStop(0, "rgba(255, 255, 255, 0)");
  band.addColorStop(0.5, "rgba(255, 255, 255, 0.07)");
  band.addColorStop(1, "rgba(255, 255, 255, 0)");
  ctx.fillStyle = band;
  ctx.fillRect(x, bandY - h * 0.08, w, h * 0.16);
  ctx.fillStyle = "rgba(0, 0, 0, " + (Math.random() * 0.04) + ")";
  ctx.fillRect(x, y, w, h);
  // Darker at the corners, as on the round glass of an old television.
  const shade = ctx.createRadialGradient(x + w / 2, y + h / 2, h * 0.4, x + w / 2, y + h / 2, w * 0.65);
  shade.addColorStop(0, "rgba(0, 0, 0, 0)");
  shade.addColorStop(1, "rgba(0, 0, 0, 0.45)");
  ctx.fillStyle = shade;
  ctx.fillRect(x, y, w, h);
}

// --- The tone ----------------------------------------------------------------

// The Web Audio API makes the tone: a sine wave of 1000 Hz. The gain 0.126
// is -18 dB, the level that stations used to set up their sound.
let audio = null;
let tone = null;

function startTone() {
  if (!settings.tone || tone) return;
  const AudioContext = window.AudioContext || window.webkitAudioContext;
  if (!AudioContext) return;
  audio = audio || new AudioContext();
  audio.resume();
  const oscillator = audio.createOscillator();
  oscillator.frequency.value = 1000;
  const gain = audio.createGain();
  // A start and a stop of 50 ms: a tone that starts at full level clicks.
  gain.gain.setValueAtTime(0, audio.currentTime);
  gain.gain.linearRampToValueAtTime(0.126, audio.currentTime + 0.05);
  oscillator.connect(gain).connect(audio.destination);
  oscillator.start();
  tone = { oscillator: oscillator, gain: gain };
}

function stopTone() {
  if (!tone) return;
  const now = audio.currentTime;
  tone.gain.gain.setValueAtTime(tone.gain.gain.value, now);
  tone.gain.gain.linearRampToValueAtTime(0, now + 0.05);
  tone.oscillator.stop(now + 0.06);
  tone = null;
}

function update(dt) {
  // Nothing on the card moves. The clock and the drift come from the time.
}

function draw(t) {
  ctx.fillStyle = "#000000";
  ctx.fillRect(0, 0, width, height);
  // The slow drift: a few pixels in a few minutes, only in the screensaver.
  let x = cardX, y = cardY;
  if (running) {
    x += Math.sin(t / 47) * width * 0.008;
    y += Math.cos(t / 61) * height * 0.008;
  }
  const w = CARD_W * scale, h = CARD_H * scale;
  ctx.drawImage(cache, x, y, w, h);
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  drawLowerBox(ctx);
  ctx.restore();
  if (settings.look === "old") drawOldTv(x, y, w, h, t);
}

// --- The loop ------------------------------------------------------------

function frame(now) {
  if (lastTime === null) lastTime = now;
  // After a hidden tab, don't jump far: at most a quarter of a second.
  const dt = Math.min((now - lastTime) / 1000, 0.25);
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
  startTone();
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
  stopTone();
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

lookInput.addEventListener("change", function () {
  settings.look = lookInput.value;
  saveSettings();
});

boxInput.addEventListener("change", function () {
  settings.box = boxInput.value;
  saveSettings();
});

toneInput.addEventListener("change", function () {
  settings.tone = toneInput.checked;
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
// A browser can also keep the tone quiet until a click.
if (window.matchMedia("(display-mode: fullscreen)").matches) startSaver();
