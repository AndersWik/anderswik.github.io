/*
 * Curling: slide your stones up the ice to the house, the rings at the far
 * end. A stone turns as it slides and curls the way it turns, and sweeping
 * in front of it makes it go further and curl less. The stones closest to
 * the middle score.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;      // one update, in ms
const SUBSTEPS = 2;
const RADIUS = 10;           // a stone
const DECEL = 0.022;         // speed lost every update on the ice
const SWEPT = 0.88;          // ...and on swept ice, that much of it
const CURL = 0.012;          // the sideways push of a turning stone
const SWEPT_CURL = 0.5;      // sweeping takes away half the curl
const BOUNCE = 0.85;         // speed kept when two stones hit
const MAX_SPEED = 7;         // pixels an update, at full power
const PULL = 130;            // pixels to pull back for full power
const STONES = 4;            // for each player, every end
const ENDS = 6;
const COMPUTER_PAUSE = 900;

// How the computer plays: how many shots it tries in its head, and how far
// its real shot is off, in power and in direction.
const LEVELS = {
    easy: { tries: 25, power: 0.05, angle: 0.02 },
    medium: { tries: 80, power: 0.02, angle: 0.008 },
    hard: { tries: 200, power: 0.006, angle: 0.0025 }
};

// --- The sheet on the canvas ---------------------------------------------

const canvas = document.getElementById("sheet");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const SIDE_LEFT = 30;        // the side boards
const SIDE_RIGHT = 270;
const CENTER_X = 150;
const TEE_Y = 140;           // the middle of the house
const HOUSE = 90;            // the rings of the house
const RINGS = [{ r: 90, color: "#2f6fd6" }, { r: 60, color: "#f4f8fb" }, { r: 30, color: "#d83a3a" }, { r: 10, color: "#f4f8fb" }];
const BACK_Y = TEE_Y - HOUSE;   // the back line: past it, a stone is out
const HOG_Y = 420;           // a stone must get past this line, or it is out
const START_Y = 660;         // where a stone is thrown from

const statusText = document.getElementById("status");
const turnButton = document.getElementById("turn");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let stones = [];         // { side: "red" or "yellow", x, y, vx, vy, spin, angle, out }
let turn = "red";
let hammer = "red";      // who throws last in the end: an advantage
let thrown = { red: 0, yellow: 0 };
let score = { red: 0, yellow: 0 };
let end = 1;
let phase = "aim";       // "aim", "sliding", "pause", "over"
let spin = 1;            // the turn for your next throw: 1 clockwise, -1 counterclockwise
let computerSpin = 1;    // the turn the computer chose, shown while it aims
let pullX = 0;
let pullY = 0;
let dragging = false;
let sweeping = false;
let sweepTime = 0;       // for drawing the brooms
let game = 0;            // goes up with every new game, to stop old timers
let audio = null;
let swish = null;

function other(side) {
    return side === "red" ? "yellow" : "red";
}

function isComputer(side) {
    return side === "yellow" && modeSelect.value !== "pvp";
}

function names() {
    return modeSelect.value === "pvp" ? { red: "Red", yellow: "Yellow" } : { red: "You", yellow: "The computer" };
}

function inPlay(list) {
    return list.filter(function (s) { return !s.out; });
}

// --- Moving ----------------------------------------------------------------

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
    // A hit stops the turning: only the thrown stone curls.
    a.spin = 0;
    b.spin = 0;
    if (events) {
        events.hit = Math.max(events.hit, closing);
    }
}

// One update. A turning stone is pushed sideways, at right angles to the
// way it goes, and more the slower it goes. Sweeping makes the ice
// smoother: the stone slows less, and curls less.
function physicsStep(list, swept, events) {
    inPlay(list).forEach(function (s) {
        const speed = Math.hypot(s.vx, s.vy);
        if (speed === 0) {
            return;
        }
        if (s.spin !== 0) {
            // Never more than half the slowing, or a slow stone would circle for ever.
            const push = s.spin * Math.min(DECEL / 2, CURL / Math.max(speed, 0.5)) * (swept ? SWEPT_CURL : 1);
            // At right angles to the way it goes: (-vy, vx) points to its
            // right on the screen, so clockwise curls right.
            const ax = -s.vy / speed * push;
            const ay = s.vx / speed * push;
            s.vx += ax;
            s.vy += ay;
            s.angle += s.spin * 0.03;
        }
    });
    for (let k = 0; k < SUBSTEPS; k++) {
        const live = inPlay(list);
        live.forEach(function (s) {
            s.x += s.vx / SUBSTEPS;
            s.y += s.vy / SUBSTEPS;
            if (s.x - RADIUS < SIDE_LEFT || s.x + RADIUS > SIDE_RIGHT || s.y + RADIUS < BACK_Y) {
                s.out = true;   // into the side boards, or past the back line
            }
        });
        for (let i = 0; i < live.length; i++) {
            for (let j = i + 1; j < live.length; j++) {
                collide(live[i], live[j], events);
            }
        }
    }
    inPlay(list).forEach(function (s) {
        const speed = Math.hypot(s.vx, s.vy);
        const slowing = s.thrown && swept ? DECEL * SWEPT : DECEL;
        const slower = Math.max(0, speed - slowing);
        s.vx = speed > 0 ? s.vx * slower / speed : 0;
        s.vy = speed > 0 ? s.vy * slower / speed : 0;
    });
}

function stopped(list) {
    return inPlay(list).every(function (s) { return s.vx === 0 && s.vy === 0; });
}

// After a throw: a stone that didn't get all the way past the hog line is out.
function clearShort(list) {
    list.forEach(function (s) {
        if (s.y - RADIUS > HOG_Y) {
            s.out = true;
        }
        s.thrown = false;
    });
}

// How hard a pull throws: the pull sets how far the stone goes, so the
// speed grows with its square root. Half the pull goes half as far.
function pullSpeed(fraction) {
    return Math.sqrt(Math.min(1, fraction)) * MAX_SPEED;
}

function speedPull(speed) {
    return Math.pow(speed / MAX_SPEED, 2);
}

// The speed that slides a stone a distance on unswept ice, without curl.
function speedFor(distance) {
    return Math.sqrt(2 * DECEL * Math.max(0, distance));
}

function newStone(side, angle, speed, turning) {
    return { side: side, x: CENTER_X, y: START_Y, vx: Math.sin(angle) * speed, vy: -Math.cos(angle) * speed,
        spin: turning, angle: 0, out: false, thrown: true };
}

// --- Scoring ---------------------------------------------------------------

function distanceToButton(s) {
    return Math.hypot(s.x - CENTER_X, s.y - TEE_Y);
}

// Who scores in the end: the side with the stone closest to the button, a
// point for each of its stones in the house closer than all of the other's.
function endScore(list) {
    const house = inPlay(list).filter(function (s) { return distanceToButton(s) - RADIUS <= HOUSE; })
        .sort(function (a, b) { return distanceToButton(a) - distanceToButton(b); });
    if (house.length === 0) {
        return { side: null, points: 0 };
    }
    const side = house[0].side;
    let points = 0;
    while (points < house.length && house[points].side === side) {
        points++;
    }
    return { side: side, points: points };
}

// --- The computer ----------------------------------------------------------

// How good the ice is for the side: what it would score now, and a little
// for each stone in the house, more the closer it is.
function evaluate(list, side) {
    const result = endScore(list);
    let v = result.side === side ? result.points * 2 : result.side ? -result.points * 2 : 0;
    inPlay(list).forEach(function (s) {
        const d = distanceToButton(s);
        if (d < HOUSE + RADIUS) {
            v += (s.side === side ? 1 : -1) * (1 - d / (HOUSE + RADIUS));
        }
    });
    return v;
}

function tryShot(list, side, angle, speed, turning) {
    const test = list.map(function (s) { return { ...s }; });
    test.push(newStone(side, angle, speed, turning));
    for (let n = 0; n < 2000 && !stopped(test); n++) {
        physicsStep(test, false, null);
    }
    clearShort(test);
    return evaluate(test, side);
}

// The computer tries throws in its head: first spread out, then small
// changes to the best ones so far. It keeps the best, and then its real
// throw is a little off.
function computerShot(side) {
    const level = LEVELS[modeSelect.value] || LEVELS.medium;
    const slowest = speedFor(START_Y - HOG_Y + 40);
    const fastest = Math.min(MAX_SPEED, speedFor(START_Y - BACK_Y) * 1.6);
    let tried = [];
    for (let t = 0; t < level.tries; t++) {
        let shot;
        if (t < level.tries * 0.6 || tried.length === 0) {
            shot = { angle: (Math.random() * 2 - 1) * 0.12, speed: slowest + Math.random() * (fastest - slowest), spin: Math.random() < 0.5 ? 1 : -1 };
        } else {
            const base = tried[Math.floor(Math.random() * Math.min(5, tried.length))];
            shot = { angle: base.angle + (Math.random() * 2 - 1) * 0.01, speed: base.speed * (1 + (Math.random() * 2 - 1) * 0.03), spin: base.spin };
        }
        shot.v = tryShot(stones, side, shot.angle, shot.speed, shot.spin);
        tried.push(shot);
        tried.sort(function (a, b) { return b.v - a.v; });
    }
    const best = tried[0];
    const wobble = function () { return Math.random() * 2 - 1; };
    return { angle: best.angle + wobble() * level.angle, speed: Math.min(MAX_SPEED, best.speed * (1 + wobble() * level.power)), spin: best.spin };
}

// --- The game --------------------------------------------------------------

function newGame() {
    game++;
    score = { red: 0, yellow: 0 };
    end = 1;
    hammer = "red";   // you throw last in the first end
    showScore();
    newEnd();
}

function newEnd() {
    stones = [];
    thrown = { red: 0, yellow: 0 };
    turn = other(hammer);
    nextThrow();
}

function nextThrow() {
    phase = "aim";
    pullX = 0;
    pullY = 0;
    sweeping = false;
    const n = names()[turn];
    const left = STONES - thrown[turn];
    statusText.textContent = "End " + end + " of " + ENDS + ". " + (n === "You" ? "Your" : n + "'s") + " stone: " + left + " left." +
        (isComputer(turn) ? "" : " Pull back to throw, and hold the ice to sweep.");
    if (isComputer(turn)) {
        const shot = computerShot(turn);
        const pull = speedPull(shot.speed) * PULL;
        pullX = -Math.sin(shot.angle) * pull;
        pullY = Math.cos(shot.angle) * pull;
        computerSpin = shot.spin;
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game && phase === "aim") {
                throwStone(shot.angle, shot.speed, shot.spin);
            }
        }, COMPUTER_PAUSE);
    }
}

function throwStone(angle, speed, turning) {
    startAudio();
    stones.push(newStone(turn, angle, speed, turning));
    thrown[turn]++;
    pullX = 0;
    pullY = 0;
    phase = "sliding";
    lastTime = performance.now();
    leftover = 0;
}

function afterThrow() {
    sweeping = false;
    stopSwish();
    clearShort(stones);
    if (thrown.red === STONES && thrown.yellow === STONES) {
        endOfEnd();
        return;
    }
    turn = thrown[other(turn)] < STONES ? other(turn) : turn;
    nextThrow();
}

function endOfEnd() {
    const result = endScore(stones);
    const n = names();
    let text;
    if (result.side) {
        score[result.side] += result.points;
        text = (n[result.side] === "You" ? "You score " : n[result.side] + " scores ") + result.points + ".";
        hammer = other(result.side);   // the other player throws last next end
        cheer(result.side);
    } else {
        text = "A blank end: nobody scores.";
    }
    showScore();
    if (end >= ENDS && score.red !== score.yellow) {
        phase = "over";
        const winner = score.red > score.yellow ? "red" : "yellow";
        statusText.textContent = text + " " + (n[winner] === "You" ? "You win, " : n[winner] + " wins, ") +
            score[winner] + " to " + score[other(winner)] + "!" + (n[winner] === "You" ? " 🎉" : "");
        return;
    }
    phase = "pause";
    statusText.textContent = text + (end >= ENDS ? " A tie: an extra end!" : " Next end…");
    end++;
    const thisGame = game;
    setTimeout(function () {
        if (thisGame === game) {
            newEnd();
        }
    }, 2400);
}

function showScore() {
    document.getElementById("score-red").textContent = score.red;
    document.getElementById("score-yellow").textContent = score.yellow;
    document.getElementById("name-red").textContent = names().red;
    document.getElementById("name-yellow").textContent = modeSelect.value === "pvp" ? "Yellow" : "Computer";
}

function showTurn() {
    turnButton.textContent = spin === 1 ? "Turn: clockwise ↻" : "Turn: counterclockwise ↺";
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

// Granite on granite: a deep knock.
function knock(strength) {
    tone("sine", 320, 120, 0.15, Math.min(0.35, strength * 0.12));
    tone("square", 900, 400, 0.03, Math.min(0.08, strength * 0.03));
}

// The swish of brooms on ice: noise, while you sweep.
function startSwish() {
    if (!audio || swish) {
        return;
    }
    const buffer = audio.createBuffer(1, audio.sampleRate, audio.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) {
        data[i] = Math.random() * 2 - 1;
    }
    const source = audio.createBufferSource();
    source.buffer = buffer;
    source.loop = true;
    const filter = audio.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = 3000;
    const volume = audio.createGain();
    volume.gain.value = 0.08;
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    swish = { source: source, volume: volume };
}

function stopSwish() {
    if (swish) {
        swish.volume.gain.setTargetAtTime(0, audio.currentTime, 0.05);
        swish.source.stop(audio.currentTime + 0.3);
        swish = null;
    }
}

function cheer(side) {
    const notes = side === "red" || modeSelect.value === "pvp" ? [523, 659, 784] : [392, 330, 262];
    notes.forEach(function (f, k) {
        tone("triangle", f, f, 0.18, 0.12, k * 0.09);
    });
}

// --- Drawing ---------------------------------------------------------------

function drawSheet() {
    // The boards, and the pebbled ice.
    ctx.fillStyle = "#2a3446";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    const ice = ctx.createLinearGradient(0, 0, 0, HEIGHT);
    ice.addColorStop(0, "#eef5fb");
    ice.addColorStop(1, "#dde9f3");
    ctx.fillStyle = ice;
    ctx.fillRect(SIDE_LEFT, 0, SIDE_RIGHT - SIDE_LEFT, HEIGHT);
    ctx.fillStyle = "rgba(120, 150, 180, 0.12)";
    for (let y = 6; y < HEIGHT; y += 13) {
        for (let x = SIDE_LEFT + 5 + (y % 26 === 6 ? 6 : 0); x < SIDE_RIGHT; x += 12) {
            ctx.fillRect(x, y, 2, 2);
        }
    }
    // The house: the rings round the button.
    RINGS.forEach(function (ring) {
        ctx.fillStyle = ring.color;
        ctx.beginPath();
        ctx.arc(CENTER_X, TEE_Y, ring.r, 0, Math.PI * 2);
        ctx.fill();
    });
    // The lines: the middle, the tee line, the back line and the hog line.
    ctx.strokeStyle = "rgba(30, 40, 60, 0.45)";
    ctx.lineWidth = 1.5;
    [[CENTER_X, 0, CENTER_X, HEIGHT], [SIDE_LEFT, TEE_Y, SIDE_RIGHT, TEE_Y], [SIDE_LEFT, BACK_Y, SIDE_RIGHT, BACK_Y]].forEach(function ([x1, y1, x2, y2]) {
        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.lineTo(x2, y2);
        ctx.stroke();
    });
    ctx.fillStyle = "#d83a3a";
    ctx.fillRect(SIDE_LEFT, HOG_Y - 2, SIDE_RIGHT - SIDE_LEFT, 4);
    // The hack, where the thrower pushes off.
    ctx.fillStyle = "#30333a";
    ctx.fillRect(CENTER_X - 14, HEIGHT - 18, 10, 8);
    ctx.fillRect(CENTER_X + 4, HEIGHT - 18, 10, 8);
}

// A stone from above: polished granite, with a handle in the player's color.
function drawStone(s) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
    ctx.beginPath();
    ctx.arc(s.x + 2, s.y + 3, RADIUS, 0, Math.PI * 2);
    ctx.fill();
    const granite = ctx.createRadialGradient(s.x - 3, s.y - 4, 1, s.x, s.y, RADIUS);
    granite.addColorStop(0, "#c9ccd2");
    granite.addColorStop(1, "#5d626b");
    ctx.fillStyle = granite;
    ctx.beginPath();
    ctx.arc(s.x, s.y, RADIUS, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = s.side === "red" ? "#d0343a" : "#f2c21b";
    ctx.beginPath();
    ctx.arc(s.x, s.y, RADIUS - 3, 0, Math.PI * 2);
    ctx.fill();
    // The handle turns with the stone.
    ctx.save();
    ctx.translate(s.x, s.y);
    ctx.rotate(s.angle);
    ctx.fillStyle = s.side === "red" ? "#7a1418" : "#8a6a00";
    ctx.beginPath();
    ctx.roundRect(-2, -6, 4, 9, 2);
    ctx.fill();
    ctx.restore();
}

// Two brooms brushing back and forth in front of the sliding stone.
function drawBrooms(s) {
    const speed = Math.hypot(s.vx, s.vy) || 1;
    const fx = s.vx / speed;
    const fy = s.vy / speed;
    [-1, 1].forEach(function (side, k) {
        const wobble = Math.sin(sweepTime * 0.6 + k * Math.PI) * 9;
        const x = s.x + fx * (22 + k * 10) - fy * wobble;
        const y = s.y + fy * (22 + k * 10) + fx * wobble;
        ctx.strokeStyle = "rgba(40, 50, 70, 0.7)";
        ctx.lineWidth = 4;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(x - fy * 8, y + fx * 8);
        ctx.lineTo(x + fy * 8, y - fx * 8);
        ctx.stroke();
    });
}

// The aim: a line the way the stone goes, an arrow for the curl, and a
// power bar with marks for the hog line, the tee and the back line.
function drawAim() {
    const pull = Math.hypot(pullX, pullY);
    if (phase !== "aim") {
        return;
    }
    const barX = SIDE_RIGHT - 16;
    const BAR = 200;
    const barTop = START_Y - BAR;
    ctx.fillStyle = "rgba(0, 0, 0, 0.3)";
    ctx.fillRect(barX, barTop, 8, BAR);
    [[HOG_Y - RADIUS, "hog"], [TEE_Y, "tee"], [BACK_Y, "back"]].forEach(function ([y, label]) {
        const p = speedPull(speedFor(START_Y - y));
        ctx.fillStyle = "#1e2a3a";
        ctx.fillRect(barX - 4, barTop + BAR - BAR * p - 1, 16, 2);
        ctx.font = "9px Arial";
        ctx.textAlign = "right";
        ctx.fillText(label, barX - 6, barTop + BAR - BAR * p + 3);
    });
    if (pull < 5) {
        return;
    }
    const power = Math.min(1, pull / PULL);
    ctx.fillStyle = "#ffb020";
    ctx.fillRect(barX, barTop + BAR - BAR * power, 8, BAR * power);
    ctx.strokeStyle = "rgba(30, 40, 60, 0.6)";
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 7]);
    ctx.beginPath();
    ctx.moveTo(CENTER_X, START_Y);
    ctx.lineTo(CENTER_X - pullX / pull * 260, START_Y - pullY / pull * 260);
    ctx.stroke();
    ctx.setLineDash([]);
    // The curl: a small curved arrow at the end of the line.
    const turning = isComputer(turn) ? computerSpin : spin;
    const ex = CENTER_X - pullX / pull * 260;
    const ey = START_Y - pullY / pull * 260;
    ctx.beginPath();
    ctx.arc(ex + turning * 14, ey, 14, turning === 1 ? Math.PI : 0, turning === 1 ? Math.PI * 1.5 : -Math.PI * 0.5, turning !== 1);
    ctx.stroke();
}

function draw() {
    drawSheet();
    inPlay(stones).forEach(drawStone);
    const moving = stones[stones.length - 1];
    if (phase === "sliding" && sweeping && moving && !moving.out) {
        drawBrooms(moving);
    }
    if (phase === "aim") {
        const power = Math.min(1, Math.hypot(pullX, pullY) / PULL);
        drawStone({ side: turn, x: CENTER_X + pullX * power * 0.2, y: START_Y + pullY * power * 0.2, angle: 0 });
    }
    drawAim();
}

// --- The loop --------------------------------------------------------------

let lastTime = performance.now();
let leftover = 0;

function update() {
    if (phase !== "sliding") {
        return;
    }
    const events = { hit: 0 };
    const yours = !isComputer(turn);
    physicsStep(stones, sweeping && yours, events);
    sweepTime++;
    if (events.hit > 0.15) {
        knock(events.hit);
    }
    if (stopped(stones)) {
        afterThrow();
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

// --- Throwing and sweeping ---------------------------------------------------

function sheetPosition(event) {
    const box = canvas.getBoundingClientRect();
    return { x: (event.clientX - box.left) * WIDTH / box.width, y: (event.clientY - box.top) * HEIGHT / box.height };
}

function yourTurn() {
    return !isComputer(turn);
}

function startSweeping() {
    if (phase === "sliding" && yourTurn()) {
        sweeping = true;
        startSwish();
    }
}

function stopSweeping() {
    sweeping = false;
    stopSwish();
}

canvas.addEventListener("pointerdown", function (event) {
    startAudio();
    canvas.setPointerCapture(event.pointerId);
    if (phase === "sliding") {
        startSweeping();
        return;
    }
    const p = sheetPosition(event);
    if (phase === "aim" && yourTurn() && Math.hypot(p.x - CENTER_X, p.y - START_Y) < RADIUS * 3.5) {
        dragging = true;
    }
});

canvas.addEventListener("pointermove", function (event) {
    if (!dragging) {
        return;
    }
    const p = sheetPosition(event);
    pullX = p.x - CENTER_X;
    pullY = Math.max(0, p.y - START_Y);
});

canvas.addEventListener("pointerup", function () {
    stopSweeping();
    if (dragging && phase === "aim" && yourTurn()) {
        const pull = Math.hypot(pullX, pullY);
        if (pull > 10 && pullY > 0) {
            throwStone(Math.atan2(-pullX, pullY), pullSpeed(pull / PULL), spin);
        } else {
            pullX = 0;
            pullY = 0;
        }
    }
    dragging = false;
});

canvas.addEventListener("pointercancel", function () {
    stopSweeping();
    dragging = false;
});

// The space bar sweeps too.
document.addEventListener("keydown", function (event) {
    if (event.code === "Space" && phase === "sliding") {
        event.preventDefault();
        startSweeping();
    }
});

document.addEventListener("keyup", function (event) {
    if (event.code === "Space") {
        stopSweeping();
    }
});

turnButton.addEventListener("click", function () {
    if (phase === "aim" && yourTurn()) {
        spin = -spin;
        showTurn();
    }
});

restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// --- Start -----------------------------------------------------------------

newGame();
draw();
requestAnimationFrame(gameLoop);
