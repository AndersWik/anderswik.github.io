/*
 * Whack A Mole: moles pop up out of five holes. Hit them with the mallet
 * before they hide again. Every mole that gets away costs a life, and the
 * moles get quicker as your score goes up.
 *
 *   click     hit (and start)
 *   P / Esc   pause / menu
 *   M         sound on / off
 *
 * It looks like a cartoon browser game from around the year 2000: moles
 * that pop up and get squashed, a swinging mallet, POW! and chunky
 * outlined letters. Everything is drawn with code, no pictures: the
 * garden, the moles and the mallet.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;      // one update step, in milliseconds
const START_LIVES = 3;
const MOLE_SIZE = 120;
const POINTS = 100;
const RISE = 8;              // steps a mole takes to pop up, or to go down again
const FONT = "'Trebuchet MS', Verdana, sans-serif";

// The middle of each hole.
const HOLES = [
    { x: 141, y: 381 }, { x: 402, y: 375 }, { x: 660, y: 384 },
    { x: 270, y: 448 }, { x: 508, y: 448 }
];

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- The moles ---------------------------------------------------------

// Three kinds of mole, each with its own face and a slightly different fur.
const MOLE_KINDS = ["happy", "surprised", "grumpy"];
const FUR = { happy: ["#b07d52", "#6b4428"], surprised: ["#a5744c", "#5e3b22"], grumpy: ["#8c776a", "#4f3f36"] };
const OUTLINE = "#2a1a0e";

// Flowers on the lawn and blades of grass in front, at places worked out
// once, so they stay put.
const flowers = [];
for (let i = 0; i < 26; i++) {
    flowers.push({ x: 20 + Math.random() * 760, y: 345 + Math.random() * 190, color: ["#ffffff", "#ffd23f", "#ff8fb1"][i % 3] });
}
const blades = [];
for (let x = -10; x < 820; x += 14) {
    blades.push({ x: x, height: 30 + Math.random() * 40, lean: (Math.random() - 0.5) * 30 });
}
const clouds = [{ x: 90, y: 70, size: 1 }, { x: 380, y: 50, size: 0.75 }, { x: 560, y: 110, size: 0.6 }];

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, playing, paused, gameOver
let gameStarted = false;

let score = 0;
let lives = START_LIVES;
let moles = [];        // { hole, kind, timeLeft, age }
let pows = [];         // "POW!" where a mole was hit: { x, y, timeLeft }
let spawnTimer = 0;
let bonked = [];       // hit moles, squashed and going down: { hole, kind, time }
let broken = [];       // hearts that break when a mole gets away: { index, time }
let swing = 0;         // steps left of the mallet's swing
let steps = 0;         // steps since the page opened
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first click or key press
let noise = null;      // half a second of noise, for the bonk and the whoosh

let mouseX = WIDTH / 2;
let mouseY = HEIGHT / 2;
let mouseDown = false;
let mouseInside = false;   // the mallet only shows while the mouse is over the game

// --- Difficulty ----------------------------------------------------------

// Moles stay up for 1.5 seconds at the start, and a little shorter for
// every 1000 points, but never less than half a second.
function upTime() {
    return Math.max(30, 90 - Math.floor(score / 1000) * 10);
}

// A new mole every second at the start, faster later.
function spawnTime() {
    return Math.max(25, 60 - Math.floor(score / 1000) * 6);
}

// --- Starting ------------------------------------------------------------

function newGame() {
    score = 0;
    lives = START_LIVES;
    moles = [];
    pows = [];
    bonked = [];
    broken = [];
    spawnTimer = 30;
    gameStarted = true;
    screen = "playing";
}

// --- Sound ---------------------------------------------------------------

// A tone that slides from one pitch to another, and fades out. "delay"
// starts it a little later, for tunes.
function tone(from, to, seconds, type, loudness, delay) {
    if (!sound || audio === null) {
        return;
    }
    const start = audio.currentTime + (delay || 0);
    const oscillator = audio.createOscillator();
    const volume = audio.createGain();
    oscillator.type = type;
    oscillator.frequency.setValueAtTime(from, start);
    oscillator.frequency.exponentialRampToValueAtTime(to, start + seconds);
    volume.gain.setValueAtTime(loudness, start);
    volume.gain.exponentialRampToValueAtTime(0.001, start + seconds);
    oscillator.connect(volume).connect(audio.destination);
    oscillator.start(start);
    oscillator.stop(start + seconds);
}

// Noise through a filter, fading out: a bonk when low, a whoosh when high.
function noiseBurst(type, pitch, seconds, loudness) {
    if (!sound || audio === null) {
        return;
    }
    if (noise === null) {
        noise = audio.createBuffer(1, audio.sampleRate / 2, audio.sampleRate);
        const samples = noise.getChannelData(0);
        for (let i = 0; i < samples.length; i++) {
            samples[i] = Math.random() * 2 - 1;
        }
    }
    const source = audio.createBufferSource();
    const filter = audio.createBiquadFilter();
    const volume = audio.createGain();
    source.buffer = noise;
    filter.type = type;
    filter.frequency.value = pitch;
    volume.gain.setValueAtTime(loudness, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + seconds);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + seconds);
}

// Browsers only allow sound after the player has clicked or pressed
// something.
function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// --- Moles ---------------------------------------------------------------

function spawnMole() {
    const freeHoles = HOLES.filter(function (hole) {
        return !moles.some(function (mole) {
            return mole.hole === hole;
        });
    });
    if (freeHoles.length === 0) {
        return;
    }
    moles.push({
        hole: freeHoles[Math.floor(Math.random() * freeHoles.length)],
        kind: MOLE_KINDS[Math.floor(Math.random() * MOLE_KINDS.length)],
        timeLeft: upTime(),
        age: 0
    });
    tone(300, 700, 0.1, "sine", 0.12);   // bloop: up it comes
}

// The box a mole is drawn in: standing in its hole.
function moleBox(mole) {
    return {
        x: mole.hole.x - MOLE_SIZE / 2,
        y: mole.hole.y - MOLE_SIZE + 15,
        width: MOLE_SIZE,
        height: MOLE_SIZE
    };
}

function hit(x, y) {
    // The last mole is drawn on top, so look at it first.
    for (let i = moles.length - 1; i >= 0; i--) {
        const box = moleBox(moles[i]);
        if (x >= box.x && x <= box.x + box.width && y >= box.y && y <= box.y + box.height) {
            score += POINTS;
            pows.push({ x: moles[i].hole.x, y: box.y, timeLeft: 30 });
            bonked.push({ hole: moles[i].hole, kind: moles[i].kind, time: 0 });
            moles.splice(i, 1);
            noiseBurst("lowpass", 600, 0.15, 0.6);   // bonk!
            tone(700, 200, 0.15, "square", 0.08);
            return;
        }
    }
    noiseBurst("bandpass", 2000, 0.15, 0.25);   // whoosh: missed
}

// --- Update --------------------------------------------------------------

function update() {
    spawnTimer--;
    if (spawnTimer <= 0) {
        spawnMole();
        spawnTimer = spawnTime();
    }

    // A mole that stays up until its time runs out got away.
    moles = moles.filter(function (mole) {
        mole.timeLeft--;
        mole.age++;
        if (mole.timeLeft <= 0) {
            lives--;
            broken.push({ index: lives, time: 0 });
            tone(500, 200, 0.4, "triangle", 0.2);   // a sad tone: it got away
            return false;
        }
        return true;
    });

    pows = pows.filter(function (pow) {
        pow.timeLeft--;
        return pow.timeLeft > 0;
    });

    if (lives <= 0) {
        screen = "gameOver";
        // Wah, wah, wah, wahhh: four notes going down, the last one long.
        [392, 370, 349, 330].forEach(function (note, i) {
            tone(note, i === 3 ? note * 0.9 : note, i === 3 ? 0.8 : 0.3, "triangle", 0.2, 0.2 + i * 0.35);
        });
    }
}

// Squashed moles, hearts and the mallet go on, on every screen but the pause.
function moveEffects() {
    bonked.forEach(function (mole) { mole.time++; });
    clouds.forEach(function (cloud) {
        cloud.x += 0.15 * cloud.size;
        if (cloud.x > WIDTH + 80) {
            cloud.x = -100;
        }
    });
    bonked = bonked.filter(function (mole) { return mole.time < 20; });
    broken.forEach(function (heart) { heart.time++; });
    broken = broken.filter(function (heart) { return heart.time < 30; });
    if (swing > 0) {
        swing--;
    }
}

// --- Drawing -------------------------------------------------------------

// Chunky, slanted letters with a thick dark outline and a drop shadow,
// the way games of the time wrote their text.
function drawText(text, x, y, size, color, align) {
    ctx.font = "bold italic " + size + "px " + FONT;
    ctx.textAlign = align || "center";
    ctx.lineJoin = "round";
    ctx.lineWidth = Math.max(3, size / 7);
    ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
    ctx.fillText(text, x + size / 14, y + size / 14);   // the drop shadow
    ctx.strokeStyle = "#2a1a0e";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = color || "white";
    ctx.fillText(text, x, y);
}

// The big title: the same letters, filled with a gradient, yellow to orange.
function drawTitle(text, x, y, size) {
    const fill = ctx.createLinearGradient(0, y - size, 0, y);
    fill.addColorStop(0, "#fff7a8");
    fill.addColorStop(0.5, "#ffd23f");
    fill.addColorStop(1, "#ff8c1a");
    drawText(text, x, y, size, fill);
}

// A glossy panel: a gradient, a dark outline, and a light shine across
// the top half.
function drawPanel(x, y, width, height, top, bottom) {
    const fill = ctx.createLinearGradient(0, y, 0, y + height);
    fill.addColorStop(0, top);
    fill.addColorStop(1, bottom);
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.roundRect(x, y, width, height, height / 2);
    ctx.fill();
    ctx.strokeStyle = "#2a1a0e";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.fillStyle = "rgba(255, 255, 255, 0.35)";
    ctx.beginPath();
    ctx.roundRect(x + 4, y + 2, width - 8, height / 2 - 2, height / 4);
    ctx.fill();
}

// --- The garden ----------------------------------------------------------

// The sky, the sun, clouds, hills, trees and a fence, then the lawn with
// flowers. Drawn every frame, so the clouds can drift.
function drawGarden() {
    const sky = ctx.createLinearGradient(0, 0, 0, 320);
    sky.addColorStop(0, "#2f7fd1");
    sky.addColorStop(0.7, "#8fd0f5");
    sky.addColorStop(1, "#dff4ff");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, WIDTH, 320);

    const sun = ctx.createRadialGradient(680, 90, 10, 680, 90, 90);
    sun.addColorStop(0, "rgba(255, 250, 200, 1)");
    sun.addColorStop(0.35, "rgba(255, 220, 120, 0.9)");
    sun.addColorStop(1, "rgba(255, 220, 120, 0)");
    ctx.fillStyle = sun;
    ctx.beginPath();
    ctx.arc(680, 90, 90, 0, Math.PI * 2);
    ctx.fill();
    clouds.forEach(drawCloud);

    // Two rows of rolling hills: the far one lighter.
    drawHills(230, 28, 0.012, "#8fd39a");
    drawHills(262, 22, 0.018, "#64bb6e");
    [[70, 268, 1], [190, 262, 0.8], [610, 258, 0.9], [735, 266, 1.1]].forEach(function (tree) {
        drawTree(tree[0], tree[1], tree[2]);
    });
    drawFence(300);

    // The lawn, in mowed stripes, darker towards the front.
    const lawn = ctx.createLinearGradient(0, 330, 0, HEIGHT);
    lawn.addColorStop(0, "#86d46a");
    lawn.addColorStop(1, "#4c9e3c");
    ctx.fillStyle = lawn;
    ctx.fillRect(0, 330, WIDTH, HEIGHT - 330);
    ctx.fillStyle = "rgba(255, 255, 255, 0.06)";
    for (let y = 330; y < HEIGHT; y += 40) {
        ctx.fillRect(0, y, WIDTH, 20);
    }
    flowers.forEach(function (flower) {
        for (let i = 0; i < 5; i++) {
            const angle = i * Math.PI * 2 / 5;
            ctx.fillStyle = flower.color;
            ctx.beginPath();
            ctx.arc(flower.x + Math.cos(angle) * 3, flower.y + Math.sin(angle) * 3, 2.5, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.fillStyle = "#f2a900";
        ctx.beginPath();
        ctx.arc(flower.x, flower.y, 1.8, 0, Math.PI * 2);
        ctx.fill();
    });
}

// A cloud is a few white circles that overlap.
function drawCloud(cloud) {
    const s = cloud.size;
    ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
    [[0, 0, 28], [30, -10, 34], [62, 0, 26], [30, 8, 26]].forEach(function (c) {
        ctx.beginPath();
        ctx.arc(cloud.x + c[0] * s, cloud.y + c[1] * s, c[2] * s, 0, Math.PI * 2);
        ctx.fill();
    });
}

// A row of hills: a wavy line made of two sine waves, filled down to the
// lawn, with a light edge on top.
function drawHills(top, height, waves, color) {
    ctx.beginPath();
    ctx.moveTo(0, 340);
    for (let x = 0; x <= WIDTH; x += 10) {
        ctx.lineTo(x, top - Math.sin(x * waves) * height - Math.sin(x * waves * 2.7 + 1) * height * 0.4);
    }
    ctx.lineTo(WIDTH, 340);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    ctx.strokeStyle = "rgba(255, 255, 255, 0.35)";
    ctx.lineWidth = 2;
    ctx.stroke();
}

// A round cartoon tree: a trunk, and a crown of three shaded circles.
function drawTree(x, y, size) {
    ctx.fillStyle = "#8a5a2b";
    ctx.strokeStyle = OUTLINE;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.rect(x - 6 * size, y - 30 * size, 12 * size, 34 * size);
    ctx.fill();
    ctx.stroke();
    const crown = ctx.createRadialGradient(x - 14 * size, y - 70 * size, 4, x, y - 50 * size, 50 * size);
    crown.addColorStop(0, "#9be27a");
    crown.addColorStop(1, "#2f8a3e");
    ctx.fillStyle = crown;
    ctx.beginPath();
    [[-18, -45, 24], [18, -45, 24], [0, -66, 28]].forEach(function (c) {
        ctx.moveTo(x + (c[0] + c[2]) * size, y + c[1] * size);
        ctx.arc(x + c[0] * size, y + c[1] * size, c[2] * size, 0, Math.PI * 2);
    });
    // The outline first, twice as thick, then the fill over it: only the
    // outer half of the line shows, so the circles look like one crown.
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.fill();
}

// A white picket fence along the back of the lawn.
function drawFence(y) {
    ctx.fillStyle = "#f7f3e8";
    ctx.strokeStyle = OUTLINE;
    ctx.lineWidth = 1.5;
    ctx.fillRect(0, y + 8, WIDTH, 6);
    ctx.strokeRect(-2, y + 8, WIDTH + 4, 6);
    ctx.fillRect(0, y + 22, WIDTH, 6);
    ctx.strokeRect(-2, y + 22, WIDTH + 4, 6);
    for (let x = 6; x < WIDTH; x += 26) {
        ctx.beginPath();
        ctx.moveTo(x, y + 36);
        ctx.lineTo(x, y);
        ctx.lineTo(x + 6, y - 7);
        ctx.lineTo(x + 12, y);
        ctx.lineTo(x + 12, y + 36);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
    }
}

// Leafy grass along the front, over everything else.
function drawFrontGrass() {
    blades.forEach(function (blade, i) {
        ctx.fillStyle = i % 2 === 0 ? "#3f8f35" : "#56aa45";
        ctx.strokeStyle = "#245a20";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(blade.x - 9, HEIGHT);
        ctx.quadraticCurveTo(blade.x, HEIGHT - blade.height * 0.6, blade.x + blade.lean, HEIGHT - blade.height);
        ctx.quadraticCurveTo(blade.x + 4, HEIGHT - blade.height * 0.5, blade.x + 9, HEIGHT);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
    });
}

// A hole: dark inside, with a rim of dirt round it. The front half of the
// rim is drawn again after the mole, so the mole is in the hole.
function drawHoleBack(hole) {
    const inside = ctx.createRadialGradient(hole.x, hole.y, 4, hole.x, hole.y + 4, 60);
    inside.addColorStop(0, "#1a0d05");
    inside.addColorStop(1, "#4a2a14");
    ctx.fillStyle = inside;
    ctx.beginPath();
    ctx.ellipse(hole.x, hole.y + 4, 60, 20, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#8a5a32";
    ctx.lineWidth = 8;
    ctx.stroke();
    ctx.strokeStyle = OUTLINE;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(hole.x, hole.y + 4, 64, 24, 0, 0, Math.PI * 2);
    ctx.stroke();
}

function drawHoleFront(hole) {
    ctx.strokeStyle = "#8a5a32";
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.ellipse(hole.x, hole.y + 4, 60, 20, 0, 0.1, Math.PI - 0.1);
    ctx.stroke();
    ctx.strokeStyle = "rgba(255, 220, 170, 0.35)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(hole.x, hole.y + 4, 58, 18, 0, 0.3, Math.PI - 0.3);
    ctx.stroke();
    ctx.strokeStyle = OUTLINE;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.ellipse(hole.x, hole.y + 4, 64, 24, 0, 0, Math.PI);
    ctx.stroke();
}

// --- Drawing a mole ----------------------------------------------------------

// A cartoon mole, drawn round (0, 0) at the bottom of its body, about 84
// wide and 100 high. Its face depends on its kind; a whacked one is dizzy,
// with X eyes.
function drawMoleArt(kind, dizzy) {
    const fur = FUR[kind];
    ctx.strokeStyle = OUTLINE;
    ctx.lineWidth = 3;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";

    // The body: straight sides and a round top.
    const body = ctx.createRadialGradient(-14, -72, 4, 0, -50, 70);
    body.addColorStop(0, fur[0]);
    body.addColorStop(1, fur[1]);
    ctx.fillStyle = body;
    ctx.beginPath();
    ctx.moveTo(-40, 4);
    ctx.lineTo(-40, -55);
    ctx.bezierCurveTo(-40, -104, 40, -104, 40, -55);
    ctx.lineTo(40, 4);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // A lighter belly.
    ctx.fillStyle = "rgba(240, 205, 160, 0.55)";
    ctx.beginPath();
    ctx.ellipse(0, -14, 24, 26, 0, 0, Math.PI * 2);
    ctx.fill();

    drawEyes(kind, dizzy);

    // Whiskers.
    ctx.lineWidth = 1.5;
    [-1, 1].forEach(function (side) {
        [-8, 0, 8].forEach(function (dy) {
            ctx.beginPath();
            ctx.moveTo(side * 12, -40 + dy * 0.3);
            ctx.lineTo(side * 40, -44 + dy);
            ctx.stroke();
        });
    });

    // Two big front teeth, then the mouth.
    ctx.lineWidth = 2;
    ctx.fillStyle = "white";
    ctx.beginPath();
    ctx.rect(-6, -36, 6, 9);
    ctx.rect(0, -36, 6, 9);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    if (kind === "surprised" || dizzy) {
        ctx.ellipse(0, -24, 4, 3, 0, 0, Math.PI * 2);   // a small "o"
    } else if (kind === "grumpy") {
        ctx.moveTo(-9, -24);
        ctx.quadraticCurveTo(0, -30, 9, -24);   // turned down
    } else {
        ctx.moveTo(-11, -32);
        ctx.quadraticCurveTo(0, -22, 11, -32);  // a smile
    }
    ctx.stroke();

    // A shiny pink nose.
    const nose = ctx.createRadialGradient(-3, -47, 1, 0, -44, 12);
    nose.addColorStop(0, "#ffd0da");
    nose.addColorStop(1, "#ff6f8e");
    ctx.fillStyle = nose;
    ctx.beginPath();
    ctx.ellipse(0, -44, 11, 8, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Two pink paws on the edge of the hole, with claws.
    [-1, 1].forEach(function (side) {
        ctx.fillStyle = "#f4a6a0";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.ellipse(side * 24, -2, 12, 7, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.lineWidth = 1.5;
        [-5, 0, 5].forEach(function (dx) {
            ctx.beginPath();
            ctx.moveTo(side * 24 + dx, -5);
            ctx.lineTo(side * 24 + dx, 1);
            ctx.stroke();
        });
    });
}

// The eyes, which show what kind of mole it is.
function drawEyes(kind, dizzy) {
    [-1, 1].forEach(function (side) {
        const x = side * 14;
        const y = -62;
        if (dizzy) {
            // Knocked out: an X for each eye.
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(x - 6, y - 6);
            ctx.lineTo(x + 6, y + 6);
            ctx.moveTo(x + 6, y - 6);
            ctx.lineTo(x - 6, y + 6);
            ctx.stroke();
            return;
        }
        const big = kind === "surprised" ? 13 : 10;
        ctx.fillStyle = "white";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.ellipse(x, y, big, big * 1.15, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = OUTLINE;
        ctx.beginPath();
        ctx.arc(x + side * 1.5, y + 1, kind === "surprised" ? 3.5 : 5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "white";
        ctx.beginPath();
        ctx.arc(x + side * 1.5 - 1.5, y - 1.5, 1.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.lineWidth = 3;
        if (kind === "grumpy") {
            // Heavy eyelids, and brows that slope down to the middle.
            ctx.fillStyle = FUR.grumpy[1];
            ctx.beginPath();
            ctx.moveTo(x - 11, y - 12);
            ctx.lineTo(x + 11, y - 12);
            ctx.lineTo(x + 11, y - side * 2);
            ctx.lineTo(x - 11, y + side * 2);
            ctx.closePath();
            ctx.fill();
            ctx.beginPath();
            ctx.moveTo(x - side * 12, y - 18);
            ctx.lineTo(x + side * 6, y - 11);
            ctx.stroke();
        } else if (kind === "surprised") {
            // Brows raised high.
            ctx.beginPath();
            ctx.arc(x, y - 12, 10, Math.PI * 1.2, Math.PI * 1.8);
            ctx.stroke();
        }
    });
}

// A mole in its hole, risen "up" (0 to 1) out of it, and squashed
// "squash" (0 to 1) from the top. Everything below the edge of the hole is
// cut off, so the mole comes out of the ground.
function drawMole(hole, kind, up, squash, dizzy) {
    const box = moleBox({ hole: hole });
    ctx.save();
    ctx.beginPath();
    ctx.rect(box.x - 20, 0, box.width + 40, hole.y + 12);
    ctx.clip();
    const sink = (1 - up) * MOLE_SIZE;
    ctx.translate(hole.x, box.y + box.height + sink);
    ctx.scale(1.15 * (1 + squash * 0.25), 1.1 * (1 - squash * 0.5));
    drawMoleArt(kind, dizzy);
    ctx.restore();
}

// A star, for the stars that spin round a whacked mole's head.
function drawStar(x, y, radius) {
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
        const r = i % 2 === 0 ? radius : radius * 0.45;
        const angle = -Math.PI / 2 + i * Math.PI / 5;
        ctx.lineTo(x + Math.cos(angle) * r, y + Math.sin(angle) * r);
    }
    ctx.closePath();
    ctx.fillStyle = "#ffe14d";
    ctx.fill();
    ctx.strokeStyle = "#2a1a0e";
    ctx.lineWidth = 1.5;
    ctx.stroke();
}

// POW! in a comic burst: a spiky yellow star with a red outline, that
// grows quickly and fades out. And +100 floating up.
function drawPow(pow) {
    const age = 30 - pow.timeLeft;
    const scale = Math.min(1, 0.4 + age / 6);
    ctx.save();
    ctx.globalAlpha = Math.min(1, pow.timeLeft / 10);
    ctx.translate(pow.x, pow.y);
    ctx.scale(scale, scale);
    ctx.rotate(-0.15);
    ctx.beginPath();
    for (let i = 0; i < 24; i++) {
        const r = i % 2 === 0 ? 62 : 40;
        const angle = i * Math.PI / 12;
        ctx.lineTo(Math.cos(angle) * r, Math.sin(angle) * r * 0.75);
    }
    ctx.closePath();
    ctx.fillStyle = "#ffe14d";
    ctx.fill();
    ctx.strokeStyle = "#e53935";
    ctx.lineWidth = 4;
    ctx.stroke();
    drawText("POW!", 0, 12, 34, "#e53935");
    ctx.restore();
    ctx.save();
    ctx.globalAlpha = Math.min(1, pow.timeLeft / 10);
    drawText("+" + POINTS, pow.x + 50, pow.y - 30 - age * 1.2, 22, "#7dff6a");
    ctx.restore();
}

function drawWorld() {
    drawGarden();

    // Hole by hole, from the back to the front: the hole, its mole, then
    // the front edge of the hole. Then a mole in a front hole is drawn over
    // the holes behind it, the way it would be in a real garden.
    const backToFront = HOLES.slice().sort(function (a, b) { return a.y - b.y; });
    backToFront.forEach(function (hole) {
        drawHoleBack(hole);
        moles.forEach(function (mole) {
            if (mole.hole === hole) {
                // Up in RISE steps, and down again in the last RISE steps.
                const up = Math.min(1, mole.age / RISE, mole.timeLeft / RISE);
                drawMole(hole, mole.kind, up, 0, false);
            }
        });
        bonked.forEach(function (mole) {
            if (mole.hole === hole) {
                // Squashed flat at once, then down into the hole, dizzy.
                const up = Math.max(0, 1 - mole.time / 20);
                drawMole(hole, mole.kind, up, Math.min(1, mole.time / 4), true);
            }
        });
        drawHoleFront(hole);
    });
    bonked.forEach(function (mole) {
        // Stars spin round its head.
        for (let i = 0; i < 3; i++) {
            const angle = mole.time * 0.3 + i * Math.PI * 2 / 3;
            drawStar(mole.hole.x + Math.cos(angle) * 40, mole.hole.y - 60 + Math.sin(angle) * 12, 9);
        }
    });

    pows.forEach(drawPow);
    drawFrontGrass();
}

// The mallet at the mouse. It is raised and leaning back while the button
// is up, and swings down when you click.
function drawMallet() {
    if (!mouseInside) {
        return;
    }
    const down = mouseDown || swing > 0;
    const angle = down ? 0.15 : -0.35;
    const lift = down ? 0 : 30;
    ctx.save();
    ctx.translate(mouseX, mouseY);
    ctx.rotate(angle);
    ctx.translate(0, -lift);
    drawMalletArt();
    ctx.restore();
}

// A cartoon mallet, with its head on (0, 0): a wooden barrel with metal
// bands, and a handle out to the left.
function drawMalletArt() {
    ctx.strokeStyle = OUTLINE;
    ctx.lineWidth = 3;
    ctx.lineJoin = "round";

    // The handle, with a round end.
    const handle = ctx.createLinearGradient(0, -18, 0, -4);
    handle.addColorStop(0, "#e8c48a");
    handle.addColorStop(1, "#a8743e");
    ctx.fillStyle = handle;
    ctx.beginPath();
    ctx.roundRect(-100, -18, 80, 14, 7);
    ctx.fill();
    ctx.stroke();

    // The head: shaded like a round barrel, lighter on the left.
    const wood = ctx.createLinearGradient(-26, 0, 26, 0);
    wood.addColorStop(0, "#7a4a22");
    wood.addColorStop(0.35, "#d79a5a");
    wood.addColorStop(1, "#6b3f1c");
    ctx.fillStyle = wood;
    ctx.beginPath();
    ctx.roundRect(-26, -48, 52, 76, 8);
    ctx.fill();
    ctx.stroke();
    // The grain of the wood.
    ctx.strokeStyle = "rgba(60, 30, 10, 0.4)";
    ctx.lineWidth = 1.5;
    [-12, 2, 14].forEach(function (x) {
        ctx.beginPath();
        ctx.moveTo(x, -36);
        ctx.quadraticCurveTo(x + 4, -10, x, 16);
        ctx.stroke();
    });
    // Two metal bands.
    [-44, 16].forEach(function (y) {
        const band = ctx.createLinearGradient(-28, 0, 28, 0);
        band.addColorStop(0, "#555b66");
        band.addColorStop(0.35, "#c9ced6");
        band.addColorStop(1, "#4a4f58");
        ctx.fillStyle = band;
        ctx.strokeStyle = OUTLINE;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.rect(-28, y, 56, 9);
        ctx.fill();
        ctx.stroke();
    });
}

function drawHud() {
    drawPanel(16, 14, 190, 40, "#ffb347", "#e8691a");
    drawText("Score " + score, 111, 43, 22);

    // A heart for each life. A heart that was just lost breaks: it grows,
    // goes grey, and fades.
    drawPanel(WIDTH - 166, 14, 150, 40, "#ff8a9a", "#d63a55");
    for (let i = 0; i < START_LIVES; i++) {
        const x = WIDTH - 136 + i * 45;
        const breaking = broken.find(function (heart) { return heart.index === i; });
        if (i < lives) {
            drawHeart(x, 34, 1, "#ff2d55");
        } else if (breaking) {
            ctx.save();
            ctx.globalAlpha = 1 - breaking.time / 30;
            drawHeart(x, 34 - breaking.time * 0.6, 1 + breaking.time / 30, "#888888");
            ctx.restore();
        } else {
            drawHeart(x, 34, 1, "rgba(0, 0, 0, 0.25)");
        }
    }
}

// A heart: two round tops and a point, made of curves.
function drawHeart(x, y, size, color) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size, size);
    ctx.beginPath();
    ctx.moveTo(0, 12);
    ctx.bezierCurveTo(-16, 2, -14, -12, 0, -5);
    ctx.bezierCurveTo(14, -12, 16, 2, 0, 12);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.strokeStyle = "#2a1a0e";
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.restore();
}

// A dark see-through panel in the middle, with a message on it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(40, 25, 10, 0.6)";
    ctx.beginPath();
    ctx.roundRect(WIDTH * 0.18, HEIGHT * 0.22, WIDTH * 0.64, HEIGHT * 0.5, 24);
    ctx.fill();
    drawTitle(title, WIDTH / 2, HEIGHT / 2 - 40, 56);
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + 10 + index * 32, 20);
    });
}

function draw() {
    drawWorld();

    if (screen === "menu") {
        const lines = ["Whack the moles before they hide!", "Click or press Enter to start", "P: pause   Esc: menu   M: sound " + (sound ? "on" : "off")];
        if (gameStarted) {
            lines.push("Esc: back to the game");
        }
        drawMessage("Whack A Mole", lines);
    } else if (screen === "playing") {
        drawHud();
    } else if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "gameOver") {
        drawMessage("Game over", ["Score: " + score, "Click or press Enter to play again", "Press Esc for the menu"]);
    }
    drawMallet();
}

// --- The loop ------------------------------------------------------------

// Run one update per 1/60 second, so the game has the same speed on
// every screen, then draw.
let lastTime = performance.now();
let leftover = 0;

function gameLoop(now) {
    leftover += Math.min(now - lastTime, 250);
    lastTime = now;

    while (leftover >= STEP) {
        steps++;
        if (screen === "playing") {
            update();
        }
        if (screen !== "paused") {
            moveEffects();
        }
        leftover -= STEP;
    }

    draw();
    requestAnimationFrame(gameLoop);
}

// --- Mouse and keyboard --------------------------------------------------

// The canvas can be shown smaller than 800x600 on a small screen. Convert
// from position on the screen to position in the canvas. clientLeft and
// clientWidth leave out the border around the canvas.
function canvasPosition(event) {
    const box = canvas.getBoundingClientRect();
    return {
        x: (event.clientX - box.left - canvas.clientLeft) * (WIDTH / canvas.clientWidth),
        y: (event.clientY - box.top - canvas.clientTop) * (HEIGHT / canvas.clientHeight)
    };
}

canvas.addEventListener("mousemove", function (event) {
    const position = canvasPosition(event);
    mouseX = position.x;
    mouseY = position.y;
    mouseInside = true;
});

canvas.addEventListener("mouseleave", function () {
    mouseInside = false;
});

canvas.addEventListener("mousedown", function (event) {
    startAudio();
    mouseDown = true;
    swing = 8;
    if (screen === "playing") {
        const position = canvasPosition(event);
        hit(position.x, position.y);
    } else if (screen === "menu" && gameStarted) {
        screen = "playing";   // back to the game you left
    } else if (screen === "menu" || screen === "gameOver") {
        newGame();   // a click starts, as well as Enter
    }
});

window.addEventListener("mouseup", function () {
    mouseDown = false;
});

document.addEventListener("keydown", function (event) {
    const key = event.key;
    startAudio();
    if (key === "m" || key === "M") {
        sound = !sound;
    }

    if (screen === "menu") {
        if (key === "Enter") {
            newGame();
        } else if (key === "Escape" && gameStarted) {
            screen = "paused";
        }
    } else if (screen === "playing") {
        if (key === "p" || key === "P") {
            screen = "paused";
        } else if (key === "Escape") {
            screen = "menu";
        }
    } else if (screen === "paused") {
        if (key === "p" || key === "P") {
            screen = "playing";
        } else if (key === "Escape") {
            screen = "menu";
        }
    } else if (screen === "gameOver") {
        if (key === "Enter") {
            newGame();
        } else if (key === "Escape") {
            gameStarted = false;
            screen = "menu";
        }
    }
});

// --- Start ---------------------------------------------------------------

requestAnimationFrame(gameLoop);
