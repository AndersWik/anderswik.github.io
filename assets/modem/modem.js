/*
 * Modem: a screensaver. An old white dial-up modem on a desk. It dials, you
 * hear the sounds of a 56k modem that connects, and the green lights on the
 * front come on and blink in the order of a real call. Then the line hangs
 * up, and after a short time the modem dials again.
 *
 * The lights are those of the classic modems: HS high speed, AA auto answer,
 * CD carrier detect, OH off hook, RD receive data, SD send data, TR terminal
 * ready and MR modem ready.
 */

// --- Settings ------------------------------------------------------------

const SETTINGS_KEY = "modem-settings";

const canvas = document.getElementById("saverCanvas");
const ctx = canvas.getContext("2d");
const soundInput = document.getElementById("soundInput");
const commandsInput = document.getElementById("commandsInput");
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
  const fallback = { sound: true, commands: true };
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
  soundInput.checked = settings.sound;
  commandsInput.checked = settings.commands;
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

// --- The call --------------------------------------------------------------

// One call, from the start to the hang-up, in seconds. Then it starts again.
// From ANSWER on, the times follow a recording of a real 56k modem.
const CYCLE = 54;
const DIAL = 2.8;        // the modem goes off hook, and the dial tone starts
const DIGITS = 4.4;      // the number, in touch-tones
const RING = 6.4;        // the other end rings
const ANSWER = 8.0;      // the other modem answers with a high tone
const AGREE = 9.1;       // the two modems agree on a standard
const PROBE = 11.3;      // they test the line
const TRAIN = 13.1;      // they train, a long hiss
const DIGITAL = 20.2;    // they test the digital line: a metallic buzz
const SETTLE = 22.9;     // a last hiss, as the modems settle
const CONNECT = 26.1;    // connected: a click, and the speaker goes off
const HANGUP = 49.0;     // the other end hangs up
const NUMBER = "0812345678";

// The lights on the front, from the left. All are green.
const LIGHTS = ["HS", "AA", "CD", "OH", "RD", "SD", "TR", "MR"];

// What the computer and the modem write, and when.
const LINES = [
  { at: 1.2, text: "ATZ", typed: true },
  { at: 1.9, text: "OK" },
  { at: 2.2, text: "ATDT " + NUMBER, typed: true },
  { at: CONNECT, text: "CONNECT 53333/V90" },
  { at: HANGUP, text: "NO CARRIER" },
];

// A random number from 0 to 1 that is always the same for the same n.
function hash(n) {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}

// A light that blinks with data: on in some of the 40 ms steps.
function busy(t, seed, density) {
  return hash(Math.floor(t * 25) * 7.13 + seed) < density;
}

// Which lights are on at time t of the call.
function lightsAt(t) {
  const on = { MR: true };
  on.TR = t >= 1.0;
  on.OH = t >= DIAL && t < HANGUP;
  on.CD = t >= CONNECT && t < HANGUP;
  on.HS = t >= CONNECT && t < HANGUP;
  on.AA = false;
  // Data to the modem: the commands, and the requests of the computer.
  const sendCommand = (t >= 1.2 && t < 1.5) || (t >= 2.2 && t < 2.9);
  const sendData = t >= CONNECT + 0.5 && t < HANGUP && busy(t, 1, 0.3);
  on.SD = sendCommand ? busy(t, 2, 0.8) : sendData;
  // Data from the modem: its answers, and the pages that come in.
  const reply = (t >= 1.9 && t < 2.05) || (t >= CONNECT && t < CONNECT + 0.3) || (t >= HANGUP && t < HANGUP + 0.2);
  const receive = t >= CONNECT + 0.5 && t < HANGUP && busy(t, 3, 0.55);
  on.RD = reply ? busy(t, 4, 0.8) : receive;
  return on;
}

// --- The modem ---------------------------------------------------------------

// The modem is drawn in points, on an area of 800 by 500, and scaled to the
// canvas.
// The corners of the top: front left, front right, back right, back left.
const TOP = [[110, 300], [690, 300], [630, 150], [170, 150]];

let scale = 1;
let areaX = 0, areaY = 0;

