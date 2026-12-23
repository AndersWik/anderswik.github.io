/*
 * Terminal: a screensaver. Columns of green characters fall down a black
 * screen, like the output of a very fast terminal.
 *
 * Each column has one stream of characters. The head of the stream falls,
 * and the characters behind it fade. Streams have different lengths and
 * speeds. In some columns a band of light moves down through the stream,
 * faster than the stream itself, and makes the characters almost white.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "terminal-settings";
const CHARACTERS = {
  katakana: "ｦｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789",
  letters: "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
  binary: "01",
};
const FONTS = {
  katakana: '"Hiragino Kaku Gothic ProN", "MS Gothic", "Noto Sans Mono CJK JP", "Noto Sans CJK JP", monospace',
  letters: '"DejaVu Sans Mono", Consolas, "Courier New", monospace',
  binary: '"DejaVu Sans Mono", Consolas, "Courier New", monospace',
};
const GREEN = [0, 255, 70];       // terminal green
const WHITE = [225, 255, 230];    // almost white, with a little green
const LIGHT_SHARE = 0.3;          // a light moves through about 3 columns in 10
const LIGHT_WIDTH = 2;            // how many characters the light covers

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const sizeInput = document.getElementById("sizeInput");
const speedInput = document.getElementById("speedInput");
const charsInput = document.getElementById("charsInput");
const startButton = document.getElementById("startButton");

let width = 400;          // the size of the canvas in CSS pixels
let height = 300;
let rows = 0;             // how many characters fit in a column
let columns = [];         // one stream for each column
let settings = loadSettings();
let lastTime = null;
let running = false;      // true while the screensaver fills the screen
let startedAt = 0;
let firstMouse = null;
let wakeLock = null;

// --- Settings, saved between visits ---------------------------------------

function loadSettings() {
  const fallback = { size: 20, speed: 1, chars: "binary" };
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
  charsInput.value = settings.chars;
}

// --- Size ----------------------------------------------------------------

// The canvas has as many pixels as the screen shows, times the pixel ratio
// of the screen, so the characters are sharp. The code draws in CSS pixels.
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
  makeColumns();
}

// --- The columns ---------------------------------------------------------

function randomCharacter() {
  const set = CHARACTERS[settings.chars] || CHARACTERS.binary;
  return set[Math.floor(Math.random() * set.length)];
}

// A new stream for a column: a random length and speed. Some streams
// have a light in them. A stream starts above the screen, after a short
// random wait, so the columns do not all start together, but few columns
// stay empty.
function newStream(column) {
  column.length = 25 + Math.floor(Math.random() * 101);
  column.speed = 6 + Math.random() * 12;               // characters a second
  column.head = -Math.random() * rows * 0.15;
  column.light = Math.random() < LIGHT_SHARE ? -LIGHT_WIDTH * 2 : null;
}

function makeColumns() {
  const size = settings.size;
  const count = Math.ceil(width / size);
  rows = Math.ceil(height / size);
  columns = [];
  for (let i = 0; i < count; i++) {
    const column = { x: i * size + size / 2, chars: [], lastRow: -1 };
    for (let r = 0; r < rows; r++) column.chars.push(randomCharacter());
    newStream(column);
    // At the start, put the streams anywhere on the screen, so the
    // screen is full at once.
    column.head = Math.random() * (rows + column.length);
    columns.push(column);
  }
}

function update(dt) {
  for (const column of columns) {
    column.head += column.speed * settings.speed * dt;

    // When the head goes into a new row, that row gets a new character.
    const row = Math.floor(column.head);
    if (row !== column.lastRow && row >= 0 && row < rows) {
      column.chars[row] = randomCharacter();
    }
    column.lastRow = row;

    // Now and then a character in the stream changes.
    if (Math.random() < dt * 4) {
      column.chars[Math.floor(Math.random() * rows)] = randomCharacter();
    }

    // The light moves from the tail to the head, faster than the stream,
    // and then starts again at the tail.
    if (column.light !== null) {
      column.light += column.speed * settings.speed * 2.5 * dt;
      if (column.light > column.length + LIGHT_WIDTH * 2) column.light = -LIGHT_WIDTH * 2;
    }

    // When all the stream is below the screen, a new stream starts.
    if (column.head - column.length > rows) newStream(column);
  }
}

// --- Drawing -------------------------------------------------------------

// How bright the light makes a character: 1 in the middle of the light, and
// less at each side. The position counts from the tail of the stream.
function lightAt(column, position) {
  if (column.light === null) return 0;
  const distance = position - column.light;
  return Math.exp(-(distance * distance) / (2 * LIGHT_WIDTH * LIGHT_WIDTH));
}

// A color between green (0) and almost white (1).
function mix(amount) {
  const c = GREEN.map(function (g, i) { return Math.round(g + (WHITE[i] - g) * amount); });
  return c[0] + "," + c[1] + "," + c[2];
}

function draw() {
  ctx.fillStyle = "#000000";
  ctx.fillRect(0, 0, width, height);
  ctx.font = settings.size + "px " + (FONTS[settings.chars] || FONTS.binary);
  ctx.textAlign = "center";
  ctx.textBaseline = "top";
  ctx.shadowColor = "rgba(160, 255, 180, 0.9)";

  for (const column of columns) {
    const head = Math.floor(column.head);
    // k is the distance from the head: 0 is the head, length - 1 the tail.
    for (let k = 0; k < column.length; k++) {
      const row = head - k;
      if (row < 0) break;
      if (row >= rows) continue;
      const fade = 1 - k / column.length;
      let light = lightAt(column, column.length - k);
      if (k === 0) light = Math.max(light, 0.35);     // the head is a little brighter
      ctx.fillStyle = "rgba(" + mix(light) + "," + Math.max(fade, light) + ")";
      ctx.shadowBlur = light > 0.5 ? settings.size * 0.6 : 0;
      ctx.fillText(column.chars[row], column.x, row * settings.size);
    }
  }
  ctx.shadowBlur = 0;
}

// --- The loop ------------------------------------------------------------

function frame(now) {
  if (lastTime === null) lastTime = now;
  // After a hidden tab, don't jump far: at most a quarter of a second.
  const dt = Math.min((now - lastTime) / 1000, 0.25);
  lastTime = now;
  update(dt);
  draw();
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
  // Keep the screen on while the characters fall, where the browser can.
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
  makeColumns();
});

speedInput.addEventListener("change", function () {
  settings.speed = Number(speedInput.value);
  saveSettings();
});

charsInput.addEventListener("change", function () {
  settings.chars = charsInput.value;
  saveSettings();
  makeColumns();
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
