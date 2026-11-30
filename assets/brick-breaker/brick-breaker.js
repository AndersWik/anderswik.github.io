/*
 * Brick Breaker: bounce the ball with the paddle and break all the bricks.
 * Some bricks drop a power-up; catch it with the paddle. Five levels,
 * with one more row of bricks on each. Lose every ball and it's game over.
 *
 *   Arrow left/right   move the paddle
 *   Space              launch the ball (and fire, with cannons)
 *   P / Esc            pause / menu
 *   M                  sound on / off
 *
 * It looks like an old arcade game: a wall of bricks in rainbow rows,
 * glowing lines on black, and a blip at every hit, in the style of
 * Rock Blaster.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;      // one update step, in milliseconds
const LAST_LEVEL = 5;
const COLUMNS = 8;
const BRICK_WIDTH = 75;
const BRICK_HEIGHT = 20;
const BRICK_GAP = 10;
const BALL_RADIUS = 10;
const PADDLE_SPEED = 7;
const POWER_UP_CHANCE = 0.2; // 20% of bricks drop a power-up

const POWER_UPS = [
    { type: "ball", color: "#ffffff", letter: "B", text: "An extra ball" },
    { type: "grow", color: "#33ccff", letter: "W", text: "A wider paddle" },
    { type: "slow", color: "#ffee33", letter: "S", text: "Slower balls" },
    { type: "cannons", color: "#ff4444", letter: "C", text: "Cannons: Space shoots" },
    { type: "up", color: "#33ff66", letter: "U", text: "All balls go up" }
];

const GLOW = 8;              // how far the light spreads round the lines
// The color of each row of bricks, top to bottom, like a rainbow.
const ROW_COLORS = ["#ff4d4d", "#ff9933", "#ffdd33", "#66ee66", "#33ccff", "#9977ff", "#ff66cc", "#dddddd", "#66ffcc"];

// --- Elements on the page ------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, controls, powerUps, playing, paused, levelDone, won, gameOver
let menuIndex = 0;
let gameStarted = false;

let paddle;
let balls = [];
let bricks = [];
let powerUps = [];     // falling power-ups
let bullets = [];
let score = 0;
let level = 1;

const keys = {};       // keys held down right now
let sparks = [];       // bits flying out of a broken brick: { x, y, dx, dy, life, color }
let steps = 0;         // steps since the page opened, for things that pulse and blink
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first key press

// Faint stars that twinkle, as in Rock Blaster.
const stars = [];
for (let i = 0; i < 70; i++) {
    stars.push({ x: Math.random() * WIDTH, y: Math.random() * HEIGHT, radius: Math.random() * 1.3, brightness: Math.random() * 0.5 });
}

const MENU_ITEMS = ["Start", "Controls", "Power-ups"];

// --- Starting ------------------------------------------------------------

function newBall() {
    // A ball that sits on the paddle until Space launches it.
    return { x: paddle.x + paddle.width / 2, y: paddle.y - BALL_RADIUS, dx: 0, dy: 0, launched: false, trail: [] };
}

function newGame() {
    score = 0;
    level = 1;
    gameStarted = true;
    startLevel();
}

function startLevel() {
    paddle = { x: WIDTH / 2 - 50, y: HEIGHT - 20, width: 100, height: 10, cannons: false };
    balls = [newBall()];
    powerUps = [];
    bullets = [];
    sparks = [];

    // One more row of bricks on each level, centered on the screen.
    bricks = [];
    const rows = 4 + level;
    const left = (WIDTH - COLUMNS * (BRICK_WIDTH + BRICK_GAP) + BRICK_GAP) / 2;
    for (let row = 0; row < rows; row++) {
        for (let col = 0; col < COLUMNS; col++) {
            bricks.push({
                x: left + col * (BRICK_WIDTH + BRICK_GAP),
                y: 50 + row * (BRICK_HEIGHT + BRICK_GAP),
                row: row
            });
        }
    }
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

// A short square-wave blip, like the old arcade machines.
function blip(pitch, seconds) {
    tone(pitch, pitch, seconds, "square", 0.06);
}

// --- Sparks --------------------------------------------------------------

function burst(x, y, count, color) {
    for (let i = 0; i < count; i++) {
        const angle = Math.random() * Math.PI * 2;
        const speed = 0.5 + Math.random() * 2.5;
        sparks.push({ x: x, y: y, dx: Math.cos(angle) * speed, dy: Math.sin(angle) * speed, life: 1, color: color });
    }
}

// Sparks keep flying on every screen but the pause.
function moveSparks() {
    sparks.forEach(function (spark) {
        spark.x += spark.dx;
        spark.y += spark.dy;
        spark.dy += 0.05;   // they fall a little
        spark.life -= 0.03;
    });
    sparks = sparks.filter(function (spark) { return spark.life > 0; });
}

// --- Helpers -------------------------------------------------------------

function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
}

// Does a circle touch a rectangle? Find the point of the rectangle that is
// closest to the center of the circle, and see if it is inside the circle.
function circleTouchesRect(ball, rect, width, height) {
    const nearestX = clamp(ball.x, rect.x, rect.x + width);
    const nearestY = clamp(ball.y, rect.y, rect.y + height);
    return Math.hypot(ball.x - nearestX, ball.y - nearestY) < BALL_RADIUS;
}

function pointInBrick(x, y, brick) {
    return x >= brick.x && x <= brick.x + BRICK_WIDTH && y >= brick.y && y <= brick.y + BRICK_HEIGHT;
}

function breakBrick(brick) {
    bricks.splice(bricks.indexOf(brick), 1);
    score += 10;
    // Sparks in the brick's color, and a blip: higher for higher rows.
    const color = ROW_COLORS[brick.row % ROW_COLORS.length];
    burst(brick.x + BRICK_WIDTH / 2, brick.y + BRICK_HEIGHT / 2, 10, color);
    blip(1000 - brick.row * 70, 0.06);
    if (Math.random() < POWER_UP_CHANCE) {
        const kind = POWER_UPS[Math.floor(Math.random() * POWER_UPS.length)];
        powerUps.push({ x: brick.x + BRICK_WIDTH / 2, y: brick.y, type: kind.type, color: kind.color });
    }
}

function pickUp(type) {
    tone(400, 1200, 0.25, "triangle", 0.2);
    if (type === "ball") {
        balls.push(newBall());
    } else if (type === "grow") {
        paddle.width = Math.min(200, paddle.width + 20);
    } else if (type === "slow") {
        balls.forEach(function (ball) {
            // Slower, but never slower than 3 pixels per step.
            const speed = Math.hypot(ball.dx, ball.dy);
            const factor = Math.max(0.8, 3 / (speed || 3));
            ball.dx *= factor;
            ball.dy *= factor;
        });
    } else if (type === "cannons") {
        paddle.cannons = true;
    } else if (type === "up") {
        balls.forEach(function (ball) {
            ball.dy = -Math.abs(ball.dy);
        });
    }
}

// --- Update --------------------------------------------------------------

function moveBall(ball) {
    if (!ball.launched) {
        // Ride on the paddle.
        ball.x = paddle.x + paddle.width / 2;
        ball.y = paddle.y - BALL_RADIUS;
        return;
    }

    // The last few places the ball was, for its trail.
    ball.trail.push({ x: ball.x, y: ball.y });
    if (ball.trail.length > 6) {
        ball.trail.shift();
    }

    ball.x += ball.dx;
    ball.y += ball.dy;

    // Walls: turn the ball away from the wall, only if it is going into
    // it. Then a ball that is a little inside the wall can't get stuck
    // turning back and forth, and each bounce blips once.
    if (ball.x < BALL_RADIUS && ball.dx < 0) {
        ball.dx = -ball.dx;
        blip(220, 0.03);
    } else if (ball.x > WIDTH - BALL_RADIUS && ball.dx > 0) {
        ball.dx = -ball.dx;
        blip(220, 0.03);
    }
    if (ball.y < BALL_RADIUS && ball.dy < 0) {
        ball.dy = -ball.dy;
        blip(220, 0.03);
    }

    // Paddle: only when the ball is on its way down, its center is still
    // above the paddle, and it touches it. A ball that has already gone
    // past the paddle is lost. Where it hits decides the new direction:
    // the middle sends it straight up, the ends out at 45 degrees.
    if (ball.dy > 0 && ball.y < paddle.y && circleTouchesRect(ball, paddle, paddle.width, paddle.height)) {
        const hit = clamp((ball.x - paddle.x) / paddle.width, 0, 1); // 0 = left end, 1 = right end
        const angle = (hit - 0.5) * Math.PI / 2;
        const speed = Math.hypot(ball.dx, ball.dy);
        ball.dx = speed * Math.sin(angle);
        ball.dy = -speed * Math.cos(angle);
        blip(330, 0.05);
    }

    // Bricks: at most one per step. If the ball's center is beside the
    // brick it hit the side, so it turns sideways; otherwise up or down.
    const brick = bricks.find(function (b) {
        return circleTouchesRect(ball, b, BRICK_WIDTH, BRICK_HEIGHT);
    });
    if (brick) {
        if (ball.x < brick.x || ball.x > brick.x + BRICK_WIDTH) {
            ball.dx = -ball.dx;
        } else {
            ball.dy = -ball.dy;
        }
        breakBrick(brick);
    }
}

function update() {
    if (keys.ArrowLeft) {
        paddle.x -= PADDLE_SPEED;
    }
    if (keys.ArrowRight) {
        paddle.x += PADDLE_SPEED;
    }
    paddle.x = clamp(paddle.x, 0, WIDTH - paddle.width);

    balls.forEach(moveBall);
    balls = balls.filter(function (ball) {
        if (ball.y - BALL_RADIUS < HEIGHT) {
            return true;
        }
        tone(400, 80, 0.5, "triangle", 0.2);   // gone below the bottom: a falling tone
        return false;
    });

    bullets = bullets.filter(function (bullet) {
        bullet.y -= 6;
        const brick = bricks.find(function (b) {
            return pointInBrick(bullet.x, bullet.y, b);
        });
        if (brick) {
            breakBrick(brick);
            return false;
        }
        return bullet.y > 0;
    });

    powerUps = powerUps.filter(function (powerUp) {
        powerUp.y += 2;
        const caught = powerUp.y + 20 >= paddle.y && powerUp.y <= paddle.y + paddle.height &&
            powerUp.x >= paddle.x && powerUp.x <= paddle.x + paddle.width;
        if (caught) {
            pickUp(powerUp.type);
            return false;
        }
        return powerUp.y < HEIGHT;
    });

    if (bricks.length === 0) {
        screen = level === LAST_LEVEL ? "won" : "levelDone";
        // Three notes going up: well done!
        [523, 659, 784].forEach(function (note, i) {
            tone(note, note, 0.15, "square", 0.05, i * 0.12);
        });
    } else if (balls.length === 0) {
        screen = "gameOver";
    }
}

// Space: launch the balls on the paddle, and fire the cannons.
function pressSpace() {
    balls.forEach(function (ball) {
        if (!ball.launched) {
            ball.launched = true;
            ball.dx = 4;
            ball.dy = -4;
        }
    });
    if (paddle.cannons) {
        bullets.push({ x: paddle.x + 12, y: paddle.y - 10 });
        bullets.push({ x: paddle.x + paddle.width - 12, y: paddle.y - 10 });
        tone(900, 200, 0.12, "square", 0.04);
    }
}

// --- Drawing -------------------------------------------------------------

// Text in capitals, in a plain typewriter font, like an arcade screen.
// Only white text glows: on colored or grey text the glow looks blurry.
function drawText(text, x, y, size, color, align) {
    ctx.shadowColor = "rgba(255, 255, 255, 0.7)";
    ctx.shadowBlur = color ? 0 : GLOW;
    ctx.fillStyle = color || "white";
    ctx.font = "bold " + size + "px 'Courier New', monospace";
    ctx.textAlign = align || "center";
    ctx.fillText(String(text).toUpperCase(), x, y);
    ctx.shadowBlur = 0;
}

// Thin lines that glow, like on an old vector screen: a shadow with no
// offset, only blur, in the same color.
function glow(color) {
    ctx.shadowColor = color;
    ctx.shadowBlur = GLOW;
}

// A brick: a glowing outline in its row's color, filled a little. The
// menu draws smaller ones, so the size can be given too.
function drawBrick(brick, width, height) {
    const w = width || BRICK_WIDTH;
    const h = height || BRICK_HEIGHT;
    const color = ROW_COLORS[brick.row % ROW_COLORS.length];
    ctx.globalAlpha = 0.25;
    ctx.fillStyle = color;
    ctx.fillRect(brick.x, brick.y, w, h);
    ctx.globalAlpha = 1;
    glow(color);
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.strokeRect(brick.x + 1, brick.y + 1, w - 2, h - 2);
    ctx.shadowBlur = 0;
}

function drawPaddle() {
    glow("#33ccff");
    ctx.strokeStyle = "#33ccff";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.roundRect(paddle.x, paddle.y, paddle.width, paddle.height, 5);
    ctx.stroke();
    if (paddle.cannons) {
        // Two small turrets, one at each end.
        ctx.strokeStyle = "#ff4444";
        glow("#ff4444");
        ctx.strokeRect(paddle.x + 8, paddle.y - 9, 8, 9);
        ctx.strokeRect(paddle.x + paddle.width - 16, paddle.y - 9, 8, 9);
    }
    ctx.shadowBlur = 0;
}

// A ball: a fading trail of where it was, then the bright ball.
function drawBall(ball) {
    ball.trail.forEach(function (spot, i) {
        ctx.fillStyle = "rgba(255, 255, 255, " + (i + 1) * 0.04 + ")";
        ctx.beginPath();
        ctx.arc(spot.x, spot.y, BALL_RADIUS * (0.5 + i * 0.08), 0, Math.PI * 2);
        ctx.fill();
    });
    glow("white");
    ctx.fillStyle = "white";
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, BALL_RADIUS - 2, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
}

// A power-up: a ring in its color with its letter inside, that slowly
// pulses, brighter and dimmer.
function drawPowerUp(kind, x, y, radius) {
    ctx.globalAlpha = 0.65 + 0.35 * Math.sin(steps / 9);
    glow(kind.color);
    ctx.strokeStyle = kind.color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = kind.color;
    ctx.font = "bold 13px 'Courier New', monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(kind.letter, x, y + 1);
    ctx.textBaseline = "alphabetic";
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
}

function drawSparks() {
    sparks.forEach(function (spark) {
        ctx.globalAlpha = spark.life;
        ctx.fillStyle = spark.color;
        ctx.fillRect(spark.x - 1.5, spark.y - 1.5, 3, 3);
    });
    ctx.globalAlpha = 1;
}

function drawHud() {
    drawText("Score " + score, 16, 30, 18, null, "left");
    drawText("Level " + level, WIDTH / 2, 30, 16, "#999999");
    drawText("Balls " + balls.length, WIDTH - 16, 30, 16, "#999999", "right");
}

function drawWorld() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    stars.forEach(function (star) {
        star.brightness = Math.min(0.5, Math.max(0.05, star.brightness + (Math.random() - 0.5) * 0.04));
        ctx.fillStyle = "rgba(255, 255, 255, " + star.brightness + ")";
        ctx.beginPath();
        ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fill();
    });

    if (!gameStarted) {
        return; // nothing to show behind the first menu
    }

    // Not forEach(drawBrick): forEach also passes the index and the list,
    // which drawBrick would take as the width and height.
    bricks.forEach(function (brick) {
        drawBrick(brick);
    });
    drawPaddle();
    balls.forEach(drawBall);
    powerUps.forEach(function (powerUp) {
        const kind = POWER_UPS.find(function (k) { return k.type === powerUp.type; });
        drawPowerUp(kind, powerUp.x, powerUp.y + 10, 10);
    });
    glow("#ffee33");
    ctx.fillStyle = "#ffee33";
    bullets.forEach(function (bullet) {
        ctx.fillRect(bullet.x - 1, bullet.y, 3, 10);
    });
    ctx.shadowBlur = 0;
    drawSparks();
    drawHud();

    // "Press Space" blinks: half a second on, half a second off.
    if (screen === "playing" && balls.some(function (ball) { return !ball.launched; }) && Math.floor(steps / 30) % 2 === 0) {
        drawText("Press Space to launch", WIDTH / 2, HEIGHT - 60, 18);
    }
}

// A message over the game: the game is dimmed behind it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.65)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawText(title, WIDTH / 2, HEIGHT / 2 - 40, 40);
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 30, 18, "#bbbbbb");
    });
}

// The menu: a little wall of rainbow bricks over the title. The chosen
// item is white, with an arrow; the others are grey.
function drawMenu() {
    if (gameStarted) {
        ctx.fillStyle = "rgba(0, 0, 0, 0.75)";
        ctx.fillRect(0, 0, WIDTH, HEIGHT);
    }
    for (let row = 0; row < 6; row++) {
        for (let col = 0; col < 8; col++) {
            drawBrick({ x: 226 + col * 44, y: 40 + row * 18, row: row }, 40, 14);
        }
    }
    drawText("Brick Breaker", WIDTH / 2, HEIGHT / 2 - 50, 56);
    MENU_ITEMS.forEach(function (item, index) {
        const chosen = index === menuIndex;
        drawText((chosen ? "> " : "  ") + item + "  ", WIDTH / 2, HEIGHT / 2 + 20 + index * 45, 24, chosen ? null : "#777777");
    });
    drawText("Arrow keys and Enter to choose", WIDTH / 2, HEIGHT - 50, 16, "#999999");
    drawText((gameStarted ? "Esc: back to the game   " : "") + "M: sound " + (sound ? "on" : "off"), WIDTH / 2, HEIGHT - 25, 16, "#999999");
}

function drawControls() {
    drawText("Controls", WIDTH / 2, 120, 40);
    const lines = [
        ["Move", "Arrow left / right"],
        ["Launch, and fire cannons", "Space"],
        ["Pause", "P"],
        ["Menu", "Esc"],
        ["Sound", "M"]
    ];
    lines.forEach(function (line, index) {
        drawText(line[0], WIDTH / 2 - 140, 200 + index * 35, 18, "#999999");
        drawText(line[1], WIDTH / 2 + 140, 200 + index * 35, 18);
    });
    drawText("Esc: back", WIDTH / 2, HEIGHT - 25, 16, "#999999");
}

function drawPowerUpHelp() {
    drawText("Power-ups", WIDTH / 2, 120, 40);
    POWER_UPS.forEach(function (kind, index) {
        const y = 190 + index * 40;
        drawPowerUp(kind, WIDTH / 2 - 170, y - 6, 12);
        drawText(kind.text, WIDTH / 2 - 140, y, 18, null, "left");
    });
    drawText("Catch them with the paddle.", WIDTH / 2, 410, 16, "#bbbbbb");
    drawText("Esc: back", WIDTH / 2, HEIGHT - 25, 16, "#999999");
}

function draw() {
    drawWorld();

    if (screen === "menu") {
        drawMenu();
    } else if (screen === "controls") {
        drawControls();
    } else if (screen === "powerUps") {
        drawPowerUpHelp();
    } else if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "levelDone") {
        drawMessage("Level " + level + " done!", ["Press Enter for the next level"]);
    } else if (screen === "won") {
        drawMessage("You win!", ["Score: " + score, "Press Enter to play again", "Press Esc for the menu"]);
    } else if (screen === "gameOver") {
        drawMessage("Game over", ["Score: " + score, "Press Enter to play again", "Press Esc for the menu"]);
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
        if (screen !== "paused") {
            moveSparks();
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
            if (item === "Start") {
                newGame();
            } else if (item === "Controls") {
                screen = "controls";
            } else {
                screen = "powerUps";
            }
        } else if (key === "Escape" && gameStarted) {
            screen = "paused";
        }
    } else if (screen === "controls" || screen === "powerUps") {
        if (key === "Escape") {
            screen = "menu";
        }
    } else if (screen === "playing") {
        // event.repeat is true for the automatic repeats while a key is
        // held, so holding Space fires once, not 30 times a second.
        if (key === " " && !event.repeat) {
            pressSpace();
        } else if (key === "p" || key === "P") {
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
    } else if (screen === "levelDone") {
        if (key === "Enter") {
            level++;
            startLevel();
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
