/*
 * Paddle: hit the ball back with your paddle. If it gets past the other
 * player, you get a point. First to five wins. Play against the computer,
 * or against a friend on the same keyboard.
 *
 *   1 player    W / S or arrow up / down
 *   2 players   left: W / S, right: arrow up / down
 *   P / Esc     pause / menu
 *   M           sound on / off
 *
 * It looks like the arcade game from 1972: a square ball, a net of
 * squares, scores made of blocks, and a short blip at every hit.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;       // one update step, in milliseconds
const WIN_SCORE = 5;
const PADDLE_WIDTH = 10;
const PADDLE_HEIGHT = 80;
const PADDLE_SPEED = 6;
const COMPUTER_SPEED = 4;     // slower than the ball, so it can miss
const BALL_RADIUS = 8;
const START_SPEED = 5;
const SPEED_UP = 0.4;         // faster after every hit...
const MAX_SPEED = 12;         // ...up to this
const SERVE_TIME = 60;        // steps to wait before a serve
const GLOW = "rgba(255, 255, 255, 0.7)";   // the soft light round everything, like an old TV

// The blips: how high (Hz) and how long (ms).
const PADDLE_SOUND = [460, 40];
const WALL_SOUND = [230, 30];
const POINT_SOUND = [490, 250];

// Letters and digits made of blocks: 1 is a block, 0 is empty.
const BLOCK_FONT = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["001", "001", "001", "001", "001"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "001", "001"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    "P": ["1110", "1001", "1110", "1000", "1000"],
    "A": ["0110", "1001", "1111", "1001", "1001"],
        "D": ["1110", "1001", "1001", "1001", "1110"],
    "E": ["1111", "1000", "1110", "1000", "1111"],
    "L": ["1000", "1000", "1000", "1000", "1111"]
};

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, controls, playing, paused, gameOver
let menuIndex = 0;
let gameStarted = false;
let twoPlayers = false;

const left = { x: 20, y: 0, score: 0 };
const right = { x: WIDTH - 20 - PADDLE_WIDTH, y: 0, score: 0 };
const ball = { x: 0, y: 0, dx: 0, dy: 0 };
let serveTimer = 0;    // steps left before the ball starts moving

const keys = {};       // keys held down right now
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first key press

const MENU_ITEMS = ["1 player", "2 players", "Controls"];

// --- Starting ------------------------------------------------------------

function newGame(withTwoPlayers) {
    twoPlayers = withTwoPlayers;
    left.score = 0;
    right.score = 0;
    left.y = (HEIGHT - PADDLE_HEIGHT) / 2;
    right.y = (HEIGHT - PADDLE_HEIGHT) / 2;
    gameStarted = true;
    serve(Math.random() < 0.5 ? 1 : -1);
    screen = "playing";
}

// Put the ball in the middle. After a short wait it goes towards
// "direction" (1 = right, -1 = left), at a random angle up to 30 degrees.
function serve(direction) {
    ball.x = WIDTH / 2;
    ball.y = HEIGHT / 2;
    const angle = (Math.random() - 0.5) * Math.PI / 3;
    ball.dx = direction * START_SPEED * Math.cos(angle);
    ball.dy = START_SPEED * Math.sin(angle);
    serveTimer = SERVE_TIME;
}

// --- Sound ---------------------------------------------------------------

// A short square-wave beep, the sound of the old arcade machines.
function beep(blip) {
    if (!sound || audio === null) {
        return;
    }
    const tone = audio.createOscillator();
    const volume = audio.createGain();
    tone.type = "square";
    tone.frequency.value = blip[0];
    volume.gain.value = 0.08;   // square waves are loud
    tone.connect(volume).connect(audio.destination);
    tone.start();
    tone.stop(audio.currentTime + blip[1] / 1000);
}

// --- Helpers -------------------------------------------------------------

function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
}

// Does the ball touch a paddle? The same test as in Brick Breaker.
function ballTouches(paddle) {
    const nearestX = clamp(ball.x, paddle.x, paddle.x + PADDLE_WIDTH);
    const nearestY = clamp(ball.y, paddle.y, paddle.y + PADDLE_HEIGHT);
    return Math.hypot(ball.x - nearestX, ball.y - nearestY) < BALL_RADIUS;
}

// Send the ball back. Where it hits the paddle decides the angle: the
// middle sends it straight, the ends at up to 50 degrees.
function bounceOff(paddle, direction) {
    const hit = clamp((ball.y - paddle.y) / PADDLE_HEIGHT, 0, 1);
    const angle = (hit - 0.5) * 2 * (50 * Math.PI / 180);
    const speed = Math.min(MAX_SPEED, Math.hypot(ball.dx, ball.dy) + SPEED_UP);
    ball.dx = direction * speed * Math.cos(angle);
    ball.dy = speed * Math.sin(angle);
    beep(PADDLE_SOUND);
}

// --- Update --------------------------------------------------------------

function movePlayer(paddle, upKeys, downKeys) {
    if (upKeys.some(function (key) { return keys[key]; })) {
        paddle.y -= PADDLE_SPEED;
    }
    if (downKeys.some(function (key) { return keys[key]; })) {
        paddle.y += PADDLE_SPEED;
    }
}

// The computer follows the ball once it is past the first third of the
// table and coming its way. Otherwise it goes back to the middle.
function moveComputer(paddle) {
    const coming = ball.dx > 0 && ball.x > WIDTH / 3;
    const target = coming ? ball.y : HEIGHT / 2;
    const middle = paddle.y + PADDLE_HEIGHT / 2;
    if (target < middle - 10) {
        paddle.y -= COMPUTER_SPEED;
    } else if (target > middle + 10) {
        paddle.y += COMPUTER_SPEED;
    }
}

function update() {
    if (twoPlayers) {
        movePlayer(left, ["w", "W"], ["s", "S"]);
        movePlayer(right, ["ArrowUp"], ["ArrowDown"]);
    } else {
        movePlayer(left, ["w", "W", "ArrowUp"], ["s", "S", "ArrowDown"]);
        moveComputer(right);
    }
    left.y = clamp(left.y, 0, HEIGHT - PADDLE_HEIGHT);
    right.y = clamp(right.y, 0, HEIGHT - PADDLE_HEIGHT);

    if (serveTimer > 0) {
        serveTimer--;
        return;
    }

    ball.x += ball.dx;
    ball.y += ball.dy;

    // Top and bottom: turn the ball away from the wall, if it is going
    // into it.
    if (ball.y < BALL_RADIUS && ball.dy < 0) {
        ball.dy = -ball.dy;
        beep(WALL_SOUND);
    } else if (ball.y > HEIGHT - BALL_RADIUS && ball.dy > 0) {
        ball.dy = -ball.dy;
        beep(WALL_SOUND);
    }

    // Paddles: only a ball on its way towards the paddle, and still in
    // front of it, bounces.
    if (ball.dx < 0 && ball.x > left.x && ballTouches(left)) {
        bounceOff(left, 1);
    } else if (ball.dx > 0 && ball.x < right.x + PADDLE_WIDTH && ballTouches(right)) {
        bounceOff(right, -1);
    }

    // Out at one side: a point to the other player. The next serve goes
    // towards the player who lost the point.
    if (ball.x < -BALL_RADIUS) {
        right.score++;
        beep(POINT_SOUND);
        serve(-1);
    } else if (ball.x > WIDTH + BALL_RADIUS) {
        left.score++;
        beep(POINT_SOUND);
        serve(1);
    }

    if (left.score === WIN_SCORE || right.score === WIN_SCORE) {
        screen = "gameOver";
    }
}

// --- Drawing -------------------------------------------------------------

// Text in capitals, in a plain typewriter font, like an arcade screen.
// Only white text glows: on grey text the glow would look blurry.
function drawText(text, x, y, size, color) {
    ctx.shadowBlur = color ? 0 : 8;
    ctx.fillStyle = color || "white";
    ctx.font = "bold " + size + "px 'Courier New', monospace";
    ctx.textAlign = "center";
    ctx.fillText(String(text).toUpperCase(), x, y);
}

// Text made of blocks, centered on x, with its top at y. "block" is the
// size of one block in pixels.
function drawBlocks(text, x, y, block) {
    const glyphs = String(text).split("").map(function (letter) { return BLOCK_FONT[letter]; });
    const width = glyphs.reduce(function (sum, glyph) { return sum + (glyph[0].length + 1) * block; }, -block);
    let left = x - width / 2;
    ctx.fillStyle = "white";
    glyphs.forEach(function (glyph) {
        glyph.forEach(function (row, r) {
            row.split("").forEach(function (cell, c) {
                if (cell === "1") {
                    ctx.fillRect(left + c * block, y + r * block, block, block);
                }
            });
        });
        left += (glyph[0].length + 1) * block;
    });
}

function drawWorld() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    // Everything white glows a little, like on an old TV.
    ctx.shadowColor = GLOW;
    ctx.shadowBlur = 8;

    // The net in the middle: a line of squares.
    ctx.fillStyle = "rgba(255, 255, 255, 0.5)";
    for (let y = 6; y < HEIGHT; y += 24) {
        ctx.fillRect(WIDTH / 2 - 3, y, 6, 12);
    }

    if (gameStarted) {
        drawBlocks(left.score, WIDTH / 4, 24, 10);
        drawBlocks(right.score, WIDTH * 3 / 4, 24, 10);

        ctx.fillStyle = "white";
        ctx.fillRect(left.x, left.y, PADDLE_WIDTH, PADDLE_HEIGHT);
        ctx.fillRect(right.x, right.y, PADDLE_WIDTH, PADDLE_HEIGHT);

        // The ball is a square, as in the arcade game from 1972.
        ctx.fillRect(ball.x - BALL_RADIUS, ball.y - BALL_RADIUS, BALL_RADIUS * 2, BALL_RADIUS * 2);
    }
    ctx.shadowBlur = 0;
}

function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.85)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.shadowColor = GLOW;
    ctx.shadowBlur = 8;
    drawText(title, WIDTH / 2, HEIGHT / 2 - 50, 36);
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 30, 18, "#bbbbbb");
    });
    ctx.shadowBlur = 0;
}

// The chosen item is white, with an arrow; the others are grey.
function drawMenu() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.shadowColor = GLOW;
    ctx.shadowBlur = 8;
    drawBlocks("PADDLE", WIDTH / 2, 60, 14);
    MENU_ITEMS.forEach(function (item, index) {
        const chosen = index === menuIndex;
        drawText((chosen ? "> " : "  ") + item + "  ", WIDTH / 2, 205 + index * 40, 24, chosen ? null : "#777777");
    });
    drawText("Arrow keys and Enter to choose", WIDTH / 2, HEIGHT - 44, 16, "#999999");
    drawText(gameStarted ? "Esc: back to the game   M: sound " + (sound ? "on" : "off") : "M: sound " + (sound ? "on" : "off"), WIDTH / 2, HEIGHT - 20, 16, "#999999");
    ctx.shadowBlur = 0;
}

function drawControls() {
    drawMessage("Controls", [
        "1 player: W / S or arrow up / down",
        "2 players: left W / S, right arrow up / down",
        "Pause: P      Menu: Esc",
        "Sound on / off: M",
        "",
        "Esc: back"
    ]);
}

function winnerText() {
    if (!twoPlayers) {
        return left.score === WIN_SCORE ? "You win!" : "The computer wins";
    }
    return left.score === WIN_SCORE ? "Left player wins!" : "Right player wins!";
}

function draw() {
    drawWorld();

    if (screen === "menu") {
        drawMenu();
    } else if (screen === "controls") {
        drawControls();
    } else if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "gameOver") {
        drawMessage(winnerText(), [left.score + " - " + right.score, "Press Enter to play again", "Press Esc for the menu"]);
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

// --- Keyboard ------------------------------------------------------------

document.addEventListener("keydown", function (event) {
    const key = event.key;
    keys[key] = true;

    // Browsers only allow sound after the player has pressed something.
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
    if (key === "m" || key === "M") {
        sound = !sound;
    }

    if (screen === "menu") {
        if (key === "ArrowUp") {
            menuIndex = (menuIndex + MENU_ITEMS.length - 1) % MENU_ITEMS.length;
        } else if (key === "ArrowDown") {
            menuIndex = (menuIndex + 1) % MENU_ITEMS.length;
        } else if (key === "Enter") {
            const item = MENU_ITEMS[menuIndex];
            if (item === "Controls") {
                screen = "controls";
            } else {
                newGame(item === "2 players");
            }
        } else if (key === "Escape" && gameStarted) {
            screen = "paused";
        }
    } else if (screen === "controls") {
        if (key === "Escape") {
            screen = "menu";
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
            newGame(twoPlayers);
        } else if (key === "Escape") {
            gameStarted = false;
            screen = "menu";
        }
    }
});

// Always note when a key is let go, whatever the screen. Otherwise a key
// let go during the pause would still count as held afterwards.
document.addEventListener("keyup", function (event) {
    keys[event.key] = false;
});

// If the window loses focus while a key is held, we never get its keyup.
window.addEventListener("blur", function () {
    for (const key in keys) {
        keys[key] = false;
    }
});

// --- Start ---------------------------------------------------------------

requestAnimationFrame(gameLoop);
