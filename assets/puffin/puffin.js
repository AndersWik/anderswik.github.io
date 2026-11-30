/*
 * Puffin: a one-button game. Tap, click or press Space to flap, and the
 * puffin flies up a little; in between, it falls. Fly through the gaps
 * between the rock stacks that rise from the sea and hang from the sky.
 * Every stack you pass is a point, and a fish in a gap is 2 more. Touch a
 * rock or the sea, and the game is over.
 *
 * The world moves, not the puffin: the stacks, the clouds, the cliffs far
 * away and the waves all slide to the left, each at its own speed, and the
 * puffin only goes up and down. Things far away move slower: that makes
 * the world look deep (parallax).
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;      // one update, in ms
const GRAVITY = 1500;        // pixels a second, every second
const FLAP = -430;           // a flap sets the speed to this: up
const START_SPEED = 150;     // how fast the world moves, in pixels a second
const MAX_SPEED = 230;
const START_GAP = 175;       // the gap between two stacks, at the start...
const MIN_GAP = 125;         // ...getting narrower down to this
const SPACING = 220;         // pixels from one stack to the next
const STACK_WIDTH = 70;
const PUFFIN_X = 110;        // the puffin stays here, across
const RADIUS = 14;           // the puffin, as a circle, for hitting things
const FISH_CHANCE = 0.35;
const MAX_STEP = 150;        // the most one gap can be higher or lower than the last
const BEST_KEY = "puffin-best";

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const SEA = HEIGHT - 44;     // where the sea starts

// --- State ---------------------------------------------------------------

let screen = "ready";        // ready, playing, over
let puffin = { y: 280, vy: 0 };
let stacks = [];             // { x, middle, gap, passed, fish, jags }
let score = 0;
let best = loadBest();
let newBest = false;
let speed = START_SPEED;
let distance = 0;            // how far the world has moved, for the background
let steps = 0;
let flapStep = -100;         // when the puffin last flapped, for its wings
let overStep = 0;            // when the game ended
let floaters = [];           // "+1" and "+2" floating up: { x, y, text, step }
let drops = [];              // a splash, when the puffin hits the sea
let flash = 0;               // a white flash when the puffin hits something
let audio = null;
let noise = null;

// Clouds, far away: they move slowly.
const clouds = [];
for (let i = 0; i < 5; i++) {
    clouds.push({ x: i * 110 + Math.random() * 60, y: 40 + Math.random() * 180, size: 0.6 + Math.random() * 0.6 });
}

// --- The game ------------------------------------------------------------

function newGame() {
    screen = "ready";
    puffin = { y: 280, vy: 0 };
    stacks = [];
    score = 0;
    speed = START_SPEED;
    floaters = [];
    drops = [];
    newBest = false;
}

// One button does everything: start, flap, and play again.
function flap() {
    startAudio();
    if (screen === "over") {
        // Wait a moment, so a tap meant as a flap doesn't start a new game.
        if (steps - overStep > 40) {
            newGame();
        }
        return;
    }
    if (screen === "ready") {
        screen = "playing";
    }
    puffin.vy = FLAP;
    flapStep = steps;
    whoosh();
}

// A new pair of stacks at the right edge, with the gap somewhere at random.
// The gap gets narrower with every point. It is never more than MAX_STEP
// higher or lower than the last one: a puffin can only climb so fast.
function addStack() {
    const gap = Math.max(MIN_GAP, START_GAP - score * 2);
    const last = stacks.length > 0 ? stacks[stacks.length - 1].middle : SEA / 2;
    const lowest = Math.max(110, last - MAX_STEP);
    const highest = Math.min(SEA - 110, last + MAX_STEP);
    const middle = lowest + Math.random() * (highest - lowest);
    const jags = [];
    for (let i = 0; i < 10; i++) {
        jags.push(Math.random());
    }
    stacks.push({
        x: WIDTH + 10, middle: middle, gap: gap, passed: false, jags: jags,
        fish: Math.random() < FISH_CHANCE ? { y: middle + (Math.random() - 0.5) * gap * 0.4, caught: false } : null
    });
}

function update() {
    const seconds = STEP / 1000;
    steps++;
    distance += (screen === "over" ? 0 : speed) * seconds;
    if (flash > 0) {
        flash -= seconds * 3;
    }
    floaters = floaters.filter(function (f) { return steps - f.step < 50; });
    drops.forEach(function (d) {
        d.vy += GRAVITY * 0.5 * seconds;
        d.x += d.vx * seconds;
        d.y += d.vy * seconds;
    });
    drops = drops.filter(function (d) { return d.y < HEIGHT + 10; });

    if (screen === "ready") {
        // Waiting for the first tap: the puffin bobs up and down.
        puffin.y = 280 + Math.sin(steps / 12) * 8;
        return;
    }
    if (screen === "over") {
        // It falls into the sea, and stays there.
        if (puffin.y < SEA + 10) {
            puffin.vy += GRAVITY * seconds;
            puffin.y = Math.min(SEA + 10, puffin.y + puffin.vy * seconds);
            if (puffin.y >= SEA + 10) {
                splash();
            }
        }
        return;
    }

    // Gravity, then move. The sky has a lid: no flying out of the top.
    puffin.vy += GRAVITY * seconds;
    puffin.y += puffin.vy * seconds;
    if (puffin.y < RADIUS) {
        puffin.y = RADIUS;
        puffin.vy = 0;
    }

    // The stacks slide left; a new one comes when there is room for it.
    stacks.forEach(function (stack) {
        stack.x -= speed * seconds;
    });
    stacks = stacks.filter(function (stack) { return stack.x > -STACK_WIDTH - 10; });
    if (stacks.length === 0 || stacks[stacks.length - 1].x < WIDTH - SPACING) {
        addStack();
    }

    stacks.forEach(function (stack) {
        // Past a stack: a point, and the world goes a little faster.
        if (!stack.passed && stack.x + STACK_WIDTH < PUFFIN_X - RADIUS) {
            stack.passed = true;
            score++;
            speed = Math.min(MAX_SPEED, START_SPEED + score * 2);
            floaters.push({ x: PUFFIN_X, y: puffin.y - 30, text: "+1", step: steps });
            tone(880, 880, 0.08, 0.12);
        }
        // A fish, close enough to catch.
        const fish = stack.fish;
        if (fish && !fish.caught && Math.hypot(stack.x + STACK_WIDTH / 2 - PUFFIN_X, fish.y - puffin.y) < RADIUS + 12) {
            fish.caught = true;
            score += 2;
            floaters.push({ x: PUFFIN_X, y: puffin.y - 30, text: "+2 🐟", step: steps });
            tone(500, 1200, 0.15, 0.15);
        }
        if (hitsStack(stack)) {
            crash();
        }
    });
    if (puffin.y + RADIUS > SEA) {
        crash();
    }
}

// Does the puffin, a circle, touch a stack? A stack is two rectangles: one
// from the top of the sky down to the gap, and one from the gap down to the
// sea. Find the point of each rectangle closest to the puffin's middle: if
// it is closer than the radius, they touch. The radius is made a little
// smaller, so a feather touching the rock doesn't count.
function hitsStack(stack) {
    const r = RADIUS * 0.85;
    const top = stack.middle - stack.gap / 2;
    const bottom = stack.middle + stack.gap / 2;
    return [[0, top], [bottom, SEA]].some(function ([y1, y2]) {
        const nearX = Math.max(stack.x, Math.min(PUFFIN_X, stack.x + STACK_WIDTH));
        const nearY = Math.max(y1, Math.min(puffin.y, y2));
        return Math.hypot(PUFFIN_X - nearX, puffin.y - nearY) < r;
    });
}

function crash() {
    screen = "over";
    overStep = steps;
    flash = 1;
    puffin.vy = Math.min(puffin.vy, 0);
    thud();
    if (navigator.vibrate) {
        navigator.vibrate(120);
    }
    if (score > best) {
        best = score;
        newBest = true;
        try {
            localStorage.setItem(BEST_KEY, String(best));
        } catch (error) {
            // Not saved, but the game still works.
        }
    }
}

function splash() {
    for (let i = 0; i < 14; i++) {
        drops.push({ x: PUFFIN_X + (Math.random() - 0.5) * 20, y: SEA, vx: (Math.random() - 0.5) * 160, vy: -150 - Math.random() * 200 });
    }
    noiseBurst(0.4, 800, 0.25);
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
    noise = audio.createBuffer(1, audio.sampleRate / 2, audio.sampleRate);
    const samples = noise.getChannelData(0);
    for (let i = 0; i < samples.length; i++) {
        samples[i] = Math.random() * 2 - 1;
    }
}

function tone(from, to, seconds, loudness) {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.frequency.setValueAtTime(from, now);
    osc.frequency.exponentialRampToValueAtTime(to, now + seconds);
    volume.gain.setValueAtTime(loudness, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(now);
    osc.stop(now + seconds);
}

function noiseBurst(seconds, frequency, loudness) {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const source = audio.createBufferSource();
    const filter = audio.createBiquadFilter();
    const volume = audio.createGain();
    source.buffer = noise;
    filter.type = "bandpass";
    filter.frequency.value = frequency;
    volume.gain.setValueAtTime(loudness, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + seconds);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start(now);
    source.stop(now + seconds);
}

// A flap is a short "fff" of air.
function whoosh() {
    noiseBurst(0.09, 1400, 0.12);
}

function thud() {
    tone(180, 50, 0.3, 0.3);
}

// --- Drawing: the world ----------------------------------------------------

function drawSky() {
    const sky = ctx.createLinearGradient(0, 0, 0, SEA);
    sky.addColorStop(0, "#7ec8f5");
    sky.addColorStop(1, "#e6f6ff");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, WIDTH, SEA);
    // The sun, with a soft glow.
    const glow = ctx.createRadialGradient(320, 90, 10, 320, 90, 90);
    glow.addColorStop(0, "rgba(255, 245, 200, 0.9)");
    glow.addColorStop(1, "rgba(255, 245, 200, 0)");
    ctx.fillStyle = glow;
    ctx.fillRect(220, 0, 200, 200);
    ctx.fillStyle = "#fff6c8";
    ctx.beginPath();
    ctx.arc(320, 90, 26, 0, Math.PI * 2);
    ctx.fill();
}

// Clouds move at a fifth of the speed of the stacks: they are far away.
function drawClouds() {
    ctx.fillStyle = "rgba(255, 255, 255, 0.9)";
    clouds.forEach(function (cloud) {
        const x = ((cloud.x - distance * 0.2) % (WIDTH + 160) + WIDTH + 160) % (WIDTH + 160) - 80;
        [[0, 0, 20], [22, -8, 26], [46, 0, 18], [22, 6, 20]].forEach(function ([dx, dy, r]) {
            ctx.beginPath();
            ctx.arc(x + dx * cloud.size, cloud.y + dy * cloud.size, r * cloud.size, 0, Math.PI * 2);
            ctx.fill();
        });
    });
}

// Cliffs far away: a hilly line from a few sine waves added together, so
// it never repeats in an obvious way. They move at a third of the speed.
function drawCliffs() {
    ctx.fillStyle = "#a7c3d6";
    ctx.beginPath();
    ctx.moveTo(0, SEA);
    for (let x = 0; x <= WIDTH; x += 8) {
        const w = x + distance * 0.3;
        const y = SEA - 90 - Math.sin(w / 90) * 30 - Math.sin(w / 37) * 12 - Math.sin(w / 160) * 25;
        ctx.lineTo(x, y);
    }
    ctx.lineTo(WIDTH, SEA);
    ctx.closePath();
    ctx.fill();
}

// The sea, with little white wave tops moving at the speed of the stacks.
function drawSea() {
    const sea = ctx.createLinearGradient(0, SEA, 0, HEIGHT);
    sea.addColorStop(0, "#3a90d0");
    sea.addColorStop(1, "#1a5a92");
    ctx.fillStyle = sea;
    ctx.fillRect(0, SEA, WIDTH, HEIGHT - SEA);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.7)";
    ctx.lineWidth = 2;
    const roll = distance % 40;
    for (let x = -40 - roll; x < WIDTH + 40; x += 40) {
        ctx.beginPath();
        ctx.arc(x, SEA + 6, 10, Math.PI * 1.15, Math.PI * 1.85);
        ctx.stroke();
    }
    ctx.fillStyle = "rgba(255, 255, 255, 0.8)";
    drops.forEach(function (d) {
        ctx.beginPath();
        ctx.arc(d.x, d.y, 3, 0, Math.PI * 2);
        ctx.fill();
    });
}

// A rock stack between y1 and y2: rough sides, lit from the left, with
// light bands in the rock. "grassTop" puts grass on the top of a stack that
// rises from the sea; a hanging one gets a round bottom instead.
function drawRock(stack, y1, y2, grassTop) {
    const x = stack.x;
    const w = STACK_WIDTH;
    ctx.beginPath();
    // Down the left side and up the right, with a little jag at every step.
    const parts = stack.jags.length;
    for (let i = 0; i <= parts; i++) {
        const y = y1 + (y2 - y1) * i / parts;
        ctx.lineTo(x + stack.jags[i % parts] * 5, y);
    }
    for (let i = parts; i >= 0; i--) {
        const y = y1 + (y2 - y1) * i / parts;
        ctx.lineTo(x + w - stack.jags[(i + 3) % parts] * 5, y);
    }
    ctx.closePath();
    const rock = ctx.createLinearGradient(x, 0, x + w, 0);
    rock.addColorStop(0, "#a59a8c");
    rock.addColorStop(0.5, "#7d7266");
    rock.addColorStop(1, "#554c43");
    ctx.fillStyle = rock;
    ctx.fill();
    ctx.save();
    ctx.clip();
    ctx.strokeStyle = "rgba(255, 255, 255, 0.12)";
    ctx.lineWidth = 3;
    for (let y = y1 + 14; y < y2; y += 26) {
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.quadraticCurveTo(x + w / 2, y + 6, x + w, y);
        ctx.stroke();
    }
    ctx.restore();
    ctx.strokeStyle = "#3a332c";
    ctx.lineWidth = 2;
    ctx.stroke();

    if (grassTop) {
        // Grass on top, with a few blades sticking up.
        ctx.fillStyle = "#5fb34a";
        ctx.beginPath();
        ctx.roundRect(x - 4, y1 - 4, w + 8, 12, 6);
        ctx.fill();
        ctx.strokeStyle = "#3c8a2e";
        ctx.lineWidth = 2;
        ctx.stroke();
        ctx.beginPath();
        for (let bx = x + 4; bx < x + w; bx += 9) {
            ctx.moveTo(bx, y1 - 2);
            ctx.lineTo(bx + 3, y1 - 9);
        }
        ctx.stroke();
    } else {
        // Wet moss dripping from the bottom of a hanging rock.
        ctx.fillStyle = "#4e8f3f";
        ctx.beginPath();
        ctx.roundRect(x - 3, y2 - 8, w + 6, 10, 5);
        ctx.fill();
        for (let bx = x + 8; bx < x + w; bx += 16) {
            ctx.beginPath();
            ctx.ellipse(bx, y2 + 3, 3, 5, 0, 0, Math.PI * 2);
            ctx.fill();
        }
    }
}

function drawFish(stack) {
    const fish = stack.fish;
    if (!fish || fish.caught) {
        return;
    }
    const x = stack.x + STACK_WIDTH / 2;
    const y = fish.y + Math.sin(steps / 10 + stack.x / 30) * 3;
    ctx.fillStyle = "#c9d6e3";
    ctx.strokeStyle = "#5a6b7d";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.ellipse(x, y, 11, 5, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x + 9, y);
    ctx.lineTo(x + 17, y - 6);
    ctx.lineTo(x + 17, y + 6);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#1d1d26";
    ctx.beginPath();
    ctx.arc(x - 6, y - 1, 1.5, 0, Math.PI * 2);
    ctx.fill();
}

// --- Drawing: the puffin -----------------------------------------------------

// A puffin, facing right: black back, white face and belly, and the big
// striped beak. It tips up when it climbs and down when it dives.
function drawPuffin() {
    ctx.save();
    ctx.translate(PUFFIN_X, puffin.y);
    const tilt = screen === "ready" ? 0 : Math.max(-0.5, Math.min(1.2, puffin.vy / 600));
    ctx.rotate(tilt);
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#111118";

    // Feet, tucked under.
    ctx.fillStyle = "#ff8a1c";
    ctx.beginPath();
    ctx.ellipse(-6, 13, 6, 3, 0.3, 0, Math.PI * 2);
    ctx.fill();

    // The body: a black egg, with a white belly.
    const body = ctx.createRadialGradient(-4, -6, 2, 0, 0, 20);
    body.addColorStop(0, "#4a4a58");
    body.addColorStop(1, "#16161d");
    ctx.fillStyle = body;
    ctx.beginPath();
    ctx.ellipse(0, 0, 18, 14, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.ellipse(3, 6, 12, 7, -0.2, 0, Math.PI * 2);
    ctx.fill();

    // The white face, the eye, and the grey line behind it.
    ctx.beginPath();
    ctx.arc(8, -4, 7.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#111118";
    ctx.beginPath();
    ctx.arc(9, -5, 2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(9.6, -5.6, 0.7, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#8a8a96";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(7, -5);
    ctx.lineTo(3, -6);
    ctx.stroke();

    // The beak: a grey base, a yellow stripe and an orange-red tip.
    [["#8a8a96", 13, 15], ["#ffd23f", 15, 18], ["#ff5a1f", 18, 25]].forEach(function ([color, from, to]) {
        const top = -6 + (from - 13) * 0.45;
        const bottom = 5 - (from - 13) * 0.35;
        const top2 = -6 + (to - 13) * 0.45;
        const bottom2 = 5 - (to - 13) * 0.35;
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.moveTo(from, top);
        ctx.lineTo(to, Math.min(top2, -0.5));
        ctx.lineTo(to, Math.max(bottom2, 0.5));
        ctx.lineTo(from, bottom);
        ctx.closePath();
        ctx.fill();
    });
    ctx.strokeStyle = "#111118";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(13, -6);
    ctx.lineTo(25, -0.5);
    ctx.lineTo(13, 5);
    ctx.stroke();

    // The wing: it beats hard just after a flap, and glides in between.
    const since = steps - flapStep;
    const beat = since < 14 ? Math.sin(since / 14 * Math.PI * 2) * 0.9 : Math.sin(steps / 8) * 0.15;
    ctx.save();
    ctx.translate(-3, -2);
    ctx.rotate(-0.3 + beat);
    ctx.fillStyle = "#26262f";
    ctx.strokeStyle = "#111118";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(-6, 0, 11, 6, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
    ctx.restore();
}

// --- Drawing: text -----------------------------------------------------------

// Big white letters with a dark edge, easy to read on the sky.
function bigText(text, x, y, size) {
    ctx.font = "bold " + size + "px Arial";
    ctx.textAlign = "center";
    ctx.lineJoin = "round";
    ctx.lineWidth = size / 6;
    ctx.strokeStyle = "#1d3b5c";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
}

function drawText() {
    floaters.forEach(function (f) {
        const age = steps - f.step;
        ctx.globalAlpha = Math.max(0, 1 - age / 50);
        bigText(f.text, f.x, f.y - age, 20);
    });
    ctx.globalAlpha = 1;

    if (screen === "ready") {
        bigText("Puffin", WIDTH / 2, 170, 56);
        bigText("Tap to flap", WIDTH / 2, 380, 26);
        if (best > 0) {
            bigText("Best: " + best, WIDTH / 2, 420, 20);
        }
        return;
    }
    bigText(String(score), WIDTH / 2, 80, 52);

    if (screen === "over") {
        // A card in the middle with the score.
        ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
        ctx.beginPath();
        ctx.roundRect(70, 180, WIDTH - 140, 200, 18);
        ctx.fill();
        ctx.strokeStyle = "#1d3b5c";
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.fillStyle = "#1d3b5c";
        ctx.textAlign = "center";
        ctx.font = "bold 30px Arial";
        ctx.fillText("Game over", WIDTH / 2, 228);
        ctx.font = "20px Arial";
        ctx.fillText("Score: " + score, WIDTH / 2, 270);
        ctx.fillText(newBest ? "A new best! 🎉" : "Best: " + best, WIDTH / 2, 302);
        if (steps - overStep > 40) {
            ctx.font = "bold 18px Arial";
            ctx.fillText("Tap to play again", WIDTH / 2, 350);
        }
    }
}

function draw() {
    drawSky();
    drawClouds();
    drawCliffs();
    stacks.forEach(function (stack) {
        drawRock(stack, 0, stack.middle - stack.gap / 2, false);
        drawRock(stack, stack.middle + stack.gap / 2, SEA, true);
        drawFish(stack);
    });
    drawSea();
    drawPuffin();
    drawText();
    if (flash > 0) {
        ctx.fillStyle = "rgba(255, 255, 255, " + flash * 0.7 + ")";
        ctx.fillRect(0, 0, WIDTH, HEIGHT);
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

// --- Tap, click and keys ---------------------------------------------------

canvas.addEventListener("pointerdown", function (event) {
    event.preventDefault();
    flap();
});

document.addEventListener("keydown", function (event) {
    if (event.key === " " || event.key === "ArrowUp" || event.key === "w") {
        event.preventDefault();
        if (!event.repeat) {
            flap();
        }
    }
});

newGame();
draw();
requestAnimationFrame(gameLoop);
