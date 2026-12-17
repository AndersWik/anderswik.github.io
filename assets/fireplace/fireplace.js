/*
 * Fireplace: a screensaver. A close view of a fire in a fireplace: a line
 * of flames that rise from a bed of glowing embers, and sparks that fly up.
 * The light of the fire flickers faintly on the dark bricks behind it. The
 * sound is a soft roar with crackles and pops, made with the Web Audio API.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "fireplace-settings";

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const amountInput = document.getElementById("amountInput");
const soundInput = document.getElementById("soundInput");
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
  const fallback = { amount: 1, sound: true };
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
  soundInput.checked = settings.sound;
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

// --- Noise -----------------------------------------------------------------

// A random number from 0 to 1 that is always the same for the same n.
function hash(n) {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}

// A number from 0 to 1 that changes smoothly with t: a random value at each
// whole number, and a soft curve between them. Each seed gives a different line.
function smooth(t, seed) {
  const i = Math.floor(t);
  const f = t - i;
  const a = hash(i + seed * 57.3);
  const b = hash(i + 1 + seed * 57.3);
  return a + (b - a) * f * f * (3 - 2 * f);
}

// How bright the fire is now: it flickers, fast and slow together.
function glowAt(t) {
  return 0.75 + 0.25 * (smooth(t * 3.7, 1) * 0.6 + smooth(t * 9.3, 2) * 0.4);
}

// --- The scene -------------------------------------------------------------

// The fire is drawn in points, on an area of 800 by 500, and scaled to the
// canvas. The middle of the fire is at x 400. The hearth is at y 440.
const FLOOR = 440;
const FRAME = { x: 185, y: 110, w: 430, h: 340 };  // the part that must show

// The top of the bed of embers at x: a low heap, highest in the middle.
function bedTop(x) {
  const k = (x - 410) / 235;
  return FLOOR - 40 * Math.max(0, 1 - k * k);
}

// The tall flames rise from hot spots in the embers. Each one flares up and
// dies down at its own time, and its flames sway together, as one tongue.
const SPOTS = [250, 290, 330, 370, 410, 450, 490, 530, 565];

let scale = 1;
let areaX = 0, areaY = 0;
let wall = null;          // the bricks, drawn once for each size
let coals = [];           // the glowing embers
let flames = [];          // the flame particles
let sparks = [];
let emitted = 0;          // part of a flame not made yet, from the last frame
let sprites = [];         // a soft spot of light for each color of the flames

function makeScene() {
  // All the fire is visible. It stands on the bottom of the canvas.
  scale = Math.min(width / FRAME.w, height / FRAME.h);
  areaX = width / 2 - 400 * scale;
  areaY = height - (FRAME.y + FRAME.h) * scale;
  wall = makeWall();
}

// The bricks of the back wall, dark with soot, on a canvas that is not on
// the page. The fire lights them later.
function makeWall() {
  const ratio = window.devicePixelRatio || 1;
  const c = document.createElement("canvas");
  c.width = Math.round(width * ratio);
  c.height = Math.round(height * ratio);
  const g = c.getContext("2d");
  g.scale(ratio, ratio);
  g.fillStyle = "#0b0706";            // the mortar
  g.fillRect(0, 0, width, height);
  const bw = 64 * scale, bh = 24 * scale, gap = 3 * scale;
  let row = 0;
  for (let y = areaY + FLOOR * scale - bh; y > -bh; y -= bh) {
    const shift = row % 2 ? bw / 2 : 0;
    for (let x = -bw + shift; x < width + bw; x += bw) {
      const n = hash(row * 31.7 + Math.round(x / bw) * 7.3);
      const v = 6 + n * 6;
      g.fillStyle = `rgb(${v + 8}, ${v * 0.62}, ${v * 0.48})`;
      g.fillRect(x + gap / 2, y + gap / 2, bw - gap, bh - gap);
    }
    row++;
  }
  return c;
}

// The embers: small coals in a low heap, each with its own pulse.
function makeCoals() {
  const list = [];
  for (let i = 0; i < 140; i++) {
    const x = 195 + Math.random() * 430;
    list.push({
      x: x,
      y: bedTop(x) + 4 + Math.random() * (FLOOR - bedTop(x)),
      r: 4 + Math.random() * 7,
      seed: Math.random() * 100,
    });
  }
  return list.sort(function (a, b) { return a.y - b.y; });
}

// The color of a flame from its age a, 0 when it is new and 1 at its end:
// white-yellow at the bottom, then orange, red and dark red.
const RAMP = [
  [0, 255, 245, 210], [0.15, 255, 215, 110], [0.4, 255, 140, 40], [0.7, 220, 60, 15], [1, 120, 20, 5],
];

function rampColor(a) {
  for (let i = 1; i < RAMP.length; i++) {
    if (a <= RAMP[i][0]) {
      const p = RAMP[i - 1], q = RAMP[i];
      const k = (a - p[0]) / (q[0] - p[0]);
      return [0, 1, 2].map(function (j) { return Math.round(p[j + 1] + (q[j + 1] - p[j + 1]) * k); });
    }
  }
  return RAMP[RAMP.length - 1].slice(1);
}

// 16 soft spots of light, one for each step of the ramp. A flame is drawn
// as a copy of one of them, so the code makes no gradient for each flame.
function makeSprites() {
  const list = [];
  for (let i = 0; i < 16; i++) {
    const [r, g, b] = rampColor(i / 15);
    const c = document.createElement("canvas");
    c.width = c.height = 64;
    const s = c.getContext("2d");
    const spot = s.createRadialGradient(32, 32, 0, 32, 32, 32);
    spot.addColorStop(0, `rgba(${r}, ${g}, ${b}, 1)`);
    spot.addColorStop(0.4, `rgba(${r}, ${g}, ${b}, 0.5)`);
    spot.addColorStop(1, `rgba(${r}, ${g}, ${b}, 0)`);
    s.fillStyle = spot;
    s.fillRect(0, 0, 64, 64);
    list.push(c);
  }
  return list;
}

// --- The fire --------------------------------------------------------------

// How strong the hot spot i is at the time t, from 0 to 1. The spots in
// the middle are stronger, so the fire is highest in the middle.
function spotStrength(i, t) {
  const middle = 1 - Math.abs(SPOTS[i] - 400) / 300;
  return (0.2 + 0.8 * smooth(t * 0.7, i * 3.1 + 11)) * middle;
}

// A new flame, at one of the hot spots. A strong spot makes more flames,
// and they live longer, so its tongue is higher.
function addFlame(t) {
  const weights = SPOTS.map(function (x, i) { return spotStrength(i, t); });
  let pick = Math.random() * weights.reduce(function (a, b) { return a + b; });
  let i = 0;
  while (pick > weights[i] && i < SPOTS.length - 1) pick -= weights[i++];
  const x = SPOTS[i] + (smooth(t * 0.3, i + 20) - 0.5) * 30 + (Math.random() - 0.5) * 28;
  flames.push({
    x: x,
    y: bedTop(x) + 2 + Math.random() * 8,
    vy: -(80 + Math.random() * 60),
    lift: 210 * (0.5 + weights[i]),
    age: 0,
    life: (0.5 + Math.random() * 0.5) * (0.45 + 0.8 * weights[i]) * (0.75 + 0.25 * settings.amount),
    size: 11 + Math.random() * 11,
    spot: i,
  });
}

// A low flame, anywhere on the embers. Many of them make a line of fire
// along all the bed, under the tall tongues.
function addLowFlame() {
  const x = 200 + Math.random() * 420;
  flames.push({
    x: x,
    y: bedTop(x) + 4 + Math.random() * 6,
    vy: -(30 + Math.random() * 30),
    lift: 60,
    age: 0,
    life: 0.25 + Math.random() * 0.3,
    size: 10 + Math.random() * 6,
    spot: x / 37,
  });
}

function addSpark(x, y, fast) {
  const speed = fast ? 120 + Math.random() * 160 : 50 + Math.random() * 70;
  const angle = -Math.PI / 2 + (Math.random() - 0.5) * (fast ? 1.4 : 0.6);
  sparks.push({
    x: x, y: y,
    vx: Math.cos(angle) * speed,
    vy: Math.sin(angle) * speed,
    age: 0,
    life: 0.8 + Math.random() * 1.6,
    seed: Math.random() * 10,
  });
}

// A pop: a pocket of gas or water in the wood bursts. It throws sparks.
function pop() {
  const x = 260 + Math.random() * 290;
  const count = 6 + Math.floor(Math.random() * 10);
  for (let i = 0; i < count; i++) addSpark(x, bedTop(x) + Math.random() * 10, true);
  crackle(0, 0.5 + Math.random() * 0.3, 0.15, 0.06);
}

function update(dt) {
  const t = clock;
  // The wind in the chimney: all the flames lean a little together.
  const wind = (smooth(t * 0.4, 7) - 0.5) * 50;

  emitted += 420 * settings.amount * dt;
  while (emitted >= 1 && flames.length < 1200) {
    if (Math.random() < 0.35) addLowFlame();
    else addFlame(t);
    emitted--;
  }
  for (const f of flames) {
    f.age += dt;
    f.vy -= f.lift * dt;
    // The flames of a spot sway together, and go a little to the middle
    // as they rise. The sway is larger high in the flame.
    const sway = Math.sin(t * 2.6 + f.spot * 1.9) * 30 * (f.age / f.life + 0.3) + (400 - f.x) * 0.35 + wind;
    f.x += sway * dt;
    f.y += f.vy * dt;
  }
  flames = flames.filter(function (f) { return f.age < f.life; });

  for (const s of sparks) {
    s.age += dt;
    s.vy -= 30 * dt;                            // the hot air takes them up
    s.vx += Math.sin(t * 5 + s.seed * 7) * 90 * dt;
    s.vx *= 1 - 0.8 * dt;                       // the air slows them
    s.x += s.vx * dt;
    s.y += s.vy * dt;
  }
  sparks = sparks.filter(function (s) { return s.age < s.life; });

  // Crackles: small and often, sometimes a few close together.
  if (Math.random() < 6 * settings.amount * dt) {
    const count = Math.random() < 0.35 ? 2 + Math.floor(Math.random() * 3) : 1;
    for (let i = 0; i < count; i++) {
      crackle(i * (0.01 + Math.random() * 0.05), 0.04 + Math.random() * Math.random() * 0.3, Math.random(), 0.004 + Math.random() * 0.02);
    }
    if (Math.random() < 0.3) {
      const x = 300 + Math.random() * 220;
      addSpark(x, bedTop(x), false);
    }
  }
  // Pops: louder and not often.
  if (Math.random() < 0.12 * settings.amount * dt) pop();

  // The roar follows the flicker of the fire.
  if (roarGain) roarGain.gain.setTargetAtTime(0.18 + 0.22 * (glowAt(t) - 0.75) * 4, audio.currentTime, 0.15);
}

// --- Drawing -----------------------------------------------------------------

// The bed of embers: a dark heap of coal and ash.
function drawBed() {
  const bed = ctx.createLinearGradient(0, FLOOR - 40, 0, FLOOR);
  bed.addColorStop(0, "#2a0f06");
  bed.addColorStop(1, "#1a0b07");
  ctx.fillStyle = bed;
  ctx.beginPath();
  ctx.moveTo(170, FLOOR + 2);
  for (let x = 175; x <= 645; x += 10) ctx.lineTo(x, bedTop(x));
  ctx.lineTo(650, FLOOR + 2);
  ctx.closePath();
  ctx.fill();
}

// The embers: spots of light on the bed, each with its own slow pulse.
function drawCoals(t) {
  for (const c of coals) {
    const heat = 0.2 + 0.8 * smooth(t * 0.5 + c.seed, c.seed);
    const hot = ctx.createRadialGradient(c.x, c.y - c.r * 0.15, 0, c.x, c.y, c.r);
    hot.addColorStop(0, `rgba(255, ${Math.round(70 + 130 * heat)}, ${Math.round(20 + 40 * heat)}, ${0.9 * heat})`);
    hot.addColorStop(1, "rgba(150, 25, 5, 0)");
    ctx.globalCompositeOperation = "lighter";
    ctx.fillStyle = hot;
    ctx.beginPath();
    ctx.ellipse(c.x, c.y, c.r, c.r * 0.7, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalCompositeOperation = "source-over";
  }
}

// The flames, added on top of each other. Where many overlap, the light
// adds up to yellow and white, as in the hot middle of a real fire.
function drawFlames() {
  ctx.globalCompositeOperation = "lighter";
  for (const f of flames) {
    const a = f.age / f.life;
    // Wide and flat at the bottom, so the flames join in a line. Thinner and
    // longer as they rise, so the tongues end in points.
    const size = f.size * (1 - 0.75 * a);
    const wide = 1.7 - a;
    const tall = 1.2 + 3.8 * a;
    ctx.globalAlpha = Math.min(1, a * 5) * Math.pow(1 - a, 0.7) * 0.42;
    ctx.drawImage(sprites[Math.min(15, Math.floor(a * 16))], f.x - size * wide, f.y - size * tall / 2, size * 2 * wide, size * tall);
  }
  ctx.globalAlpha = 1;
  ctx.globalCompositeOperation = "source-over";
}

function drawSparks() {
  ctx.globalCompositeOperation = "lighter";
  for (const s of sparks) {
    const a = s.age / s.life;
    const flicker = 0.6 + 0.4 * Math.sin(s.age * 40 + s.seed * 9);
    ctx.strokeStyle = `rgba(255, ${Math.round(210 - 120 * a)}, ${Math.round(120 - 100 * a)}, ${(1 - a) * flicker})`;
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.moveTo(s.x, s.y);
    ctx.lineTo(s.x - s.vx * 0.025, s.y - s.vy * 0.025);   // a short trail
    ctx.stroke();
  }
  ctx.globalCompositeOperation = "source-over";
}

function draw(t) {
  const glow = glowAt(t);
  // The slow drift: a few pixels in a few minutes, only in the screensaver.
  let x = areaX, y = areaY;
  if (running) {
    x += Math.sin(t / 47) * width * 0.01;
    y += (Math.cos(t / 61) - 1) * height * 0.005;
  }
  const fireX = x + 410 * scale, fireY = y + 360 * scale;

  // The wall, lit by the fire.
  ctx.drawImage(wall, 0, 0, width, height);
  ctx.globalCompositeOperation = "lighter";
  const light = ctx.createRadialGradient(fireX, fireY, 0, fireX, fireY, 380 * scale);
  light.addColorStop(0, `rgba(255, 120, 40, ${0.4 * glow})`);
  light.addColorStop(0.45, `rgba(200, 70, 20, ${0.1 * glow})`);
  light.addColorStop(1, "rgba(120, 30, 10, 0)");
  ctx.fillStyle = light;
  ctx.fillRect(0, 0, width, height);
  ctx.globalCompositeOperation = "source-over";

  // The hearth under the fire, with ash.
  const floorY = y + FLOOR * scale;
  const floor = ctx.createLinearGradient(0, floorY, 0, height);
  floor.addColorStop(0, "#2a1f1a");
  floor.addColorStop(1, "#0c0908");
  ctx.fillStyle = floor;
  ctx.fillRect(0, floorY, width, height - floorY);

  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  drawBed();
  drawCoals(t);
  // A band of light along the top of the embers, where the flames start.
  ctx.globalCompositeOperation = "lighter";
  ctx.save();
  ctx.translate(410, FLOOR - 32);
  ctx.scale(1, 0.15);
  const band = ctx.createRadialGradient(0, 0, 0, 0, 0, 240);
  band.addColorStop(0, `rgba(255, 170, 60, ${0.55 * glow})`);
  band.addColorStop(1, "rgba(255, 80, 20, 0)");
  ctx.fillStyle = band;
  ctx.fillRect(-240, -240, 480, 480);
  ctx.restore();
  ctx.globalCompositeOperation = "source-over";
  drawFlames();
  drawSparks();
  ctx.restore();

  // Darker at the top, where the light of the fire does not go.
  const shade = ctx.createLinearGradient(0, 0, 0, height);
  shade.addColorStop(0, "rgba(0, 0, 0, 0.55)");
  shade.addColorStop(0.45, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = shade;
  ctx.fillRect(0, 0, width, height);
}

// --- The sound ---------------------------------------------------------------

// The Web Audio API makes the sound, with no files: a roar of low noise,
// and short clicks of noise for the crackles.
let audio = null;
let master = null;        // the gain node of all the sound
let roarGain = null;
let sources = [];         // the noise that plays in a loop, to stop later
let noiseBuffer = null;

// Two seconds of white noise, with 16000 samples a second on all computers.
// Then the noise has the same volume everywhere.
function makeNoise() {
  const buffer = audio.createBuffer(1, 32000, 16000);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
  return buffer;
}

function loopNoise(out, type, freq, level) {
  const source = audio.createBufferSource();
  source.buffer = noiseBuffer;
  source.loop = true;
  const filter = audio.createBiquadFilter();
  filter.type = type;
  filter.frequency.value = freq;
  const gain = audio.createGain();
  gain.gain.value = level;
  source.connect(filter).connect(gain).connect(out);
  source.start(0, Math.random() * 2);
  sources.push(source);
  return gain;
}

function startSound() {
  stopSound();
  if (!running || !settings.sound) return;
  const AudioContext = window.AudioContext || window.webkitAudioContext;
  if (!AudioContext) return;
  audio = audio || new AudioContext();
  audio.resume();
  noiseBuffer = noiseBuffer || makeNoise();
  master = audio.createGain();
  master.gain.setValueAtTime(0, audio.currentTime);
  master.gain.linearRampToValueAtTime(0.7, audio.currentTime + 1.5);   // the fire fades in
  master.connect(audio.destination);
  // The roar: low noise. Its volume follows the flicker, in update.
  roarGain = loopNoise(master, "lowpass", 380, 0.25);
  // A soft hiss of the gas from the wood.
  loopNoise(master, "bandpass", 2600, 0.025);
}

// One crackle: a very short click of noise. bright, from 0 to 1, makes it
// sharper. delay is in seconds from now.
function crackle(delay, strength, bright, length) {
  if (!master) return;
  const at = audio.currentTime + delay;
  const source = audio.createBufferSource();
  source.buffer = noiseBuffer;
  source.playbackRate.value = 0.7 + Math.random() * 0.8;
  const filter = audio.createBiquadFilter();
  filter.type = "highpass";
  filter.frequency.value = 700 + bright * 3500;
  const gain = audio.createGain();
  gain.gain.setValueAtTime(strength, at);
  gain.gain.exponentialRampToValueAtTime(0.0005, at + length);
  source.connect(filter).connect(gain).connect(master);
  source.start(at, Math.random() * 1.9, length + 0.01);
}

function stopSound() {
  if (!master) return;
  const node = master, old = sources;
  node.gain.cancelScheduledValues(audio.currentTime);
  node.gain.setValueAtTime(node.gain.value, audio.currentTime);
  node.gain.linearRampToValueAtTime(0, audio.currentTime + 0.2);
  setTimeout(function () {
    for (const source of old) source.stop();
    node.disconnect();
  }, 300);
  master = null;
  roarGain = null;
  sources = [];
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
  startSound();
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
  stopSound();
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
});

soundInput.addEventListener("change", function () {
  settings.sound = soundInput.checked;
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

sprites = makeSprites();
coals = makeCoals();
showSettings();
resize();
// Start with a fire that burns already, not an empty hearth.
for (let i = 0; i < 90; i++) {
  clock += 1 / 60;
  update(1 / 60);
}
requestAnimationFrame(frame);

// Installed as an app that opens on the whole screen: start at once. A
// browser only gives fullscreen after a click, so this covers the window.
// A browser can also keep the sound quiet until a click.
if (window.matchMedia("(display-mode: fullscreen)").matches) startSaver();
