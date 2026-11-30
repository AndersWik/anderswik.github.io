/*
 * Plinko: drop a ball through rows of pegs. It bounces left and right, and
 * lands in a slot at the bottom. The slot says how many times your bet you
 * get back.
 *
 * The ball moves with a little physics: gravity pulls it down, and when it
 * hits a peg it bounces off. A loop runs 60 times a second, as in the
 * arcade games, and moves every ball a small step.
 */

// --- Settings ------------------------------------------------------------

const START_COINS = 100;
const BET_STEP = 10;
const MAX_BET = 100;
const SAVE_KEY = "plinko";

const ROWS = 12;            // rows of pegs
const SPACING = 28;         // pixels between two pegs, across and down
const TOP = 52;             // the first row of pegs
const PEG_RADIUS = 4;
const BALL_RADIUS = 7;
const GRAVITY = 0.2;        // added to the speed down, every step
const BOUNCE = 0.35;        // how much speed a bounce keeps
const AIR = 0.985;          // the speed sideways that is kept every step
const STEP = 1000 / 60;     // one update, in milliseconds

// What each slot pays, times the bet, from left to right. There is one
// more slot than there are pegs in the last row, minus one: 13.
const SLOTS = [10, 3, 1.5, 1, 0.8, 0.6, 0.3, 0.6, 0.8, 1, 1.5, 3, 10];

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const canvas = byId("board");
const ctx = canvas.getContext("2d");
const statusText = byId("status");
const betText = byId("bet");
const betMinus = byId("bet-minus");
const betPlus = byId("bet-plus");
const coinsText = byId("coins");
const dropButton = byId("drop");

const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const CENTER = WIDTH / 2;
const SLOT_TOP = TOP + (ROWS - 1) * SPACING + 18;   // where the slots start
const SLOT_HEIGHT = 34;

// --- State ---------------------------------------------------------------

let coins = START_COINS;
let bet = 10;
let balls = [];     // the balls on the board: { x, y, vx, vy, bet }
let flashes = [];   // slots that were just hit: { slot, time }
let time = 0;       // ms since the page opened