// A point on the top, from u (0 left, 1 right) and v (0 front, 1 back).
function onTop(u, v) {
  const fx = TOP[0][0] + (TOP[1][0] - TOP[0][0]) * u;
  const bx = TOP[3][0] + (TOP[2][0] - TOP[3][0]) * u;
  return [fx + (bx - fx) * v, TOP[0][1] + (TOP[3][1] - TOP[0][1]) * v];
}

function drawBody() {
  // A soft shadow on the desk.
  const shadow = ctx.createRadialGradient(400, 372, 20, 400, 372, 330);
  shadow.addColorStop(0, "rgba(0, 0, 0, 0.55)");
  shadow.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = shadow;
  ctx.beginPath();
  ctx.ellipse(400, 372, 330, 26, 0, 0, Math.PI * 2);
  ctx.fill();

  // The base, a little darker, under the front.
  ctx.fillStyle = "#bdb6a4";
  ctx.beginPath();
  ctx.roundRect(122, 355, 556, 18, 6);
  ctx.fill();

  // The front.
  const front = ctx.createLinearGradient(0, 300, 0, 362);
  front.addColorStop(0, "#efeadd");
  front.addColorStop(1, "#d6cfbe");
  ctx.fillStyle = front;
  ctx.beginPath();
  ctx.roundRect(110, 298, 580, 64, 10);
  ctx.fill();

  // The top: lighter at the back.
  const top = ctx.createLinearGradient(0, 150, 0, 300);
  top.addColorStop(0, "#f4f0e6");
  top.addColorStop(1, "#e4ddcd");
  ctx.fillStyle = top;
  ctx.beginPath();
  ctx.moveTo(TOP[0][0] + 6, TOP[0][1]);
  ctx.lineTo(TOP[1][0] - 6, TOP[1][1]);
  ctx.quadraticCurveTo(TOP[1][0], TOP[1][1], TOP[1][0] - 3, TOP[1][1] - 8);
  ctx.lineTo(TOP[2][0] + 1, TOP[2][1] + 6);
  ctx.quadraticCurveTo(TOP[2][0], TOP[2][1], TOP[2][0] - 8, TOP[2][1]);
  ctx.lineTo(TOP[3][0] + 8, TOP[3][1]);
  ctx.quadraticCurveTo(TOP[3][0], TOP[3][1], TOP[3][0] - 1, TOP[3][1] + 6);
  ctx.lineTo(TOP[0][0] + 3, TOP[0][1] - 8);
  ctx.quadraticCurveTo(TOP[0][0], TOP[0][1], TOP[0][0] + 6, TOP[0][1]);
  ctx.fill();

  // The raised lid on the right, with a curved edge.
  ctx.fillStyle = "#f7f4ec";
  ctx.beginPath();
  ctx.moveTo(372, 152);
  ctx.bezierCurveTo(318, 196, 300, 262, 336, 298);
  ctx.lineTo(680, 298);
  ctx.lineTo(624, 152);
  ctx.closePath();
  ctx.fill();
  // A shadow along the curved edge, and light on the top of it.
  ctx.lineWidth = 3;
  ctx.strokeStyle = "rgba(90, 80, 60, 0.18)";
  ctx.beginPath();
  ctx.moveTo(369, 153);
  ctx.bezierCurveTo(315, 197, 297, 262, 332, 298);
  ctx.stroke();
  ctx.lineWidth = 1.5;
  ctx.strokeStyle = "rgba(255, 255, 255, 0.9)";
  ctx.beginPath();
  ctx.moveTo(374, 152);
  ctx.bezierCurveTo(321, 196, 303, 262, 339, 298);
  ctx.stroke();

  // The air holes, in rows, smaller at the back.
  for (let row = 0; row < 4; row++) {
    for (let col = 0; col < 6; col++) {
      const u = 0.07 + col * 0.045 + (row % 2) * 0.022;
      const v = 0.2 + row * 0.15;
      const [x, y] = onTop(u, v);
      const size = 1 - v * 0.35;
      ctx.fillStyle = "#9d9584";
      ctx.beginPath();
      ctx.ellipse(x, y, 4.2 * size, 2.2 * size, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // A bright line along the front edge of the top.
  ctx.strokeStyle = "rgba(255, 255, 255, 0.8)";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(118, 300);
  ctx.lineTo(682, 300);
  ctx.stroke();

  // The name of the model, at the right of the front.
  ctx.textBaseline = "middle";
  ctx.textAlign = "right";
  ctx.font = "bold 21px Helvetica, Arial, sans-serif";
  ctx.fillStyle = "#48443b";
  ctx.fillText("Faxmodem", 668, 336);
  const width = ctx.measureText("Faxmodem").width;
  ctx.fillStyle = "#c62a20";
  ctx.fillText("56K ", 668 - width, 336);
}

// The lights, with their names over them. A light that is on glows.
function drawLights(on) {
  for (let i = 0; i < LIGHTS.length; i++) {
    const x = 150 + i * 34;
    const name = LIGHTS[i];
    ctx.fillStyle = "#6f6a5e";
    ctx.font = "bold 10px Helvetica, Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(name, x, 318);
    // The window of the light: a small triangle.
    ctx.fillStyle = on[name] ? "#7dff9a" : "#3d4038";
    ctx.beginPath();
    ctx.moveTo(x, 331);
    ctx.lineTo(x + 6, 341);
    ctx.lineTo(x - 6, 341);
    ctx.closePath();
    ctx.fill();
    if (on[name]) {
      const glow = ctx.createRadialGradient(x, 337, 0, x, 337, 16);
      glow.addColorStop(0, "rgba(90, 255, 130, 0.55)");
      glow.addColorStop(1, "rgba(90, 255, 130, 0)");
      ctx.fillStyle = glow;
      ctx.fillRect(x - 16, 321, 32, 32);
    }
  }
}

// The lines of the terminal, over the modem. A command is typed, a few
// letters at a time.
function drawLines(t) {
  const shown = [];
  for (const line of LINES) {
    if (t < line.at) continue;
    const letters = line.typed ? Math.floor((t - line.at) * 14) : line.text.length;
    shown.push(line.text.slice(0, letters));
  }
  ctx.font = '16px "DejaVu Sans Mono", Consolas, Menlo, monospace';
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.fillStyle = "rgba(110, 255, 150, 0.8)";
  shown.slice(-5).forEach(function (text, i) {
    ctx.fillText(text, 120, 30 + i * 22);
  });
}

// The part of the area with the modem, its shadow and the commands. The
// code fits this part to the canvas.
const FRAME = { x: 90, y: 10, w: 620, h: 390 };

function makeScene() {
  // In the screensaver the modem is a little smaller, so that it can move.
  scale = Math.min(width / FRAME.w, height / FRAME.h) * (running ? 0.92 : 0.96);
  areaX = (width - FRAME.w * scale) / 2 - FRAME.x * scale;
  areaY = (height - FRAME.h * scale) / 2 - FRAME.y * scale;
}

function update(dt) {
  // A new call: the sound starts again with the lights.
  if (clock % CYCLE < dt) playCall();
}

function draw(t) {
  // A dark room, a little lighter round the modem.
  const room = ctx.createRadialGradient(width / 2, height * 0.6, 0, width / 2, height * 0.6, Math.max(width, height) * 0.7);
  room.addColorStop(0, "#2a2c31");
  room.addColorStop(1, "#08090b");
  ctx.fillStyle = room;
  ctx.fillRect(0, 0, width, height);
  // The slow drift: a few pixels in a few minutes, only in the screensaver.
  let x = areaX, y = areaY;
  if (running) {
    x += Math.sin(t / 47) * width * 0.01;
    y += Math.cos(t / 61) * height * 0.01;
  }
  const time = t % CYCLE;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  drawBody();
  drawLights(lightsAt(time));
  if (settings.commands) drawLines(time);
  ctx.restore();
}

// --- The sound ---------------------------------------------------------------

// The Web Audio API makes all the sounds of the call, with no files. The
// code puts the sounds of one call on the time line of the AudioContext.
let audio = null;
let call = null;        // the gain node of the call that plays now

// A tone of one or more frequencies, from the time start to the time end.
function tone(out, freqs, start, end, level) {
  const gain = audio.createGain();
  gain.gain.setValueAtTime(0, start);
  gain.gain.linearRampToValueAtTime(level, start + 0.01);
  gain.gain.setValueAtTime(level, end - 0.01);
  gain.gain.linearRampToValueAtTime(0, end);
  gain.connect(out);
  for (const f of freqs) {
    const oscillator = audio.createOscillator();
    oscillator.frequency.value = f;
    oscillator.connect(gain);
    oscillator.start(start);
    oscillator.stop(end);
  }
  return gain;
}

// The two frequencies of each touch-tone key: a row and a column.
const DTMF_ROWS = [697, 770, 852, 941];
const DTMF_COLUMNS = [1209, 1336, 1477];
const KEYS = ["123", "456", "789", "*0#"];

function dtmf(key) {
  for (let r = 0; r < KEYS.length; r++) {
    const c = KEYS[r].indexOf(key);
    if (c >= 0) return [DTMF_ROWS[r], DTMF_COLUMNS[c]];
  }
  return [];
}

// Data sent as two tones, one for 0 and one for 1, 300 bits a second. The
// tone jumps between them, at random, as the bits of a message.
function fsk(out, low, high, start, end, level) {
  const gain = audio.createGain();
  gain.gain.setValueAtTime(0, start);
  gain.gain.linearRampToValueAtTime(level, start + 0.01);
  gain.gain.setValueAtTime(level, end - 0.01);
  gain.gain.linearRampToValueAtTime(0, end);
  gain.connect(out);
  const oscillator = audio.createOscillator();
  for (let t = start; t < end; t += 1 / 300) {
    oscillator.frequency.setValueAtTime(Math.random() < 0.5 ? low : high, t);
  }
  oscillator.connect(gain);
  oscillator.start(start);
  oscillator.stop(end);
}

// One second of white noise, played in a loop. The buffer has 16000 samples
// a second on all computers. Then the hiss has the same volume everywhere.
function noise(start, end) {
  const buffer = audio.createBuffer(1, 16000, 16000);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
  const source = audio.createBufferSource();
  source.buffer = buffer;
  source.loop = true;
  source.start(start);
  source.stop(end);
  return source;
}

// A gain that comes up at start, and goes down at end.
function envelope(out, start, end, level) {
  const gain = audio.createGain();
  gain.gain.setValueAtTime(0, start);
  gain.gain.linearRampToValueAtTime(level, start + 0.04);
  gain.gain.setValueAtTime(level, end - 0.04);
  gain.gain.linearRampToValueAtTime(0, end);
  gain.connect(out);
  return gain;
}

// White noise through a filter, from the low to the high frequency: the
// hiss of the training. The level goes from level to endLevel.
function hiss(out, start, end, level, endLevel, low, high) {
  const lowCut = audio.createBiquadFilter();
  lowCut.type = "highpass";
  lowCut.frequency.value = low;
  const highCut = audio.createBiquadFilter();
  highCut.type = "lowpass";
  highCut.frequency.value = high;
  const gain = audio.createGain();
  gain.gain.setValueAtTime(0, start);
  gain.gain.linearRampToValueAtTime(level, start + 0.04);
  gain.gain.linearRampToValueAtTime(endLevel, end - 0.04);
  gain.gain.linearRampToValueAtTime(0, end);
  gain.connect(out);
  noise(start, end).connect(lowCut).connect(highCut).connect(gain);
}

// The test of the digital line: a short random pattern, played again and
// again. The pattern is 126 samples long at 8000 samples a second, as on the
// digital telephone network. A sound that repeats 63.5 times a second has
// tones at all the multiples of 63.5 Hz, and sounds metallic.
function digitalTest(out, start, end, level) {
  const buffer = audio.createBuffer(1, 126, 8000);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
  const source = audio.createBufferSource();
  source.buffer = buffer;
  source.loop = true;
  const highCut = audio.createBiquadFilter();
  highCut.type = "lowpass";
  highCut.frequency.value = 3400;
  source.connect(highCut).connect(envelope(out, start, end, level));
  source.start(start);
  source.stop(end);
}

// The tones of the line test: all the multiples of 150 Hz up to 3750 Hz,
// but not 900, 1200, 1800 and 2400 Hz.
function probeTones() {
  const freqs = [];
  for (let f = 150; f <= 3750; f += 150) {
    if (![900, 1200, 1800, 2400].includes(f)) freqs.push(f);
  }
  return freqs;
}

// The click of the speaker, when it goes off.
function click(out, at) {
  noise(at, at + 0.012).connect(envelope(out, at, at + 0.012, 0.6));
}

// All the sounds of one call, from now.
function playCall() {
  stopCall();
  if (!running || !settings.sound) return;
  const AudioContext = window.AudioContext || window.webkitAudioContext;
  if (!AudioContext) return;
  audio = audio || new AudioContext();
  audio.resume();
  // The call may start a little late: the lights are already at clock % CYCLE.
  const t0 = audio.currentTime - (clock % CYCLE);
  call = audio.createGain();
  call.gain.value = 0.5;
  call.connect(audio.destination);
  // The dial tone: 350 and 440 Hz together.
  tone(call, [350, 440], t0 + DIAL, t0 + DIGITS - 0.2, 0.25);
  // The number: each key is two tones for 0.1 seconds.
  for (let i = 0; i < NUMBER.length; i++) {
    const start = t0 + DIGITS + i * 0.17;
    tone(call, dtmf(NUMBER[i]), start, start + 0.1, 0.25);
  }
  // One ring at the other end: 440 and 480 Hz.
  tone(call, [440, 480], t0 + RING, t0 + RING + 1.2, 0.15);
  // The answer: 2100 Hz, which gets louder and softer 15 times a second.
  const answer = tone(call, [2100], t0 + ANSWER, t0 + ANSWER + 2.1, 0.1);
  const wobble = audio.createOscillator();
  wobble.frequency.value = 15;
  const depth = audio.createGain();
  depth.gain.value = 0.02;
  wobble.connect(depth).connect(answer.gain);
  wobble.start(t0 + ANSWER);
  wobble.stop(t0 + ANSWER + 2.1);
  // The calling modem sends its list of standards, and the answering modem
  // answers at the same time, in a higher pair of tones.
  fsk(call, 980, 1180, t0 + AGREE, t0 + PROBE - 0.1, 0.4);
  fsk(call, 1650, 1850, t0 + AGREE + 1.0, t0 + PROBE - 0.1, 0.3);
  // The line test: two tones, many tones in two bursts, and two tones again.
  tone(call, [1800, 2400], t0 + PROBE, t0 + PROBE + 0.25, 0.4);
  tone(call, probeTones(), t0 + PROBE + 0.3, t0 + PROBE + 0.75, 0.07);
  tone(call, probeTones(), t0 + PROBE + 0.8, t0 + PROBE + 1.3, 0.05);
  tone(call, [1800, 2400], t0 + PROBE + 1.3, t0 + PROBE + 1.7, 0.4);
  // The training: a loud burst, then two long parts of hiss.
  hiss(call, t0 + TRAIN, t0 + TRAIN + 0.7, 0.55, 0.55, 100, 4000);
  hiss(call, t0 + TRAIN + 0.7, t0 + TRAIN + 2.9, 0.33, 0.33, 200, 3500);
  hiss(call, t0 + TRAIN + 2.9, t0 + DIGITAL, 0.33, 0.3, 80, 3800);
  // The test of the digital line, a short tone, and a short gap.
  digitalTest(call, t0 + DIGITAL, t0 + DIGITAL + 2.2, 0.17);
  tone(call, [1334], t0 + DIGITAL + 2.2, t0 + DIGITAL + 2.5, 0.15);
  // The last hiss fades. Then the speaker goes off with a click.
  hiss(call, t0 + SETTLE, t0 + CONNECT - 0.05, 0.37, 0.12, 150, 3600);
  click(call, t0 + CONNECT - 0.05);
}

function stopCall() {
  if (!call) return;
  const node = call;
  node.gain.setValueAtTime(node.gain.value, audio.currentTime);
  node.gain.linearRampToValueAtTime(0, audio.currentTime + 0.05);
  setTimeout(function () { node.disconnect(); }, 100);
  call = null;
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
  clock = 0;              // a new call, from the start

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
  playCall();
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
  stopCall();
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

soundInput.addEventListener("change", function () {
  settings.sound = soundInput.checked;
  saveSettings();
});

commandsInput.addEventListener("change", function () {
  settings.commands = commandsInput.checked;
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
// A browser can also keep the sound quiet until a click.
if (window.matchMedia("(display-mode: fullscreen)").matches) startSaver();
