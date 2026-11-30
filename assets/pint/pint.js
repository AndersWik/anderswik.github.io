/*
 * Pint: your phone is a glass of beer. Tip it like a glass, and the beer
 * stays level with the world, and pours out over the rim, just like real
 * beer. Tip it towards your face to "drink" it.
 *
 * The tilt comes from the "deviceorientation" event, as in the Bubble level
 * and Marble Maze. On a computer, the mouse tips the glass instead.
 *
 * The glass is seen from the side, as a shape with four corners. The beer
 * is the part of the glass below a straight line, the surface, which is
 * always at right angles to gravity. Its height is found so that the area
 * under it is the amount of beer left.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;        // one update, in ms
const FULL = 0.86;             // a fresh pint fills this part of the glass; the rest is foam
const FLOW = 2.5;              // how fast beer over the rim pours out, per second
const FOAM_START = 34;         // pixels of foam on a fresh pint...
const FOAM_LEAST = 10;         // ...that slowly settles to this
const REFILL_TIME = 1800;      // ms to pour a new pint
const PINT_ML = 568;           // a British pint
const BEST_KEY = "pint-best";

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("glass");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const message = document.getElementById("message");
const startButton = document.getElementById("start");

// The glass, seen from the side: wide at the rim, narrower at the bottom.
// The corners go round clockwise, starting at the rim.
const GLASS = [[40, 40], [320, 40], [290, 520], [70, 520]];

// --- State ---------------------------------------------------------------

let state = "ready";     // ready, full, drinking, empty, refilling
let amount = 0;          // beer left, as an area in square pixels
let foam = FOAM_START;   // how thick the foam is
let tip = 0;             // how far the glass is tipped, in radians: 0 is upright
let angle = 0;           // the tip we can see on the screen, to the left or right
let shown = 0;           // the angle the surface is drawn at: it sloshes a little behind
let sloshSpeed = 0;
let flowing = 0;         // how much beer is pouring out right now, per second
let clock = 0;           // ms since the first sip
let refillClock = 0;
let best = loadBest();
let bubbles = [];
let sensor = null;       // the latest { beta, gamma } from the phone
let upright = null;      // the phone's tilt when Start was tapped: that counts as upright
let listening = false;
let mouseAngle = null;   // the tip from the mouse, on a computer
let audio = null;
let noise = null;
let glugClock = 0;

// --- Areas ---------------------------------------------------------------

function dot(point, g) {
    return point[0] * g[0] + point[1] * g[1];
}

// The area of a shape with straight sides (the shoelace formula): go round
// the corners, and add up the cross products of each corner and the next.
function area(shape) {
    let sum = 0;
    shape.forEach(function (p, i) {
        const q = shape[(i + 1) % shape.length];
        sum += p[0] * q[1] - q[0] * p[1];
    });
    return Math.abs(sum) / 2;
}

// The part of a shape that lies "below" a line: where dot(point, g) is at
// least "level". g points the way gravity pulls. Each side of the shape
// that crosses the line is cut where it crosses (Sutherland-Hodgman).
function below(shape, g, level) {
    const result = [];
    shape.forEach(function (p, i) {
        const q = shape[(i + 1) % shape.length];
        const pIn = dot(p, g) >= level;
        const qIn = dot(q, g) >= level;
        if (pIn) {
            result.push(p);
        }
        if (pIn !== qIn) {
            // Where the side crosses the line: a part t of the way from p to q.
            const t = (level - dot(p, g)) / (dot(q, g) - dot(p, g));
            result.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]);
        }
    });
    return result;
}

// Gravity, as seen from the glass, when the glass is tipped by "radians".
function gravity(radians) {
    return [Math.sin(radians), Math.cos(radians)];
}

// Where the surface is: the level of the line that has "beer" square
// pixels of glass below it. More level means less below it, so we can
// halve the search 30 times, like guessing a number between 1 and 100.
function surfaceLevel(g, beer) {
    const levels = GLASS.map(function (p) { return dot(p, g); });
    let low = Math.min.apply(null, levels);
    let high = Math.max.apply(null, levels);
    for (let i = 0; i < 30; i++) {
        const middle = (low + high) / 2;
        if (area(below(GLASS, g, middle)) > beer) {
            low = middle;
        } else {
            high = middle;
        }
    }
    return (low + high) / 2;
}

// How much beer the glass can hold when it is tipped: everything below the
// lower corner of the rim. More, and it pours out over the rim.
function capacity(radians) {
    const g = gravity(radians);
    const rimLevel = Math.max(dot(GLASS[0], g), dot(GLASS[1], g));
    return area(below(GLASS, g, rimLevel));
}

const GLASS_AREA = area(GLASS);

// --- The tilt ------------------------------------------------------------

// Which way is "up", seen from the phone: x to the right of the screen, y
// to its top, z out of the screen. beta tips the phone forward and back,
// gamma left and right, and together they give the direction of up (the
// formula comes from the way the phone's sensors turn the phone).
function upFromSensor(beta, gamma) {
    const b = beta * Math.PI / 180;
    const c = gamma * Math.PI / 180;
    return { x: -Math.sin(c) * Math.cos(b), y: Math.sin(b), z: Math.cos(c) * Math.cos(b) };
}

// Two angles from the tilt: how far the glass is tipped from upright, in
// any direction, and how far it is turned to the left or right, which is
// the angle we can see the beer at on the screen.
function readTilt() {
    if (mouseAngle !== null) {
        return { tip: Math.abs(mouseAngle), angle: mouseAngle };
    }
    if (!sensor) {
        return { tip: 0, angle: 0 };
    }
    // The first reading after Start counts as upright, if there was none.
    if (!upright && state !== "ready") {
        upright = sensor;
    }
    if (!upright) {
        return { tip: 0, angle: 0 };
    }
    // Most people hold a phone leaned back a little. The lean at Start
    // counts as upright: turn every reading forward by that much, around
    // the phone's side-to-side axis.
    const start = upFromSensor(upright.beta, upright.gamma);
    const lean = Math.atan2(start.z, start.y);
    const raw = upFromSensor(sensor.beta, sensor.gamma);
    const up = {
        x: raw.x,
        y: raw.y * Math.cos(lean) + raw.z * Math.sin(lean),
        z: -raw.y * Math.sin(lean) + raw.z * Math.cos(lean)
    };
    // Tipped: the angle between the glass, the phone's y, and up.
    const result = { tip: Math.acos(Math.max(-1, Math.min(1, up.y))), angle: angle };
    // Gravity on the screen: down is minus up, and the screen's y goes
    // down. Lying flat, gravity points into the screen, and the angle we
    // can see means nothing: keep the last one.
    const x = -up.x;
    const y = up.y;
    if (Math.hypot(x, y) > 0.25) {
        result.angle = Math.atan2(x, y);
    }
    return result;
}

function onOrientation(event) {
    if (event.beta !== null && event.gamma !== null) {
        sensor = { beta: event.beta, gamma: event.gamma };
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

// On a computer, the mouse across the glass tips it: the middle is
// upright, the edges far over to the left or right.
canvas.addEventListener("pointermove", function (event) {
    if (sensor) {
        return;
    }
    const box = canvas.getBoundingClientRect();
    const across = (event.clientX - box.left) / box.width - 0.5;
    mouseAngle = Math.max(-1, Math.min(1, across * 2)) * 2.1;
});

canvas.addEventListener("pointerleave", function () {
    if (!sensor) {
        mouseAngle = 0;
    }
});

// --- Sound ---------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
        noise = audio.createBuffer(1, audio.sampleRate, audio.sampleRate);
        const samples = noise.getChannelData(0);
        for (let i = 0; i < samples.length; i++) {
            samples[i] = Math.random() * 2 - 1;
        }
    }
}

// A short burst of noise through a filter: a deep "glug", or a high fizz.
function noiseBurst(seconds, frequency, loudness, type) {
    if (!audio) {
        return;
    }
    const source = audio.createBufferSource();
    const filter = audio.createBiquadFilter();
    const volume = audio.createGain();
    source.buffer = noise;
    filter.type = type || "bandpass";
    filter.frequency.value = frequency;
    filter.Q.value = type ? 0.7 : 6;
    volume.gain.setValueAtTime(loudness, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + seconds);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + seconds);
}

function glug() {
    noiseBurst(0.12, 220 + Math.random() * 120, 0.5);
}

// A burp: a low buzz that wobbles in pitch, through a filter that makes it
// sound like it comes from inside.
function burp() {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const buzz = audio.createOscillator();
    const wobble = audio.createOscillator();
    const wobbleSize = audio.createGain();
    const filter = audio.createBiquadFilter();
    const volume = audio.createGain();
    buzz.type = "sawtooth";
    buzz.frequency.setValueAtTime(95, now);
    buzz.frequency.linearRampToValueAtTime(70, now + 0.7);
    wobble.frequency.value = 22;
    wobbleSize.gain.value = 14;
    wobble.connect(wobbleSize).connect(buzz.frequency);
    filter.type = "lowpass";
    filter.frequency.value = 500;
    volume.gain.setValueAtTime(0.001, now);
    volume.gain.exponentialRampToValueAtTime(0.5, now + 0.08);
    volume.gain.exponentialRampToValueAtTime(0.001, now + 0.75);
    buzz.connect(filter).connect(volume).connect(audio.destination);
    buzz.start(now);
    wobble.start(now);
    buzz.stop(now + 0.8);
    wobble.stop(now + 0.8);
}

// --- The game ------------------------------------------------------------

function update() {
    const seconds = STEP / 1000;
    const tilt = readTilt();
    tip = tilt.tip;
    angle = tilt.angle;

    // The surface follows the tilt on a spring, so it sloshes a little.
    sloshSpeed += ((angle - shown) * 60 - sloshSpeed * 7) * seconds;
    shown += sloshSpeed * seconds;

    if (state === "refilling") {
        refillClock += STEP;
        const t = Math.min(1, refillClock / REFILL_TIME);
        amount = GLASS_AREA * FULL * t;
        foam = FOAM_START * t;
        if (Math.random() < 0.3) {
            noiseBurst(0.2, 5000, 0.03, "highpass");   // fizz
        }
        if (t === 1) {
            pourDone();
        }
    } else if (state === "full" || state === "drinking") {
        // Beer above the rim pours out, faster the further over it is.
        const room = capacity(tip);
        flowing = amount > room ? (amount - room) * FLOW + GLASS_AREA * 0.02 : 0;
        amount = Math.max(0, amount - flowing * seconds);
        foam = Math.max(FOAM_LEAST, foam - 1.5 * seconds);
        if (flowing > 0) {
            if (state === "full") {
                state = "drinking";
                clock = 0;
                message.textContent = "Glug, glug, glug...";
            }
            glugClock += STEP;
            if (glugClock > 160) {
                glugClock = 0;
                glug();
            }
        }
        if (state === "drinking") {
            clock += STEP;
        }
        if (amount < GLASS_AREA * 0.004) {
            finish();
        }
    }
    moveBubbles(seconds);
}

function finish() {
    state = "empty";
    amount = 0;
    flowing = 0;
    const time = clock / 1000;
    let text = "Cheers! You emptied the pint in " + time.toFixed(1) + " seconds.";
    if (best === null || time < best) {
        text += best === null ? "" : " A new best!";
        best = time;
        try {
            localStorage.setItem(BEST_KEY, String(best));
        } catch (error) {
            // Not saved, but the game still works.
        }
    } else {
        text += " Your best is " + best.toFixed(1) + " seconds.";
    }
    message.textContent = text;
    burp();
    if (navigator.vibrate) {
        navigator.vibrate(200);
    }
    startButton.disabled = false;
    startButton.textContent = "Pour another";
}

function pourDone() {
    state = "full";
    // Whatever way the phone is held now counts as upright.
    upright = sensor;
    message.textContent = "Your pint is ready. Tip it to drink!" +
        (listening && !sensor ? " (No tilt sensor found: use the mouse.)" : "");
}

function loadBest() {
    try {
        const saved = Number(localStorage.getItem(BEST_KEY));
        return saved > 0 ? saved : null;
    } catch (error) {
        return null;
    }
}

// --- Bubbles ---------------------------------------------------------------

// Small bubbles rise from the bottom of the glass, against gravity, and
// are gone when they reach the surface.
function moveBubbles(seconds) {
    const g = gravity(shown);
    const level = surfaceLevel(g, amount);
    if (amount > GLASS_AREA * 0.02 && Math.random() < 0.6) {
        bubbles.push({ x: 90 + Math.random() * 180, y: 515, size: 0.8 + Math.random() * 1.8, speed: 30 + Math.random() * 50 });
    }
    bubbles = bubbles.filter(function (b) {
        b.x -= g[0] * b.speed * seconds;
        b.y -= g[1] * b.speed * seconds;
        b.x += Math.sin(b.y / 9) * 0.2;
        return dot([b.x, b.y], g) > level && b.y > 40;
    });
}

// --- Drawing -------------------------------------------------------------

function shapePath(shape) {
    ctx.beginPath();
    shape.forEach(function (p, i) {
        if (i === 0) {
            ctx.moveTo(p[0], p[1]);
        } else {
            ctx.lineTo(p[0], p[1]);
        }
    });
    ctx.closePath();
}

function draw() {
    // A dark, warm pub behind the glass, with soft lights.
    const pub = ctx.createLinearGradient(0, 0, 0, HEIGHT);
    pub.addColorStop(0, "#3a2416");
    pub.addColorStop(1, "#1c110a");
    ctx.fillStyle = pub;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    [[60, 90, "255, 190, 90"], [300, 150, "255, 160, 70"], [180, 40, "255, 220, 150"]].forEach(function (light) {
        const glow = ctx.createRadialGradient(light[0], light[1], 0, light[0], light[1], 90);
        glow.addColorStop(0, "rgba(" + light[2] + ", 0.35)");
        glow.addColorStop(1, "rgba(" + light[2] + ", 0)");
        ctx.fillStyle = glow;
        ctx.fillRect(0, 0, WIDTH, HEIGHT);
    });
    // The bar the glass stands on.
    ctx.fillStyle = "#5e3a1c";
    ctx.fillRect(0, 528, WIDTH, HEIGHT - 528);

    // The inside of the glass, a little lighter.
    shapePath(GLASS);
    ctx.fillStyle = "rgba(255, 255, 255, 0.07)";
    ctx.fill();

    drawBeer();
    drawStream();
    drawGlass();

    // How much is left, and the clock.
    ctx.fillStyle = "rgba(255, 255, 255, 0.85)";
    ctx.font = "bold 16px Arial";
    ctx.textAlign = "left";
    ctx.fillText(Math.round(amount / (GLASS_AREA * FULL) * PINT_ML) + " ml", 14, 548);
    ctx.textAlign = "right";
    if (state === "drinking" || state === "empty") {
        ctx.fillText((clock / 1000).toFixed(1) + " s", WIDTH - 14, 548);
    } else if (best !== null) {
        ctx.fillText("Best " + best.toFixed(1) + " s", WIDTH - 14, 548);
    }
}

function drawBeer() {
    if (amount <= 0) {
        return;
    }
    const g = gravity(shown);
    const level = surfaceLevel(g, amount);

    // The beer: golden, darker at the bottom.
    const beer = below(GLASS, g, level);
    shapePath(beer);
    const color = ctx.createLinearGradient(0, 40, 0, 520);
    color.addColorStop(0, "#ffcf3f");
    color.addColorStop(1, "#c9780a");
    ctx.fillStyle = color;
    ctx.fill();

    ctx.save();
    shapePath(beer);
    ctx.clip();
    ctx.fillStyle = "rgba(255, 250, 220, 0.75)";
    bubbles.forEach(function (b) {
        ctx.beginPath();
        ctx.arc(b.x, b.y, b.size, 0, Math.PI * 2);
        ctx.fill();
    });
    ctx.restore();

    // The foam on top: a band above the surface, inside the glass, thinner
    // when there is little beer left, with a bumpy top.
    const thick = Math.min(foam, amount / GLASS_AREA * 400);
    const head = below(below(GLASS, g, level - thick), [-g[0], -g[1]], -level);
    if (head.length > 2) {
        ctx.save();
        shapePath(GLASS);
        ctx.clip();
        shapePath(head);
        ctx.fillStyle = "#fff8e6";
        ctx.fill();
        // Bumps along the top of the foam: little circles on the line.
        const ends = lineEnds(g, level - thick);
        if (ends) {
            const [a, b] = ends;
            const length = Math.hypot(b[0] - a[0], b[1] - a[1]);
            for (let d = 0; d <= length; d += 11) {
                const x = a[0] + (b[0] - a[0]) * d / length;
                const y = a[1] + (b[1] - a[1]) * d / length;
                ctx.beginPath();
                ctx.arc(x, y, 5 + (d * 7 % 3), 0, Math.PI * 2);
                ctx.fill();
            }
        }
        // A soft shadow where the foam meets the beer.
        ctx.strokeStyle = "rgba(200, 140, 40, 0.5)";
        ctx.lineWidth = 2;
        const bottom = lineEnds(g, level);
        if (bottom) {
            ctx.beginPath();
            ctx.moveTo(bottom[0][0], bottom[0][1]);
            ctx.lineTo(bottom[1][0], bottom[1][1]);
            ctx.stroke();
        }
        ctx.restore();
    }
}

// Where a level line crosses the sides of the glass: its two ends.
function lineEnds(g, level) {
    const points = [];
    GLASS.forEach(function (p, i) {
        const q = GLASS[(i + 1) % GLASS.length];
        const dp = dot(p, g) - level;
        const dq = dot(q, g) - level;
        if ((dp < 0) !== (dq < 0)) {
            const t = dp / (dp - dq);
            points.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]);
        }
    });
    return points.length === 2 ? points : null;
}

// Beer pouring over the rim, when the glass is tipped to the side. Tipped
// towards your face, it goes in your mouth instead, where we can't see it.
function drawStream() {
    if (flowing <= 0 || Math.abs(shown) < 0.3) {
        return;
    }
    // The lower corner of the rim, and gravity on the screen from there.
    const g = gravity(shown);
    const corner = dot(GLASS[0], g) > dot(GLASS[1], g) ? GLASS[0] : GLASS[1];
    const width = Math.min(18, 3 + flowing / GLASS_AREA * 40);
    ctx.strokeStyle = "rgba(240, 170, 30, 0.9)";
    ctx.lineWidth = width;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(corner[0], corner[1]);
    // It leaves the rim sideways, then falls: a curve that bends down.
    const side = shown > 0 ? 1 : -1;
    ctx.quadraticCurveTo(corner[0] + side * 30, corner[1] + 10, corner[0] + side * 30 + g[0] * 600, corner[1] + g[1] * 600);
    ctx.stroke();
}

function drawGlass() {
    // The glass walls: a thick, light outline with shine down the sides.
    shapePath(GLASS);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.45)";
    ctx.lineWidth = 5;
    ctx.lineJoin = "round";
    ctx.stroke();
    // The thick bottom of the glass.
    ctx.fillStyle = "rgba(255, 255, 255, 0.25)";
    ctx.beginPath();
    ctx.moveTo(70, 520);
    ctx.lineTo(290, 520);
    ctx.lineTo(292, 534);
    ctx.lineTo(68, 534);
    ctx.closePath();
    ctx.fill();
    // Shine: two light stripes down the left side.
    ctx.strokeStyle = "rgba(255, 255, 255, 0.35)";
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(62, 70);
    ctx.lineTo(86, 490);
    ctx.stroke();
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(76, 70);
    ctx.lineTo(98, 470);
    ctx.stroke();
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

// --- Start ---------------------------------------------------------------

startButton.addEventListener("click", async function () {
    startAudio();
    await startSensor();
    startButton.disabled = true;
    if (state === "ready") {
        // The first pint is already poured.
        pourDone();
    } else {
        state = "refilling";
        refillClock = 0;
        bubbles = [];
        message.textContent = "Pouring...";
    }
});

amount = GLASS_AREA * FULL;
draw();
requestAnimationFrame(gameLoop);
