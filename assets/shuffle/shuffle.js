/*
 * Shuffle: table shuffleboard. Slide your weights to the far end of a long
 * table, as far as you dare: a weight that falls off scores nothing. Only
 * the player with the weight furthest up scores, for each of their weights
 * further than all of the other player's.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;      // one update, in ms
const SUBSTEPS = 2;
const RADIUS = 14;
const DECEL = 0.045;         // speed lost every update: the weights slide on sand
const BOUNCE = 0.9;          // speed kept when two weights hit
const MAX_SPEED = 9;         // pixels an update, at full power
const PULL = 130;            // pixels to pull back for full power
const WEIGHTS = 4;           // for each player, every round
const WIN = 15;
const COMPUTER_PAUSE = 900;  // ms the computer shows its aim

// How the computer plays: how many shots it tries in its head, and how far
// its real shot is off, in power and in direction.
const LEVELS = {
    easy: { tries: 12, power: 0.12, angle: 0.03 },
    medium: { tries: 40, power: 0.05, angle: 0.012 },
    hard: { tries: 120, power: 0.015, angle: 0.004 }
};

// --- The table on the canvas ---------------------------------------------

const canvas = document.getElementById("table");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const LEFT = 50;             // the table's edges: past them are the gutters
const RIGHT = 250;
const GUTTER = 20;
const END_Y = 44;            // the far end: past it, a weight falls off
const LINE_3 = 104;          // the lines of the scoring zones
const LINE_2 = 174;
const LINE_1 = 254;
const FOUL_Y = 430;          // a weight must get past this line, or it is out
const START_Y = 640;         // where a weight waits to be thrown

const statusText = document.getElementById("status");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let weights = [];        // { side: "red" or "blue", x, y, vx, vy, out }
let turn = "red";
let hammer = "blue";     // who throws last in the round: an advantage
let thrown = { red: 0, blue: 0 };
let score = { red: 0, blue: 0 };
let phase = "aim";       // "aim", "sliding", "pause", "over"
let startX = (LEFT + RIGHT) / 2;
let drag = null;         // "aim" or "place", while the pointer is down
let pullX = 0;           // how far back the weight is pulled
let pullY = 0;
let game = 0;            // goes up with every new game, to stop old timers
let audio = null;

function other(side) {
    return side === "red" ? "blue" : "red";
}

function isComputer(side) {
    return side === "blue" && modeSelect.value !== "pvp";
}

function names() {
    return modeSelect.value === "pvp" ? { red: "Red", blue: "Blue" } : { red: "You", blue: "The computer" };
}

function inPlay(list) {
    return list.filter(function (w) { return !w.out; });
}

// --- Moving ----------------------------------------------------------------

// Two weights hit: they are the same weight, so they swap their speeds
// along the line between them, losing a little.
function collide(a, b, events) {
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const distance = Math.hypot(dx, dy);
    if (distance === 0 || distance >= 2 * RADIUS) {
        return;
    }
    const nx = dx / distance;
    const ny = dy / distance;
    const overlap = 2 * RADIUS - distance;
    a.x -= nx * overlap / 2;
    a.y -= ny * overlap / 2;
    b.x += nx * overlap / 2;
    b.y += ny * overlap / 2;
    const closing = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
    if (closing <= 0) {
        return;
    }
    const push = (1 + BOUNCE) * closing / 2;
    a.vx -= push * nx;
    a.vy -= push * ny;
    b.vx += push * nx;
    b.vy += push * ny;
    if (events) {
        events.hit = Math.max(events.hit, closing);
    }
}

// One update. A weight on sand slows down by the same amount every update,
// whatever its speed, so it stops after a distance that grows with the
// square of its speed.
function physicsStep(list, events) {
    for (let s = 0; s < SUBSTEPS; s++) {
        const live = inPlay(list);
        live.forEach(function (w) {
            w.x += w.vx / SUBSTEPS;
            w.y += w.vy / SUBSTEPS;
            if (w.x < LEFT || w.x > RIGHT || w.y < END_Y) {
                w.out = true;   // into a gutter, or off the end
                if (events) {
                    events.fell = true;
                }
            }
        });
        for (let i = 0; i < live.length; i++) {
            for (let j = i + 1; j < live.length; j++) {
                collide(live[i], live[j], events);
            }
        }
    }
    inPlay(list).forEach(function (w) {
        const speed = Math.hypot(w.vx, w.vy);
        const slower = Math.max(0, speed - DECEL);
        w.vx = speed > 0 ? w.vx * slower / speed : 0;
        w.vy = speed > 0 ? w.vy * slower / speed : 0;
    });
}

function stopped(list) {
    return inPlay(list).every(function (w) { return w.vx === 0 && w.vy === 0; });
}

// After a shot: weights that didn't get past the foul line are out.
function clearShort(list) {
    list.forEach(function (w) {
        if (w.y > FOUL_Y) {
            w.out = true;
        }
    });
}

// The speed that makes a weight stop after a distance: v² = 2 × slowing × distance.
function speedFor(distance) {
    return Math.sqrt(2 * DECEL * Math.max(0, distance));
}

// --- Scoring ---------------------------------------------------------------

// What a weight is worth: 4 hanging over the end, otherwise the zone it is
// completely inside.
function value(w) {
    if (w.y - RADIUS < END_Y) {
        return 4;
    }
    const back = w.y + RADIUS;
    return back <= LINE_3 ? 3 : back <= LINE_2 ? 2 : back <= LINE_1 ? 1 : 0;
}

// Who scores, and how much: the side with the weight furthest up, for each
// of its weights further than all of the other side's.
function roundScore(list) {
    const live = inPlay(list);
    if (live.length === 0) {
        return { side: null, points: 0 };
    }
    const leader = live.reduce(function (a, b) { return b.y < a.y ? b : a; }).side;
    const theirBest = Math.min.apply(null, live.filter(function (w) { return w.side !== leader; }).map(function (w) { return w.y; }).concat([Infinity]));
    const points = live.filter(function (w) { return w.side === leader && w.y < theirBest; })
        .reduce(function (sum, w) { return sum + value(w); }, 0);
    return { side: points > 0 ? leader : null, points: points };
}

// --- The computer ----------------------------------------------------------

// How good the table is for the side: what it would score now, and a little
// for every weight it has in a scoring zone.
function evaluate(list, side) {
    const result = roundScore(list);
    let v = result.side === side ? result.points : result.side ? -result.points : 0;
    inPlay(list).forEach(function (w) {
        v += (w.side === side ? 0.15 : -0.15) * value(w);
    });
    return v;
}

// Play a shot out on a copy of the table.
function tryShot(list, side, x, angle, speed) {
    const test = list.map(function (w) { return { ...w }; });
    test.push({ side: side, x: x, y: START_Y, vx: Math.sin(angle) * speed, vy: -Math.cos(angle) * speed, out: false });
    for (let n = 0; n < 1500 && !stopped(test); n++) {
        physicsStep(test, null);
    }
    clearShort(test);
    return evaluate(test, side);
}

// The computer tries shots in its head: half slide to a spot in the zones,
// half go for one of the other player's weights. It keeps the best, and
// then its real shot is a little off.
function computerShot(side) {
    const level = LEVELS[modeSelect.value] || LEVELS.medium;
    const targets = inPlay(weights).filter(function (w) { return w.side !== side; });
    let best = null;
    for (let t = 0; t < level.tries; t++) {
        const x = LEFT + RADIUS + Math.random() * (RIGHT - LEFT - 2 * RADIUS);
        let tx, ty, extra;
        if (targets.length > 0 && Math.random() < 0.5) {
            const target = targets[Math.floor(Math.random() * targets.length)];
            tx = target.x + (Math.random() * 2 - 1) * RADIUS;
            ty = target.y;
            extra = 1 + Math.random() * 0.6;   // hit it hard enough to move it
        } else {
            tx = LEFT + RADIUS + Math.random() * (RIGHT - LEFT - 2 * RADIUS);
            ty = END_Y + Math.random() * (LINE_2 - END_Y);
            extra = 1;
        }
        const angle = Math.atan2(tx - x, START_Y - ty);
        const speed = Math.min(MAX_SPEED, speedFor(Math.hypot(tx - x, START_Y - ty)) * extra);
        const v = tryShot(weights, side, x, angle, speed) + Math.random() * 0.01;
        if (!best || v > best.v) {
            best = { x, angle, speed, v };
        }
    }
    const wobble = function () { return Math.random() * 2 - 1; };
    return {
        x: best.x,
        angle: best.angle + wobble() * level.angle,
        speed: Math.min(MAX_SPEED, best.speed * (1 + wobble() * level.power))
    };
}

// --- The game --------------------------------------------------------------

function newGame() {
    game++;
    score = { red: 0, blue: 0 };
    hammer = "blue";   // the computer throws last in the first round
    showScore();
    newRound();
}

function newRound() {
    weights = [];
    thrown = { red: 0, blue: 0 };
    turn = other(hammer);
    nextThrow();
}

// A new weight waits at the bottom for the player whose turn it is.
function nextThrow() {
    phase = "aim";
    startX = (LEFT + RIGHT) / 2;
    pullX = 0;
    pullY = 0;
    const n = names()[turn];
    const left = WEIGHTS - thrown[turn];
    statusText.textContent = (n === "You" ? "Your" : n + "'s") + " throw: " + left + (left === 1 ? " weight" : " weights") + " left." +
        (isComputer(turn) ? "" : " Pull back from the weight, and let go.");
    if (isComputer(turn)) {
        const shot = computerShot(turn);
        startX = shot.x;
        // Show the pull for a moment before the shot.
        const pull = shot.speed / MAX_SPEED * PULL;
        pullX = -Math.sin(shot.angle) * pull;
        pullY = Math.cos(shot.angle) * pull;
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game && phase === "aim") {
                throwWeight(shot.x, shot.angle, shot.speed);
            }
        }, COMPUTER_PAUSE);
    }
}

function throwWeight(x, angle, speed) {
    startAudio();
    weights.push({ side: turn, x: x, y: START_Y, vx: Math.sin(angle) * speed, vy: -Math.cos(angle) * speed, out: false });
    thrown[turn]++;
    pullX = 0;
    pullY = 0;
    phase = "sliding";
    slide();
}

// Everything has stopped: the next throw, or the end of the round.
function afterShot() {
    clearShort(weights);
    if (thrown.red === WEIGHTS && thrown.blue === WEIGHTS) {
        endRound();
        return;
    }
    turn = thrown[other(turn)] < WEIGHTS ? other(turn) : turn;
    nextThrow();
}

function endRound() {
    const result = roundScore(weights);
    const n = names();
    let text;
    if (result.side) {
        score[result.side] += result.points;
        text = (n[result.side] === "You" ? "You score " : n[result.side] + " scores ") + result.points + ".";
        // The player who scored throws first next round: the other gets the hammer.
        hammer = other(result.side);
        cheer(result.side);
    } else {
        text = "Nobody scores.";
    }
    showScore();
    phase = "pause";
    const winner = ["red", "blue"].find(function (s) { return score[s] >= WIN && score[s] > score[other(s)]; });
    if (winner) {
        phase = "over";
        statusText.textContent = text + " " + (n[winner] === "You" ? "You win, " : n[winner] + " wins, ") +
            score[winner] + " to " + score[other(winner)] + "!" + (n[winner] === "You" ? " 🎉" : "");
        return;
    }
    statusText.textContent = text + " Next round…";
    const thisGame = game;
    setTimeout(function () {
        if (thisGame === game) {
            newRound();
        }
    }, 2200);
}

function showScore() {
    document.getElementById("score-red").textContent = score.red;
    document.getElementById("score-blue").textContent = score.blue;
    document.getElementById("name-red").textContent = names().red;
    document.getElementById("name-blue").textContent = modeSelect.value === "pvp" ? "Blue" : "Computer";
}

// --- Sound -----------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

function tone(type, from, to, seconds, loudness, delay = 0) {
    if (!audio || loudness < 0.005) {
        return;
    }
    const start = audio.currentTime + delay;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(from, start);
    osc.frequency.exponentialRampToValueAtTime(to, start + seconds);
    volume.gain.setValueAtTime(loudness, start);
    volume.gain.exponentialRampToValueAtTime(0.001, start + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(start);
    osc.stop(start + seconds);
}

// The ring of two steel weights.
function clink(strength) {
    tone("sine", 2400, 1800, 0.12, Math.min(0.25, strength * 0.06));
    tone("sine", 3300, 2600, 0.08, Math.min(0.12, strength * 0.03));
}

function thud() {
    tone("sine", 160, 60, 0.25, 0.25);
}

function cheer(side) {
    const notes = side === "red" || modeSelect.value === "pvp" ? [523, 659, 784] : [392, 330, 262];
    notes.forEach(function (f, k) {
        tone("triangle", f, f, 0.18, 0.12, k * 0.09);
    });
}

// --- Drawing ---------------------------------------------------------------

function drawTable() {
    // The frame, the gutters, and the dark drop past the end.
    ctx.fillStyle = "#4a2f17";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = "#26211c";
    ctx.fillRect(LEFT - GUTTER, 0, RIGHT - LEFT + 2 * GUTTER, HEIGHT);
    ctx.fillStyle = "#0e0c0a";
    ctx.fillRect(LEFT, 0, RIGHT - LEFT, END_Y);

    // The playing surface: polished maple, with a shine down the middle.
    const wood = ctx.createLinearGradient(LEFT, 0, RIGHT, 0);
    wood.addColorStop(0, "#d9b27a");
    wood.addColorStop(0.5, "#f3d9a8");
    wood.addColorStop(1, "#d9b27a");
    ctx.fillStyle = wood;
    ctx.fillRect(LEFT, END_Y, RIGHT - LEFT, HEIGHT - END_Y);
    ctx.fillStyle = "rgba(160, 110, 50, 0.07)";
    for (let y = END_Y; y < HEIGHT; y += 9) {
        ctx.fillRect(LEFT, y, RIGHT - LEFT, 3);
    }

    // The zones, their lines and numbers.
    ctx.fillStyle = "rgba(208, 52, 58, 0.08)";
    ctx.fillRect(LEFT, END_Y, RIGHT - LEFT, LINE_3 - END_Y);
    ctx.strokeStyle = "#5a3a1e";
    ctx.lineWidth = 2;
    [LINE_3, LINE_2, LINE_1].forEach(function (y) {
        ctx.beginPath();
        ctx.moveTo(LEFT, y);
        ctx.lineTo(RIGHT, y);
        ctx.stroke();
    });
    ctx.fillStyle = "rgba(90, 58, 30, 0.35)";
    ctx.font = "bold 34px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    [[3, (END_Y + LINE_3) / 2], [2, (LINE_3 + LINE_2) / 2], [1, (LINE_2 + LINE_1) / 2]].forEach(function ([n, y]) {
        ctx.fillText(n, (LEFT + RIGHT) / 2, y);
    });
    ctx.setLineDash([6, 6]);
    ctx.beginPath();
    ctx.moveTo(LEFT, FOUL_Y);
    ctx.lineTo(RIGHT, FOUL_Y);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.textBaseline = "alphabetic";
}

// A weight from above: a steel ring with a colored cap.
function drawWeight(x, y, side) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.3)";
    ctx.beginPath();
    ctx.arc(x + 2, y + 4, RADIUS, 0, Math.PI * 2);
    ctx.fill();
    const steel = ctx.createRadialGradient(x - 5, y - 6, 2, x, y, RADIUS);
    steel.addColorStop(0, "#ffffff");
    steel.addColorStop(0.5, "#c7ccd3");
    steel.addColorStop(1, "#7d838c");
    ctx.fillStyle = steel;
    ctx.beginPath();
    ctx.arc(x, y, RADIUS, 0, Math.PI * 2);
    ctx.fill();
    const cap = ctx.createRadialGradient(x - 3, y - 4, 1, x, y, RADIUS - 4);
    cap.addColorStop(0, side === "red" ? "#ff8a8f" : "#8ab4ff");
    cap.addColorStop(1, side === "red" ? "#b3202a" : "#1d4fa8");
    ctx.fillStyle = cap;
    ctx.beginPath();
    ctx.arc(x, y, RADIUS - 4, 0, Math.PI * 2);
    ctx.fill();
}

// The weights not thrown yet, small, in the corners.
function drawWaiting() {
    ["red", "blue"].forEach(function (side) {
        const left = WEIGHTS - thrown[side] - (phase === "aim" && turn === side ? 1 : 0);
        for (let k = 0; k < left; k++) {
            const x = side === "red" ? LEFT - GUTTER / 2 : RIGHT + GUTTER / 2;
            const y = HEIGHT - 20 - k * 22;
            ctx.fillStyle = side === "red" ? "#d0343a" : "#2563c9";
            ctx.beginPath();
            ctx.arc(x, y, 8, 0, Math.PI * 2);
            ctx.fill();
        }
    });
}

// The aim: a line the way the weight will go, and a power bar.
function drawAim() {
    const pull = Math.hypot(pullX, pullY);
    if (phase !== "aim" || pull < 5) {
        return;
    }
    const power = Math.min(1, pull / PULL);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.85)";
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 7]);
    ctx.beginPath();
    ctx.moveTo(startX, START_Y);
    ctx.lineTo(startX - pullX / pull * 300, START_Y - pullY / pull * 300);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
    ctx.fillRect(RIGHT - 16, START_Y - 100, 8, 100);
    ctx.fillStyle = power > 0.85 ? "#ff5a4a" : "#ffd23f";
    ctx.fillRect(RIGHT - 16, START_Y - 100 * power, 8, 100 * power);
}

function draw() {
    drawTable();
    inPlay(weights).forEach(function (w) {
        drawWeight(w.x, w.y, w.side);
    });
    if (phase === "aim") {
        drawWeight(startX + Math.min(1, Math.hypot(pullX, pullY) / PULL) * pullX * 0.2,
            START_Y + Math.min(1, Math.hypot(pullX, pullY) / PULL) * pullY * 0.2, turn);
    }
    drawWaiting();
    drawAim();
}

// --- The loop --------------------------------------------------------------

let lastTime = performance.now();
let leftover = 0;

function slide() {
    // Only starts the clock: the loop below does the moving.
    leftover = 0;
    lastTime = performance.now();
}

function update() {
    if (phase !== "sliding") {
        return;
    }
    const events = { hit: 0, fell: false };
    physicsStep(weights, events);
    if (events.hit > 0.2) {
        clink(events.hit);
    }
    if (events.fell) {
        thud();
    }
    if (stopped(weights)) {
        afterShot();
    }
}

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

// --- Pulling back ------------------------------------------------------------

function tablePosition(event) {
    const box = canvas.getBoundingClientRect();
    return { x: (event.clientX - box.left) * WIDTH / box.width, y: (event.clientY - box.top) * HEIGHT / box.height };
}

function yourThrow() {
    return phase === "aim" && !isComputer(turn);
}

canvas.addEventListener("pointerdown", function (event) {
    startAudio();
    if (!yourThrow()) {
        return;
    }
    const p = tablePosition(event);
    canvas.setPointerCapture(event.pointerId);
    if (Math.hypot(p.x - startX, p.y - START_Y) < RADIUS * 2.5) {
        drag = "aim";
    } else if (p.y > FOUL_Y + 60) {
        drag = "place";
        startX = Math.max(LEFT + RADIUS, Math.min(RIGHT - RADIUS, p.x));
    }
});

canvas.addEventListener("pointermove", function (event) {
    const p = tablePosition(event);
    if (drag === "aim") {
        // Pull back: down from the weight, a little to the side to aim.
        pullX = p.x - startX;
        pullY = Math.max(0, p.y - START_Y);
    } else if (drag === "place") {
        startX = Math.max(LEFT + RADIUS, Math.min(RIGHT - RADIUS, p.x));
    }
});

canvas.addEventListener("pointerup", function () {
    if (drag === "aim" && yourThrow()) {
        const pull = Math.hypot(pullX, pullY);
        if (pull > 10 && pullY > 0) {
            const speed = Math.min(1, pull / PULL) * MAX_SPEED;
            const angle = Math.atan2(-pullX, pullY);
            throwWeight(startX, angle, speed);
        } else {
            pullX = 0;
            pullY = 0;
        }
    }
    drag = null;
});

canvas.addEventListener("pointercancel", function () {
    drag = null;
    pullX = 0;
    pullY = 0;
});

restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// --- Start -----------------------------------------------------------------

newGame();
draw();
requestAnimationFrame(gameLoop);
