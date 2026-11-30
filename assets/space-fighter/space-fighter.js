/*
 * Space fighter: fly your ship through five levels of enemies. Shoot
 * them, dodge them and their bullets, and catch power-ups. Every level
 * brings a new kind of enemy. If your health runs out, the game is over.
 *
 *   Arrow keys   fly
 *   Space        shoot (hold it down)
 *   P / Esc      pause / menu
 *   M            sound on / off
 *
 * It looks like an old arcade game: thin glowing lines on black, as in
 * Rock Blaster.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;        // one update step, in milliseconds
const LAST_LEVEL = 5;
const SHIP_RADIUS = 15;
const SHIP_SPEED = 5;
const FAST_SHIP_SPEED = 9;
const SHOT_TIME = 12;          // steps between shots
const BULLET_SPEED = 8;
const SPREAD = 0.15;           // angle between the bullets of a multi-shot
const POWER_UP_TIME = 600;     // steps a power-up lasts (10 seconds)
const POWER_UP_EVERY = 300;    // steps between new power-ups (5 seconds)
const GLOW = 8;                // how far the light spreads round the lines

// The kinds of enemies, and the first level they come on.
const ENEMIES = {
    saucer:  { level: 1, radius: 20, speed: 2, shootChance: 0.01, points: 10, color: "#87ceeb" },
    rocket:  { level: 2, radius: 14, speed: 5, shootChance: 0, points: 20, color: "#b388ff" },
    cruiser: { level: 3, radius: 26, speed: 1.2, shootChance: 0.03, points: 30, color: "orange" }
};

const POWER_UPS = {
    health:    { level: 1, color: "#33ff66", letter: "+", text: "Health: +30" },
    triple:    { level: 1, color: "#ff4444", letter: "3", text: "Triple shot for 10 seconds" },
    quintuple: { level: 2, color: "#ff44cc", letter: "5", text: "Five shots for 10 seconds" },
    speed:     { level: 3, color: "#ffee33", letter: "S", text: "Faster ship for 10 seconds" }
};

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, controls, powerUps, playing, paused, levelDone, won, gameOver
let menuIndex = 0;
let gameStarted = false;

let level = 1;
let score = 0;

// Everything that can hit something is a circle: x, y and radius.
let ship = null;
let bullets = [];        // { x, y, dx, dy, radius }
let enemies = [];        // { kind, x, y, radius, age }
let enemyBullets = [];
let powerUps = [];       // { type, x, y, radius }
let stars = [];

let enemiesLeft = 0;     // enemies still to come this level
let spawnTimer = 0;
let powerUpTimer = 0;
let shotTimer = 0;
let shotType = "single"; // single, triple or quintuple
let shotTime = 0;        // steps left of a multi-shot power-up
let speedTime = 0;       // steps left of the speed power-up
let hurtTime = 0;        // steps left to show the red flash
let sparks = [];         // bits flying out of a destroyed enemy: { x, y, dx, dy, life, color }
let steps = 0;           // steps since the page opened, for things that pulse

const keys = {};
let sound = true;        // M turns the sound off and on
let audio = null;        // the AudioContext, made at the first key press
let noise = null;        // half a second of noise, for the explosions

const MENU_ITEMS = ["Start", "Controls", "Power-ups"];

// --- Stars ---------------------------------------------------------------

function newStar(y) {
    return { x: Math.random() * WIDTH, y: y, radius: Math.random() * 2, brightness: Math.random() };
}

for (let i = 0; i < 100; i++) {
    stars.push(newStar(Math.random() * HEIGHT));
}

// The stars drift down, and very fast between levels. A star that leaves
// the bottom comes back at the top.
function moveStars() {
    const speed = screen === "levelDone" ? 15 : 0.5;
    stars.forEach(function (star) {
        star.y += speed;
        if (star.y > HEIGHT) {
            Object.assign(star, newStar(0));
        }
        star.brightness = Math.min(1, Math.max(0.1, star.brightness + (Math.random() - 0.5) * 0.05));
    });
}

// --- Starting ------------------------------------------------------------

function newGame() {
    level = 1;
    score = 0;
    ship = { x: WIDTH / 2, y: HEIGHT - 60, radius: SHIP_RADIUS, health: 100 };
    gameStarted = true;
    startLevel();
}

function startLevel() {
    bullets = [];
    enemies = [];
    enemyBullets = [];
    powerUps = [];
    sparks = [];
    enemiesLeft = 20 + level * 10;
    spawnTimer = 60;
    powerUpTimer = POWER_UP_EVERY;
    shotType = "single";
    shotTime = 0;
    speedTime = 0;
    hurtTime = 0;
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

// An explosion: noise that fades out. A low "pitch" lets only the deep
// sound through: a boom.
function bang(pitch, seconds) {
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
    filter.type = "lowpass";
    filter.frequency.value = pitch;
    volume.gain.setValueAtTime(0.35, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + seconds);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + seconds);
}

// --- Sparks --------------------------------------------------------------

function burst(x, y, count, color) {
    for (let i = 0; i < count; i++) {
        const angle = Math.random() * Math.PI * 2;
        const speed = 1 + Math.random() * 2.5;
        sparks.push({ x: x, y: y, dx: Math.cos(angle) * speed, dy: Math.sin(angle) * speed, life: 1, color: color });
    }
}

// Sparks keep flying on every screen but the pause.
function moveSparks() {
    sparks.forEach(function (spark) {
        spark.x += spark.dx;
        spark.y += spark.dy;
        spark.life -= 0.025;
    });
    sparks = sparks.filter(function (spark) { return spark.life > 0; });
}

// --- Helpers -------------------------------------------------------------

function touches(a, b) {
    return Math.hypot(a.x - b.x, a.y - b.y) < a.radius + b.radius;
}

function randomItem(list) {
    return list[Math.floor(Math.random() * list.length)];
}

// The names in "table" whose level has been reached.
function unlocked(table) {
    return Object.keys(table).filter(function (name) {
        return table[name].level <= level;
    });
}

function hurt(damage) {
    ship.health -= damage;
    hurtTime = 15;
    tone(140, 50, 0.25, "square", 0.12);
}

// An enemy is destroyed: sparks in its color, and a bang. Big enemies
// boom deeper.
function explode(enemy) {
    burst(enemy.x, enemy.y, Math.round(enemy.radius / 1.5), ENEMIES[enemy.kind].color);
    bang(enemy.radius > 20 ? 500 : 1000, enemy.radius > 20 ? 0.5 : 0.3);
}

// --- Spawning ------------------------------------------------------------

function spawnEnemy() {
    const kind = randomItem(unlocked(ENEMIES));
    const radius = ENEMIES[kind].radius;
    enemies.push({ kind: kind, x: radius + Math.random() * (WIDTH - 2 * radius), y: -radius, radius: radius, age: 0 });
    enemiesLeft--;
}

function spawnPowerUp() {
    const type = randomItem(unlocked(POWER_UPS));
    powerUps.push({ type: type, x: 20 + Math.random() * (WIDTH - 40), y: -12, radius: 12 });
}

function pickUp(type) {
    tone(400, 1200, 0.25, "triangle", 0.2);
    if (type === "health") {
        ship.health = Math.min(100, ship.health + 30);
    } else if (type === "speed") {
        speedTime = POWER_UP_TIME;
    } else {
        shotType = type;   // triple or quintuple
        shotTime = POWER_UP_TIME;
    }
}

// --- Shooting ------------------------------------------------------------

// One bullet straight up, and with a power-up more, spread out like a fan.
function shoot() {
    tone(900, 200, 0.12, "square", 0.04);
    let angles = [0];
    if (shotType === "triple") {
        angles = [-SPREAD, 0, SPREAD];
    } else if (shotType === "quintuple") {
        angles = [-2 * SPREAD, -SPREAD, 0, SPREAD, 2 * SPREAD];
    }
    angles.forEach(function (angle) {
        bullets.push({
            x: ship.x,
            y: ship.y - SHIP_RADIUS,
            dx: Math.sin(angle) * BULLET_SPEED,
            dy: -Math.cos(angle) * BULLET_SPEED,
            radius: 3
        });
    });
}

// --- Update --------------------------------------------------------------

function moveShip() {
    const speed = speedTime > 0 ? FAST_SHIP_SPEED : SHIP_SPEED;
    if (keys.ArrowLeft) {
        ship.x -= speed;
    }
    if (keys.ArrowRight) {
        ship.x += speed;
    }
    if (keys.ArrowUp) {
        ship.y -= speed;
    }
    if (keys.ArrowDown) {
        ship.y += speed;
    }
    ship.x = Math.max(SHIP_RADIUS, Math.min(WIDTH - SHIP_RADIUS, ship.x));
    ship.y = Math.max(SHIP_RADIUS, Math.min(HEIGHT - SHIP_RADIUS, ship.y));

    shotTimer--;
    if (keys[" "] && shotTimer <= 0) {
        shoot();
        shotTimer = SHOT_TIME;
    }
}

function moveEnemy(enemy) {
    const kind = ENEMIES[enemy.kind];
    enemy.age++;
    enemy.y += kind.speed;
    if (enemy.kind === "cruiser") {
        enemy.x += Math.sin(enemy.age / 30) * 2;   // weaves from side to side
    }
    if (Math.random() < kind.shootChance) {
        enemyBullets.push({ x: enemy.x, y: enemy.y + enemy.radius, dx: 0, dy: 4, radius: 3 });
    }
}

function update() {
    moveShip();

    spawnTimer--;
    if (spawnTimer <= 0 && enemiesLeft > 0) {
        spawnEnemy();
        spawnTimer = Math.max(20, 60 - level * 8);
    }
    powerUpTimer--;
    if (powerUpTimer <= 0) {
        spawnPowerUp();
        powerUpTimer = POWER_UP_EVERY;
    }

    // Power-ups run out, each on its own clock.
    shotTime--;
    if (shotTime <= 0) {
        shotType = "single";
    }
    speedTime--;
    hurtTime--;

    enemies.forEach(moveEnemy);

    // Your bullets: each one can destroy one enemy.
    bullets = bullets.filter(function (bullet) {
        bullet.x += bullet.dx;
        bullet.y += bullet.dy;
        const enemy = enemies.find(function (e) {
            return touches(bullet, e);
        });
        if (enemy) {
            enemies.splice(enemies.indexOf(enemy), 1);
            score += ENEMIES[enemy.kind].points;
            explode(enemy);
            return false;
        }
        return bullet.y > 0 && bullet.x > 0 && bullet.x < WIDTH;
    });

    // Flying into an enemy destroys it, but hurts you.
    enemies = enemies.filter(function (enemy) {
        if (touches(enemy, ship)) {
            hurt(20);
            explode(enemy);
            return false;
        }
        return enemy.y - enemy.radius < HEIGHT;
    });

    enemyBullets = enemyBullets.filter(function (bullet) {
        bullet.y += bullet.dy;
        if (touches(bullet, ship)) {
            hurt(10);
            return false;
        }
        return bullet.y < HEIGHT;
    });

    powerUps = powerUps.filter(function (powerUp) {
        powerUp.y += 2;
        if (touches(powerUp, ship)) {
            pickUp(powerUp.type);
            return false;
        }
        return powerUp.y < HEIGHT + powerUp.radius;
    });

    if (ship.health <= 0) {
        ship.health = 0;
        screen = "gameOver";
    } else if (enemiesLeft === 0 && enemies.length === 0) {
        screen = level === LAST_LEVEL ? "won" : "levelDone";
        // Three notes going up: well done!
        [523, 659, 784].forEach(function (note, i) {
            tone(note, note, 0.15, "square", 0.05, i * 0.12);
        });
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

// Every kind of enemy is an outline in its own color.
function drawEnemy(enemy) {
    const color = ENEMIES[enemy.kind].color;
    const r = enemy.radius;
    const x = enemy.x;
    const y = enemy.y;
    glow(color);
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    if (enemy.kind === "saucer") {
        // A flying saucer: a flat ellipse with a dome on top.
        ctx.ellipse(x, y, r, r / 2.5, 0, 0, Math.PI * 2);
        ctx.moveTo(x + r * 0.45, y - r * 0.2);
        ctx.arc(x, y - r * 0.2, r * 0.45, 0, Math.PI, true);
    } else if (enemy.kind === "rocket") {
        // A rocket pointing down, with two fins.
        ctx.moveTo(x, y + r);
        ctx.lineTo(x + r * 0.45, y - r * 0.4);
        ctx.lineTo(x + r, y - r);
        ctx.lineTo(x, y - r * 0.6);
        ctx.lineTo(x - r, y - r);
        ctx.lineTo(x - r * 0.45, y - r * 0.4);
        ctx.closePath();
    } else {
        // A cruiser: a long hull with wings.
        ctx.moveTo(x - r, y - r * 0.15);
        ctx.lineTo(x - r * 0.4, y - r * 0.5);
        ctx.lineTo(x + r * 0.4, y - r * 0.5);
        ctx.lineTo(x + r, y - r * 0.15);
        ctx.lineTo(x + r * 0.4, y + r * 0.5);
        ctx.lineTo(x - r * 0.4, y + r * 0.5);
        ctx.closePath();
        ctx.moveTo(x - r * 0.4, y);
        ctx.lineTo(x + r * 0.4, y);
    }
    ctx.stroke();
    ctx.shadowBlur = 0;
}

function drawShip() {
    const color = speedTime > 0 ? "#ffee33" : "white";
    glow(color);
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(ship.x, ship.y - 20);
    ctx.lineTo(ship.x - 15, ship.y + 10);
    ctx.lineTo(ship.x + 15, ship.y + 10);
    ctx.closePath();
    ctx.stroke();
    if (screen === "playing") {
        // A flame under the ship, a different length every frame, so it
        // flickers.
        const flame = 8 + Math.random() * 8;
        glow("orange");
        ctx.strokeStyle = "orange";
        ctx.beginPath();
        ctx.moveTo(ship.x - 5, ship.y + 10);
        ctx.lineTo(ship.x, ship.y + 10 + flame);
        ctx.lineTo(ship.x + 5, ship.y + 10);
        ctx.stroke();
    }
    ctx.shadowBlur = 0;
}

// A power-up: a ring in its color with its letter inside, that slowly
// pulses, brighter and dimmer.
function drawPowerUp(type, x, y, radius) {
    const kind = POWER_UPS[type];
    ctx.globalAlpha = 0.65 + 0.35 * Math.sin(steps / 9);
    glow(kind.color);
    ctx.strokeStyle = kind.color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = kind.color;
    ctx.font = "bold 14px 'Courier New', monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(kind.letter, x, y + 1);
    ctx.textBaseline = "alphabetic";
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
}

function drawBullets() {
    // Yours: short streaks the way they fly.
    glow("white");
    ctx.strokeStyle = "white";
    ctx.lineWidth = 2;
    bullets.forEach(function (bullet) {
        ctx.beginPath();
        ctx.moveTo(bullet.x, bullet.y);
        ctx.lineTo(bullet.x - bullet.dx, bullet.y - bullet.dy);
        ctx.stroke();
    });
    // The enemies': glowing red dots.
    glow("#ff5533");
    ctx.fillStyle = "#ff8866";
    enemyBullets.forEach(function (bullet) {
        ctx.beginPath();
        ctx.arc(bullet.x, bullet.y, bullet.radius, 0, Math.PI * 2);
        ctx.fill();
    });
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

// When the ship is hit, the edges of the screen glow red for a moment.
function drawHurt() {
    const edge = ctx.createRadialGradient(WIDTH / 2, HEIGHT / 2, HEIGHT * 0.45, WIDTH / 2, HEIGHT / 2, WIDTH * 0.65);
    edge.addColorStop(0, "rgba(255, 0, 0, 0)");
    edge.addColorStop(1, "rgba(255, 0, 0, 0.4)");
    ctx.fillStyle = edge;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
}

function drawHud() {
    drawText("Score " + score, 20, 32, 20, null, "left");
    drawText("Level " + level, 20, 56, 16, "#999999", "left");

    // Health: a thin white frame, filled from red to green.
    ctx.fillStyle = "rgb(" + Math.round(255 - ship.health * 2.55) + ", " + Math.round(ship.health * 2.55) + ", 60)";
    ctx.fillRect(WIDTH - 122, 18, ship.health * 1.04, 10);
    ctx.strokeStyle = "white";
    ctx.lineWidth = 1;
    ctx.strokeRect(WIDTH - 124.5, 15.5, 109, 15);

    // Seconds left of a power-up, in its own color.
    let y = 52;
    if (shotTime > 0 && shotType !== "single") {
        drawText(shotType + " " + Math.ceil(shotTime / 60), WIDTH - 16, y, 16, POWER_UPS[shotType].color, "right");
        y += 22;
    }
    if (speedTime > 0) {
        drawText("speed " + Math.ceil(speedTime / 60), WIDTH - 16, y, 16, POWER_UPS.speed.color, "right");
    }
}

function drawWorld() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    stars.forEach(function (star) {
        ctx.fillStyle = "rgba(255, 255, 255, " + star.brightness + ")";
        ctx.beginPath();
        ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fill();
    });

    if (!gameStarted) {
        return;
    }

    enemies.forEach(drawEnemy);
    powerUps.forEach(function (powerUp) {
        drawPowerUp(powerUp.type, powerUp.x, powerUp.y, powerUp.radius);
    });
    drawBullets();
    drawSparks();
    drawShip();

    if (hurtTime > 0) {
        drawHurt();
    }
    drawHud();
}

// A message over the game: the game is dimmed behind it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.6)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawText(title, WIDTH / 2, HEIGHT / 2 - 60, 40);
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 30, 18, "#bbbbbb");
    });
}

// The chosen item is white, with an arrow; the others are grey.
function drawMenu() {
    if (gameStarted) {
        ctx.fillStyle = "rgba(0, 0, 0, 0.6)";
        ctx.fillRect(0, 0, WIDTH, HEIGHT);
    }
    drawText("Space Fighter", WIDTH / 2, HEIGHT / 2 - 60, 60);
    MENU_ITEMS.forEach(function (item, index) {
        const chosen = index === menuIndex;
        drawText((chosen ? "> " : "  ") + item + "  ", WIDTH / 2, HEIGHT / 2 + 15 + index * 45, 24, chosen ? null : "#777777");
    });
    drawText("Arrow keys and Enter to choose", WIDTH / 2, HEIGHT - 60, 16, "#999999");
    drawText((gameStarted ? "Esc: back to the game   " : "") + "M: sound " + (sound ? "on" : "off"), WIDTH / 2, HEIGHT - 35, 16, "#999999");
}

function drawPowerUpHelp() {
    drawText("Power-ups", WIDTH / 2, 150, 40);
    Object.keys(POWER_UPS).forEach(function (type, index) {
        const y = 240 + index * 45;
        drawPowerUp(type, WIDTH / 2 - 230, y - 6, 13);
        drawText(POWER_UPS[type].text, WIDTH / 2 - 200, y, 18, null, "left");
        drawText("level " + POWER_UPS[type].level, WIDTH / 2 + 230, y, 16, "#999999", "right");
    });
    drawText("Esc: back", WIDTH / 2, HEIGHT - 35, 16, "#999999");
}

function draw() {
    drawWorld();

    if (screen === "menu") {
        drawMenu();
    } else if (screen === "controls") {
        drawMessage("Controls", ["Fly: arrow keys", "Shoot: Space", "Pause: P      Menu: Esc", "Sound: M", "", "Esc: back"]);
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
// every screen, then draw. The stars move on every screen.
let lastTime = performance.now();
let leftover = 0;

function gameLoop(now) {
    leftover += Math.min(now - lastTime, 250);
    lastTime = now;

    while (leftover >= STEP) {
        steps++;
        moveStars();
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
