/*
 * Rock Blaster: fly a small ship and shoot the rocks. Big rocks break into
 * two medium ones, medium ones into two small ones. Colored balls are
 * power-ups: fly into them to pick them up.
 *
 *   Arrow left/right   turn
 *   Arrow up           thrust
 *   Space              shoot (hold it down)
 *   P / Esc            pause / menu
 *   M                  sound on / off
 *
 * It looks like the arcade game from 1979, which drew with thin, glowing
 * lines on a vector screen.
 *
 * Everything that moves is an object with x, y (position), dx, dy (speed
 * per step) and radius. Things that fly off one side of the screen come
 * back on the other side.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;         // one update step, in milliseconds
const TURN_SPEED = 0.08;        // radians per step
const THRUST = 0.15;
const MAX_SPEED = 6;
const FRICTION = 0.99;          // the ship slowly stops by itself
const BULLET_SPEED = 6;
const BULLET_TIME = 1500;       // ms a bullet flies
const FIRE_DELAY = 200;         // ms between shots
const POWER_UP_DELAY = 10000;   // ms between power-ups
const POWER_UP_TIME = 10000;    // ms a power-up lasts

const ROCK_SIZES = { large: 50, medium: 30, small: 15 };
const SPLITS_INTO = { large: "medium", medium: "small", small: null };
const SPARKS = { large: 16, medium: 11, small: 7 };   // sparks when a rock breaks
const GLOW = 8;                 // how far the light spreads round the lines

// A new kind of power-up is added on each level, in this order.
const POWER_UPS = [
    { type: "health", color: "#33ff66", letter: "+", text: "Repairs 10 health" },
    { type: "triple", color: "#ff4444", letter: "3", text: "Shoots 3 bullets at once" },
    { type: "five", color: "#ff44cc", letter: "5", text: "Shoots 5 bullets at once" },
    { type: "speed", color: "#ffee33", letter: "S", text: "Faster ship" }
];

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, controls, powerUps, playing, paused, levelDone, gameOver
let menuIndex = 0;
let gameStarted = false;

let ship;
let bullets = [];
let rocks = [];
let powerUps = [];
let sparks = [];       // bits flying out of a broken rock
let level = 1;
let score = 0;
let rocksToSpawn = 0;
let gameTime = 0;      // ms of playing time; stops while paused
let nextRockTime = 0;
let nextPowerUpTime = 0;

// Which keys are held down right now, e.g. keys["ArrowUp"] === true.
const keys = {};
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first key press
let noise = null;      // half a second of noise, for the explosions

const MENU_ITEMS = ["Start", "Controls", "Power-ups"];

// The stars only twinkle, they never move.
const stars = [];
for (let i = 0; i < 100; i++) {
    stars.push({
        x: Math.random() * WIDTH,
        y: Math.random() * HEIGHT,
        radius: Math.random() * 2,
        brightness: Math.random()
    });
}

// --- Starting ------------------------------------------------------------

function newShip() {
    return {
        x: WIDTH / 2, y: HEIGHT / 2, dx: 0, dy: 0,
        angle: -Math.PI / 2,  // pointing up
        radius: 15,
        health: 100,
        lastShot: -FIRE_DELAY,  // so the first shot can come right away
        shotType: "single",
        shotUntil: 0,
        speedUntil: 0,
        hurtUntil: 0
    };
}

function newGame() {
    ship = newShip();
    level = 1;
    score = 0;
    gameStarted = true;
    startLevel();
}

function startLevel() {
    bullets = [];
    rocks = [];
    powerUps = [];
    sparks = [];
    rocksToSpawn = 5 + level;
    gameTime = 0;
    // The clock starts again at 0, so the ship's times must too. Otherwise
    // lastShot is a time from the last level, later than any time in this
    // one, and the ship can't shoot until the new clock gets that far.
    ship.lastShot = -FIRE_DELAY;
    ship.shotUntil = 0;
    ship.speedUntil = 0;
    ship.hurtUntil = 0;
    nextRockTime = 0;
    nextPowerUpTime = POWER_UP_DELAY;
    screen = "playing";
}

// --- Sound ---------------------------------------------------------------

// A tone that slides from one pitch to another: "pew" for a shot, up for
// a power-up, a low thud when a rock hits the ship.
function tone(from, to, seconds, type, loudness) {
    if (!sound || audio === null) {
        return;
    }
    const oscillator = audio.createOscillator();
    const volume = audio.createGain();
    oscillator.type = type;
    oscillator.frequency.setValueAtTime(from, audio.currentTime);
    oscillator.frequency.exponentialRampToValueAtTime(to, audio.currentTime + seconds);
    volume.gain.setValueAtTime(loudness, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + seconds);
    oscillator.connect(volume).connect(audio.destination);
    oscillator.start();
    oscillator.stop(audio.currentTime + seconds);
}

// An explosion is noise, random numbers, that fades out. A filter takes
// away the high sounds: more for a big rock, so it booms deeper and longer.
function bang(size) {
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
    const pitch = { large: 400, medium: 800, small: 1600 }[size];
    const seconds = { large: 0.5, medium: 0.35, small: 0.2 }[size];
    const source = audio.createBufferSource();
    const filter = audio.createBiquadFilter();
    const volume = audio.createGain();
    source.buffer = noise;
    filter.type = "lowpass";
    filter.frequency.value = pitch;
    volume.gain.setValueAtTime(0.4, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + seconds);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + seconds);
}

// --- Helpers -------------------------------------------------------------

function randomItem(list) {
    return list[Math.floor(Math.random() * list.length)];
}

// A place on a random edge of the screen, and a speed into the screen.
function fromRandomEdge() {
    const side = Math.floor(Math.random() * 4);
    const along = Math.random();
    const inward = Math.random() * 2 + 1;   // 1 to 3
    const sideways = Math.random() * 2 - 1; // -1 to 1

    if (side === 0) return { x: 0, y: along * HEIGHT, dx: inward, dy: sideways };       // left
    if (side === 1) return { x: WIDTH, y: along * HEIGHT, dx: -inward, dy: sideways };  // right
    if (side === 2) return { x: along * WIDTH, y: 0, dx: sideways, dy: inward };        // top
    return { x: along * WIDTH, y: HEIGHT, dx: sideways, dy: -inward };                  // bottom
}

// Move by the speed. Off one side of the screen: back on the other side.
function move(thing) {
    thing.x = (thing.x + thing.dx + WIDTH) % WIDTH;
    thing.y = (thing.y + thing.dy + HEIGHT) % HEIGHT;
}

// Two circles touch if the distance between the centers is less than
// the two radii added together (Pythagoras for the distance).
function touching(a, b) {
    return Math.hypot(a.x - b.x, a.y - b.y) < a.radius + b.radius;
}

// --- Spawning ------------------------------------------------------------

// A rock with its own shape: ten corners, each at a random distance from
// the middle, as in Cave Flyer. It turns slowly as it flies. Hits are
// still tested with a circle of the rock's radius.
function newRock(x, y, dx, dy, size) {
    const radius = ROCK_SIZES[size];
    const corners = [];
    for (let i = 0; i < 10; i++) {
        corners.push(radius * (0.7 + Math.random() * 0.4));
    }
    return {
        x: x, y: y, dx: dx, dy: dy, size: size, radius: radius,
        corners: corners,
        turn: Math.random() * Math.PI * 2,      // how far it has turned
        spin: (Math.random() - 0.5) * 0.04      // how fast it turns, either way
    };
}

function spawnRock() {
    const place = fromRandomEdge();
    rocks.push(newRock(place.x, place.y, place.dx, place.dy, "large"));
    rocksToSpawn--;
    // Rocks come faster on higher levels, but not faster than every 0.5 s.
    nextRockTime = gameTime + Math.max(500, 3000 - level * 100);
}

function spawnPowerUp() {
    const place = fromRandomEdge();
    const kind = randomItem(POWER_UPS.slice(0, level));
    powerUps.push({
        x: place.x, y: place.y, dx: place.dx, dy: place.dy, radius: 10,
        type: kind.type, color: kind.color,
        hideTime: gameTime + POWER_UP_TIME
    });
    nextPowerUpTime = gameTime + POWER_UP_DELAY;
}

function breakRock(rock) {
    score += 10;
    bang(rock.size);
    // Sparks fly out in all directions, and fade.
    for (let i = 0; i < SPARKS[rock.size]; i++) {
        const angle = Math.random() * Math.PI * 2;
        const speed = 1 + Math.random() * 2.5;
        sparks.push({
            x: rock.x, y: rock.y,
            dx: Math.cos(angle) * speed, dy: Math.sin(angle) * speed,
            life: 1   // from 1 down to 0
        });
    }
    const smaller = SPLITS_INTO[rock.size];
    if (smaller === null) {
        return;
    }
    for (let i = 0; i < 2; i++) {
        rocks.push(newRock(rock.x, rock.y, Math.random() * 2 - 1, Math.random() * 2 - 1, smaller));
    }
}

// --- The ship ------------------------------------------------------------

function steerShip() {
    if (keys.ArrowLeft) {
        ship.angle -= TURN_SPEED;
    }
    if (keys.ArrowRight) {
        ship.angle += TURN_SPEED;
    }

    const fast = gameTime < ship.speedUntil;
    if (keys.ArrowUp) {
        // Push in the direction the ship points.
        const thrust = fast ? THRUST * 2 : THRUST;
        ship.dx += Math.cos(ship.angle) * thrust;
        ship.dy += Math.sin(ship.angle) * thrust;
    }

    ship.dx *= FRICTION;
    ship.dy *= FRICTION;

    // Not faster than the top speed.
    const maxSpeed = fast ? MAX_SPEED * 1.5 : MAX_SPEED;
    const speed = Math.hypot(ship.dx, ship.dy);
    if (speed > maxSpeed) {
        ship.dx = ship.dx / speed * maxSpeed;
        ship.dy = ship.dy / speed * maxSpeed;
    }
}

function shoot() {
    if (!keys[" "] || gameTime - ship.lastShot < FIRE_DELAY) {
        return;
    }
    ship.lastShot = gameTime;
    tone(900, 200, 0.12, "square", 0.04);

    // Extra bullets go out at small angles to the sides.
    let angles = [0];
    if (gameTime < ship.shotUntil && ship.shotType === "triple") {
        angles = [-0.15, 0, 0.15];
    } else if (gameTime < ship.shotUntil && ship.shotType === "five") {
        angles = [-0.3, -0.15, 0, 0.15, 0.3];
    }

    angles.forEach(function (spread) {
        const angle = ship.angle + spread;
        bullets.push({
            x: ship.x + Math.cos(angle) * 20,
            y: ship.y + Math.sin(angle) * 20,
            dx: Math.cos(angle) * BULLET_SPEED,
            dy: Math.sin(angle) * BULLET_SPEED,
            radius: 2,
            hideTime: gameTime + BULLET_TIME
        });
    });
}

function pickUp(powerUp) {
    tone(400, 1200, 0.25, "triangle", 0.2);
    if (powerUp.type === "health") {
        ship.health = Math.min(100, ship.health + 10);
    } else if (powerUp.type === "speed") {
        ship.speedUntil = gameTime + POWER_UP_TIME;
    } else {
        ship.shotType = powerUp.type;
        ship.shotUntil = gameTime + POWER_UP_TIME;
    }
}

// The ship and a rock bounce off each other, and the ship takes damage.
function crash(rock) {
    // A line from the ship to the rock, made 1 long.
    const distance = Math.hypot(rock.x - ship.x, rock.y - ship.y) || 1;
    const nx = (rock.x - ship.x) / distance;
    const ny = (rock.y - ship.y) / distance;

    // Already moving apart? Then they bounced last step; do nothing.
    if ((ship.dx - rock.dx) * nx + (ship.dy - rock.dy) * ny < 0) {
        return;
    }
    ship.dx -= nx;
    ship.dy -= ny;
    rock.dx += nx;
    rock.dy += ny;

    ship.health -= 5;
    ship.hurtUntil = gameTime + 250;
    tone(140, 50, 0.25, "square", 0.12);
}

// --- Update --------------------------------------------------------------

function update() {
    gameTime += STEP;

    if (rocksToSpawn > 0 && gameTime >= nextRockTime) {
        spawnRock();
    }
    if (gameTime >= nextPowerUpTime) {
        spawnPowerUp();
    }

    steerShip();
    shoot();

    move(ship);
    bullets.forEach(move);
    rocks.forEach(move);
    powerUps.forEach(move);
    rocks.forEach(function (rock) {
        rock.turn += rock.spin;
    });
    sparks.forEach(function (spark) {
        spark.x += spark.dx;
        spark.y += spark.dy;
        spark.life -= 0.025;
    });
    sparks = sparks.filter(function (spark) { return spark.life > 0; });

    // Bullets that hit something are removed, and so is what they hit.
    bullets = bullets.filter(function (bullet) {
        if (gameTime > bullet.hideTime) {
            return false;
        }
        const rock = rocks.find(function (r) { return touching(bullet, r); });
        if (rock) {
            rocks.splice(rocks.indexOf(rock), 1);
            breakRock(rock);
            return false;
        }
        const powerUp = powerUps.find(function (p) { return touching(bullet, p); });
        if (powerUp) {
            powerUps.splice(powerUps.indexOf(powerUp), 1);
            return false;
        }
        return true;
    });

    powerUps = powerUps.filter(function (powerUp) {
        if (touching(ship, powerUp)) {
            pickUp(powerUp);
            return false;
        }
        return gameTime < powerUp.hideTime;
    });

    rocks.forEach(function (rock) {
        if (touching(ship, rock)) {
            crash(rock);
        }
    });

    if (ship.health <= 0) {
        ship.health = 0;
        screen = "gameOver";
    } else if (rocksToSpawn === 0 && rocks.length === 0) {
        level++;
        screen = "levelDone";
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

function drawCircle(thing, color, filled) {
    ctx.beginPath();
    ctx.arc(thing.x, thing.y, thing.radius, 0, Math.PI * 2);
    if (filled) {
        ctx.fillStyle = color;
        ctx.fill();
    } else {
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.stroke();
    }
}

// Thin lines that glow, like on the vector screen of the arcade game. The
// glow is a shadow with no offset, only blur, in the same color.
function glow(color) {
    ctx.shadowColor = color;
    ctx.shadowBlur = GLOW;
}

function drawRock(rock) {
    ctx.beginPath();
    rock.corners.forEach(function (distance, i) {
        const angle = rock.turn + i / rock.corners.length * Math.PI * 2;
        const x = rock.x + Math.cos(angle) * distance;
        const y = rock.y + Math.sin(angle) * distance;
        if (i === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
    });
    ctx.closePath();
    glow("rgba(200, 200, 200, 0.8)");
    ctx.strokeStyle = "#c8c8c8";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.shadowBlur = 0;
}

function drawStars() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    stars.forEach(function (star) {
        // Change the brightness a little, up or down, every frame.
        star.brightness += (Math.random() - 0.5) * 0.05;
        star.brightness = Math.min(1, Math.max(0.1, star.brightness));

        ctx.fillStyle = "rgba(255, 255, 255, " + star.brightness + ")";
        ctx.beginPath();
        ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fill();
    });
}

function drawShip() {
    // Move and turn the canvas to the ship, then draw a triangle that
    // points right. This is easier than working out turned corners.
    ctx.save();
    ctx.translate(ship.x, ship.y);
    ctx.rotate(ship.angle);
    glow("rgba(255, 255, 255, 0.9)");
    ctx.beginPath();
    ctx.moveTo(20, 0);
    ctx.lineTo(-15, -10);
    ctx.lineTo(-15, 10);
    ctx.closePath();
    ctx.strokeStyle = "white";
    ctx.lineWidth = 2;
    ctx.stroke();

    if (keys.ArrowUp && screen === "playing") {
        // A flame behind the ship, a different length every frame, so it
        // flickers.
        const length = 22 + Math.random() * 12;
        glow("orange");
        ctx.beginPath();
        ctx.moveTo(-15, -5);
        ctx.lineTo(-length, 0);
        ctx.lineTo(-15, 5);
        ctx.strokeStyle = "orange";
        ctx.stroke();
    }
    ctx.restore();
}

// A power-up: a ring in its color with its letter inside, that slowly
// pulses, brighter and dimmer.
function drawPowerUp(powerUp) {
    const kind = POWER_UPS.find(function (k) { return k.type === powerUp.type; });
    const pulse = 0.65 + 0.35 * Math.sin(gameTime / 150);
    ctx.globalAlpha = pulse;
    glow(kind.color);
    drawCircle(powerUp, kind.color, false);
    ctx.fillStyle = kind.color;
    ctx.font = "bold 13px 'Courier New', monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(kind.letter, powerUp.x, powerUp.y + 1);
    ctx.textBaseline = "alphabetic";
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
}

function drawSparks() {
    sparks.forEach(function (spark) {
        ctx.fillStyle = "rgba(255, 255, 255, " + spark.life + ")";
        ctx.fillRect(spark.x - 1.5, spark.y - 1.5, 3, 3);
    });
}

function drawHud() {
    drawText("Score " + score, 20, 32, 20, null, "left");
    drawText("Level " + level, 20, 56, 16, "#999999", "left");

    // Health: a thin white frame, filled from red to green.
    const red = Math.round(255 - ship.health * 2.55);
    const green = Math.round(ship.health * 2.55);
    ctx.fillStyle = "rgb(" + red + ", " + green + ", 60)";
    ctx.fillRect(WIDTH - 122, 18, ship.health * 1.04, 10);
    ctx.strokeStyle = "white";
    ctx.lineWidth = 1;
    ctx.strokeRect(WIDTH - 124.5, 15.5, 109, 15);

    // Seconds left of a power-up, in its own color.
    let y = 52;
    if (gameTime < ship.shotUntil) {
        const kind = POWER_UPS.find(function (k) { return k.type === ship.shotType; });
        drawText(ship.shotType + " " + Math.ceil((ship.shotUntil - gameTime) / 1000), WIDTH - 16, y, 16, kind.color, "right");
        y += 22;
    }
    if (gameTime < ship.speedUntil) {
        drawText("speed " + Math.ceil((ship.speedUntil - gameTime) / 1000), WIDTH - 16, y, 16, POWER_UPS[3].color, "right");
    }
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
    drawText("Rock Blaster", WIDTH / 2, HEIGHT / 2 - 60, 64);
    MENU_ITEMS.forEach(function (item, index) {
        const chosen = index === menuIndex;
        drawText((chosen ? "> " : "  ") + item + "  ", WIDTH / 2, HEIGHT / 2 + 20 + index * 50, 24, chosen ? null : "#777777");
    });
    drawText("Arrow keys and Enter to choose", WIDTH / 2, HEIGHT - 60, 16, "#999999");
    drawText((gameStarted ? "Esc: back to the game   " : "") + "M: sound " + (sound ? "on" : "off"), WIDTH / 2, HEIGHT - 35, 16, "#999999");
}

function drawControls() {
    drawText("Controls", WIDTH / 2, 150, 40);
    const lines = [
        ["Turn", "Arrow left / right"],
        ["Thrust", "Arrow up"],
        ["Shoot", "Space"],
        ["Pause", "P"],
        ["Menu", "Esc"],
        ["Sound", "M"]
    ];
    lines.forEach(function (line, index) {
        drawText(line[0], WIDTH / 2 - 120, 240 + index * 35, 20, "#999999");
        drawText(line[1], WIDTH / 2 + 120, 240 + index * 35, 20);
    });
    drawText("Esc: back", WIDTH / 2, HEIGHT - 35, 16, "#999999");
}

function drawPowerUpHelp() {
    drawText("Power-ups", WIDTH / 2, 150, 40);
    POWER_UPS.forEach(function (kind, index) {
        const y = 240 + index * 45;
        drawPowerUp({ x: WIDTH / 2 - 230, y: y - 6, radius: 12, type: kind.type });
        drawText(kind.text, WIDTH / 2 - 200, y, 18, null, "left");
        drawText("level " + (index + 1), WIDTH / 2 + 230, y, 16, "#999999", "right");
    });
    drawText("Shot and speed power-ups last 10 seconds.", WIDTH / 2, 450, 16, "#bbbbbb");
    drawText("Esc: back", WIDTH / 2, HEIGHT - 35, 16, "#999999");
}

// When a rock hits the ship, the edges of the screen glow red for a moment.
function drawHurt() {
    const edge = ctx.createRadialGradient(WIDTH / 2, HEIGHT / 2, HEIGHT * 0.45, WIDTH / 2, HEIGHT / 2, WIDTH * 0.65);
    edge.addColorStop(0, "rgba(255, 0, 0, 0)");
    edge.addColorStop(1, "rgba(255, 0, 0, 0.4)");
    ctx.fillStyle = edge;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
}

function draw() {
    drawStars();

    if (screen === "menu") {
        drawMenu();
        return;
    }
    if (screen === "controls") {
        drawControls();
        return;
    }
    if (screen === "powerUps") {
        drawPowerUpHelp();
        return;
    }

    rocks.forEach(drawRock);
    drawSparks();
    powerUps.forEach(drawPowerUp);
    glow("white");
    bullets.forEach(function (bullet) {
        drawCircle(bullet, "white", true);
    });
    ctx.shadowBlur = 0;
    drawShip();
    drawHud();

    if (gameTime < ship.hurtUntil) {
        drawHurt();
    }

    if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "levelDone") {
        drawMessage("Level " + (level - 1) + " done!", ["Press Enter for level " + level]);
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
            startLevel();
        }
    } else if (screen === "gameOver") {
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

ship = newShip();
requestAnimationFrame(gameLoop);
