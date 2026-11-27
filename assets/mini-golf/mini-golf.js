/*
 * Mini Golf: 20 holes. Drag back from anywhere on the course and let go to
 * putt, like a slingshot: the further you drag, the harder the putt. Get the
 * ball in the hole in as few strokes as you can.
 *
 *   drag and let go   putt (mouse or finger)
 *   P                 pause
 *   Esc               menu
 *   M                 sound on / off
 *
 * The holes are in levels.js. Everything the ball can hit is turned into
 * straight line segments, so one bounce function handles every wall.
 *
 * It looks like the casino games: the course in a wooden frame on a white
 * card, with the score and a scorecard under it.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;        // one update step, in milliseconds
const SUBSTEPS = 4;            // the ball moves in 4 small steps, so it can't jump through a wall
const BALL_RADIUS = 8;
const HOLE_RADIUS = 12;
const WALL_HALF = 4;           // half the thickness of a drawn wall
const BLADE_HALF = 3;          // half the thickness of a windmill blade
const MAX_SPEED = 16;          // pixels a step at full power
const MAX_PULL = 150;          // drag this far for full power
const FRICTION = 0.985;        // speed kept each step on grass
const SAND_FRICTION = 0.92;    // ... and in sand
const STOP_SPEED = 0.05;       // slower than this and the ball stops
const SINK_SPEED = 6;          // faster than this and the ball rolls over the hole
const WALL_BOUNCE = 0.75;      // speed kept when bouncing off a wall
const BUMPER_BOUNCE = 1.15;    // bumpers give a little extra
const MAX_STROKES = 10;        // the hole ends after this many
const BEST_KEY = "mini-golf-best";
const FONT = "'Ubuntu', Arial, sans-serif";

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- Elements on the page ------------------------------------------------

const holeText = document.getElementById("hole");
const parText = document.getElementById("par");
const strokesText = document.getElementById("strokes");
const totalText = document.getElementById("total");
const card = document.getElementById("scorecard");
const newGameButton = document.getElementById("new-game");

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, playing, paused, holeDone, finished
let gameStarted = false;

let holeIndex = 0;     // which hole, 0 to 19
let course = null;     // the hole, made ready by buildCourse()
let ball = { x: 0, y: 0, vx: 0, vy: 0 };
let lastSpot = { x: 0, y: 0 };   // where the last putt was from, for water
let strokes = 0;
let scores = [];       // strokes for every finished hole
let time = 0;          // steps since the hole started, for movers and windmills
let best = loadBest(); // the lowest total ever, or null

let dragging = false;
let dragStart = { x: 0, y: 0 };
let dragNow = { x: 0, y: 0 };

let notice = "";       // a short message, like "Splash!"
let noticeSteps = 0;   // how many more steps to show it

let steps = 0;         // steps since the page opened, for the flag and the water
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first click or key press
let noise = null;      // half a second of noise, for the splash

// Tufts of rough grass round the course, at places worked out once.
const tufts = [];
for (let i = 0; i < 140; i++) {
    tufts.push({ x: Math.random() * 800, y: Math.random() * 400 });
}

// --- Building a hole -------------------------------------------------------

// A segment is a straight line the ball bounces off. "half" is half its
// thickness, so the ball bounces off the edge of a thick wall, not its middle.
function segment(ax, ay, bx, by, half) {
    return { ax: ax, ay: ay, bx: bx, by: by, half: half };
}

// The four edges of a rectangle [left, top, right, bottom].
function rectSegments(rect, half) {
    const [left, top, right, bottom] = rect;
    return [
        segment(left, top, right, top, half),
        segment(right, top, right, bottom, half),
        segment(right, bottom, left, bottom, half),
        segment(left, bottom, left, top, half)
    ];
}

// Turn a hole from levels.js into everything the physics needs.
// || [] means "an empty list if the hole has none".
function buildCourse(level) {
    const segments = [];

    // The outline: from each corner to the next, and the last one back to the first.
    level.course.forEach(function (corner, i) {
        const next = level.course[(i + 1) % level.course.length];
        segments.push(segment(corner[0], corner[1], next[0], next[1], WALL_HALF));
    });
    (level.walls || []).forEach(function (w) {
        segments.push(segment(w[0], w[1], w[2], w[3], WALL_HALF));
    });
    (level.blocks || []).forEach(function (rect) {
        segments.push(...rectSegments(rect, 0));
    });

    return {
        level: level,
        segments: segments,
        bumpers: level.bumpers || [],
        sand: level.sand || [],
        water: level.water || [],
        movers: level.movers || [],
        windmills: level.windmills || []
    };
}

// --- Sound ---------------------------------------------------------------

// A tone that slides from one pitch to another, and fades out. "delay"
// starts it a little later, for tunes.
function tone(from, to, seconds, type, loudness, delay) {
    if (!sound || audio === null || loudness < 0.005) {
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

// A splash: noise with only the high sounds let through, fading out.
function splash() {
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
    filter.type = "bandpass";
    filter.frequency.value = 1200;
    volume.gain.setValueAtTime(0.5, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.5);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + 0.5);
}

// The ball in the cup: it rattles round the rim, then drops in.
function cupSound() {
    [1600, 1400, 1250].forEach(function (pitch, i) {
        tone(pitch, pitch * 0.9, 0.05, "triangle", 0.12, i * 0.07);
    });
    tone(300, 120, 0.2, "sine", 0.3, 0.24);
}

// Browsers only allow sound after the player has clicked or pressed
// something.
function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// --- Things that move ------------------------------------------------------

// A mover goes to and fro with Math.sin, which goes smoothly from -1 to 1 and back.
function moverOffset(mover, t) {
    return Math.sin(t * mover.speed + (mover.phase || 0)) * mover.range;
}

function moverRect(mover, t) {
    const offset = moverOffset(mover, t);
    const [left, top, right, bottom] = mover.rect;
    if (mover.axis === "x") {
        return [left + offset, top, right + offset, bottom];
    }
    return [left, top + offset, right, bottom + offset];
}

// How fast the mover goes: the change of sin is cos.
function moverVelocity(mover, t) {
    const speed = Math.cos(t * mover.speed + (mover.phase || 0)) * mover.range * mover.speed;
    return mover.axis === "x" ? { x: speed, y: 0 } : { x: 0, y: speed };
}

// The blades of a windmill: each one is a line right through the middle.
function bladeSegments(windmill, t) {
    const blades = [];
    for (let i = 0; i < windmill.blades; i++) {
        const angle = t * windmill.speed + i * Math.PI / windmill.blades;
        const dx = Math.cos(angle) * windmill.radius;
        const dy = Math.sin(angle) * windmill.radius;
        blades.push(segment(windmill.x - dx, windmill.y - dy, windmill.x + dx, windmill.y + dy, BLADE_HALF));
    }
    return blades;
}

// How fast a point on a turning blade moves: faster further out, at a
// right angle to the blade.
function bladeVelocity(windmill, x, y) {
    return { x: -windmill.speed * (y - windmill.y), y: windmill.speed * (x - windmill.x) };
}

// --- Bouncing ------------------------------------------------------------

function still() {
    return { x: 0, y: 0 };
}

// Bounce the ball off a segment. velocityAt(x, y) says how fast the wall
// moves at that point: still() for a wall that doesn't move.
function bounceOffSegment(ball, seg, velocityAt) {
    // The point on the segment closest to the ball. t is how far along it,
    // from 0 (the start) to 1 (the end).
    const abx = seg.bx - seg.ax;
    const aby = seg.by - seg.ay;
    const lengthSquared = abx * abx + aby * aby;
    let t = lengthSquared === 0 ? 0 : ((ball.x - seg.ax) * abx + (ball.y - seg.ay) * aby) / lengthSquared;
    t = Math.max(0, Math.min(1, t));
    const cx = seg.ax + abx * t;
    const cy = seg.ay + aby * t;

    const dx = ball.x - cx;
    const dy = ball.y - cy;
    const distance = Math.hypot(dx, dy);
    const minimum = BALL_RADIUS + seg.half;
    if (distance >= minimum || distance === 0) {
        return;
    }

    // nx, ny: one pixel long, pointing from the wall to the ball.
    const nx = dx / distance;
    const ny = dy / distance;

    // Move the ball out of the wall.
    ball.x = cx + nx * minimum;
    ball.y = cy + ny * minimum;

    // How fast the ball goes into the wall, compared to the wall itself.
    const wall = velocityAt(cx, cy);
    const into = (ball.vx - wall.x) * nx + (ball.vy - wall.y) * ny;
    if (into < 0) {
        // Take that part of the speed away, and give some of it back the other way.
        ball.vx -= (1 + WALL_BOUNCE) * into * nx;
        ball.vy -= (1 + WALL_BOUNCE) * into * ny;
        tone(500, 300, 0.05, "square", Math.min(0.12, -into * 0.015));   // a wooden clack
    }
}

function bounceOffBumper(ball, bumper) {
    const [x, y, radius] = bumper;
    const dx = ball.x - x;
    const dy = ball.y - y;
    const distance = Math.hypot(dx, dy);
    const minimum = BALL_RADIUS + radius;
    if (distance >= minimum || distance === 0) {
        return;
    }
    const nx = dx / distance;
    const ny = dy / distance;
    ball.x = x + nx * minimum;
    ball.y = y + ny * minimum;
    const into = ball.vx * nx + ball.vy * ny;
    if (into < 0) {
        ball.vx -= (1 + BUMPER_BOUNCE) * into * nx;
        ball.vy -= (1 + BUMPER_BOUNCE) * into * ny;
        tone(220, 520, 0.12, "sine", Math.min(0.3, -into * 0.04));   // boing
    }
}

function inside(point, rect) {
    return point.x > rect[0] && point.x < rect[2] && point.y > rect[1] && point.y < rect[3];
}

function distanceToHole(ball, level) {
    return Math.hypot(ball.x - level.hole[0], ball.y - level.hole[1]);
}

// --- Rolling ---------------------------------------------------------------

// One step of the ball, about 1/60 of a second. Returns what happened:
//   "sunk"     the ball went in the hole
//   "water"    the ball went in the water
//   "stopped"  the ball just stopped
//   null       nothing special
// It doesn't use anything outside its arguments, so the same function can
// try out putts without playing them.
function rollStep(ball, course, t) {
    const level = course.level;

    for (let s = 0; s < SUBSTEPS; s++) {
        const now = t + s / SUBSTEPS;
        ball.x += ball.vx / SUBSTEPS;
        ball.y += ball.vy / SUBSTEPS;

        course.segments.forEach(function (seg) {
            bounceOffSegment(ball, seg, still);
        });
        course.movers.forEach(function (mover) {
            const velocity = moverVelocity(mover, now);
            rectSegments(moverRect(mover, now), 0).forEach(function (seg) {
                bounceOffSegment(ball, seg, function () { return velocity; });
            });
        });
        course.windmills.forEach(function (windmill) {
            bladeSegments(windmill, now).forEach(function (seg) {
                bounceOffSegment(ball, seg, function (x, y) { return bladeVelocity(windmill, x, y); });
            });
        });
        course.bumpers.forEach(function (bumper) {
            bounceOffBumper(ball, bumper);
        });

        if (course.water.some(function (rect) { return inside(ball, rect); })) {
            return "water";
        }
        // Too fast and the ball rolls right over the hole.
        if (distanceToHole(ball, level) < HOLE_RADIUS && Math.hypot(ball.vx, ball.vy) < SINK_SPEED) {
            return "sunk";
        }
    }

    const speed = Math.hypot(ball.vx, ball.vy);
    if (speed === 0) {
        return null;   // lying still
    }

    // Friction: keep a part of the speed, and take a little more away, so
    // the ball stops in the end instead of creeping on for ever.
    const inSand = course.sand.some(function (rect) { return inside(ball, rect); });
    let newSpeed = inSand ? speed * SAND_FRICTION - 0.08 : speed * FRICTION - 0.02;
    newSpeed = Math.min(newSpeed, MAX_SPEED);   // bumpers can't make it faster than a full putt

    if (newSpeed < STOP_SPEED) {
        ball.vx = 0;
        ball.vy = 0;
        // Stopped on the edge of the hole: it drops in.
        if (distanceToHole(ball, level) < HOLE_RADIUS + 3) {
            return "sunk";
        }
        return "stopped";
    }
    ball.vx *= newSpeed / speed;
    ball.vy *= newSpeed / speed;
    return null;
}

// --- The game --------------------------------------------------------------

function loadBest() {
    try {
        const saved = Number(localStorage.getItem(BEST_KEY));
        return saved > 0 ? saved : null;
    } catch (error) {
        return null;
    }
}

function saveBest(total) {
    best = total;
    try {
        localStorage.setItem(BEST_KEY, String(total));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

function newGame() {
    scores = [];
    gameStarted = true;
    startHole(0);
}

function startHole(index) {
    holeIndex = index;
    course = buildCourse(LEVELS[index]);
    ball = { x: course.level.start[0], y: course.level.start[1], vx: 0, vy: 0 };
    lastSpot = { x: ball.x, y: ball.y };
    strokes = 0;
    time = 0;
    dragging = false;
    notice = "";
    screen = "playing";
    showCard();
}

function ballStill() {
    return ball.vx === 0 && ball.vy === 0;
}

// The putt from dragging: the opposite way of the drag, like a slingshot.
function puttFromDrag() {
    const pullX = dragStart.x - dragNow.x;
    const pullY = dragStart.y - dragNow.y;
    const pull = Math.hypot(pullX, pullY);
    return {
        dx: pull === 0 ? 0 : pullX / pull,
        dy: pull === 0 ? 0 : pullY / pull,
        power: Math.min(1, pull / MAX_PULL)
    };
}

function putt() {
    const shot = puttFromDrag();
    dragging = false;
    if (shot.power < 0.03) {
        return;   // a click, not a drag
    }
    lastSpot = { x: ball.x, y: ball.y };
    ball.vx = shot.dx * shot.power * MAX_SPEED;
    ball.vy = shot.dy * shot.power * MAX_SPEED;
    strokes++;
    tone(1100, 700, 0.04, "triangle", 0.1 + shot.power * 0.2);   // the putter's tick
}

function showNotice(text) {
    notice = text;
    noticeSteps = 120;   // two seconds
}

function finishHole() {
    scores.push(Math.min(strokes, MAX_STROKES));
    dragging = false;
    showCard();
    if (holeIndex === LEVELS.length - 1) {
        const total = totalStrokes();
        if (best === null || total < best) {
            saveBest(total);
        }
        screen = "finished";
        [523, 659, 784, 1047].forEach(function (note, i) {
            tone(note, note, i === 3 ? 0.6 : 0.15, "triangle", 0.25, 0.4 + i * 0.15);
        });
    } else {
        screen = "holeDone";
    }
}

function totalStrokes() {
    return scores.reduce(function (sum, s) { return sum + s; }, 0);
}

// Strokes compared to par for the holes played: -2 is two under par.
function totalToPar() {
    let par = 0;
    for (let i = 0; i < scores.length; i++) {
        par += LEVELS[i].par;
    }
    return totalStrokes() - par;
}

function toParText(n) {
    if (n === 0) {
        return "even";
    }
    return n > 0 ? "+" + n : String(n);
}

// The name of a score on one hole.
function scoreName(strokesTaken, par) {
    if (strokesTaken === 1) {
        return "Hole in one!";
    }
    const names = { "-3": "Albatross!", "-2": "Eagle!", "-1": "Birdie!", "0": "Par", "1": "Bogey", "2": "Double bogey" };
    return names[strokesTaken - par] || toParText(strokesTaken - par) + " over par";
}

// --- Update ----------------------------------------------------------------

function update() {
    time++;
    if (noticeSteps > 0) {
        noticeSteps--;
    }

    const wasStill = ballStill();
    const result = rollStep(ball, course, time);

    // A mover or a windmill hit the ball while you were aiming.
    if (wasStill && !ballStill()) {
        dragging = false;
    }

    if (result === "sunk") {
        cupSound();
        finishHole();
    } else if (result === "water") {
        splash();
        strokes++;
        ball = { x: lastSpot.x, y: lastSpot.y, vx: 0, vy: 0 };
        showNotice("Splash! One stroke penalty.");
        if (strokes >= MAX_STROKES) {
            finishHole();
        }
    } else if (result === "stopped" && strokes >= MAX_STROKES) {
        showNotice("That's " + MAX_STROKES + " strokes. On to the next hole.");
        finishHole();
    }
}

// --- The score under the table -----------------------------------------------

// Hole, par, strokes and total, and the scorecard. Called when they change.
function showCard() {
    const level = LEVELS[holeIndex];
    holeText.textContent = (holeIndex + 1) + " · " + level.name;
    parText.textContent = level.par;
    strokesText.textContent = strokes;
    totalText.textContent = toParText(totalToPar());

    // The scorecard: two rows of ten holes, like a paper card.
    card.textContent = "";
    for (let half = 0; half < 2; half++) {
        const rows = [["Hole"], ["Par"], ["You"]];
        for (let i = 0; i < 10; i++) {
            const hole = half * 10 + i;
            rows[0].push(hole + 1);
            rows[1].push(LEVELS[hole].par);
            rows[2].push(scores[hole] === undefined ? "" : scores[hole]);
        }
        rows.forEach(function (cells, r) {
            const row = document.createElement("tr");
            cells.forEach(function (value, c) {
                const cell = document.createElement(c === 0 ? "th" : "td");
                cell.textContent = value;
                const hole = half * 10 + c - 1;
                if (c > 0 && hole === holeIndex && gameStarted && scores[hole] === undefined) {
                    cell.className = "now";
                }
                // Under par is a birdie (or better), over par a bogey.
                if (r === 2 && c > 0 && value !== "") {
                    const par = LEVELS[hole].par;
                    cell.className = value < par ? "under" : value > par ? "over" : "";
                }
                row.appendChild(cell);
            });
            card.appendChild(row);
        });
    }
}

// The strokes change all the time while you play.
function showStrokes() {
    const text = String(strokes);
    if (strokesText.textContent !== text) {
        strokesText.textContent = text;
    }
}

// --- Drawing ---------------------------------------------------------------

function drawText(text, x, y, size, color, align) {
    ctx.fillStyle = color || "white";
    ctx.font = "bold " + size + "px " + FONT;
    ctx.textAlign = align || "center";
    ctx.fillText(text, x, y);
}

function rectPath(rect) {
    ctx.beginPath();
    ctx.rect(rect[0], rect[1], rect[2] - rect[0], rect[3] - rect[1]);
}

function outlinePath(level) {
    ctx.beginPath();
    level.course.forEach(function (corner, i) {
        if (i === 0) {
            ctx.moveTo(corner[0], corner[1]);
        } else {
            ctx.lineTo(corner[0], corner[1]);
        }
    });
    ctx.closePath();
}

// A shadow a little down and to the right, for whatever is drawn next.
function castShadow() {
    ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
    ctx.shadowBlur = 6;
    ctx.shadowOffsetX = 3;
    ctx.shadowOffsetY = 4;
}

function noShadow() {
    ctx.shadowColor = "transparent";
    ctx.shadowBlur = 0;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 0;
}

// A wooden block: a brown gradient, a dark edge, and a light line on top.
function drawWood(rect) {
    castShadow();
    const wood = ctx.createLinearGradient(rect[0], rect[1], rect[0], rect[3]);
    wood.addColorStop(0, "#b07a4a");
    wood.addColorStop(1, "#7a4e2a");
    ctx.fillStyle = wood;
    rectPath(rect);
    ctx.fill();
    noShadow();
    ctx.strokeStyle = "#4e2f17";
    ctx.lineWidth = 1.5;
    ctx.stroke();
}

function drawCourse() {
    const level = course.level;

    // The rough round the course: dark grass with tufts.
    ctx.fillStyle = "#2d6a34";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.strokeStyle = "rgba(20, 60, 25, 0.6)";
    ctx.lineWidth = 1.5;
    tufts.forEach(function (tuft) {
        ctx.beginPath();
        ctx.moveTo(tuft.x - 3, tuft.y + 3);
        ctx.lineTo(tuft.x, tuft.y - 3);
        ctx.lineTo(tuft.x + 3, tuft.y + 3);
        ctx.stroke();
    });

    // The green, with stripes like a mowed lawn and a little light in the
    // middle. clip() keeps it all inside the outline.
    outlinePath(level);
    ctx.save();
    ctx.clip();
    for (let x = 0; x < WIDTH; x += 40) {
        ctx.fillStyle = (x / 40) % 2 === 0 ? "#6cc070" : "#61b866";
        ctx.fillRect(x, 0, 40, HEIGHT);
    }
    const light = ctx.createRadialGradient(WIDTH / 2, HEIGHT / 2, 50, WIDTH / 2, HEIGHT / 2, WIDTH * 0.6);
    light.addColorStop(0, "rgba(255, 255, 255, 0.08)");
    light.addColorStop(1, "rgba(0, 0, 0, 0.12)");
    ctx.fillStyle = light;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    // Sand: a sandy gradient with grains.
    course.sand.forEach(function (rect) {
        const sand = ctx.createLinearGradient(rect[0], rect[1], rect[0], rect[3]);
        sand.addColorStop(0, "#f1dfad");
        sand.addColorStop(1, "#dcc187");
        ctx.fillStyle = sand;
        rectPath(rect);
        ctx.fill();
        ctx.fillStyle = "rgba(150, 110, 60, 0.3)";
        for (let i = 0; i < (rect[2] - rect[0]) * (rect[3] - rect[1]) / 120; i++) {
            ctx.fillRect(rect[0] + (i * 37) % (rect[2] - rect[0]), rect[1] + (i * 53) % (rect[3] - rect[1]), 2, 2);
        }
    });

    // Water: deep blue with ripples that drift along.
    course.water.forEach(function (rect) {
        const water = ctx.createLinearGradient(rect[0], rect[1], rect[0], rect[3]);
        water.addColorStop(0, "#4fb3e8");
        water.addColorStop(1, "#2b7fbf");
        ctx.fillStyle = water;
        rectPath(rect);
        ctx.fill();
        ctx.save();
        rectPath(rect);
        ctx.clip();
        ctx.strokeStyle = "rgba(255, 255, 255, 0.45)";
        ctx.lineWidth = 2;
        const drift = (steps * 0.3) % 40;
        for (let y = rect[1] + 15; y < rect[3]; y += 25) {
            for (let x = rect[0] - 40 + drift; x < rect[2]; x += 40) {
                ctx.beginPath();
                ctx.arc(x + 6, y, 6, Math.PI * 1.1, Math.PI * 1.9);
                ctx.stroke();
            }
        }
        ctx.restore();
    });

    // A soft shadow inside the walls, where the green meets them.
    outlinePath(level);
    ctx.strokeStyle = "rgba(0, 0, 0, 0.18)";
    ctx.lineWidth = 18;
    ctx.stroke();
    ctx.restore();

    // The tee: a small dark mat where the ball starts.
    ctx.fillStyle = "rgba(20, 70, 30, 0.35)";
    ctx.beginPath();
    ctx.roundRect(level.start[0] - 18, level.start[1] - 18, 36, 36, 6);
    ctx.fill();

    // The walls: wooden rails, with a light line along the top of the wood.
    ctx.lineJoin = "round";
    ctx.lineCap = "round";
    castShadow();
    ctx.strokeStyle = "#8a5a32";
    ctx.lineWidth = WALL_HALF * 2;
    outlinePath(level);
    ctx.stroke();
    (level.walls || []).forEach(function (w) {
        ctx.beginPath();
        ctx.moveTo(w[0], w[1]);
        ctx.lineTo(w[2], w[3]);
        ctx.stroke();
    });
    noShadow();
    ctx.strokeStyle = "rgba(255, 220, 170, 0.45)";
    ctx.lineWidth = 2;
    outlinePath(level);
    ctx.stroke();
    (level.walls || []).forEach(function (w) {
        ctx.beginPath();
        ctx.moveTo(w[0], w[1]);
        ctx.lineTo(w[2], w[3]);
        ctx.stroke();
    });

    (level.blocks || []).forEach(drawWood);

    // Bumpers: shiny red rubber with a white ring.
    course.bumpers.forEach(function (bumper) {
        const [x, y, r] = bumper;
        castShadow();
        const rubber = ctx.createRadialGradient(x - r * 0.35, y - r * 0.35, 1, x, y, r);
        rubber.addColorStop(0, "#ff8a80");
        rubber.addColorStop(0.5, "#e53935");
        rubber.addColorStop(1, "#8e1c1a");
        ctx.fillStyle = rubber;
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fill();
        noShadow();
        ctx.lineWidth = 3;
        ctx.strokeStyle = "rgba(255, 255, 255, 0.85)";
        ctx.beginPath();
        ctx.arc(x, y, r * 0.6, 0, Math.PI * 2);
        ctx.stroke();
    });

    drawHole(level.hole);

    // Moving gates: yellow and black stripes, like a barrier.
    course.movers.forEach(function (mover) {
        const rect = moverRect(mover, time);
        castShadow();
        ctx.fillStyle = "#ffc107";
        rectPath(rect);
        ctx.fill();
        noShadow();
        ctx.save();
        rectPath(rect);
        ctx.clip();
        ctx.strokeStyle = "#222222";
        ctx.lineWidth = 5;
        for (let d = -40; d < 80; d += 12) {
            ctx.beginPath();
            ctx.moveTo(rect[0] + d, rect[1]);
            ctx.lineTo(rect[0] + d + 40, rect[1] + 40);
            ctx.stroke();
        }
        ctx.restore();
        ctx.strokeStyle = "#4e2f17";
        ctx.lineWidth = 1.5;
        rectPath(rect);
        ctx.stroke();
    });

    // Windmills: white sails with a dark edge, round a wooden hub.
    course.windmills.forEach(function (windmill) {
        castShadow();
        bladeSegments(windmill, time).forEach(function (seg) {
            ctx.strokeStyle = "#5a3a22";
            ctx.lineWidth = BLADE_HALF * 2 + 2;
            ctx.beginPath();
            ctx.moveTo(seg.ax, seg.ay);
            ctx.lineTo(seg.bx, seg.by);
            ctx.stroke();
        });
        noShadow();
        bladeSegments(windmill, time).forEach(function (seg) {
            ctx.strokeStyle = "#f7f3e8";
            ctx.lineWidth = BLADE_HALF * 2 - 1;
            ctx.beginPath();
            ctx.moveTo(seg.ax, seg.ay);
            ctx.lineTo(seg.bx, seg.by);
            ctx.stroke();
        });
        ctx.beginPath();
        ctx.arc(windmill.x, windmill.y, 8, 0, Math.PI * 2);
        ctx.fillStyle = "#8a5a32";
        ctx.fill();
        ctx.strokeStyle = "#4e2f17";
        ctx.lineWidth = 2;
        ctx.stroke();
    });
    ctx.lineCap = "butt";
}

// The cup, with a light rim, and a flag that waves in the wind.
function drawHole(hole) {
    const [x, y] = hole;
    ctx.beginPath();
    ctx.arc(x, y, HOLE_RADIUS, 0, Math.PI * 2);
    ctx.fillStyle = "#e9f5e4";
    ctx.fill();
    const cup = ctx.createRadialGradient(x - 2, y - 2, 1, x, y, HOLE_RADIUS - 1);
    cup.addColorStop(0, "#000000");
    cup.addColorStop(1, "#2a2a2a");
    ctx.fillStyle = cup;
    ctx.beginPath();
    ctx.arc(x, y, HOLE_RADIUS - 2, 0, Math.PI * 2);
    ctx.fill();

    // The pole's shadow on the grass, then the pole.
    ctx.strokeStyle = "rgba(0, 0, 0, 0.25)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + 14, y - 30);
    ctx.stroke();
    ctx.strokeStyle = "#eeeeee";
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x, y - 40);
    ctx.stroke();

    // The flag: its free end goes up and down with a sine, so it waves.
    const wave = Math.sin(steps / 8) * 3;
    ctx.fillStyle = "#e53935";
    ctx.beginPath();
    ctx.moveTo(x, y - 40);
    ctx.quadraticCurveTo(x + 11, y - 40 + wave, x + 22, y - 34 + wave);
    ctx.quadraticCurveTo(x + 11, y - 28 - wave, x, y - 28);
    ctx.closePath();
    ctx.fill();
}

// The ball: white with a shadow, round with light at the top left, and a
// few dimples.
function drawBall() {
    const r = BALL_RADIUS;
    ctx.beginPath();
    ctx.arc(ball.x + 2, ball.y + 3, r, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(0, 0, 0, 0.3)";
    ctx.fill();
    const shine = ctx.createRadialGradient(ball.x - r * 0.4, ball.y - r * 0.4, 1, ball.x, ball.y, r);
    shine.addColorStop(0, "#ffffff");
    shine.addColorStop(1, "#d8d8d8");
    ctx.fillStyle = shine;
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, r, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(0, 0, 0, 0.08)";
    [[-2, 2], [2, 1], [0, -2], [3, -3], [-3, -1]].forEach(function (d) {
        ctx.beginPath();
        ctx.arc(ball.x + d[0], ball.y + d[1], 1, 0, Math.PI * 2);
        ctx.fill();
    });
}

// While dragging: an arrow the way the ball will go, longer and redder
// the harder the putt, and a power meter in the corner.
function drawAim() {
    if (!dragging) {
        return;
    }
    const shot = puttFromDrag();
    if (shot.power === 0) {
        return;
    }

    // From green (soft) to red (full power).
    const color = "hsl(" + Math.round(120 - 120 * shot.power) + ", 85%, 50%)";
    const length = 30 + 170 * shot.power;
    const endX = ball.x + shot.dx * length;
    const endY = ball.y + shot.dy * length;
    ctx.strokeStyle = color;
    ctx.lineWidth = 3;
    ctx.setLineDash([8, 6]);
    ctx.beginPath();
    ctx.moveTo(ball.x, ball.y);
    ctx.lineTo(endX, endY);
    ctx.stroke();
    ctx.setLineDash([]);
    // The arrowhead: two short lines back from the end, at an angle.
    const angle = Math.atan2(shot.dy, shot.dx);
    ctx.beginPath();
    ctx.moveTo(endX - Math.cos(angle - 0.5) * 12, endY - Math.sin(angle - 0.5) * 12);
    ctx.lineTo(endX, endY);
    ctx.lineTo(endX - Math.cos(angle + 0.5) * 12, endY - Math.sin(angle + 0.5) * 12);
    ctx.stroke();

    ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
    ctx.beginPath();
    ctx.roundRect(20, HEIGHT - 26, 164, 14, 7);
    ctx.fill();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.roundRect(20, HEIGHT - 26, 164 * shot.power, 14, 7);
    ctx.fill();
}

// A message in a dark pill in the middle, like "Splash!".
function drawNotice() {
    ctx.font = "bold 22px " + FONT;
    const width = ctx.measureText(notice).width + 40;
    ctx.fillStyle = "rgba(10, 30, 20, 0.75)";
    ctx.beginPath();
    ctx.roundRect(WIDTH / 2 - width / 2, HEIGHT / 2 - 26, width, 40, 20);
    ctx.fill();
    drawText(notice, WIDTH / 2, HEIGHT / 2 + 2, 22, "#e8b455");
}

function drawHud() {
    if (holeIndex === 0 && strokes === 0 && !dragging) {
        drawText("Drag back from anywhere and let go to putt", WIDTH / 2, HEIGHT - 12, 15, "rgba(255, 255, 255, 0.85)");
    }
    if (noticeSteps > 0) {
        drawNotice();
    }
}

// A dark see-through layer over the course, with a message on it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(10, 30, 20, 0.7)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawText(title, WIDTH / 2, HEIGHT / 2 - 50, 40, "#e8b455");
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 28, 17, "rgba(255, 255, 255, 0.9)");
    });
}

// The end of the round: the total, and a pointer to the scorecard.
function drawFinished() {
    const total = totalStrokes();
    drawMessage("Round done!", [
        "Total: " + total + " strokes (" + toParText(totalToPar()) + ")",
        total === best ? "That's your best!" : "Your best: " + best,
        "Your scorecard is under the course.",
        "Click or tap to play again"
    ]);
}

function draw() {
    if (course === null) {
        // Before the first game: show the first hole behind the menu.
        course = buildCourse(LEVELS[0]);
        ball = { x: course.level.start[0], y: course.level.start[1], vx: 0, vy: 0 };
        showCard();
    }
    drawCourse();
    drawBall();
    showStrokes();

    if (screen === "menu") {
        const lines = [
            "Drag back from anywhere and let go to putt.",
            "The further you drag, the harder the putt.",
            "20 holes. Click or tap to start.   ·   M: sound " + (sound ? "on" : "off")
        ];
        if (best !== null) {
            lines.push("Your best: " + best + " strokes");
        }
        if (gameStarted) {
            lines.push("Esc: back to the game");
        }
        drawMessage("Mini Golf", lines);
    } else if (screen === "playing") {
        drawAim();
        drawHud();
    } else if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "holeDone") {
        const taken = scores[scores.length - 1];
        drawMessage(scoreName(taken, course.level.par), [
            "Hole " + (holeIndex + 1) + " in " + taken + (taken === 1 ? " stroke" : " strokes") + ", par " + course.level.par,
            "Total " + toParText(totalToPar()),
            "Click or tap for the next hole"
        ]);
    } else if (screen === "finished") {
        drawFinished();
    }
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
        leftover -= STEP;
    }

    draw();
    requestAnimationFrame(gameLoop);
}

// --- Mouse, finger and keyboard ------------------------------------------

// The canvas can be shown smaller than 800x400 on a small screen. Convert
// from position on the screen to position in the canvas. clientLeft and
// clientWidth leave out the border around the canvas.
function canvasPosition(event) {
    const box = canvas.getBoundingClientRect();
    return {
        x: (event.clientX - box.left - canvas.clientLeft) * (WIDTH / canvas.clientWidth),
        y: (event.clientY - box.top - canvas.clientTop) * (HEIGHT / canvas.clientHeight)
    };
}

// Click, tap or Enter: go on from a message.
function goOn() {
    if (screen === "menu") {
        newGame();
    } else if (screen === "holeDone") {
        startHole(holeIndex + 1);
    } else if (screen === "finished") {
        newGame();
    }
}

// Pointer events work the same for a mouse, a finger and a pen.
canvas.addEventListener("pointerdown", function (event) {
    startAudio();
    if (screen !== "playing") {
        goOn();
        return;
    }
    if (!ballStill()) {
        return;   // wait until the ball has stopped
    }
    // Keep getting the moves even when the finger leaves the canvas.
    try {
        canvas.setPointerCapture(event.pointerId);
    } catch (error) {
        // Some browsers say no; dragging still works inside the canvas.
    }
    dragging = true;
    dragStart = canvasPosition(event);
    dragNow = dragStart;
});

canvas.addEventListener("pointermove", function (event) {
    if (dragging) {
        dragNow = canvasPosition(event);
    }
});

canvas.addEventListener("pointerup", function () {
    if (dragging && screen === "playing" && ballStill()) {
        putt();
    }
    dragging = false;
});

canvas.addEventListener("pointercancel", function () {
    dragging = false;
});

document.addEventListener("keydown", function (event) {
    const key = event.key;
    startAudio();
    if (key === "m" || key === "M") {
        sound = !sound;
    }

    if (key === "Enter") {
        goOn();
    } else if (key === "Escape") {
        if (screen === "playing" || screen === "paused") {
            screen = "menu";
        } else if (screen === "menu" && gameStarted) {
            screen = "playing";
        }
    } else if (key === "p" || key === "P") {
        if (screen === "playing") {
            screen = "paused";
        } else if (screen === "paused") {
            screen = "playing";
        }
    }
});

newGameButton.addEventListener("click", function () {
    startAudio();
    newGame();
    newGameButton.blur();   // so Enter doesn't press the button again
});

// --- Start ---------------------------------------------------------------

requestAnimationFrame(gameLoop);
