/*
 * Moon Lander: land gently on a flat pad on the Moon. Tilt the phone to
 * turn the lander, and hold a finger on the screen to fire the engine. On
 * a computer, the arrow keys do the same.
 *
 * Gravity pulls the lander down all the time. The engine pushes it the way
 * its top points, and uses fuel. Touch down slowly and upright on a pad,
 * and you land; anything else is a crash.
 *
 * The tilt comes from the "deviceorientation" event, as in Marble Maze:
 * gamma is how far the phone is tipped to the left or right.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;         // one update, in ms
const GRAVITY = 16;             // pixels a second, every second, on level 1
const THRUST = 42;              // how hard the engine pushes
const FUEL_USE = 6;             // fuel a second, of 100
const TURN_SPEED = 2.5;         // radians a second, with the keys
const TILT_TURN = 1.6;          // the lander turns this much more than the phone
const MAX_ANGLE = Math.PI / 2;  // never further over than on its side
const SAFE_DOWN = 30;           // fastest safe landing speed, in pixels a second (3 m/s)
const SAFE_SIDE = 15;           // fastest safe sideways speed (1.5 m/s)
const SAFE_ANGLE = 0.21;        // how far from upright is still safe: 12 degrees
const LANDERS = 3;
const BEST_KEY = "moon-lander-best";
const SEGMENT = 18;             // the ground is made of pieces this wide

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const message = document.getElementById("message");
const startButton = document.getElementById("start");

// --- State ---------------------------------------------------------------

let screen = "menu";     // menu, flying, landed, crashed, over
let level = 1;
let score = 0;
let landers = LANDERS;
let best = loadBest();
let lander = null;       // { x, y, vx, vy, angle, fuel }
let ground = [];         // the height of the ground every SEGMENT pixels
let pads = [];           // { left, right, y, times }
let wind = 0;            // pushes the lander sideways, from level 3
let thrusting = false;   // finger on the screen, or the key held
let keys = {};
let debris = [];         // pieces flying after a crash
let stars = [];
let sensor = null;       // the latest gamma from the phone
let straight = null;     // gamma when the landing started: that counts as upright
let listening = false;
let steps = 0;
let audio = null;
let engineSound = null;  // the engine's volume, to turn up and down

for (let i = 0; i < 70; i++) {
    stars.push({ x: Math.random() * WIDTH, y: Math.random() * HEIGHT * 0.7, size: Math.random() < 0.2 ? 1.5 : 1 });
}

// --- The ground ----------------------------------------------------------

// The ground is a line through a point every 18 pixels, going up and down
// at random. Some flat stretches are pads: the narrower, the more points.
function makeGround() {
    const count = WIDTH / SEGMENT + 1;
    const rough = 14 + level * 3;
    ground = [];
    let y = HEIGHT - 110 + Math.random() * 40;
    for (let i = 0; i < count; i++) {
        y += (Math.random() - 0.5) * rough * 2;
        y = Math.max(HEIGHT - 190, Math.min(HEIGHT - 30, y));
        ground.push(y);
    }

    // The pads: 4 pieces wide is worth x2, 3 is x3, 2 is x5. From level 4
    // the widest pad is gone. The ground is split in three zones, and each
    // pad gets a zone of its own, so they never overlap.
    const kinds = level >= 4 ? [[3, 3], [2, 5]] : [[4, 2], [3, 3], [2, 5]];
    const zones = [0, 1, 2].sort(function () { return Math.random() - 0.5; });
    const zoneSize = Math.floor((count - 2) / 3);
    pads = kinds.map(function ([pieces, times], k) {
        const zoneStart = 1 + zones[k] * zoneSize;
        // The last piece of each zone stays rough ground, between the pads.
        const start = zoneStart + Math.floor(Math.random() * (zoneSize - pieces - 1));
        const end = start + pieces;
        const height = ground[start];
        for (let i = start; i <= end; i++) {
            ground[i] = height;
        }
        return { left: start * SEGMENT, right: end * SEGMENT, y: height, times: times };
    });
}

// How high the ground is at x: between two points, a straight line.
function groundAt(x) {
    const i = Math.max(0, Math.min(ground.length - 2, Math.floor(x / SEGMENT)));
    const t = (x - i * SEGMENT) / SEGMENT;
    return ground[i] + (ground[i + 1] - ground[i]) * t;
}

// --- The lander ----------------------------------------------------------

// Points of the lander, as seen from its middle, upright: the two feet,
// and the top of the cabin. Turned by its angle, then moved to where it is.
const FEET = [[-11, 14], [11, 14]];
const TOP = [0, -11];

function turned([x, y], angle) {
    return [x * Math.cos(angle) - y * Math.sin(angle), x * Math.sin(angle) + y * Math.cos(angle)];
}

function worldPoint(point) {
    const [x, y] = turned(point, lander.angle);
    return [lander.x + x, lander.y + y];
}

function startLanding() {
    makeGround();
    lander = {
        x: 60 + Math.random() * (WIDTH - 120), y: 60,
        vx: (Math.random() - 0.5) * 40, vy: 0,
        angle: 0, fuel: 100
    };
    // From level 3 there is wind, a little stronger every level.
    wind = level >= 3 ? (Math.random() < 0.5 ? -1 : 1) * (level - 2) * 2 : 0;
    debris = [];
    straight = sensor;
    screen = "flying";
    startButton.disabled = true;
    message.textContent = "Level " + level + ". Land on a pad!" + (wind ? " Watch out for the wind." : "");
}

// --- The tilt and the keys -----------------------------------------------

function onOrientation(event) {
    if (event.gamma !== null) {
        sensor = event.gamma;
    }
}

// iPhones ask first, and only after a tap.
async function startSensor() {
    if (listening || !window.DeviceOrientationEvent) {
        return;
    }
    if (typeof DeviceOrientationEvent.requestPermission === "function") {
        try {
            if (await DeviceOrientationEvent.requestPermission() !== "granted") {
                return;
            }
        } catch (error) {
            return;
        }
    }
    window.addEventListener("deviceorientation", onOrientation);
    listening = true;
}

// Turn the lander: with the phone, it leans as far as the phone does (a
// bit more, so you don't have to tip the phone far); with the keys, it
// turns while a key is held.
function steer(seconds) {
    if (keys.ArrowLeft || keys.ArrowRight) {
        lander.angle += (keys.ArrowRight ? 1 : -1) * TURN_SPEED * seconds;
    } else if (sensor !== null) {
        if (straight === null) {
            straight = sensor;
        }
        const target = (sensor - straight) * Math.PI / 180 * TILT_TURN;
        // Follow the phone smoothly, not with every little shake.
        lander.angle += (target - lander.angle) * Math.min(1, seconds * 10);
    }
    lander.angle = Math.max(-MAX_ANGLE, Math.min(MAX_ANGLE, lander.angle));
}

// --- Flying --------------------------------------------------------------

function update() {
    const seconds = STEP / 1000;
    steps++;
    debris.forEach(function (piece) {
        piece.vy += GRAVITY * seconds;
        piece.x += piece.vx * seconds;
        piece.y += piece.vy * seconds;
        piece.angle += piece.spin * seconds;
    });
    if (screen !== "flying") {
        engine(false);
        return;
    }
    steer(seconds);

    // The engine pushes the way the top of the lander points: straight up
    // when upright, more to the side the further it leans.
    const burning = (thrusting || keys.ArrowUp || keys[" "]) && lander.fuel > 0;
    engine(burning);
    if (burning) {
        lander.vx += Math.sin(lander.angle) * THRUST * seconds;
        lander.vy -= Math.cos(lander.angle) * THRUST * seconds;
        lander.fuel = Math.max(0, lander.fuel - FUEL_USE * seconds);
    }
    lander.vy += (GRAVITY + level) * seconds;
    lander.vx += wind * seconds;
    lander.x += lander.vx * seconds;
    lander.y += lander.vy * seconds;

    // The sides of the screen stop the lander.
    if (lander.x < 14 || lander.x > WIDTH - 14) {
        lander.x = Math.max(14, Math.min(WIDTH - 14, lander.x));
        lander.vx = 0;
    }

    // Has any part of the lander touched the ground?
    const points = FEET.concat([TOP]).map(worldPoint);
    if (points.some(function ([x, y]) { return y >= groundAt(x); })) {
        touchDown();
    }
}

// Touched the ground: a landing, or a crash?
function touchDown() {
    const feet = FEET.map(worldPoint);
    const pad = pads.find(function (p) {
        return feet.every(function ([x]) { return x >= p.left && x <= p.right; });
    });
    const gentle = lander.vy <= SAFE_DOWN && Math.abs(lander.vx) <= SAFE_SIDE;
    const upright = Math.abs(lander.angle) <= SAFE_ANGLE;
    if (pad && gentle && upright) {
        land(pad);
    } else {
        let why = "You crashed!";
        if (!pad) {
            why = "You missed the pads!";
        } else if (!upright) {
            why = "Too far over: it tipped!";
        } else if (lander.vy > SAFE_DOWN) {
            why = "Too fast: " + (lander.vy / 10).toFixed(1) + " m/s down!";
        } else {
            why = "Too fast to the side!";
        }
        crash(why);
    }
}

function land(pad) {
    screen = "landed";
    // Stand the lander on the pad.
    lander.y = pad.y - 14;
    lander.angle = 0;
    const points = Math.round((50 + lander.fuel) * pad.times);
    score += points;
    level++;
    sound(880, 0.15, 0);
    sound(1320, 0.3, 0.15);
    message.textContent = "Landed on the ×" + pad.times + " pad! +" + points + " points.";
    startButton.disabled = false;
    startButton.textContent = "Next landing";
}

function crash(why) {
    screen = "crashed";
    landers--;
    // The lander breaks into its lines, which fly apart.
    for (let i = 0; i < 12; i++) {
        const angle = Math.random() * Math.PI * 2;
        const speed = 30 + Math.random() * 90;
        debris.push({
            x: lander.x, y: lander.y,
            vx: Math.cos(angle) * speed + lander.vx * 0.3, vy: Math.sin(angle) * speed - 40,
            angle: Math.random() * 6, spin: (Math.random() - 0.5) * 12, size: 4 + Math.random() * 8
        });
    }
    boom();
    if (navigator.vibrate) {
        navigator.vibrate([100, 50, 200]);
    }
    startButton.disabled = false;
    if (landers > 0) {
        message.textContent = why + " " + landers + (landers === 1 ? " lander" : " landers") + " left.";
        startButton.textContent = "Try again";
    } else {
        screen = "over";
        let text = why + " Game over, with " + score + " points.";
        if (score > best) {
            best = score;
            text += " A new best!";
            try {
                localStorage.setItem(BEST_KEY, String(best));
            } catch (error) {
                // Not saved, but the game still works.
            }
        }
        message.textContent = text;
        startButton.textContent = "New game";
    }
}

function loadBest() {
    try {
        return Number(localStorage.getItem(BEST_KEY)) || 0;
    } catch (error) {
        return 0;
    }
}

// --- Sound ---------------------------------------------------------------

function startAudio() {
    if (audio !== null || !window.AudioContext) {
        return;
    }
    audio = new AudioContext();
    // The engine: noise, played over and over, with only the low sounds
    // left: a rumble. Its volume is turned up while the engine burns.
    const noise = audio.createBuffer(1, audio.sampleRate, audio.sampleRate);
    const samples = noise.getChannelData(0);
    for (let i = 0; i < samples.length; i++) {
        samples[i] = Math.random() * 2 - 1;
    }
    const source = audio.createBufferSource();
    source.buffer = noise;
    source.loop = true;
    const filter = audio.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.value = 400;
    engineSound = audio.createGain();
    engineSound.gain.value = 0;
    source.connect(filter).connect(engineSound).connect(audio.destination);
    source.start();
}

function engine(on) {
    if (engineSound) {
        engineSound.gain.setTargetAtTime(on ? 0.35 : 0, audio.currentTime, 0.05);
    }
}

function sound(frequency, seconds, delay) {
    if (!audio) {
        return;
    }
    const start = audio.currentTime + delay;
    const tone = audio.createOscillator();
    const volume = audio.createGain();
    tone.frequency.value = frequency;
    volume.gain.setValueAtTime(0.2, start);
    volume.gain.exponentialRampToValueAtTime(0.001, start + seconds);
    tone.connect(volume).connect(audio.destination);
    tone.start(start);
    tone.stop(start + seconds);
}

// A crash: a low thump that falls in pitch.
function boom() {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const thump = audio.createOscillator();
    const volume = audio.createGain();
    thump.type = "sawtooth";
    thump.frequency.setValueAtTime(120, now);
    thump.frequency.exponentialRampToValueAtTime(30, now + 0.8);
    volume.gain.setValueAtTime(0.4, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + 0.9);
    thump.connect(volume).connect(audio.destination);
    thump.start(now);
    thump.stop(now + 0.9);
}

// --- Drawing -------------------------------------------------------------

// Lines glow, like on an old vector screen, as in Rock Blaster.
function glow(color, blur) {
    ctx.strokeStyle = color;
    ctx.fillStyle = color;
    ctx.shadowColor = color;
    ctx.shadowBlur = blur;
}

function draw() {
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.shadowBlur = 0;
    ctx.fillStyle = "#ffffff";
    stars.forEach(function (star, i) {
        ctx.globalAlpha = 0.5 + 0.4 * Math.sin(steps / 30 + i);
        ctx.fillRect(star.x, star.y, star.size, star.size);
    });
    ctx.globalAlpha = 1;
    drawEarth();

    if (screen !== "menu") {
        drawGround();
        if (screen !== "crashed" && screen !== "over") {
            drawLander();
        }
        drawDebris();
        drawHud();
    } else {
        drawTitle();
    }
}

// The Earth, far away: half lit, blue with a bit of green.
function drawEarth() {
    const x = WIDTH - 40;
    const y = 120;
    ctx.save();
    ctx.beginPath();
    ctx.arc(x, y, 16, 0, Math.PI * 2);
    ctx.fillStyle = "#2a6fd6";
    ctx.fill();
    ctx.clip();
    ctx.fillStyle = "#3fa34d";
    ctx.beginPath();
    ctx.ellipse(x - 4, y - 3, 7, 5, 0.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(0, 0, 0, 0.55)";
    ctx.fillRect(x + 2, y - 16, 16, 32);
    ctx.restore();
}

function drawGround() {
    // The ground: a glowing white line, dark grey below it.
    ctx.beginPath();
    ctx.moveTo(0, HEIGHT);
    ground.forEach(function (y, i) {
        ctx.lineTo(i * SEGMENT, y);
    });
    ctx.lineTo(WIDTH, HEIGHT);
    ctx.closePath();
    ctx.fillStyle = "#1a1a1a";
    ctx.shadowBlur = 0;
    ctx.fill();
    glow("#ffffff", 6);
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ground.forEach(function (y, i) {
        ctx.lineTo(i * SEGMENT, y);
    });
    ctx.stroke();

    // The pads: thick yellow lines, with their points under them.
    pads.forEach(function (pad) {
        glow("#ffd23f", 10);
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(pad.left, pad.y);
        ctx.lineTo(pad.right, pad.y);
        ctx.stroke();
        ctx.shadowBlur = 0;
        ctx.font = "bold 13px 'Courier New', monospace";
        ctx.textAlign = "center";
        ctx.fillText("×" + pad.times, (pad.left + pad.right) / 2, pad.y + 18);
    });
    ctx.shadowBlur = 0;
}

function drawLander() {
    ctx.save();
    ctx.translate(lander.x, lander.y);
    ctx.rotate(lander.angle);
    glow("#ffffff", 8);
    ctx.lineWidth = 1.5;
    ctx.lineJoin = "round";
    // The cabin: a round top with a window.
    ctx.beginPath();
    ctx.arc(0, -3, 8, Math.PI * 0.85, Math.PI * 2.15);
    ctx.closePath();
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(0, -4, 3, 0, Math.PI * 2);
    ctx.stroke();
    // The body under it, the legs and the feet, and the engine bell.
    ctx.strokeRect(-9, 2, 18, 5);
    ctx.beginPath();
    ctx.moveTo(-7, 7);
    ctx.lineTo(-11, 14);
    ctx.moveTo(-14, 14);
    ctx.lineTo(-8, 14);
    ctx.moveTo(7, 7);
    ctx.lineTo(11, 14);
    ctx.moveTo(8, 14);
    ctx.lineTo(14, 14);
    ctx.moveTo(-3, 7);
    ctx.lineTo(-4, 11);
    ctx.lineTo(4, 11);
    ctx.lineTo(3, 7);
    ctx.stroke();
    // The flame, when the engine burns: a flickering triangle.
    if (screen === "flying" && (thrusting || keys.ArrowUp || keys[" "]) && lander.fuel > 0) {
        const length = 10 + Math.random() * 10;
        glow("#ff9a3c", 12);
        ctx.beginPath();
        ctx.moveTo(-3.5, 12);
        ctx.lineTo(0, 12 + length);
        ctx.lineTo(3.5, 12);
        ctx.stroke();
    }
    ctx.restore();
    ctx.shadowBlur = 0;
}

function drawDebris() {
    glow("#ffffff", 6);
    ctx.lineWidth = 1.5;
    debris.forEach(function (piece) {
        const dx = Math.cos(piece.angle) * piece.size / 2;
        const dy = Math.sin(piece.angle) * piece.size / 2;
        ctx.beginPath();
        ctx.moveTo(piece.x - dx, piece.y - dy);
        ctx.lineTo(piece.x + dx, piece.y + dy);
        ctx.stroke();
    });
    ctx.shadowBlur = 0;
}

// Score, landers, fuel, and the speeds: green when they are safe.
function drawHud() {
    ctx.font = "bold 14px 'Courier New', monospace";
    ctx.textAlign = "left";
    ctx.fillStyle = "#ffffff";
    ctx.fillText("SCORE " + score, 10, 22);
    ctx.fillText("LEVEL " + level, 10, 40);
    ctx.textAlign = "right";
    ctx.fillText("LANDERS " + landers, WIDTH - 10, 22);
    if (wind) {
        ctx.fillText("WIND " + (wind < 0 ? "←" : "→"), WIDTH - 10, 40);
    }

    // The fuel gauge: a bar that empties, red when it is low.
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 1;
    ctx.strokeRect(10, 50, 100, 8);
    ctx.fillStyle = lander.fuel > 25 ? "#ffd23f" : "#ff4b3e";
    ctx.fillRect(10, 50, lander.fuel, 8);

    const down = lander.vy / 10;
    const side = Math.abs(lander.vx) / 10;
    const lean = Math.round(Math.abs(lander.angle) * 180 / Math.PI);
    ctx.textAlign = "left";
    [["↓ " + down.toFixed(1) + " m/s", lander.vy <= SAFE_DOWN],
        ["↔ " + side.toFixed(1) + " m/s", Math.abs(lander.vx) <= SAFE_SIDE],
        ["∠ " + lean + "°", Math.abs(lander.angle) <= SAFE_ANGLE]].forEach(function ([text, safe], i) {
        ctx.fillStyle = safe ? "#5bff8a" : "#ff4b3e";
        ctx.fillText(text, 10 + i * 112, 78);
    });
}

function drawTitle() {
    glow("#ffffff", 12);
    ctx.font = "bold 34px 'Courier New', monospace";
    ctx.textAlign = "center";
    ctx.fillText("MOON LANDER", WIDTH / 2, HEIGHT / 2 - 40);
    ctx.shadowBlur = 0;
    ctx.font = "15px 'Courier New', monospace";
    ctx.fillText("Tilt to turn", WIDTH / 2, HEIGHT / 2);
    ctx.fillText("Hold the screen to fire", WIDTH / 2, HEIGHT / 2 + 22);
    if (best > 0) {
        ctx.fillText("Best: " + best, WIDTH / 2, HEIGHT / 2 + 60);
    }
}

// --- The loop ------------------------------------------------------------

let lastTime = performance.now();
let leftover = 0;

function gameLoop(now) {
    leftover += Math.min(now - lastTime, 250);
    lastTime = now;
    while (leftover >= STEP) {
        update();
        leftover -= STEP;
    }
    draw();
    requestAnimationFrame(gameLoop);
}

// --- Fingers, keys and the button ------------------------------------------

// A finger (or the mouse button) held anywhere on the screen fires the engine.
canvas.addEventListener("pointerdown", function (event) {
    event.preventDefault();
    thrusting = true;
    canvas.setPointerCapture(event.pointerId);
});
["pointerup", "pointercancel"].forEach(function (name) {
    canvas.addEventListener(name, function () {
        thrusting = false;
    });
});
canvas.addEventListener("contextmenu", function (event) {
    event.preventDefault();   // a long press shouldn't open a menu
});

document.addEventListener("keydown", function (event) {
    if (["ArrowLeft", "ArrowRight", "ArrowUp", " "].includes(event.key)) {
        keys[event.key] = true;
        event.preventDefault();
    }
});
document.addEventListener("keyup", function (event) {
    keys[event.key] = false;
});

startButton.addEventListener("click", async function () {
    startAudio();
    await startSensor();
    if (screen === "menu" || screen === "over") {
        level = 1;
        score = 0;
        landers = LANDERS;
    }
    startButton.blur();   // so the space bar fires the engine, not the button
    startLanding();
});

requestAnimationFrame(gameLoop);
