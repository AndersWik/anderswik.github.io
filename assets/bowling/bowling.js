/*
 * Bowling: ten-pin bowling on a lane seen from above. Swipe up from the
 * ball to roll it, and curve the swipe to make it hook. Ten frames, with
 * strikes and spares scored as in a real bowling alley.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;      // one update, in ms
const SUBSTEPS = 4;          // the ball and pins move in 4 small steps per update
const PIN_RADIUS = 12;
const BALL_RADIUS = 20;
const BALL_WEIGHT = 4.5;     // a 16 lb ball and 3.5 lb pins
const PIN_SPACING = 60;      // between the pins in the triangle
const BALL_FRICTION = 0.9985;
const PIN_FRICTION = 0.965;  // pins tumble, and stop quickly
const BALL_BOUNCE = 0.6;     // speed kept when the ball hits a pin
const PIN_BOUNCE = 0.9;      // when two pins hit, or a pin hits the side
const DOWN = 6;              // a pin moved this far from its spot falls over
const MIN_SPEED = 4;         // pixels an update
const MAX_SPEED = 11;
const MAX_ANGLE = 0.2;       // radians either side of straight up the lane
const HOOK = 0.15;           // sideways push of full spin, near the pins
const SLICK = 0.02;          // ...and on the oil, in the first part of the lane
const COMPUTER_PAUSE = 800;  // ms before the computer rolls

// How the computer bowls: how many throws it tries in its head, and how
// far its real throw is off from the one it chose.
const LEVELS = {
    easy: { tries: 6, miss: 18 },
    medium: { tries: 20, miss: 8 },
    hard: { tries: 40, miss: 3 }
};

// --- The lane on the canvas ----------------------------------------------

const canvas = document.getElementById("lane");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const LANE_LEFT = 60;
const LANE_RIGHT = 280;
const GUTTER = 24;               // the gutters, on both sides of the lane
const CENTER = (LANE_LEFT + LANE_RIGHT) / 2;
const PIT_Y = 26;                // behind the pins: the pit
const HEAD_PIN_Y = 210;          // the front pin
const HOOK_Y = 440;              // past here the oil is gone, and the ball hooks
const FOUL_Y = 620;
const BALL_Y = 650;              // where the ball waits

// The 10 pins, in rows of 1, 2, 3 and 4 from the front.
const SPOTS = [];
for (let row = 0; row < 4; row++) {
    for (let i = 0; i <= row; i++) {
        SPOTS.push({ x: CENTER + (i - row / 2) * PIN_SPACING, y: HEAD_PIN_Y - row * PIN_SPACING * 0.866 });
    }
}

const scoresBox = document.getElementById("scores");
const statusText = document.getElementById("status");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let world = null;        // { ball, pins }: what moves on the lane
let players = [];        // { name, rolls, computer }
let current = 0;         // whose turn it is
let ballX = CENTER;      // where the ball waits, before you roll
let phase = "aim";       // "aim", "rolling", "over"
let swipe = null;        // the points of a swipe, while it goes on
let placing = false;     // moving the ball sideways, before rolling
let rollSteps = 0;
let audio = null;
let rumble = null;
let game = 0;            // goes up with every new game, to stop old timers
let banner = "";         // a message shown on the lane, like "Strike!"

// --- Scoring -------------------------------------------------------------

// The frames from a list of rolls: each { balls, total }. total is the
// score so far, or null while a strike or spare still waits for its bonus.
function frames(rolls) {
    const result = [];
    let i = 0;
    for (let f = 0; f < 10 && i < rolls.length; f++) {
        const start = i;
        if (f === 9) {
            i += 3;
        } else {
            i += rolls[i] === 10 ? 1 : 2;
        }
        result.push({ balls: rolls.slice(start, i), start: start });
    }
    let total = 0;
    result.forEach(function (frame, f) {
        const r = rolls;
        const s = frame.start;
        let value = null;
        if (f === 9) {
            value = tenthDone(frame.balls) ? frame.balls.reduce(function (a, b) { return a + b; }, 0) : null;
        } else if (r[s] === 10) {
            value = r[s + 2] === undefined ? null : 10 + r[s + 1] + r[s + 2];       // strike
        } else if (frame.balls.length === 2) {
            const two = r[s] + r[s + 1];
            value = two < 10 ? two : r[s + 2] === undefined ? null : 10 + r[s + 2];   // open, or spare
        }
        total = value === null || total === null ? null : total + value;
        frame.total = total;
    });
    return result;
}

// The 10th frame ends after 3 balls, or 2 without a strike or spare.
function tenthDone(balls) {
    return balls.length === 3 || (balls.length === 2 && balls[0] + balls[1] < 10);
}

function frameDone(f, balls) {
    return f === 9 ? tenthDone(balls) : balls[0] === 10 || balls.length === 2;
}

function gameDone(rolls) {
    const all = frames(rolls);
    return all.length === 10 && tenthDone(all[9].balls);
}

function finalScore(rolls) {
    const all = frames(rolls);
    return all.length ? all[all.length - 1].total : 0;
}

// The marks for a frame's balls: X a strike, / a spare, - nothing. In the
// 10th frame, all 10 pins are set up again after a strike or spare.
function marks(balls) {
    let standing = 10;
    return balls.map(function (n) {
        const mark = n === 10 && standing === 10 ? "X" : n === standing ? "/" : n === 0 ? "-" : String(n);
        standing -= n;
        if (standing === 0) {
            standing = 10;
        }
        return mark;
    });
}

// --- The ball and the pins -----------------------------------------------

function newPin(spot) {
    return { x: spot.x, y: spot.y, vx: 0, vy: 0, spotX: spot.x, spotY: spot.y, down: false, gone: false, angle: 0 };
}

function rack() {
    return SPOTS.map(newPin);
}

function copyWorld(w) {
    return {
        ball: w.ball ? { ...w.ball } : null,
        pins: w.pins.map(function (p) { return { ...p }; })
    };
}

// Two round things hit: they bounce apart along the line between them,
// the lighter one more. weightA and weightB are their weights.
function collide(a, b, radius, weightA, weightB, bounce, events) {
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const distance = Math.hypot(dx, dy);
    if (distance === 0 || distance >= radius) {
        return;
    }
    const nx = dx / distance;
    const ny = dy / distance;
    const overlap = radius - distance;
    const total = weightA + weightB;
    a.x -= nx * overlap * weightB / total;
    a.y -= ny * overlap * weightB / total;
    b.x += nx * overlap * weightA / total;
    b.y += ny * overlap * weightA / total;
    const closing = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
    if (closing <= 0) {
        return;
    }
    const push = (1 + bounce) * closing / (1 / weightA + 1 / weightB);
    a.vx -= push / weightA * nx;
    a.vy -= push / weightA * ny;
    b.vx += push / weightB * nx;
    b.vy += push / weightB * ny;
    if (events) {
        events.hits = Math.max(events.hits, closing);
    }
}

// One update of everything on the lane, in small steps.
function physicsStep(w, events) {
    const ball = w.ball;
    for (let s = 0; s < SUBSTEPS; s++) {
        if (ball && !ball.gone) {
            if (!ball.gutter) {
                // Spin pushes the ball sideways: a little on the oil, a lot
                // when it gets to the dry end of the lane.
                ball.vx += ball.spin * (ball.y < HOOK_Y ? HOOK : SLICK) / SUBSTEPS;
            }
            ball.x += ball.vx / SUBSTEPS;
            ball.y += ball.vy / SUBSTEPS;
            // Off the edge of the lane: into the gutter, and straight on.
            if (!ball.gutter && (ball.x < LANE_LEFT || ball.x > LANE_RIGHT)) {
                ball.gutter = true;
                ball.x = ball.x < LANE_LEFT ? LANE_LEFT - GUTTER / 2 : LANE_RIGHT + GUTTER / 2;
                ball.vx = 0;
                if (events) {
                    events.gutter = true;
                }
            }
            if (ball.y < PIT_Y - BALL_RADIUS) {
                ball.gone = true;
            }
        }
        const live = w.pins.filter(function (p) { return !p.gone; });
        live.forEach(function (p) {
            p.x += p.vx / SUBSTEPS;
            p.y += p.vy / SUBSTEPS;
            // The side boards behind the gutters send pins back in.
            const left = LANE_LEFT - GUTTER + PIN_RADIUS;
            const right = LANE_RIGHT + GUTTER - PIN_RADIUS;
            if ((p.x < left && p.vx < 0) || (p.x > right && p.vx > 0)) {
                p.vx = -p.vx * PIN_BOUNCE;
            }
            p.x = Math.max(left, Math.min(right, p.x));
            if (p.x < LANE_LEFT || p.x > LANE_RIGHT) {
                p.down = true;   // into a gutter
            }
            if (p.y < PIT_Y) {
                p.down = true;   // into the pit
                p.gone = true;
            }
        });
        if (ball && !ball.gone && !ball.gutter) {
            live.forEach(function (p) {
                collide(ball, p, BALL_RADIUS + PIN_RADIUS, BALL_WEIGHT, 1, BALL_BOUNCE, events);
            });
        }
        for (let i = 0; i < live.length; i++) {
            for (let j = i + 1; j < live.length; j++) {
                collide(live[i], live[j], 2 * PIN_RADIUS, 1, 1, PIN_BOUNCE, events);
            }
        }
    }
    if (ball) {
        ball.vx *= BALL_FRICTION;
        ball.vy *= BALL_FRICTION;
    }
    w.pins.forEach(function (p) {
        p.vx *= PIN_FRICTION;
        p.vy *= PIN_FRICTION;
        if (Math.hypot(p.vx, p.vy) < 0.05) {
            p.vx = 0;
            p.vy = 0;
        }
        // A pin pushed off its spot falls over, the way it was pushed.
        if (!p.down && Math.hypot(p.x - p.spotX, p.y - p.spotY) > DOWN) {
            p.down = true;
            p.angle = Math.atan2(p.vy, p.vx);
        }
    });
}

// Is the roll over: the ball gone, and every pin still?
function settled(w) {
    const ballDone = !w.ball || w.ball.gone || Math.hypot(w.ball.vx, w.ball.vy) < 0.1;
    return ballDone && w.pins.every(function (p) { return p.gone || (p.vx === 0 && p.vy === 0); });
}

function knocked(w) {
    return w.pins.filter(function (p) { return p.down; }).length;
}

// The ball, set rolling from x: speed in pixels an update, angle from
// straight up the lane, and spin from -1 (hooks left) to 1 (hooks right).
function launch(w, x, speed, angle, spin) {
    w.ball = { x: x, y: BALL_Y, vx: Math.sin(angle) * speed, vy: -Math.cos(angle) * speed, spin: spin, gutter: false, gone: false };
}

// --- The computer --------------------------------------------------------

// Play a throw out on a copy of the lane, and count the pins it knocks down.
function tryThrow(w, x, speed, angle, spin) {
    const test = copyWorld(w);
    launch(test, x, speed, angle, spin);
    for (let n = 0; n < 900 && !settled(test); n++) {
        physicsStep(test, null);
    }
    return knocked(test) - knocked(w);
}

// The computer tries throws in its head and keeps the best. Then its real
// throw is a little off, more on the easy level.
function computerThrow() {
    const level = LEVELS[modeSelect.value] || LEVELS.medium;
    const standing = world.pins.filter(function (p) { return !p.down; });
    // Aim near the middle of the pins that are left.
    const aimX = standing.reduce(function (sum, p) { return sum + p.x; }, 0) / Math.max(1, standing.length);
    let best = null;
    for (let t = 0; t < level.tries; t++) {
        const x = CENTER + (Math.random() * 2 - 1) * 70;
        const spin = Math.random() * 2 - 1;
        const speed = 8 + Math.random() * 3;
        // Point from x towards the pins, with a guess at the hook.
        const target = aimX + (Math.random() * 2 - 1) * 30 - spin * 25;
        const angle = Math.max(-MAX_ANGLE, Math.min(MAX_ANGLE, Math.atan2(target - x, BALL_Y - HEAD_PIN_Y)));
        const pins = tryThrow(world, x, speed, angle, spin);
        if (!best || pins > best.pins) {
            best = { x, speed, angle, spin, pins };
        }
    }
    const x = best.x + (Math.random() * 2 - 1) * level.miss;
    const angle = best.angle + (Math.random() * 2 - 1) * level.miss / 1500;
    return { x: Math.max(LANE_LEFT + BALL_RADIUS, Math.min(LANE_RIGHT - BALL_RADIUS, x)), speed: best.speed, angle: angle, spin: best.spin };
}

// --- The game ------------------------------------------------------------

function newGame() {
    const mode = modeSelect.value;
    if (mode === "two") {
        players = [{ name: "Player 1", rolls: [] }, { name: "Player 2", rolls: [] }];
    } else if (mode === "solo") {
        players = [{ name: "You", rolls: [] }];
    } else {
        players = [{ name: "You", rolls: [] }, { name: "Computer", rolls: [], computer: true }];
    }
    current = 0;
    game++;
    stopRumble();
    world = { ball: null, pins: rack() };
    startBall();
}

function player() {
    return players[current];
}

// Get ready for the next ball: the computer rolls by itself.
function startBall() {
    phase = "aim";
    world.ball = null;
    ballX = CENTER;
    const p = player();
    const all = frames(p.rolls);
    const frameNumber = all.length === 0 || frameDone(all.length - 1, all[all.length - 1].balls) ? all.length + 1 : all.length;
    const name = p.name === "You" ? "Your" : p.name + "'s";
    statusText.textContent = name + " turn: frame " + frameNumber + ". " + (p.computer ? "" : "Swipe up from the ball.");
    showScores();
    if (p.computer) {
        const throwIt = computerThrow();
        ballX = throwIt.x;
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game && phase === "aim") {
                roll(throwIt.x, throwIt.speed, throwIt.angle, throwIt.spin);
            }
        }, COMPUTER_PAUSE);
    }
}

function roll(x, speed, angle, spin) {
    startAudio();
    launch(world, x, speed, angle, spin);
    phase = "rolling";
    rollSteps = 0;
    startRumble();
}

// The ball and pins have stopped: count, score, and see who is next.
function afterRoll() {
    stopRumble();
    const pins = knocked(world);
    const p = player();
    p.rolls.push(pins);
    const all = frames(p.rolls);
    const f = all.length - 1;
    const balls = all[f].balls;
    let text = pins === 0 ? "No pins." : pins + (pins === 1 ? " pin." : " pins.");
    const mark = marks(balls)[balls.length - 1];
    if (mark === "X") {
        text = "Strike!";
        cheer();
    } else if (mark === "/") {
        text = "Spare!";
        cheer();
    }
    if (frameDone(f, balls)) {
        // The frame is over: a fresh rack for the next player.
        world = { ball: null, pins: rack() };
        if (gameDone(p.rolls)) {
            text += " " + (p.name === "You" ? "Your" : p.name + "'s") + " game: " + finalScore(p.rolls) + ".";
        }
        current = (current + 1) % players.length;
        if (players.every(function (q) { return gameDone(q.rolls); })) {
            gameOver(text);
            return;
        }
        while (gameDone(player().rolls)) {
            current = (current + 1) % players.length;
        }
    } else if (world.pins.every(function (q) { return q.down; })) {
        // A strike or spare in the 10th frame: all 10 pins again.
        world = { ball: null, pins: rack() };
    } else {
        // The second ball: the fallen pins are swept away, the rest stay.
        world.pins = world.pins.filter(function (q) { return !q.down; }).map(function (q) {
            return { ...q, vx: 0, vy: 0, spotX: q.x, spotY: q.y };
        });
        world.ball = null;
    }
    showScores();
    statusText.textContent = text;
    banner = text;
    phase = "pause";
    const thisGame = game;
    setTimeout(function () {
        if (thisGame === game) {
            startBall();
        }
    }, 1300);
}

function gameOver(text) {
    phase = "over";
    showScores();
    const scores = players.map(function (p) { return { name: p.name, score: finalScore(p.rolls) }; });
    let result;
    if (scores.length === 1) {
        result = "You scored " + scores[0].score + ".";
    } else if (scores[0].score === scores[1].score) {
        result = "A tie, " + scores[0].score + " each.";
    } else {
        const winner = scores[0].score > scores[1].score ? scores[0] : scores[1];
        const loser = winner === scores[0] ? scores[1] : scores[0];
        result = (winner.name === "You" ? "You win" : winner.name + " wins") + ", " + winner.score + " to " + loser.score + "." +
            (winner.name === "You" ? " 🎉" : "");
    }
    statusText.textContent = text + " " + result;
    banner = result;
}

// --- The score sheet -----------------------------------------------------

function showScores() {
    scoresBox.innerHTML = "";
    players.forEach(function (p, n) {
        const sheet = document.createElement("div");
        sheet.className = "sheet" + (n === current && phase !== "over" ? " now" : "");
        const all = frames(p.rolls);
        const name = document.createElement("div");
        name.className = "name";
        const total = all.length ? all.filter(function (f) { return f.total !== null; }).map(function (f) { return f.total; }).pop() : 0;
        name.innerHTML = "<span></span><small></small>";
        name.firstChild.textContent = p.name;
        name.lastChild.textContent = total === undefined ? 0 : total;
        sheet.appendChild(name);
        for (let f = 0; f < 10; f++) {
            const frame = document.createElement("div");
            frame.className = "frame";
            const balls = all[f] ? all[f].balls : [];
            const inPlay = n === current && phase !== "over" && (all.length === f || (all.length === f + 1 && !frameDone(f, balls)));
            if (inPlay) {
                frame.classList.add("current");
            }
            const top = document.createElement("div");
            top.className = "balls";
            const shown = marks(balls);
            for (let k = 0; k < (f === 9 ? 3 : 2); k++) {
                const box = document.createElement("span");
                // A strike goes in the second box, as on a real score sheet.
                box.textContent = f < 9 && balls[0] === 10 ? (k === 1 ? "X" : "") : (shown[k] || "");
                top.appendChild(box);
            }
            const bottom = document.createElement("div");
            bottom.className = "total";
            bottom.textContent = all[f] && all[f].total !== null ? all[f].total : "";
            frame.appendChild(top);
            frame.appendChild(bottom);
            sheet.appendChild(frame);
        }
        scoresBox.appendChild(sheet);
    });
}

// --- Sound ---------------------------------------------------------------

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

// The low rumble of the ball rolling down the lane.
function startRumble() {
    if (!audio) {
        return;
    }
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = "triangle";
    osc.frequency.value = 55;
    volume.gain.value = 0.12;
    osc.connect(volume).connect(audio.destination);
    osc.start();
    rumble = { osc: osc, volume: volume };
}

function stopRumble() {
    if (rumble) {
        rumble.volume.gain.setTargetAtTime(0, audio.currentTime, 0.05);
        rumble.osc.stop(audio.currentTime + 0.3);
        rumble = null;
    }
}

// Pins clattering: a few wooden knocks, louder for a harder hit.
function clatter(strength) {
    const n = Math.min(4, 1 + Math.floor(strength / 3));
    for (let k = 0; k < n; k++) {
        tone("square", 500 + Math.random() * 700, 200, 0.05, Math.min(0.12, strength * 0.015), k * 0.03);
    }
}

function cheer() {
    [523, 659, 784].forEach(function (f, k) {
        tone("triangle", f, f, 0.18, 0.12, k * 0.09);
    });
}

// --- Drawing -------------------------------------------------------------

function drawLane() {
    // The dark surround, the gutters, and the pit behind the pins.
    ctx.fillStyle = "#1e2230";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = "#3a4052";
    ctx.beginPath();
    ctx.roundRect(LANE_LEFT - GUTTER, PIT_Y, GUTTER, HEIGHT - PIT_Y, 10);
    ctx.roundRect(LANE_RIGHT, PIT_Y, GUTTER, HEIGHT - PIT_Y, 10);
    ctx.fill();
    ctx.fillStyle = "#0b0d14";
    ctx.fillRect(LANE_LEFT - GUTTER, 0, LANE_RIGHT - LANE_LEFT + 2 * GUTTER, PIT_Y);

    // The lane: maple boards, lighter on the pin deck.
    const wood = ctx.createLinearGradient(0, PIT_Y, 0, HEIGHT);
    wood.addColorStop(0, "#f1d6a6");
    wood.addColorStop(0.35, "#e2b97c");
    wood.addColorStop(1, "#d7a865");
    ctx.fillStyle = wood;
    ctx.fillRect(LANE_LEFT, PIT_Y, LANE_RIGHT - LANE_LEFT, HEIGHT - PIT_Y);
    ctx.strokeStyle = "rgba(120, 70, 20, 0.15)";
    ctx.lineWidth = 1;
    for (let x = LANE_LEFT + 5.5; x < LANE_RIGHT; x += 5.5) {
        ctx.beginPath();
        ctx.moveTo(x, PIT_Y);
        ctx.lineTo(x, HEIGHT);
        ctx.stroke();
    }
    // The oil shines on the first part of the lane.
    ctx.fillStyle = "rgba(255, 255, 255, 0.12)";
    ctx.fillRect(LANE_LEFT, HOOK_Y, LANE_RIGHT - LANE_LEFT, FOUL_Y - HOOK_Y);

    // The aiming arrows, and the foul line.
    ctx.fillStyle = "#7a4a1c";
    for (let k = -3; k <= 3; k++) {
        const x = CENTER + k * 25;
        const y = 470 + Math.abs(k) * 12;
        ctx.beginPath();
        ctx.moveTo(x, y - 10);
        ctx.lineTo(x - 4, y + 4);
        ctx.lineTo(x + 4, y + 4);
        ctx.closePath();
        ctx.fill();
    }
    ctx.fillStyle = "#d22f2f";
    ctx.fillRect(LANE_LEFT - GUTTER, FOUL_Y, LANE_RIGHT - LANE_LEFT + 2 * GUTTER, 3);

    // The spots of the pins that are not there.
    ctx.fillStyle = "rgba(120, 70, 20, 0.35)";
    SPOTS.forEach(function (s) {
        ctx.beginPath();
        ctx.arc(s.x, s.y, 3, 0, Math.PI * 2);
        ctx.fill();
    });
}

// A standing pin from above: white, with its red neck stripes round the top.
function drawPin(p) {
    if (p.down) {
        // A fallen pin lies on its side, the way it was knocked.
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.angle);
        ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
        ctx.beginPath();
        ctx.ellipse(2, 3, 19, 8, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#f6f3ec";
        ctx.beginPath();
        ctx.ellipse(-4, 0, 13, 8, 0, 0, Math.PI * 2);
        ctx.ellipse(11, 0, 7, 5, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#d22f2f";
        ctx.fillRect(4, -4.5, 2.5, 9);
        ctx.restore();
        return;
    }
    ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
    ctx.beginPath();
    ctx.arc(p.x + 3, p.y + 4, PIN_RADIUS, 0, Math.PI * 2);
    ctx.fill();
    const body = ctx.createRadialGradient(p.x - 4, p.y - 4, 2, p.x, p.y, PIN_RADIUS);
    body.addColorStop(0, "#ffffff");
    body.addColorStop(1, "#d9d4c7");
    ctx.fillStyle = body;
    ctx.beginPath();
    ctx.arc(p.x, p.y, PIN_RADIUS, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#d22f2f";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(p.x, p.y, 7, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
    ctx.fill();
}

// The ball: a shiny swirl of color, with its three finger holes.
function drawBall(x, y, sunk) {
    const r = BALL_RADIUS * (sunk ? 0.8 : 1);
    ctx.fillStyle = "rgba(0, 0, 0, 0.3)";
    ctx.beginPath();
    ctx.arc(x + 3, y + 5, r, 0, Math.PI * 2);
    ctx.fill();
    const color = player() && player().computer ? ["#7dd3fc", "#1e40af"] : ["#f0abfc", "#6b21a8"];
    const shine = ctx.createRadialGradient(x - 7, y - 8, 2, x, y, r);
    shine.addColorStop(0, "#ffffff");
    shine.addColorStop(0.2, color[0]);
    shine.addColorStop(1, color[1]);
    ctx.fillStyle = shine;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#1a1030";
    [[-5, -5], [5, -5], [0, 6]].forEach(function ([dx, dy]) {
        ctx.beginPath();
        ctx.arc(x + dx, y + dy, 2.6, 0, Math.PI * 2);
        ctx.fill();
    });
}

// A message on the lane, so it is seen on a phone too, where the text under
// the lane may be off the screen. Long ones are split over a few lines.
function drawBanner() {
    if ((phase !== "pause" && phase !== "over") || !banner) {
        return;
    }
    ctx.font = "bold 24px Arial";
    const lines = [];
    banner.split(" ").forEach(function (word) {
        const last = lines[lines.length - 1];
        if (last && ctx.measureText(last + " " + word).width < LANE_RIGHT - LANE_LEFT - 30) {
            lines[lines.length - 1] = last + " " + word;
        } else {
            lines.push(word);
        }
    });
    const height = lines.length * 30 + 20;
    const top = 330 - height / 2;
    ctx.fillStyle = "rgba(20, 24, 36, 0.85)";
    ctx.beginPath();
    ctx.roundRect(LANE_LEFT - 10, top, LANE_RIGHT - LANE_LEFT + 20, height, 12);
    ctx.fill();
    ctx.fillStyle = "#ffd23f";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    lines.forEach(function (line, k) {
        ctx.fillText(line, CENTER, top + 25 + k * 30);
    });
    ctx.textBaseline = "alphabetic";
}

// Your swipe, while you make it.
function drawSwipe() {
    if (!swipe || swipe.points.length < 2) {
        return;
    }
    ctx.strokeStyle = "rgba(255, 210, 63, 0.8)";
    ctx.lineWidth = 4;
    ctx.lineCap = "round";
    ctx.beginPath();
    swipe.points.forEach(function (p, k) {
        if (k === 0) {
            ctx.moveTo(p.x, p.y);
        } else {
            ctx.lineTo(p.x, p.y);
        }
    });
    ctx.stroke();
}

function draw() {
    drawLane();
    world.pins.forEach(function (p) {
        if (!p.gone && p.down) {
            drawPin(p);
        }
    });
    world.pins.forEach(function (p) {
        if (!p.gone && !p.down) {
            drawPin(p);
        }
    });
    if (world.ball && !world.ball.gone) {
        drawBall(world.ball.x, world.ball.y, world.ball.gutter);
    } else if (phase === "aim") {
        drawBall(ballX, BALL_Y, false);
    }
    drawSwipe();
    drawBanner();
}

// --- The loop ------------------------------------------------------------

let lastTime = performance.now();
let leftover = 0;

function update() {
    if (phase !== "rolling") {
        return;
    }
    const events = { hits: 0, gutter: false };
    physicsStep(world, events);
    rollSteps++;
    if (events.hits > 0.5) {
        clatter(events.hits);
    }
    if (rumble && world.ball && !world.ball.gone) {
        rumble.volume.gain.value = world.ball.gutter ? 0.06 : 0.12;
    } else if (rumble) {
        stopRumble();
    }
    if (settled(world) || rollSteps > 900) {
        afterRoll();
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

// --- Swiping -------------------------------------------------------------

function lanePosition(event) {
    const box = canvas.getBoundingClientRect();
    return { x: (event.clientX - box.left) * WIDTH / box.width, y: (event.clientY - box.top) * HEIGHT / box.height, t: event.timeStamp };
}

function yourTurn() {
    return phase === "aim" && !player().computer;
}

// Press on the ball to swipe it. Press elsewhere below the foul line to
// move the ball sideways first.
canvas.addEventListener("pointerdown", function (event) {
    startAudio();
    if (!yourTurn()) {
        return;
    }
    const p = lanePosition(event);
    canvas.setPointerCapture(event.pointerId);
    if (Math.hypot(p.x - ballX, p.y - BALL_Y) < BALL_RADIUS * 2) {
        swipe = { points: [p] };
    } else if (p.y > FOUL_Y) {
        placing = true;
        ballX = Math.max(LANE_LEFT + BALL_RADIUS, Math.min(LANE_RIGHT - BALL_RADIUS, p.x));
    }
});

canvas.addEventListener("pointermove", function (event) {
    const p = lanePosition(event);
    if (swipe) {
        swipe.points.push(p);
    } else if (placing) {
        ballX = Math.max(LANE_LEFT + BALL_RADIUS, Math.min(LANE_RIGHT - BALL_RADIUS, p.x));
    }
});

canvas.addEventListener("pointerup", function (event) {
    placing = false;
    if (!swipe) {
        return;
    }
    const points = swipe.points;
    swipe = null;
    const throwIt = readSwipe(points);
    if (throwIt && yourTurn()) {
        roll(ballX, throwIt.speed, throwIt.angle, throwIt.spin);
    }
});

canvas.addEventListener("pointercancel", function () {
    swipe = null;
    placing = false;
});

// Turn a swipe into a throw. The way comes from the first half of the
// swipe, and the speed from its last part. The spin comes from how much the
// swipe turns: the way at the end, compared with the way at the start. So
// a swipe that curves right at the end sends the ball off straight, and it
// hooks right near the pins.
function readSwipe(points) {
    if (points.length < 3) {
        return null;
    }
    const first = points[0];
    const last = points[points.length - 1];
    if (first.y - last.y < 40) {
        return null;   // not up the lane
    }
    let k = points.length - 1;
    while (k > 0 && last.t - points[k - 1].t < 100) {
        k--;
    }
    const from = points[Math.max(0, k - 1)];
    const ms = Math.max(1, last.t - from.t);
    const speed = Math.hypot(last.x - from.x, last.y - from.y) / ms * STEP * 0.5;
    const middle = points[Math.floor(points.length / 2)];
    const startWay = Math.atan2(middle.x - first.x, first.y - middle.y);
    const endWay = Math.atan2(last.x - from.x, from.y - last.y);
    const angle = startWay;
    return {
        speed: Math.max(MIN_SPEED, Math.min(MAX_SPEED, speed)),
        angle: Math.max(-MAX_ANGLE, Math.min(MAX_ANGLE, angle)),
        spin: Math.max(-1, Math.min(1, (endWay - startWay) / 0.35))
    };
}

restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// --- Start ---------------------------------------------------------------

newGame();
draw();
requestAnimationFrame(gameLoop);
