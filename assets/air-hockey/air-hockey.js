/*
 * Air Hockey: hit the puck into the other player's goal with your mallet.
 * Your mallet (red, at the bottom) follows the mouse or your finger in your
 * half of the table. The computer plays the blue mallet at the top, or a
 * friend does, with a finger in the top half. The first to 7 goals wins.
 *
 * The puck glides on air: almost no friction. It bounces off the rails,
 * and off the mallets, taking their speed with it: a mallet that moves
 * fast when it hits sends the puck off fast. The mallets are moved by the
 * players, not pushed by the puck, so for the puck they are like walls
 * that move.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;      // one update, in ms
const SUBSTEPS = 4;          // the puck moves in 4 small steps per update
const RIM = 14;              // the rail round the table
const GOAL_WIDTH = 130;
const PUCK_RADIUS = 16;
const MALLET_RADIUS = 28;
const MAX_PUCK_SPEED = 22;   // pixels an update
const MALLET_SPEED = 26;     // the most a player's mallet moves in an update
const FRICTION = 0.996;      // speed the puck keeps every update: air is slippery
const BOUNCE = 0.9;          // speed kept when the puck hits a rail or a mallet
const WIN = 7;
const GOAL_PAUSE = 70;       // updates to wait after a goal

// How fast the computer's mallet moves, how often it thinks again, and how
// far off it may aim, in pixels at your end of the table.
const LEVELS = {
    easy: { speed: 5, think: 12, miss: 70 },
    medium: { speed: 9, think: 5, miss: 35 },
    hard: { speed: 14, think: 1, miss: 0 }
};

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("table");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const GOAL_LEFT = WIDTH / 2 - GOAL_WIDTH / 2;
const GOAL_RIGHT = WIDTH / 2 + GOAL_WIDTH / 2;

const statusText = document.getElementById("status");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let puck = { x: WIDTH / 2, y: HEIGHT / 2, vx: 0, vy: 0 };
// Each mallet: where it is, how far it moved in the last update (its
// speed), and where its player wants it.
let mallets = {
    top: { x: WIDTH / 2, y: 90, vx: 0, vy: 0, target: { x: WIDTH / 2, y: 90 } },
    bottom: { x: WIDTH / 2, y: HEIGHT - 90, vx: 0, vy: 0, target: { x: WIDTH / 2, y: HEIGHT - 90 } }
};
let score = { top: 0, bottom: 0 };
let phase = "playing";   // "playing", "goal" (a short pause), "over"
let pause = 0;
let steps = 0;
let fingers = {};        // which mallet each finger moves: fingers[pointerId] = "top" or "bottom"
let trail = [];          // where the puck was, for a streak when it is fast
let audio = null;

// --- Who plays -----------------------------------------------------------

function computerPlays() {
    return modeSelect.value !== "pvp";
}

function names() {
    return computerPlays() ? { top: "Computer", bottom: "You" } : { top: "Blue", bottom: "Red" };
}

// --- Moving the mallets --------------------------------------------------

// A mallet must stay in its own half, and on the table.
function keepInHalf(side, point) {
    const top = side === "top" ? RIM + MALLET_RADIUS : HEIGHT / 2 + MALLET_RADIUS;
    const bottom = side === "top" ? HEIGHT / 2 - MALLET_RADIUS : HEIGHT - RIM - MALLET_RADIUS;
    return {
        x: Math.max(RIM + MALLET_RADIUS, Math.min(WIDTH - RIM - MALLET_RADIUS, point.x)),
        y: Math.max(top, Math.min(bottom, point.y))
    };
}

// Move a mallet towards where its player wants it, but never further than
// "most" in one update: a mallet can't jump across the table.
function moveMallet(mallet, most) {
    let dx = mallet.target.x - mallet.x;
    let dy = mallet.target.y - mallet.y;
    const distance = Math.hypot(dx, dy);
    if (distance > most) {
        dx = dx / distance * most;
        dy = dy / distance * most;
    }
    mallet.vx = dx;
    mallet.vy = dy;
    mallet.x += dx;
    mallet.y += dy;
}

// --- The computer --------------------------------------------------------

// Where the computer aims its next shot: a point on your end of the table.
// Forgotten after each hit, so every shot is picked again.
let aim = null;
// After a hit the computer steps aside for a moment, out of the way of a
// puck that bounces back off a rail.
let backOff = 0;
let aside = null;

// Pick a shot: straight at the side of your goal away from your mallet,
// or off one of the side rails. A bank shot aims at the goal seen in the
// rail as in a mirror: the puck bounces off the rail on its way there.
function pickAim() {
    const away = mallets.bottom.x < WIDTH / 2 ? 1 : -1;
    const goalX = WIDTH / 2 + away * GOAL_WIDTH / 4;
    const left = RIM + PUCK_RADIUS;
    const right = WIDTH - RIM - PUCK_RADIUS;
    const shots = [goalX, 2 * left - goalX, 2 * right - goalX];
    const miss = LEVELS[modeSelect.value].miss;
    return { x: shots[Math.floor(Math.random() * shots.length)] + (Math.random() * 2 - 1) * miss, y: HEIGHT };
}

// Where a puck coming at the computer's goal will be when it gets near:
// follow its line, folding it back at the side rails where it bounces.
function guardPoint() {
    const y = RIM + 60;
    let x = WIDTH / 2;
    if (puck.vy < 0) {
        x = puck.x + puck.vx * (y - puck.y) / puck.vy;
        const left = RIM + PUCK_RADIUS;
        const span = WIDTH - 2 * left;
        let fold = ((x - left) % (2 * span) + 2 * span) % (2 * span);
        x = left + (fold > span ? 2 * span - fold : fold);
    }
    // Stay in front of the goal, between the puck and the middle of it.
    x = Math.max(GOAL_LEFT - 10, Math.min(GOAL_RIGHT + 10, x));
    return { x: x, y: y };
}

// Where the computer wants its mallet. With the puck on its side, it gets
// behind the puck, on the side away from where it aims, and strikes through
// it. With the puck on your side, or racing at its goal, it guards its
// goal, in the way of the puck.
function computerTarget() {
    const m = mallets.top;
    if (backOff > 0) {
        return aside;
    }
    if (puck.y > HEIGHT / 2 + 20) {
        aim = null;
        return puck.vy < -2 ? guardPoint() : { x: WIDTH / 2 + (puck.x - WIDTH / 2) * 0.6, y: RIM + 70 };
    }
    // A fast puck coming at its goal: block it, don't chase it.
    if (puck.vy < -6 && puck.y > m.y + 60) {
        return guardPoint();
    }
    // Right at its own end, the mallet can't get behind the puck.
    if (puck.y < RIM + MALLET_RADIUS + 8) {
        const close = Math.hypot(puck.x - m.x, puck.y - m.y) < MALLET_RADIUS + PUCK_RADIUS + 14;
        // In front of the goal: sweep it out sideways, from the post side.
        if (puck.x > GOAL_LEFT - PUCK_RADIUS && puck.x < GOAL_RIGHT + PUCK_RADIUS) {
            const post = puck.x < WIDTH / 2 ? -1 : 1;
            return close ? { x: puck.x - post * 30, y: puck.y + 20 } : { x: puck.x + post * 48, y: RIM + MALLET_RADIUS };
        }
        // Against the rail: hit it into the rail from below, to bounce it
        // back out, and then step aside.
        return { x: puck.x, y: close ? puck.y - 30 : puck.y + MALLET_RADIUS + PUCK_RADIUS + 6 };
    }
    // The puck got past it, between it and its goal: go round it.
    if (puck.y < m.y - 4) {
        return { x: puck.x + (puck.x < WIDTH / 2 ? 50 : -50), y: puck.y - MALLET_RADIUS - PUCK_RADIUS - 6 };
    }
    if (aim === null) {
        aim = pickAim();
    }
    // The way from the puck to the aim, as an arrow of length 1.
    const gx = aim.x - puck.x;
    const gy = aim.y - puck.y;
    const length = Math.hypot(gx, gy);
    // Close enough: strike through the puck. Otherwise: get behind it.
    const close = Math.hypot(puck.x - m.x, puck.y - m.y) < MALLET_RADIUS + PUCK_RADIUS + 14;
    const reach = close ? -30 : MALLET_RADIUS + PUCK_RADIUS - 4;
    return { x: puck.x - gx / length * reach, y: puck.y - gy / length * reach };
}

// --- The puck ------------------------------------------------------------

// The puck hits a round thing that may be moving: a mallet, or a goal post
// (a mallet that never moves, with no size). The puck takes the moving
// thing's speed into account, so a fast mallet sends it off fast.
function hitRound(x, y, radius, vx, vy) {
    const dx = puck.x - x;
    const dy = puck.y - y;
    const distance = Math.hypot(dx, dy);
    const touch = radius + PUCK_RADIUS;
    if (distance >= touch || distance === 0) {
        return false;
    }
    const nx = dx / distance;
    const ny = dy / distance;
    puck.x = x + nx * touch;
    puck.y = y + ny * touch;
    // How fast the puck moves towards the thing, seen from the thing.
    const closing = (puck.vx - vx) * nx + (puck.vy - vy) * ny;
    if (closing < 0) {
        puck.vx -= (1 + BOUNCE) * closing * nx;
        puck.vy -= (1 + BOUNCE) * closing * ny;
        return -closing;
    }
    return false;
}

// The rails: the puck stays on the table, and bounces off a rail it moves
// into. Except at the goals, where the end rails have an opening.
function rails() {
    const left = RIM + PUCK_RADIUS;
    const right = WIDTH - RIM - PUCK_RADIUS;
    const top = RIM + PUCK_RADIUS;
    const bottom = HEIGHT - RIM - PUCK_RADIUS;
    if ((puck.x < left && puck.vx < 0) || (puck.x > right && puck.vx > 0)) {
        puck.vx = -puck.vx * BOUNCE;
        knock(Math.abs(puck.vx));
    }
    puck.x = Math.max(left, Math.min(right, puck.x));
    if (puck.x > GOAL_LEFT && puck.x < GOAL_RIGHT) {
        return;
    }
    if ((puck.y < top && puck.vy < 0) || (puck.y > bottom && puck.vy > 0)) {
        puck.vy = -puck.vy * BOUNCE;
        knock(Math.abs(puck.vy));
    }
    puck.y = Math.max(top, Math.min(bottom, puck.y));
}

// One small step of the puck: move, rails, goal posts, mallets.
function movePuck(fraction, malletsNow) {
    puck.x += puck.vx * fraction;
    puck.y += puck.vy * fraction;
    rails();
    // The goal posts: the corners of the goals.
    [[GOAL_LEFT, RIM], [GOAL_RIGHT, RIM], [GOAL_LEFT, HEIGHT - RIM], [GOAL_RIGHT, HEIGHT - RIM]].forEach(function ([x, y]) {
        const hit = hitRound(x, y, 0, 0, 0);
        if (hit) {
            knock(hit);
        }
    });
    ["top", "bottom"].forEach(function (side) {
        const m = malletsNow[side];
        const hit = hitRound(m.x, m.y, MALLET_RADIUS, m.vx, m.vy);
        if (hit) {
            clack(hit);
            if (side === "top") {
                aim = null;
                backOff = 15;
                aside = { x: m.x + (puck.x > m.x ? -60 : 60), y: m.y - 20 };
            }
        }
    });
    // A mallet may have pushed the puck into a rail: back onto the table.
    rails();
    // No faster than the fastest a puck may go.
    const speed = Math.hypot(puck.vx, puck.vy);
    if (speed > MAX_PUCK_SPEED) {
        puck.vx *= MAX_PUCK_SPEED / speed;
        puck.vy *= MAX_PUCK_SPEED / speed;
    }
}

// --- The game ------------------------------------------------------------

function update() {
    steps++;
    if (phase === "goal") {
        if (--pause <= 0) {
            phase = "playing";
            statusText.textContent = "";
        }
        return;
    }
    if (phase !== "playing") {
        return;
    }

    if (backOff > 0) {
        backOff--;
    }
    if (computerPlays() && (backOff > 0 || steps % LEVELS[modeSelect.value].think === 0)) {
        mallets.top.target = keepInHalf("top", computerTarget());
    }
    // Where the mallets were, then move them.
    const before = {
        top: { x: mallets.top.x, y: mallets.top.y },
        bottom: { x: mallets.bottom.x, y: mallets.bottom.y }
    };
    moveMallet(mallets.top, computerPlays() ? LEVELS[modeSelect.value].speed : MALLET_SPEED);
    moveMallet(mallets.bottom, MALLET_SPEED);

    // The puck moves in small steps, and the mallets are put part of the
    // way along their move at each one, so a fast mallet can't jump over
    // the puck without hitting it.
    for (let s = 1; s <= SUBSTEPS; s++) {
        const t = s / SUBSTEPS;
        const now = {};
        ["top", "bottom"].forEach(function (side) {
            const m = mallets[side];
            now[side] = { x: before[side].x + (m.x - before[side].x) * t, y: before[side].y + (m.y - before[side].y) * t, vx: m.vx, vy: m.vy };
        });
        movePuck(1 / SUBSTEPS, now);
    }
    // A puck trapped against a rail stops a mallet: the mallet can't go
    // into it.
    ["top", "bottom"].forEach(function (side) {
        const m = mallets[side];
        const dx = m.x - puck.x;
        const dy = m.y - puck.y;
        const distance = Math.hypot(dx, dy);
        const touch = MALLET_RADIUS + PUCK_RADIUS;
        if (distance < touch && distance > 0) {
            const out = keepInHalf(side, { x: puck.x + dx / distance * touch, y: puck.y + dy / distance * touch });
            m.x = out.x;
            m.y = out.y;
        }
    });
    puck.vx *= FRICTION;
    puck.vy *= FRICTION;
    trail.push({ x: puck.x, y: puck.y });
    if (trail.length > 6) {
        trail.shift();
    }

    // In a goal?
    if (puck.y < -PUCK_RADIUS) {
        goal("bottom");
    } else if (puck.y > HEIGHT + PUCK_RADIUS) {
        goal("top");
    }
}

function goal(scorer) {
    score[scorer]++;
    showScore();
    buzz();
    const who = names()[scorer];
    if (score[scorer] === WIN) {
        phase = "over";
        statusText.textContent = who === "You" ? "You win, " + score.bottom + " to " + score.top + "! 🎉" :
            who + " wins, " + Math.max(score.top, score.bottom) + " to " + Math.min(score.top, score.bottom) + ".";
        return;
    }
    phase = "goal";
    pause = GOAL_PAUSE;
    statusText.textContent = who === "You" ? "Goal! You scored." : "Goal for " + who.toLowerCase() + "!";
    // The puck goes to the player who let the goal in.
    serve(scorer === "top" ? "bottom" : "top");
}

// Put the puck still on one side. Against the computer, the mallets go
// back home too; two friends keep holding theirs.
function serve(side) {
    puck = { x: WIDTH / 2, y: side === "bottom" ? HEIGHT / 2 + 110 : HEIGHT / 2 - 110, vx: 0, vy: 0 };
    trail = [];
    aim = null;
    backOff = 0;
    if (computerPlays()) {
        mallets.top.x = WIDTH / 2;
        mallets.top.y = 90;
        mallets.top.target = { x: WIDTH / 2, y: 90 };
        mallets.bottom.x = WIDTH / 2;
        mallets.bottom.y = HEIGHT - 90;
    }
}

function showScore() {
    document.getElementById("score-top").textContent = score.top;
    document.getElementById("score-bottom").textContent = score.bottom;
    document.getElementById("name-top").textContent = names().top;
    document.getElementById("name-bottom").textContent = names().bottom;
}

function newGame() {
    score = { top: 0, bottom: 0 };
    phase = "playing";
    fingers = {};
    serve(Math.random() < 0.5 ? "top" : "bottom");
    ["top", "bottom"].forEach(function (side) {
        const home = { x: WIDTH / 2, y: side === "top" ? 90 : HEIGHT - 90 };
        mallets[side].x = home.x;
        mallets[side].y = home.y;
        mallets[side].target = home;
    });
    statusText.textContent = computerPlays() ? "Move the mouse or your finger to play. First to 7!" :
        "Red plays the bottom half, blue the top half. First to 7!";
    showScore();
}

// --- Sound ---------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

function tone(type, from, to, seconds, loudness) {
    if (!audio || loudness < 0.01) {
        return;
    }
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(from, now);
    osc.frequency.exponentialRampToValueAtTime(to, now + seconds);
    volume.gain.setValueAtTime(Math.min(0.35, loudness), now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(now);
    osc.stop(now + seconds);
}

// The clack of a mallet on the puck, and the knock of the puck on a rail:
// both louder for a harder hit.
function clack(speed) {
    tone("triangle", 1400, 900, 0.05, speed * 0.03);
}

function knock(speed) {
    tone("sine", 300, 160, 0.08, speed * 0.025);
}

// The goal horn.
function buzz() {
    tone("sawtooth", 220, 200, 0.5, 0.15);
}

// --- Drawing -------------------------------------------------------------

function drawTable() {
    // The rail: dark, with a glowing inner edge.
    ctx.fillStyle = "#1d2333";
    ctx.beginPath();
    ctx.roundRect(0, 0, WIDTH, HEIGHT, 24);
    ctx.fill();
    // The playing surface: cool white, with rows of tiny air holes.
    const ice = ctx.createLinearGradient(0, 0, 0, HEIGHT);
    ice.addColorStop(0, "#eaf4ff");
    ice.addColorStop(0.5, "#f7fbff");
    ice.addColorStop(1, "#eaf4ff");
    ctx.fillStyle = ice;
    ctx.beginPath();
    ctx.roundRect(RIM, RIM, WIDTH - RIM * 2, HEIGHT - RIM * 2, 16);
    ctx.fill();
    ctx.fillStyle = "rgba(30, 50, 90, 0.12)";
    for (let y = RIM + 12; y < HEIGHT - RIM; y += 18) {
        for (let x = RIM + 12 + (y % 36 === 0 ? 9 : 0); x < WIDTH - RIM; x += 18) {
            ctx.fillRect(x, y, 1.5, 1.5);
        }
    }

    // The markings: a red center line and circle, and a crease in front of
    // each goal, in the color of the player who guards it.
    ctx.lineWidth = 4;
    ctx.strokeStyle = "rgba(255, 61, 85, 0.7)";
    ctx.beginPath();
    ctx.moveTo(RIM, HEIGHT / 2);
    ctx.lineTo(WIDTH - RIM, HEIGHT / 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(WIDTH / 2, HEIGHT / 2, 60, 0, Math.PI * 2);
    ctx.stroke();
    ctx.lineWidth = 3;
    ctx.strokeStyle = "rgba(61, 139, 255, 0.6)";
    ctx.beginPath();
    ctx.arc(WIDTH / 2, RIM, 90, 0, Math.PI);
    ctx.stroke();
    ctx.strokeStyle = "rgba(255, 61, 85, 0.6)";
    ctx.beginPath();
    ctx.arc(WIDTH / 2, HEIGHT - RIM, 90, Math.PI, Math.PI * 2);
    ctx.stroke();

    // The goals: dark slots in the rail, glowing in the player's color.
    [[0, "#3d8bff"], [HEIGHT - RIM - 2, "#ff3d55"]].forEach(function ([y, color]) {
        ctx.save();
        ctx.shadowColor = color;
        ctx.shadowBlur = 14;
        ctx.fillStyle = "#05070d";
        ctx.fillRect(GOAL_LEFT, y, GOAL_WIDTH, RIM + 2);
        ctx.restore();
        ctx.fillStyle = color;
        ctx.fillRect(GOAL_LEFT - 6, y + (y === 0 ? RIM - 3 : 0), 6, 3);
        ctx.fillRect(GOAL_RIGHT, y + (y === 0 ? RIM - 3 : 0), 6, 3);
    });
}

// A mallet: a colored disc with a raised ring, and a round handle on top.
function drawMallet(m, color, dark) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.2)";
    ctx.beginPath();
    ctx.arc(m.x + 4, m.y + 6, MALLET_RADIUS, 0, Math.PI * 2);
    ctx.fill();
    const disc = ctx.createRadialGradient(m.x - 8, m.y - 10, 4, m.x, m.y, MALLET_RADIUS);
    disc.addColorStop(0, color);
    disc.addColorStop(1, dark);
    ctx.fillStyle = disc;
    ctx.beginPath();
    ctx.arc(m.x, m.y, MALLET_RADIUS, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(255, 255, 255, 0.35)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(m.x, m.y, MALLET_RADIUS - 7, 0, Math.PI * 2);
    ctx.stroke();
    const knob = ctx.createRadialGradient(m.x - 4, m.y - 5, 1, m.x, m.y, 13);
    knob.addColorStop(0, "#ffffff");
    knob.addColorStop(0.3, color);
    knob.addColorStop(1, dark);
    ctx.fillStyle = knob;
    ctx.beginPath();
    ctx.arc(m.x, m.y, 12, 0, Math.PI * 2);
    ctx.fill();
}

// The puck: black, with a bright rim. A fast puck leaves a short streak.
function drawPuck() {
    const speed = Math.hypot(puck.vx, puck.vy);
    if (speed > 8) {
        trail.forEach(function (p, i) {
            ctx.fillStyle = "rgba(255, 210, 60, " + (i / trail.length) * 0.25 + ")";
            ctx.beginPath();
            ctx.arc(p.x, p.y, PUCK_RADIUS * (0.5 + i / trail.length / 2), 0, Math.PI * 2);
            ctx.fill();
        });
    }
    ctx.fillStyle = "rgba(0, 0, 0, 0.2)";
    ctx.beginPath();
    ctx.arc(puck.x + 3, puck.y + 4, PUCK_RADIUS, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#1d2333";
    ctx.beginPath();
    ctx.arc(puck.x, puck.y, PUCK_RADIUS, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#ffd23f";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(puck.x, puck.y, PUCK_RADIUS - 2, 0, Math.PI * 2);
    ctx.stroke();
}

function draw() {
    drawTable();
    drawPuck();
    drawMallet(mallets.top, "#6aa8ff", "#1f4fb0");
    drawMallet(mallets.bottom, "#ff7a8a", "#b01f35");
    if (phase === "goal" && pause > GOAL_PAUSE - 45) {
        ctx.fillStyle = "#ffd23f";
        ctx.strokeStyle = "#1d2333";
        ctx.lineWidth = 6;
        ctx.font = "bold 64px Arial";
        ctx.textAlign = "center";
        ctx.strokeText("GOAL!", WIDTH / 2, HEIGHT / 2 + 22);
        ctx.fillText("GOAL!", WIDTH / 2, HEIGHT / 2 + 22);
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

// --- The mouse and fingers -----------------------------------------------

function tablePosition(event) {
    const box = canvas.getBoundingClientRect();
    return { x: (event.clientX - box.left) * WIDTH / box.width, y: (event.clientY - box.top) * HEIGHT / box.height };
}

// Which mallet a finger moves: the one in the half it first touched. The
// computer's mallet can't be moved by a finger.
function malletFor(event) {
    if (event.pointerType === "mouse" && computerPlays()) {
        return "bottom";
    }
    if (fingers[event.pointerId] === undefined) {
        const p = tablePosition(event);
        const side = p.y < HEIGHT / 2 ? "top" : "bottom";
        fingers[event.pointerId] = side === "top" && computerPlays() ? null : side;
    }
    return fingers[event.pointerId];
}

canvas.addEventListener("pointerdown", function (event) {
    startAudio();
    delete fingers[event.pointerId];
    canvas.setPointerCapture(event.pointerId);
    moveTo(event);
});

// The mouse moves the mallet without pressing a button; a finger, while
// it touches the table.
canvas.addEventListener("pointermove", moveTo);

function moveTo(event) {
    if (event.pointerType !== "mouse" && event.buttons === 0 && event.type === "pointermove") {
        return;
    }
    const side = malletFor(event);
    if (side) {
        mallets[side].target = keepInHalf(side, tablePosition(event));
    }
}

["pointerup", "pointercancel"].forEach(function (name) {
    canvas.addEventListener(name, function (event) {
        delete fingers[event.pointerId];
    });
});

restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// --- Start ---------------------------------------------------------------

newGame();
draw();
requestAnimationFrame(gameLoop);
