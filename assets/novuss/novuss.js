/*
 * Novuss: the Estonian board game with pucks and a cue, played in the
 * Nordic countries too, as Koroona or Couronne. Shoot the striker with the
 * cue to knock your pucks into the corner pockets. This is a simple version:
 *
 *   - Each player has 8 pucks. They start in a ring in the middle.
 *   - You shoot from your line: light from the bottom, dark from the top.
 *   - Pocket one of your own pucks, and you shoot again. The other
 *     player's pucks that go in count for them.
 *   - The striker in a pocket is a foul: one of your pocketed pucks comes
 *     back to the middle.
 *   - The first to pocket all 8 wins.
 *
 * The computer tries many shots in a copy of the board, plays each one out
 * with the same physics as the game, and picks the best.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;          // one update, in ms
const SIZE = 600;                // the board, in pixels
const EDGE = 26;                 // the frame: pieces bounce off it
const PUCK_RADIUS = 11;
const STRIKER_RADIUS = 14;
const STRIKER_WEIGHT = 2;        // the striker is twice as heavy as a puck
const POCKET_RADIUS = 24;
const FRICTION = 0.985;          // speed kept every half step
const BOUNCE = 0.95;             // speed kept when two pieces hit
const WALL_BOUNCE = 0.75;        // speed kept when a piece hits the frame
const MAX_SPEED = 16;            // pixels a half step, at full power
const PULL = 140;                // pixels to pull back for full power
const LINE_LEFT = 160;           // the shooting lines go from here...
const LINE_RIGHT = 440;          // ...to here
const LINE_Y = { light: SIZE - 110, dark: 110 };
const COMPUTER_DELAY = 900;      // ms the computer shows its aim before shooting
const NAMES = { light: "You", dark: "The computer" };

// Who plays the dark pucks, for every choice in the drop-down list.
const MODES = { easy: "easy", hard: "hard", pvp: "human" };

const POCKETS = [
    { x: EDGE + 12, y: EDGE + 12 }, { x: SIZE - EDGE - 12, y: EDGE + 12 },
    { x: EDGE + 12, y: SIZE - EDGE - 12 }, { x: SIZE - EDGE - 12, y: SIZE - EDGE - 12 }
];

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const canvas = byId("board");
const ctx = canvas.getContext("2d");
const statusText = byId("status");
const restartButton = byId("restart");
const modeSelect = byId("mode");

// --- State ---------------------------------------------------------------

let pieces = [];         // { kind: "light", "dark" or "striker", x, y, vx, vy, radius, weight, pocketed }
let turn = "light";
let phase = "aim";       // "aim": waiting for a shot, "moving", "over"
let shot = null;         // what happened in this shot: { light, dark, striker }
let drag = null;         // "aim" or "place", while a finger or the mouse is down
let aimX = 0;            // the way the shot will go, as an arrow of length 1
let aimY = -1;
let power = 0;
let computerTimer = null;
let audio = null;

// --- The pieces ----------------------------------------------------------

function newPiece(kind, x, y) {
    const striker = kind === "striker";
    return {
        kind: kind, x: x, y: y, vx: 0, vy: 0, pocketed: false,
        radius: striker ? STRIKER_RADIUS : PUCK_RADIUS,
        weight: striker ? STRIKER_WEIGHT : 1
    };
}

// The 16 pucks in a ring in the middle, light and dark in turn, and the
// striker on the first player's line.
function setUp() {
    pieces = [newPiece("striker", SIZE / 2, LINE_Y.light)];
    for (let i = 0; i < 16; i++) {
        const angle = i * Math.PI * 2 / 16;
        pieces.push(newPiece(i % 2 === 0 ? "light" : "dark",
            SIZE / 2 + Math.cos(angle) * 58, SIZE / 2 + Math.sin(angle) * 58));
    }
}

function striker() {
    return pieces[0];
}

function other(side) {
    return side === "light" ? "dark" : "light";
}

// How many pucks of a side are in the pockets.
function pocketedCount(side) {
    return pieces.filter(function (p) { return p.kind === side && p.pocketed; }).length;
}

// Is there room for a piece at (x, y)? Not on top of another piece.
function free(x, y, radius, list) {
    return (list || pieces).every(function (p) {
        return p.pocketed || p.kind === "striker" || Math.hypot(p.x - x, p.y - y) >= p.radius + radius + 1;
    });
}

// --- Physics -------------------------------------------------------------

// One half step for a list of pieces: move, bounce off the frame and each
// other, slow down, and drop into pockets. "events" counts what went in.
// It works on any list, so the computer can try shots on a copy.
function physicsStep(list, events) {
    const live = list.filter(function (p) { return !p.pocketed; });
    live.forEach(function (p) {
        p.x += p.vx;
        p.y += p.vy;
        // The frame.
        if (p.x < EDGE + p.radius || p.x > SIZE - EDGE - p.radius) {
            p.x = Math.max(EDGE + p.radius, Math.min(SIZE - EDGE - p.radius, p.x));
            p.vx = -p.vx * WALL_BOUNCE;
            sound(events, 140, 0.05, Math.abs(p.vx) * 0.03);
        }
        if (p.y < EDGE + p.radius || p.y > SIZE - EDGE - p.radius) {
            p.y = Math.max(EDGE + p.radius, Math.min(SIZE - EDGE - p.radius, p.y));
            p.vy = -p.vy * WALL_BOUNCE;
            sound(events, 140, 0.05, Math.abs(p.vy) * 0.03);
        }
    });
    for (let i = 0; i < live.length; i++) {
        for (let j = i + 1; j < live.length; j++) {
            collide(live[i], live[j], events);
        }
    }
    live.forEach(function (p) {
        p.vx *= FRICTION;
        p.vy *= FRICTION;
        if (Math.hypot(p.vx, p.vy) < 0.03) {
            p.vx = 0;
            p.vy = 0;
        }
        // Over a pocket: it drops in.
        const pocket = POCKETS.some(function (k) { return Math.hypot(p.x - k.x, p.y - k.y) < POCKET_RADIUS - 6; });
        if (pocket) {
            p.pocketed = true;
            p.vx = 0;
            p.vy = 0;
            if (p.kind === "striker") {
                events.striker = true;
            } else {
                events[p.kind]++;
            }
            sound(events, 220, 0.2, 0.3);
        }
    });
}

// Two pieces hit. The heavier one is pushed less: the push is shared by
// weight. Each piece's change in speed is the push divided by its weight.
function collide(a, b, events) {
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const distance = Math.hypot(dx, dy);
    const touch = a.radius + b.radius;
    if (distance === 0 || distance >= touch) {
        return;
    }
    const nx = dx / distance;
    const ny = dy / distance;
    // Push them apart, the lighter one further.
    const overlap = touch - distance;
    const total = a.weight + b.weight;
    a.x -= nx * overlap * b.weight / total;
    a.y -= ny * overlap * b.weight / total;
    b.x += nx * overlap * a.weight / total;
    b.y += ny * overlap * a.weight / total;
    // How fast they move towards each other, along the line between them.
    const closing = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
    if (closing <= 0) {
        return;
    }
    const push = (1 + BOUNCE) * closing / (1 / a.weight + 1 / b.weight);
    a.vx -= push / a.weight * nx;
    a.vy -= push / a.weight * ny;
    b.vx += push / b.weight * nx;
    b.vy += push / b.weight * ny;
    sound(events, 900, 0.04, Math.min(0.3, closing * 0.05));   // the tock of wood on wood
}

function stopped(list) {
    return list.every(function (p) { return p.pocketed || (p.vx === 0 && p.vy === 0); });
}

// --- Shooting ------------------------------------------------------------

function shoot(dirX, dirY, strength) {
    const s = striker();
    s.vx = dirX * strength * MAX_SPEED;
    s.vy = dirY * strength * MAX_SPEED;
    shot = { light: 0, dark: 0, striker: false, loud: true };
    phase = "moving";
    power = 0;
    sound(shot, 600, 0.06, 0.1 + strength * 0.2);   // the cue hits the striker
    show();
}

// Everything has stopped: what happened, and whose turn is next?
function afterShot() {
    const me = turn;
    let text;
    if (shot.striker) {
        // A foul: one of your pocketed pucks comes back to the middle.
        const back = pieces.find(function (p) { return p.kind === me && p.pocketed; });
        if (back) {
            putInMiddle(back);
        }
        text = "Foul: the striker went in." + (back ? " A puck comes back to the middle." : "");
        turn = other(me);
    } else if (shot[me] > 0) {
        text = shot[me] + (shot[me] === 1 ? " puck" : " pucks") + " in! " + NAMES[me] + (me === "light" && NAMES.light === "You" ? " shoot again." : " shoots again.");
    } else {
        text = shot[other(me)] > 0 ? "That one counts for " + NAMES[other(me)].toLowerCase() + "." : "Nothing went in.";
        turn = other(me);
    }

    // Has someone pocketed all 8?
    const winner = ["light", "dark"].find(function (side) { return pocketedCount(side) === 8; });
    if (winner) {
        phase = "over";
        statusText.textContent = winner === "light" && NAMES.light === "You" ? "You win! 🎉" : NAMES[winner] + " wins!";
        show();
        return;
    }
    phase = "aim";
    // The striker goes back to the middle of the next player's line, or
    // as near it as there is room.
    const s = striker();
    s.pocketed = false;
    s.y = LINE_Y[turn];
    s.x = SIZE / 2;
    placeStriker(SIZE / 2);
    statusText.textContent = text + " " + whoseTurn();
    show();
    if (isComputersTurn()) {
        computerTimer = setTimeout(computerPlays, 300);
    }
}

// Put a puck back in the middle, or as near as there is room.
function putInMiddle(puck) {
    for (let r = 0; r < 200; r += 4) {
        for (let a = 0; a < Math.PI * 2; a += 0.4) {
            const x = SIZE / 2 + Math.cos(a) * r;
            const y = SIZE / 2 + Math.sin(a) * r;
            if (free(x, y, puck.radius)) {
                puck.x = x;
                puck.y = y;
                puck.pocketed = false;
                return;
            }
        }
    }
}

// Move the striker along the line, but not on top of a puck: then it
// stays where it was, or, if it was on a puck already, goes to the nearest
// free place.
function placeStriker(x) {
    const s = striker();
    const wanted = Math.max(LINE_LEFT, Math.min(LINE_RIGHT, x));
    if (free(wanted, s.y, s.radius)) {
        s.x = wanted;
        return;
    }
    if (!free(s.x, s.y, s.radius)) {
        for (let d = 0; d < LINE_RIGHT - LINE_LEFT; d += 2) {
            for (const tryX of [wanted + d, wanted - d]) {
                if (tryX >= LINE_LEFT && tryX <= LINE_RIGHT && free(tryX, s.y, s.radius)) {
                    s.x = tryX;
                    return;
                }
            }
        }
    }
}

function whoseTurn() {
    if (turn === "light" && NAMES.light === "You") {
        return "Your turn.";
    }
    return NAMES[turn] + (isComputersTurn() ? " is thinking..." : "'s turn.");
}

// --- The computer --------------------------------------------------------

function isComputersTurn() {
    return phase !== "over" && turn === "dark" && MODES[modeSelect.value] !== "human";
}

// Play a shot out on a copy of the board, and say how good it was.
function tryShot(x, dirX, dirY, strength, side) {
    const copy = pieces.map(function (p) { return Object.assign({}, p); });
    const s = copy[0];
    s.x = x;
    s.y = LINE_Y[side];
    if (!free(s.x, s.y, s.radius, copy)) {
        return -Infinity;
    }
    s.vx = dirX * strength * MAX_SPEED;
    s.vy = dirY * strength * MAX_SPEED;
    const events = { light: 0, dark: 0, striker: false, loud: false };
    for (let n = 0; n < 3000 && !stopped(copy); n++) {
        physicsStep(copy, events);
    }
    // Own pucks in: good. The other's pucks in, or the striker: bad. Then,
    // a little, own pucks left close to a pocket: good for the next shot.
    let score = events[side] * 10 - events[other(side)] * 8 - (events.striker ? 14 : 0);
    copy.forEach(function (p) {
        if (p.kind === side && !p.pocketed) {
            const nearest = Math.min.apply(null, POCKETS.map(function (k) { return Math.hypot(p.x - k.x, p.y - k.y); }));
            score -= nearest * 0.004;
        }
    });
    return score;
}

// Many shots to try: half of them aimed at one of our pucks so that it
// would go to a pocket (the striker must hit it on the far side from the
// pocket), the other half at random.
function computerPlays() {
    const side = turn;
    const hard = MODES[modeSelect.value] === "hard";
    const deadline = performance.now() + (hard ? 900 : 300);
    const lineY = LINE_Y[side];
    const towards = side === "dark" ? 1 : -1;   // the dark line is at the top: shoot down
    const mine = pieces.filter(function (p) { return p.kind === side && !p.pocketed; });
    let best = null;
    for (let n = 0; n < (hard ? 400 : 60) && performance.now() < deadline; n++) {
        const x = LINE_LEFT + Math.random() * (LINE_RIGHT - LINE_LEFT);
        let dx;
        let dy;
        if (n % 2 === 0 && mine.length > 0) {
            const puck = mine[Math.floor(Math.random() * mine.length)];
            const pocket = POCKETS[Math.floor(Math.random() * 4)];
            const px = pocket.x - puck.x;
            const py = pocket.y - puck.y;
            const pl = Math.hypot(px, py);
            // The "ghost": where the striker must be when it touches the puck.
            const gx = puck.x - px / pl * (PUCK_RADIUS + STRIKER_RADIUS);
            const gy = puck.y - py / pl * (PUCK_RADIUS + STRIKER_RADIUS);
            dx = gx - x;
            dy = gy - lineY;
        } else {
            const angle = (Math.random() - 0.5) * 2.6;
            dx = Math.sin(angle);
            dy = Math.cos(angle) * towards;
        }
        const length = Math.hypot(dx, dy) || 1;
        const strength = 0.35 + Math.random() * 0.65;
        const score = tryShot(x, dx / length, dy / length, strength, side);
        if (best === null || score > best.score) {
            best = { score: score, x: x, dx: dx / length, dy: dy / length, strength: strength };
        }
    }
    // Nobody is perfect: a little wobble in the aim, more when easy.
    const wobble = (Math.random() - 0.5) * (hard ? 0.02 : 0.12);
    const angle = Math.atan2(best.dy, best.dx) + wobble;
    placeStriker(best.x);
    aimX = Math.cos(angle);
    aimY = Math.sin(angle);
    power = best.strength;
    statusText.textContent = NAMES[side] + " takes aim...";
    show();
    computerTimer = setTimeout(function () {
        shoot(aimX, aimY, best.strength);
    }, COMPUTER_DELAY);
}

// --- Sound ---------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// Only real shots make sounds, not the computer's tries.
function sound(events, frequency, seconds, loudness) {
    if (!events.loud || !audio || loudness < 0.01) {
        return;
    }
    const now = audio.currentTime;
    const tone = audio.createOscillator();
    const volume = audio.createGain();
    tone.type = "triangle";
    tone.frequency.setValueAtTime(frequency, now);
    tone.frequency.exponentialRampToValueAtTime(frequency * 0.6, now + seconds);
    volume.gain.setValueAtTime(Math.min(0.4, loudness), now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + seconds);
    tone.connect(volume).connect(audio.destination);
    tone.start(now);
    tone.stop(now + seconds);
}

// --- Drawing -------------------------------------------------------------

function drawBoard() {
    // The frame: dark wood.
    ctx.fillStyle = "#4a2e16";
    ctx.beginPath();
    ctx.roundRect(0, 0, SIZE, SIZE, 14);
    ctx.fill();
    // The board: light birch plywood with a faint grain.
    const wood = ctx.createLinearGradient(0, 0, SIZE, SIZE);
    wood.addColorStop(0, "#f2dfb4");
    wood.addColorStop(1, "#dcc08a");
    ctx.fillStyle = wood;
    ctx.fillRect(EDGE, EDGE, SIZE - EDGE * 2, SIZE - EDGE * 2);
    ctx.strokeStyle = "rgba(150, 110, 60, 0.12)";
    ctx.lineWidth = 2;
    for (let y = EDGE + 8; y < SIZE - EDGE; y += 11) {
        ctx.beginPath();
        ctx.moveTo(EDGE, y);
        ctx.bezierCurveTo(200, y + 6, 400, y - 6, SIZE - EDGE, y + 2);
        ctx.stroke();
    }

    // The markings, in dark red: the two shooting lines with a circle at
    // each end, the circle in the middle, and lines towards the pockets.
    ctx.strokeStyle = "#8a1c1c";
    ctx.lineWidth = 2;
    ["light", "dark"].forEach(function (side) {
        const y = LINE_Y[side];
        ctx.beginPath();
        ctx.moveTo(LINE_LEFT, y - 16);
        ctx.lineTo(LINE_RIGHT, y - 16);
        ctx.moveTo(LINE_LEFT, y + 16);
        ctx.lineTo(LINE_RIGHT, y + 16);
        ctx.stroke();
        [LINE_LEFT, LINE_RIGHT].forEach(function (x) {
            ctx.beginPath();
            ctx.arc(x, y, 16, 0, Math.PI * 2);
            ctx.stroke();
        });
    });
    ctx.beginPath();
    ctx.arc(SIZE / 2, SIZE / 2, 80, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(SIZE / 2, SIZE / 2, 6, 0, Math.PI * 2);
    ctx.fillStyle = "#8a1c1c";
    ctx.fill();
    POCKETS.forEach(function (pocket) {
        const sx = pocket.x < SIZE / 2 ? 1 : -1;
        const sy = pocket.y < SIZE / 2 ? 1 : -1;
        ctx.beginPath();
        ctx.moveTo(pocket.x + sx * 34, pocket.y + sy * 34);
        ctx.lineTo(pocket.x + sx * 110, pocket.y + sy * 110);
        ctx.stroke();
    });

    // The pockets: dark holes with a net.
    POCKETS.forEach(function (pocket) {
        ctx.beginPath();
        ctx.arc(pocket.x, pocket.y, POCKET_RADIUS, 0, Math.PI * 2);
        const hole = ctx.createRadialGradient(pocket.x, pocket.y, 4, pocket.x, pocket.y, POCKET_RADIUS);
        hole.addColorStop(0, "#000000");
        hole.addColorStop(1, "#2a1a0c");
        ctx.fillStyle = hole;
        ctx.fill();
        ctx.save();
        ctx.clip();
        ctx.strokeStyle = "rgba(255, 255, 255, 0.15)";
        ctx.lineWidth = 1;
        for (let d = -POCKET_RADIUS; d < POCKET_RADIUS; d += 6) {
            ctx.beginPath();
            ctx.moveTo(pocket.x + d, pocket.y - POCKET_RADIUS);
            ctx.lineTo(pocket.x + d + POCKET_RADIUS, pocket.y + POCKET_RADIUS);
            ctx.moveTo(pocket.x + d + POCKET_RADIUS, pocket.y - POCKET_RADIUS);
            ctx.lineTo(pocket.x + d, pocket.y + POCKET_RADIUS);
            ctx.stroke();
        }
        ctx.restore();
    });
}

// A puck: a flat wooden disc, with a ring cut into it and a shine.
function drawPiece(p) {
    const colors = {
        light: ["#fbf1dc", "#d8c39a"],
        dark: ["#4a3a30", "#1e1612"],
        striker: ["#e8584b", "#9a1f17"]
    }[p.kind];
    ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
    ctx.beginPath();
    ctx.arc(p.x + 2, p.y + 3, p.radius, 0, Math.PI * 2);
    ctx.fill();
    const disc = ctx.createRadialGradient(p.x - p.radius / 3, p.y - p.radius / 3, 1, p.x, p.y, p.radius);
    disc.addColorStop(0, colors[0]);
    disc.addColorStop(1, colors[1]);
    ctx.fillStyle = disc;
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(0, 0, 0, 0.35)";
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.radius * 0.6, 0, Math.PI * 2);
    ctx.strokeStyle = p.kind === "dark" ? "rgba(255, 255, 255, 0.2)" : "rgba(0, 0, 0, 0.2)";
    ctx.stroke();
}

// Where the shot will go: a dotted line to where the striker first touches
// something, a ghost striker there, and the cue pulled back behind it.
function drawAim() {
    const s = striker();
    // How far the striker can go before it touches a puck or the frame.
    let distance = 600;
    pieces.forEach(function (p) {
        if (p === s || p.pocketed) {
            return;
        }
        const fx = p.x - s.x;
        const fy = p.y - s.y;
        const along = fx * aimX + fy * aimY;
        const beside = fx * fx + fy * fy - along * along;
        const reach = p.radius + s.radius;
        if (along > 0 && beside < reach * reach) {
            distance = Math.min(distance, along - Math.sqrt(reach * reach - beside));
        }
    });
    const gx = s.x + aimX * distance;
    const gy = s.y + aimY * distance;
    ctx.strokeStyle = "rgba(40, 20, 10, 0.6)";
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 6]);
    ctx.beginPath();
    ctx.moveTo(s.x, s.y);
    ctx.lineTo(gx, gy);
    ctx.stroke();
    ctx.setLineDash([]);
    if (distance < 600) {
        ctx.beginPath();
        ctx.arc(gx, gy, s.radius, 0, Math.PI * 2);
        ctx.stroke();
    }
    // The cue: behind the striker, pulled back as far as the power.
    const gap = s.radius + 6 + power * 60;
    const tipX = s.x - aimX * gap;
    const tipY = s.y - aimY * gap;
    const wood = ctx.createLinearGradient(tipX, tipY, tipX - aimX * 300, tipY - aimY * 300);
    wood.addColorStop(0, "#f1dcae");
    wood.addColorStop(1, "#6b4423");
    ctx.strokeStyle = wood;
    ctx.lineWidth = 7;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(tipX, tipY);
    ctx.lineTo(tipX - aimX * 300, tipY - aimY * 300);
    ctx.stroke();
    ctx.lineCap = "butt";
}

function draw() {
    drawBoard();
    pieces.forEach(function (p) {
        if (!p.pocketed) {
            drawPiece(p);
        }
    });
    if (phase === "aim" && (power > 0 || isComputersTurn())) {
        drawAim();
    }
}

function show() {
    byId("count-light").textContent = pocketedCount("light");
    byId("count-dark").textContent = pocketedCount("dark");
    byId("name-light").textContent = NAMES.light;
    byId("name-dark").textContent = NAMES.dark;
}

// --- The loop ------------------------------------------------------------

let lastTime = performance.now();
let leftover = 0;

function gameLoop(now) {
    leftover += Math.min(now - lastTime, 250);
    lastTime = now;
    while (leftover >= STEP) {
        if (phase === "moving") {
            // Two half steps, so a fast piece can't jump through another.
            physicsStep(pieces, shot);
            physicsStep(pieces, shot);
            if (stopped(pieces)) {
                afterShot();
            }
        }
        leftover -= STEP;
    }
    draw();
    requestAnimationFrame(gameLoop);
}

// --- Pulling the cue -------------------------------------------------------

function boardPosition(event) {
    const box = canvas.getBoundingClientRect();
    return { x: (event.clientX - box.left) * SIZE / box.width, y: (event.clientY - box.top) * SIZE / box.height };
}

function humansTurn() {
    return phase === "aim" && !isComputersTurn();
}

// Press on the striker to pull the cue back, or on your line to move it.
canvas.addEventListener("pointerdown", function (event) {
    startAudio();
    if (!humansTurn()) {
        return;
    }
    const p = boardPosition(event);
    const s = striker();
    if (Math.hypot(p.x - s.x, p.y - s.y) < s.radius + 22) {
        drag = "aim";
    } else if (Math.abs(p.y - LINE_Y[turn]) < 32) {
        drag = "place";
        placeStriker(p.x);
    } else {
        statusText.textContent = "Press on the red striker and pull back, or press on your line to move it.";
        return;
    }
    canvas.setPointerCapture(event.pointerId);
});

// Pulling back: the shot goes the other way, and harder the further you pull.
canvas.addEventListener("pointermove", function (event) {
    if (!drag || !humansTurn()) {
        return;
    }
    const p = boardPosition(event);
    const s = striker();
    if (drag === "place") {
        placeStriker(p.x);
        return;
    }
    const pullX = s.x - p.x;
    const pullY = s.y - p.y;
    const length = Math.hypot(pullX, pullY);
    if (length > 8) {
        aimX = pullX / length;
        aimY = pullY / length;
        power = Math.min(1, (length - 8) / PULL);
    } else {
        power = 0;
    }
});

canvas.addEventListener("pointerup", function () {
    if (drag === "aim" && power > 0.05 && humansTurn()) {
        shoot(aimX, aimY, power);
    }
    drag = null;
    power = 0;
});

// --- Start ---------------------------------------------------------------

function newGame() {
    clearTimeout(computerTimer);
    NAMES.light = MODES[modeSelect.value] === "human" ? "Light" : "You";
    NAMES.dark = MODES[modeSelect.value] === "human" ? "Dark" : "The computer";
    setUp();
    turn = "light";
    phase = "aim";
    power = 0;
    statusText.textContent = whoseTurn() + " Press on the red striker, pull back, and let go.";
    show();
}

restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

newGame();
draw();
requestAnimationFrame(gameLoop);