// --- Saving --------------------------------------------------------------

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved) {
            coins = saved.coins;
            bet = saved.bet;
        }
    } catch (error) {
        // Nothing saved: start with 100 coins.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ coins: coins, bet: bet }));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

// --- The pegs ------------------------------------------------------------

// Row r has r + 3 pegs, centered, so the pegs make a triangle. The last
// row has ROWS + 2 pegs, with ROWS + 1 gaps between them: the slots.
const PEGS = [];
for (let row = 0; row < ROWS; row++) {
    const count = row + 3;
    for (let i = 0; i < count; i++) {
        PEGS.push({ x: CENTER + (i - (count - 1) / 2) * SPACING, y: TOP + row * SPACING });
    }
}

// How far from the middle a ball may go at height y: just inside the
// outermost pegs, so no ball can fall past the side of the triangle.
function halfWidth(y) {
    const row = Math.max(0, (y - TOP) / SPACING);
    return (row + 2) / 2 * SPACING;
}

// The middle of slot "index" (0 is the left one).
function slotX(index) {
    return CENTER + (index - (SLOTS.length - 1) / 2) * SPACING;
}

// --- Moving the balls ----------------------------------------------------

function drop() {
    if (coins === 0 && balls.length === 0) {
        coins = START_COINS;
        bet = 10;
        save();
        statusText.textContent = "You have " + START_COINS + " new coins. Good luck!";
        showNumbers();
        return;
    }
    if (coins < bet) {
        statusText.textContent = coins === 0 ? "Wait for your balls to land." : "Not enough coins: make your bet smaller.";
        return;
    }
    coins -= bet;
    // Every ball starts at the top in the middle, a tiny bit to one side,
    // so no two balls fall the same way.
    balls.push({ x: CENTER + (Math.random() - 0.5) * 4, y: 12, vx: 0, vy: 0, bet: bet });
    save();
    showNumbers();
}

// One step for one ball. Returns the slot it landed in, or -1 if it is
// still falling.
function moveBall(ball) {
    ball.vy += GRAVITY;
    ball.vx *= AIR;
    ball.x += ball.vx;
    ball.y += ball.vy;

    // Bounce off any peg it touches.
    PEGS.forEach(function (peg) {
        const dx = ball.x - peg.x;
        const dy = ball.y - peg.y;
        const distance = Math.sqrt(dx * dx + dy * dy);
        const touch = BALL_RADIUS + PEG_RADIUS;
        if (distance < touch && distance > 0) {
            // The direction from the peg to the ball, as a line of length 1.
            const nx = dx / distance;
            const ny = dy / distance;
            // Move the ball out of the peg...
            ball.x = peg.x + nx * touch;
            ball.y = peg.y + ny * touch;
            // ...and, if it moves towards the peg, turn that part of its
            // speed around, a bit slower.
            const towards = ball.vx * nx + ball.vy * ny;
            if (towards < 0) {
                ball.vx -= (1 + BOUNCE) * towards * nx;
                ball.vy -= (1 + BOUNCE) * towards * ny;
                // A small random push, so a ball never balances on top of a peg.
                ball.vx += (Math.random() - 0.5) * 0.3;
            }
        }
    });

    // The sides of the triangle.
    const limit = halfWidth(ball.y) - BALL_RADIUS;
    if (ball.x < CENTER - limit) {
        ball.x = CENTER - limit;
        ball.vx = Math.abs(ball.vx) * BOUNCE;
    } else if (ball.x > CENTER + limit) {
        ball.x = CENTER + limit;
        ball.vx = -Math.abs(ball.vx) * BOUNCE;
    }

    if (ball.y >= SLOT_TOP + 6) {
        const index = Math.round((ball.x - CENTER) / SPACING + (SLOTS.length - 1) / 2);
        return Math.max(0, Math.min(SLOTS.length - 1, index));
    }
    return -1;
}

function update() {
    time += STEP;
    balls = balls.filter(function (ball) {
        const slot = moveBall(ball);
        if (slot === -1) {
            return true;
        }
        land(ball, slot);
        return false;
    });
    flashes = flashes.filter(function (flash) {
        return time - flash.time < 400;
    });
}

function land(ball, slot) {
    const win = Math.round(ball.bet * SLOTS[slot]);
    coins += win;
    flashes.push({ slot: slot, time: time });
    statusText.textContent = SLOTS[slot] + "x: you get " + win + " coins." +
        (coins === 0 && balls.length <= 1 ? " You are out of coins." : "");
    save();
    showNumbers();
}

// --- Drawing -------------------------------------------------------------

// The color of a slot: red for the big wins at the edges, through orange,
// to yellow in the middle.
function slotColor(index) {
    const fromMiddle = Math.abs(index - (SLOTS.length - 1) / 2) / ((SLOTS.length - 1) / 2);
    const hue = 50 - fromMiddle * 50;   // 50 is yellow, 0 is red
    return "hsl(" + hue + ", 90%, 55%)";
}

function draw() {
    ctx.clearRect(0, 0, WIDTH, HEIGHT);

    // The chute at the top, where the balls come in.
    ctx.fillStyle = "#e8b455";
    ctx.beginPath();
    ctx.moveTo(CENTER - 16, 0);
    ctx.lineTo(CENTER + 16, 0);
    ctx.lineTo(CENTER + 6, 16);
    ctx.lineTo(CENTER - 6, 16);
    ctx.closePath();
    ctx.fill();

    // The pegs: white, with a soft glow.
    ctx.fillStyle = "#ffffff";
    ctx.shadowColor = "rgba(255, 255, 255, 0.8)";
    ctx.shadowBlur = 6;
    PEGS.forEach(function (peg) {
        ctx.beginPath();
        ctx.arc(peg.x, peg.y, PEG_RADIUS, 0, Math.PI * 2);
        ctx.fill();
    });
    ctx.shadowBlur = 0;

    // The slots. A slot that was just hit jumps down and back.
    SLOTS.forEach(function (pays, index) {
        let jump = 0;
        flashes.forEach(function (flash) {
            if (flash.slot === index) {
                jump = Math.sin((time - flash.time) / 400 * Math.PI) * 6;
            }
        });
        const x = slotX(index) - SPACING / 2 + 1.5;
        ctx.fillStyle = slotColor(index);
        ctx.beginPath();
        ctx.roundRect(x, SLOT_TOP + jump, SPACING - 3, SLOT_HEIGHT, 5);
        ctx.fill();
        ctx.fillStyle = "#3a1a00";
        ctx.font = "bold " + (String(pays).length > 2 ? 10 : 12) + "px Arial";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(pays + "x", slotX(index), SLOT_TOP + jump + SLOT_HEIGHT / 2);
    });

    // The balls: shiny gold.
    balls.forEach(function (ball) {
        const shine = ctx.createRadialGradient(ball.x - 2, ball.y - 3, 1, ball.x, ball.y, BALL_RADIUS);
        shine.addColorStop(0, "#fff6c8");
        shine.addColorStop(0.5, "#ffcc33");
        shine.addColorStop(1, "#c98a00");
        ctx.fillStyle = shine;
        ctx.beginPath();
        ctx.arc(ball.x, ball.y, BALL_RADIUS, 0, Math.PI * 2);
        ctx.fill();
    });
}

function showNumbers() {
    betText.textContent = bet;
    coinsText.textContent = coins;
    betMinus.disabled = bet <= BET_STEP;
    betPlus.disabled = bet >= MAX_BET;
    dropButton.textContent = coins === 0 && balls.length === 0 ? "Start over" : "Drop";
}

function changeBet(change) {
    bet = Math.max(BET_STEP, Math.min(MAX_BET, bet + change));
    save();
    showNumbers();
}

// --- The loop ------------------------------------------------------------

// As in the arcade games: update in fixed steps, draw once per frame.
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

// --- Buttons -------------------------------------------------------------

dropButton.addEventListener("click", drop);
canvas.addEventListener("click", drop);
betMinus.addEventListener("click", function () { changeBet(-BET_STEP); });
betPlus.addEventListener("click", function () { changeBet(BET_STEP); });

// --- Start ---------------------------------------------------------------

load();
showNumbers();
requestAnimationFrame(gameLoop);
