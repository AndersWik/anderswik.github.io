/*
 * Pool: a game of 8-ball for one player. The first ball you pot decides
 * your group: solids (1-7) or stripes (9-15). Pot all of your group, then
 * the black 8. Pot the 8 too early and you lose.
 *
 *   mouse        aim (the line shows where the white ball goes)
 *   hold button  build up power
 *   let go       shoot
 *   P / Esc      pause / menu
 *   M            sound on / off
 *
 * It looks like the casino games: green felt in a wooden rail, shiny
 * balls, and a cue stick that pulls back as you build up power. The
 * score, the shots and the potted balls are shown under the table.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;        // one update step, in milliseconds
const BALL_RADIUS = 10;
const POCKET_RADIUS = 22;
const FRICTION = 0.985;        // speed kept each step
const MAX_SPEED = 14;          // pixels a step at full power
const CHARGE_STEPS = 90;       // steps to build up full power
const CUE_START = { x: 200, y: 200 };

// The order of the balls in the triangle, row by row. The 8 is in the
// middle, and the two back corners are one solid and one stripe.
const RACK = [1, 9, 2, 10, 8, 3, 11, 4, 12, 5, 13, 6, 14, 15, 7];

const COLORS = [
    "white", "#f2c500", "#1f4fd1", "#d42020", "#6a2c91", "#f07c00",
    "#138a36", "#7a1f1f", "black"
];

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const FONT = "'Ubuntu', Arial, sans-serif";

// --- Elements on the page ------------------------------------------------

const scoreText = document.getElementById("score");
const shotsText = document.getElementById("shots");
const groupText = document.getElementById("group");
const pottedBox = document.getElementById("potted");
const newGameButton = document.getElementById("new-game");

// Six pockets: the four corners and the middle of the long sides.
const POCKETS = [
    { x: 0, y: 0 }, { x: WIDTH / 2, y: 0 }, { x: WIDTH, y: 0 },
    { x: 0, y: HEIGHT }, { x: WIDTH / 2, y: HEIGHT }, { x: WIDTH, y: HEIGHT }
];

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, playing, paused, won, gameOver
let gameStarted = false;

let balls = [];        // { number, x, y, vx, vy, potted }
let group = null;      // null, "solids" or "stripes"
let score = 0;
let shots = 0;
let message = "";      // why the game ended

let mouseX = WIDTH / 2;
let mouseY = HEIGHT / 2;
let charging = false;
let power = 0;         // 0 to 1
let potted = [];       // the numbers of the balls potted, in order
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first click or key press

// --- Starting ------------------------------------------------------------

function newBall(number, x, y) {
    return { number: number, x: x, y: y, vx: 0, vy: 0, potted: false };
}

function newGame() {
    balls = [newBall(0, CUE_START.x, CUE_START.y)];

    // Five rows: 1 ball, then 2, 3, 4 and 5. Each row is a little further
    // right, and half a ball lower at the top. The 1 px gap stops the balls
    // from touching before the first shot.
    let index = 0;
    for (let row = 0; row < 5; row++) {
        for (let col = 0; col <= row; col++) {
            const x = 580 + row * (BALL_RADIUS * 2 * 0.87 + 1);
            const y = HEIGHT / 2 + (col - row / 2) * (BALL_RADIUS * 2 + 1);
            balls.push(newBall(RACK[index], x, y));
            index++;
        }
    }

    group = null;
    score = 0;
    shots = 0;
    potted = [];
    showPotted();
    charging = false;
    power = 0;
    gameStarted = true;
    screen = "playing";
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

// Browsers only allow sound after the player has clicked or pressed
// something.
function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// --- Helpers -------------------------------------------------------------

function cueBall() {
    return balls[0];
}

function groupOf(number) {
    if (number >= 1 && number <= 7) {
        return "solids";
    }
    if (number >= 9) {
        return "stripes";
    }
    return null;   // the white ball and the 8
}

function allStopped() {
    return balls.every(function (ball) {
        return ball.potted || (ball.vx === 0 && ball.vy === 0);
    });
}

function ballsLeft(whichGroup) {
    return balls.filter(function (ball) {
        return !ball.potted && groupOf(ball.number) === whichGroup;
    }).length;
}

// --- Shooting ------------------------------------------------------------

function shoot() {
    const cue = cueBall();
    const dx = mouseX - cue.x;
    const dy = mouseY - cue.y;
    const distance = Math.hypot(dx, dy);
    if (distance > 0 && power > 0) {
        cue.vx = dx / distance * power * MAX_SPEED;
        cue.vy = dy / distance * power * MAX_SPEED;
        shots++;
        tone(900, 500, 0.05, "triangle", 0.1 + power * 0.2);   // the tip of the cue
    }
    charging = false;
    power = 0;
}

// --- Physics -------------------------------------------------------------

function bounceOffCushions(ball) {
    const before = Math.abs(ball.vx) + Math.abs(ball.vy);
    let hit = 0;
    if (ball.x < BALL_RADIUS) {
        ball.x = BALL_RADIUS;
        hit = Math.max(hit, -ball.vx);
        ball.vx = Math.abs(ball.vx);
    } else if (ball.x > WIDTH - BALL_RADIUS) {
        ball.x = WIDTH - BALL_RADIUS;
        hit = Math.max(hit, ball.vx);
        ball.vx = -Math.abs(ball.vx);
    }
    if (ball.y < BALL_RADIUS) {
        ball.y = BALL_RADIUS;
        hit = Math.max(hit, -ball.vy);
        ball.vy = Math.abs(ball.vy);
    } else if (ball.y > HEIGHT - BALL_RADIUS) {
        ball.y = HEIGHT - BALL_RADIUS;
        hit = Math.max(hit, ball.vy);
        ball.vy = -Math.abs(ball.vy);
    }
    // A soft thump, if the ball was going into the cushion.
    if (hit > 0.5 && before > 0) {
        tone(140, 90, 0.08, "sine", Math.min(0.3, hit * 0.03));
    }
}

// Two balls of the same weight hit each other.
function collide(a, b) {
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const distance = Math.hypot(dx, dy);
    if (distance === 0 || distance >= BALL_RADIUS * 2) {
        return;
    }

    // nx, ny: one pixel long, pointing from a to b.
    const nx = dx / distance;
    const ny = dy / distance;

    // Push them apart so they don't overlap.
    const overlap = (BALL_RADIUS * 2 - distance) / 2;
    a.x -= nx * overlap;
    a.y -= ny * overlap;
    b.x += nx * overlap;
    b.y += ny * overlap;

    // How fast they move towards each other, along the line between them.
    const closing = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
    if (closing <= 0) {
        return;   // already moving apart
    }

    // The click of two balls: louder for a harder hit.
    tone(2200, 1500, 0.04, "triangle", Math.min(0.35, closing * 0.04));

    // Swap that part of their speeds: a gives it to b.
    a.vx -= closing * nx;
    a.vy -= closing * ny;
    b.vx += closing * nx;
    b.vy += closing * ny;
}

function checkPockets(ball) {
    const inPocket = POCKETS.some(function (pocket) {
        return Math.hypot(ball.x - pocket.x, ball.y - pocket.y) < POCKET_RADIUS;
    });
    if (!inPocket) {
        return;
    }
    ball.potted = true;
    ball.vx = 0;
    ball.vy = 0;
    tone(320, 110, 0.25, "sine", 0.3);   // the clunk of a ball dropping in

    if (ball.number === 0) {
        // The white ball: a foul. It comes back when everything stops.
        score = Math.max(0, score - 1);
        tone(150, 140, 0.4, "square", 0.08, 0.15);   // a low buzz
    } else if (ball.number === 8) {
        if (group !== null && ballsLeft(group) === 0) {
            score += 10;
            message = "You potted the 8 in " + shots + " shots!";
            screen = "won";
            [523, 659, 784, 1047].forEach(function (note, i) {
                tone(note, note, i === 3 ? 0.6 : 0.15, "triangle", 0.25, 0.3 + i * 0.15);
            });
        } else {
            message = "The 8 went in too early.";
            screen = "gameOver";
        }
    } else {
        potted.push(ball.number);
        showPotted();
        if (group === null) {
            group = groupOf(ball.number);   // the first ball decides
        }
        if (groupOf(ball.number) === group) {
            score++;
        }
    }
}

// --- Update --------------------------------------------------------------

// One step of the game: about 1/60 of a second. The balls move in two half
// steps, so a fast ball can't jump through another one.
function update() {
    if (charging) {
        power = Math.min(1, power + 1 / CHARGE_STEPS);
    }

    const moving = balls.filter(function (ball) {
        return !ball.potted;
    });
    for (let half = 0; half < 2; half++) {
        moving.forEach(function (ball) {
            ball.x += ball.vx / 2;
            ball.y += ball.vy / 2;
            bounceOffCushions(ball);
        });
        for (let i = 0; i < moving.length; i++) {
            for (let j = i + 1; j < moving.length; j++) {
                collide(moving[i], moving[j]);
            }
        }
    }

    moving.forEach(function (ball) {
        ball.vx *= FRICTION;
        ball.vy *= FRICTION;
        if (Math.hypot(ball.vx, ball.vy) < 0.05) {
            ball.vx = 0;
            ball.vy = 0;
        }
        if (screen === "playing") {
            checkPockets(ball);
        }
    });

    // A potted white ball comes back when everything has stopped.
    if (cueBall().potted && allStopped()) {
        const cue = cueBall();
        cue.potted = false;
        cue.x = CUE_START.x;
        cue.y = CUE_START.y;
    }
}

// --- Drawing -------------------------------------------------------------

function drawText(text, x, y, size, color, align) {
    ctx.fillStyle = color || "white";
    ctx.font = "bold " + size + "px " + FONT;
    ctx.textAlign = align || "center";
    ctx.fillText(text, x, y);
}

function colorOf(number) {
    // Stripes have the same colors as solids: 9 is like 1, 10 like 2...
    return COLORS[number > 8 ? number - 8 : number];
}

// A ball: a soft shadow, the ball in its color (a stripe is white with a
// colored band), the number on a small white disc, and a shine at the top
// left, where the light is.
function drawBall(ball) {
    const x = ball.x;
    const y = ball.y;
    const r = BALL_RADIUS;
    const color = colorOf(ball.number);

    ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
    ctx.beginPath();
    ctx.arc(x + 2.5, y + 3, r, 0, Math.PI * 2);
    ctx.fill();

    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fillStyle = ball.number >= 9 || ball.number === 0 ? "#f7f3e8" : color;
    ctx.fill();

    // A stripe: the colored ball, but only inside a band across the middle.
    if (ball.number >= 9) {
        ctx.save();
        ctx.beginPath();
        ctx.rect(x - r, y - r / 2, r * 2, r);
        ctx.clip();
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fillStyle = color;
        ctx.fill();
        ctx.restore();
    }

    if (ball.number > 0) {
        ctx.fillStyle = "#f7f3e8";
        ctx.beginPath();
        ctx.arc(x, y, r * 0.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#111111";
        ctx.font = "bold 7px Arial";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(ball.number, x, y + 0.5);
        ctx.textBaseline = "alphabetic";
    }

    // Light on a round ball: white at the top left, fading out, and a
    // little darker at the bottom right.
    const shine = ctx.createRadialGradient(x - r * 0.4, y - r * 0.45, 0, x, y, r);
    shine.addColorStop(0, "rgba(255, 255, 255, 0.85)");
    shine.addColorStop(0.3, "rgba(255, 255, 255, 0.1)");
    shine.addColorStop(1, "rgba(0, 0, 0, 0.3)");
    ctx.fillStyle = shine;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
}

// The felt, lighter in the middle like under a lamp, with the cushions
// a darker green along the edges, and the six pockets.
function drawTable() {
    const felt = ctx.createRadialGradient(WIDTH / 2, HEIGHT / 2, 60, WIDTH / 2, HEIGHT / 2, WIDTH * 0.6);
    felt.addColorStop(0, "#2f8a5b");
    felt.addColorStop(1, "#1b5a3a");
    ctx.fillStyle = felt;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    // The cushions: a band along each edge that gets darker towards it.
    [[0, 0, WIDTH, 10, 0, 0, 0, 10], [0, HEIGHT - 10, WIDTH, 10, 0, HEIGHT, 0, HEIGHT - 10],
        [0, 0, 10, HEIGHT, 0, 0, 10, 0], [WIDTH - 10, 0, 10, HEIGHT, WIDTH, 0, WIDTH - 10, 0]].forEach(function (c) {
        const band = ctx.createLinearGradient(c[4], c[5], c[6], c[7]);
        band.addColorStop(0, "rgba(0, 0, 0, 0.45)");
        band.addColorStop(1, "rgba(0, 0, 0, 0)");
        ctx.fillStyle = band;
        ctx.fillRect(c[0], c[1], c[2], c[3]);
    });

    // The head string and the spot, faint lines on the felt.
    ctx.strokeStyle = "rgba(255, 255, 255, 0.12)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(CUE_START.x, 12);
    ctx.lineTo(CUE_START.x, HEIGHT - 12);
    ctx.stroke();
    ctx.fillStyle = "rgba(255, 255, 255, 0.25)";
    ctx.beginPath();
    ctx.arc(580, HEIGHT / 2, 2.5, 0, Math.PI * 2);
    ctx.fill();

    POCKETS.forEach(function (pocket) {
        // A deep hole: black in the middle, with a leather rim.
        const hole = ctx.createRadialGradient(pocket.x, pocket.y, 4, pocket.x, pocket.y, POCKET_RADIUS);
        hole.addColorStop(0, "#000000");
        hole.addColorStop(0.75, "#0b0b0b");
        hole.addColorStop(1, "#2a1a10");
        ctx.fillStyle = hole;
        ctx.beginPath();
        ctx.arc(pocket.x, pocket.y, POCKET_RADIUS, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "#5a3a22";
        ctx.lineWidth = 3;
        ctx.stroke();
    });
}

// Where would the white ball go? Follow its line until it would touch
// another ball (their centers 2 radii apart) or a cushion, and return how
// far that is, and which ball it hits, if any.
function aim(cue, nx, ny) {
    let distance = Infinity;
    if (nx > 0) {
        distance = Math.min(distance, (WIDTH - BALL_RADIUS - cue.x) / nx);
    } else if (nx < 0) {
        distance = Math.min(distance, (BALL_RADIUS - cue.x) / nx);
    }
    if (ny > 0) {
        distance = Math.min(distance, (HEIGHT - BALL_RADIUS - cue.y) / ny);
    } else if (ny < 0) {
        distance = Math.min(distance, (BALL_RADIUS - cue.y) / ny);
    }
    let target = null;
    const reach = BALL_RADIUS * 2;
    balls.forEach(function (ball) {
        if (ball === cue || ball.potted) {
            return;
        }
        // How far along the line the ball is, and how far beside it.
        const fx = ball.x - cue.x;
        const fy = ball.y - cue.y;
        const along = fx * nx + fy * ny;
        const beside = fx * fx + fy * fy - along * along;
        if (along <= 0 || beside > reach * reach) {
            return;
        }
        const touch = along - Math.sqrt(reach * reach - beside);
        if (touch < distance) {
            distance = touch;
            target = ball;
        }
    });
    return { distance: distance, target: target };
}

// The aiming aids: a dotted line to a ghost ball where the white ball will
// touch the first ball, and a short line showing where that ball will go.
function drawAim(cue, nx, ny) {
    const result = aim(cue, nx, ny);
    const gx = cue.x + nx * result.distance;
    const gy = cue.y + ny * result.distance;
    ctx.strokeStyle = "rgba(255, 255, 255, 0.55)";
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 6]);
    ctx.beginPath();
    ctx.moveTo(cue.x, cue.y);
    ctx.lineTo(gx, gy);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.arc(gx, gy, BALL_RADIUS, 0, Math.PI * 2);
    ctx.stroke();
    if (result.target !== null) {
        // The struck ball goes off along the line between the two centers.
        const tx = result.target.x - gx;
        const ty = result.target.y - gy;
        const length = Math.hypot(tx, ty) || 1;
        ctx.strokeStyle = "rgba(255, 230, 150, 0.8)";
        ctx.beginPath();
        ctx.moveTo(result.target.x, result.target.y);
        ctx.lineTo(result.target.x + tx / length * 45, result.target.y + ty / length * 45);
        ctx.stroke();
    }
}

// The cue stick lies behind the white ball, pointing at it. The more
// power, the further it is pulled back.
function drawCue(cue, nx, ny) {
    const gap = BALL_RADIUS + 6 + power * 50;
    const tipX = cue.x - nx * gap;
    const tipY = cue.y - ny * gap;
    const buttX = tipX - nx * 320;
    const buttY = tipY - ny * 320;
    ctx.lineCap = "round";
    // Its shadow on the felt.
    ctx.strokeStyle = "rgba(0, 0, 0, 0.3)";
    ctx.lineWidth = 7;
    ctx.beginPath();
    ctx.moveTo(tipX + 4, tipY + 5);
    ctx.lineTo(buttX + 4, buttY + 5);
    ctx.stroke();
    // The wood: light maple at the front, dark at the back.
    const wood = ctx.createLinearGradient(tipX, tipY, buttX, buttY);
    wood.addColorStop(0, "#f1dcae");
    wood.addColorStop(0.6, "#c89a5a");
    wood.addColorStop(0.62, "#3b2414");
    wood.addColorStop(1, "#24160c");
    ctx.strokeStyle = wood;
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(tipX - nx * 6, tipY - ny * 6);
    ctx.lineTo(buttX, buttY);
    ctx.stroke();
    // The white ferrule and the blue chalked tip.
    ctx.lineWidth = 5;
    ctx.strokeStyle = "#f7f3e8";
    ctx.beginPath();
    ctx.moveTo(tipX - nx * 2, tipY - ny * 2);
    ctx.lineTo(tipX - nx * 6, tipY - ny * 6);
    ctx.stroke();
    ctx.strokeStyle = "#3a6fb0";
    ctx.beginPath();
    ctx.moveTo(tipX, tipY);
    ctx.lineTo(tipX - nx * 2, tipY - ny * 2);
    ctx.stroke();
    ctx.lineCap = "butt";
}

// The power meter in the corner: green to yellow to red.
function drawPower() {
    ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
    ctx.beginPath();
    ctx.roundRect(24, HEIGHT - 32, 160, 12, 6);
    ctx.fill();
    if (power > 0) {
        const bar = ctx.createLinearGradient(24, 0, 184, 0);
        bar.addColorStop(0, "#7ddc6a");
        bar.addColorStop(0.6, "#f2c500");
        bar.addColorStop(1, "#e53935");
        ctx.fillStyle = bar;
        ctx.beginPath();
        ctx.roundRect(24, HEIGHT - 32, 160 * power, 12, 6);
        ctx.fill();
    }
    drawText("Power", 24, HEIGHT - 38, 12, "rgba(255, 255, 255, 0.7)", "left");
}

function drawWorld() {
    drawTable();
    balls.forEach(function (ball) {
        if (!ball.potted) {
            drawBall(ball);
        }
    });
}

// Aim, cue and power, only while you can shoot.
function drawShooting() {
    const cue = cueBall();
    if (!allStopped() || cue.potted) {
        return;
    }
    const dx = mouseX - cue.x;
    const dy = mouseY - cue.y;
    const distance = Math.hypot(dx, dy) || 1;
    drawAim(cue, dx / distance, dy / distance);
    drawCue(cue, dx / distance, dy / distance);
    drawPower();
}

// Score, shots and group, under the table, only when they change.
function showScore() {
    const texts = [[scoreText, String(score)], [shotsText, String(shots)],
        [groupText, group === null ? "Pot any ball" : group === "solids" ? "Solids" : "Stripes"]];
    texts.forEach(function (pair) {
        if (pair[0].textContent !== pair[1]) {
            pair[0].textContent = pair[1];
        }
    });
}

// The potted balls, as small balls in a row under the table.
function showPotted() {
    pottedBox.textContent = "";
    potted.forEach(function (number) {
        const chip = document.createElement("span");
        chip.className = number >= 9 ? "chip stripe" : "chip";
        chip.style.setProperty("--color", colorOf(number));
        chip.textContent = number;
        pottedBox.appendChild(chip);
    });
}

// A dark see-through layer over the table, with a message on it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(10, 30, 20, 0.7)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawText(title, WIDTH / 2, HEIGHT / 2 - 50, 40, "#e8b455");
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 28, 17, "rgba(255, 255, 255, 0.9)");
    });
}

function draw() {
    drawWorld();
    showScore();

    if (screen === "menu") {
        const lines = [
            "Aim with the mouse. Hold the button for power, let go to shoot.",
            "Pot your group, then the 8.",
            "Press Enter or New game to start   ·   M: sound " + (sound ? "on" : "off")
        ];
        if (gameStarted) {
            lines.push("Esc: back to the game");
        }
        drawMessage("8-Ball Pool", lines);
    } else if (screen === "playing") {
        drawShooting();
    } else if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "won") {
        drawMessage("You win!", [message, "Score: " + score, "Press Enter or New game to play again"]);
    } else if (screen === "gameOver") {
        drawMessage("Game over", [message, "Press Enter or New game to play again"]);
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
        if (screen === "playing") {
            update();
        }
        leftover -= STEP;
    }

    draw();
    requestAnimationFrame(gameLoop);
}

// --- Mouse and keyboard --------------------------------------------------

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

canvas.addEventListener("mousemove", function (event) {
    const position = canvasPosition(event);
    mouseX = position.x;
    mouseY = position.y;
});

// Only one shot at a time: wait until all the balls have stopped.
canvas.addEventListener("mousedown", function (event) {
    startAudio();
    if (screen === "playing" && event.button === 0 && allStopped() && !cueBall().potted) {
        event.preventDefault();
        charging = true;
        power = 0;
    }
});

// On the whole window, so letting go outside the canvas still shoots.
window.addEventListener("mouseup", function () {
    if (charging && screen === "playing") {
        shoot();
    }
    charging = false;
    power = 0;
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
    } else if (screen === "won" || screen === "gameOver") {
        if (key === "Enter") {
            newGame();
        } else if (key === "Escape") {
            gameStarted = false;
            screen = "menu";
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
