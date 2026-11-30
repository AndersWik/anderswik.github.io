/*
 * Invasion: a formation of aliens moves from side to side, and one
 * row down every time it reaches an edge. Shoot them all before they get
 * down to you. Hide behind the shields, and catch the power-ups some
 * aliens drop. Five levels, each a little faster.
 *
 *   Arrow left/right   move
 *   Space              shoot (hold it down)
 *   P / Esc            pause / menu
 *   M                  sound on / off
 *
 * Inspired by the arcade games of the late 1970s: aliens in pixels that
 * move their legs as they march, to a beat of four low notes. Around it is
 * the glowing arcade style of Rock Blaster.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;        // one update step, in milliseconds
const LAST_LEVEL = 5;
const START_LIVES = 3;
const ROWS = 5;
const COLUMNS = 8;
const ALIEN_WIDTH = 40;
const ALIEN_HEIGHT = 20;
const DROP = 15;               // how far the aliens move down at an edge
const BULLET_SPEED = 7;
const ALIEN_BULLET_SPEED = 3;
const SHOT_TIME = 20;          // steps between shots...
const FAST_SHOT_TIME = 7;      // ...with rapid fire
const PLAYER_SPEED = 5;
const FAST_PLAYER_SPEED = 9;
const POWER_UP_TIME = 600;     // steps a power-up lasts (10 seconds)
const SAFE_TIME = 120;         // steps you can't be hit after a hit

const POWER_UPS = [
    { type: "speed", color: "#ffee33", letter: "S", text: "Faster ship for 10 seconds" },
    { type: "rapid", color: "#ff44cc", letter: "R", text: "Rapid fire for 10 seconds" },
    { type: "life", color: "#33ff66", letter: "+", text: "An extra life" }
];

const GLOW = 8;                // how far the light spreads round things
const GREEN = "#33ff66";       // the cannon, the shields and the ground, as in the arcade game
const MARCH_NOTES = [110, 98, 92, 82];   // the four notes of the march, in Hz

// The pictures, in pixels: 1 is lit, 0 is dark. Every alien has two
// pictures, legs one way and the other, and swaps them at every step.
const SPRITES = {
    eye: [
        ["000111000", "001111100", "011000110", "110010011", "110010011", "011000110", "001111100", "010000010"],
        ["000111000", "001111100", "011000110", "110010011", "110010011", "011000110", "001111100", "100000001"]
    ],
    beetle: [
        ["00011111000", "00111011100", "01111011110", "11011011011", "11111011111", "01111011110", "10100000101", "01000000010"],
        ["00011111000", "00111011100", "01111011110", "11011011011", "11111011111", "01111011110", "01010001010", "10000000001"]
    ],
    jelly: [
        ["000111111000", "011111111110", "110011110011", "111111111111", "011111111110", "010010010010", "100100100100", "010010010010"],
        ["000111111000", "011111111110", "110011110011", "111111111111", "011111111110", "001001001001", "010010010010", "001001001001"]
    ],
    cannon: [
        ["0000001000000", "0000011100000", "0000111110000", "0001101011000", "0111111111110", "1111111111111", "1101100011011", "1000000000001"]
    ],
    boom: [
        ["10001010001", "01000000010", "00100100100", "10010001001", "00100100100", "01000000010", "10001010001"]
    ]
};
const ROW_KINDS = ["eye", "beetle", "beetle", "jelly", "jelly"];   // top row to bottom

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
let lives = START_LIVES;

// Everything that can hit something has x, y, width and height.
let player = null;
let aliens = [];
let alienSpeed = 0;      // pixels a step; negative is to the left
let bullets = [];        // yours, going up
let alienBullets = [];   // theirs, going down
let shields = [];        // small blocks that bullets break off
let powerUps = [];       // falling power-ups

let shotTimer = 0;       // steps until you can shoot again
let speedTime = 0;       // steps left of each power-up
let rapidTime = 0;
let safeTime = 0;        // steps left you can't be hit

let marchTimer = 0;      // steps until the next beat of the march
let marchBeat = 0;       // which of the four notes is next
let frame = 0;           // which picture the aliens show: 0 or 1
let booms = [];          // dead aliens, shown as a burst for a moment: { x, y, width, height, time }
let sparks = [];         // { x, y, dx, dy, life, color }
let hurtTime = 0;        // steps left of the red edges
let steps = 0;           // steps since the page opened, for things that pulse

const keys = {};
let sound = true;        // M turns the sound off and on
let audio = null;        // the AudioContext, made at the first key press
let noise = null;        // half a second of noise, for the explosions

// Faint stars that twinkle, as in Rock Blaster.
const stars = [];
for (let i = 0; i < 70; i++) {
    stars.push({ x: Math.random() * WIDTH, y: Math.random() * HEIGHT, radius: Math.random() * 1.3, brightness: Math.random() * 0.6 });
}

const MENU_ITEMS = ["Start", "Controls", "Power-ups"];

// --- Starting ------------------------------------------------------------

function newGame() {
    level = 1;
    score = 0;
    lives = START_LIVES;
    gameStarted = true;
    startLevel();
}

function startLevel() {
    player = { x: WIDTH / 2 - 25, y: HEIGHT - 30, width: 50, height: 20 };

    aliens = [];
    for (let row = 0; row < ROWS; row++) {
        for (let col = 0; col < COLUMNS; col++) {
            aliens.push({ x: 100 + col * 60, y: 50 + row * 40, width: ALIEN_WIDTH, height: ALIEN_HEIGHT, kind: ROW_KINDS[row] });
        }
    }
    alienSpeed = 0.5 + level * 0.3;

    // Four shields, each 10 x 5 blocks of 8 x 8 pixels, shaped like an
    // arch, as in the arcade game: no blocks in the top corners, and a
    // notch at the bottom in the middle.
    shields = [];
    [120, 280, 440, 600].forEach(function (left) {
        for (let row = 0; row < 5; row++) {
            for (let col = 0; col < 10; col++) {
                const corner = row === 0 && (col === 0 || col === 9);
                const notch = row >= 3 && col >= 3 && col <= 6;
                if (!corner && !notch) {
                    shields.push({ x: left + col * 8, y: 400 + row * 8, width: 8, height: 8 });
                }
            }
        }
    });

    bullets = [];
    alienBullets = [];
    powerUps = [];
    booms = [];
    sparks = [];
    marchTimer = 0;
    hurtTime = 0;
    speedTime = 0;
    rapidTime = 0;
    safeTime = 0;
    shotTimer = 0;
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
    source.loop = true;
    filter.type = "lowpass";
    filter.frequency.value = pitch;
    volume.gain.setValueAtTime(0.35, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + seconds);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + seconds);
}

// The march: a beat whenever the aliens take a step. Fewer aliens march
// faster, so the beat gets faster too, and the aliens move their legs.
function march() {
    marchTimer--;
    if (marchTimer > 0) {
        return;
    }
    marchTimer = Math.max(6, Math.round(aliens.length * 1.2));
    frame = 1 - frame;
    const note = MARCH_NOTES[marchBeat % MARCH_NOTES.length];
    marchBeat++;
    tone(note, note, 0.09, "square", 0.08);
}

// --- Sparks --------------------------------------------------------------

function burst(x, y, count, color) {
    for (let i = 0; i < count; i++) {
        const angle = Math.random() * Math.PI * 2;
        const speed = 0.5 + Math.random() * 2;
        sparks.push({ x: x, y: y, dx: Math.cos(angle) * speed, dy: Math.sin(angle) * speed, life: 1, color: color });
    }
}

// Sparks and bursts go on on every screen but the pause.
function moveSparks() {
    sparks.forEach(function (spark) {
        spark.x += spark.dx;
        spark.y += spark.dy;
        spark.life -= 0.03;
    });
    sparks = sparks.filter(function (spark) { return spark.life > 0; });
    booms.forEach(function (boom) {
        boom.time--;
    });
    booms = booms.filter(function (boom) { return boom.time > 0; });
}

// --- Helpers -------------------------------------------------------------

// Do two rectangles overlap?
function overlaps(a, b) {
    return a.x < b.x + b.width && a.x + a.width > b.x &&
        a.y < b.y + b.height && a.y + a.height > b.y;
}

// Remove the first shield block that "thing" touches. Returns true if
// there was one.
function hitShield(thing) {
    const index = shields.findIndex(function (block) {
        return overlaps(thing, block);
    });
    if (index === -1) {
        return false;
    }
    shields.splice(index, 1);
    return true;
}

function newBullet(x, y) {
    return { x: x - 2, y: y, width: 4, height: 10 };
}

// --- Update --------------------------------------------------------------

function movePlayer() {
    const speed = speedTime > 0 ? FAST_PLAYER_SPEED : PLAYER_SPEED;
    if (keys.ArrowLeft) {
        player.x -= speed;
    }
    if (keys.ArrowRight) {
        player.x += speed;
    }
    player.x = Math.max(0, Math.min(WIDTH - player.width, player.x));

    shotTimer--;
    if (keys[" "] && shotTimer <= 0) {
        bullets.push(newBullet(player.x + player.width / 2, player.y));
        shotTimer = rapidTime > 0 ? FAST_SHOT_TIME : SHOT_TIME;
        tone(1100, 300, 0.1, "square", 0.035);
    }
}

// The aliens move together. If any of them would go past an edge, they
// all turn around and move down a row instead.
function moveAliens() {
    const atEdge = aliens.some(function (alien) {
        const x = alien.x + alienSpeed;
        return x < 0 || x + alien.width > WIDTH;
    });
    aliens.forEach(function (alien) {
        if (atEdge) {
            alien.y += DROP;
        } else {
            alien.x += alienSpeed;
        }
        hitShield(alien);   // aliens crush the shields they fly through
    });
    if (atEdge) {
        alienSpeed = -alienSpeed;
    }

    // A random alien shoots now and then. More often on later levels.
    if (aliens.length > 0 && Math.random() < 0.01 + level * 0.005) {
        const shooter = aliens[Math.floor(Math.random() * aliens.length)];
        alienBullets.push(newBullet(shooter.x + shooter.width / 2, shooter.y + shooter.height));
    }
}

function killAlien(alien) {
    aliens.splice(aliens.indexOf(alien), 1);
    score += 10;
    booms.push({ x: alien.x, y: alien.y, width: alien.width, height: alien.height, time: 15 });
    burst(alien.x + alien.width / 2, alien.y + alien.height / 2, 8, "white");
    bang(1400, 0.25);
    // Fewer aliens move faster: a little faster for each one shot.
    alienSpeed *= 1.03;
    if (Math.random() < 0.1) {
        const kind = POWER_UPS[Math.floor(Math.random() * POWER_UPS.length)];
        powerUps.push({ x: alien.x + 12, y: alien.y, width: 15, height: 15, type: kind.type, color: kind.color });
    }
}

function pickUp(type) {
    tone(400, 1200, 0.25, "triangle", 0.2);
    if (type === "speed") {
        speedTime = POWER_UP_TIME;
    } else if (type === "rapid") {
        rapidTime = POWER_UP_TIME;
    } else if (type === "life") {
        lives++;
    }
}

function update() {
    movePlayer();
    moveAliens();
    march();
    speedTime--;
    hurtTime--;
    rapidTime--;
    safeTime--;

    // Your bullets: they stop at a shield, or kill the first alien they hit.
    bullets = bullets.filter(function (bullet) {
        bullet.y -= BULLET_SPEED;
        if (bullet.y + bullet.height < 0 || hitShield(bullet)) {
            return false;
        }
        const alien = aliens.find(function (a) {
            return overlaps(bullet, a);
        });
        if (alien) {
            killAlien(alien);
            return false;
        }
        return true;
    });

    alienBullets = alienBullets.filter(function (bullet) {
        bullet.y += ALIEN_BULLET_SPEED;
        if (bullet.y > HEIGHT || hitShield(bullet)) {
            return false;
        }
        if (overlaps(bullet, player)) {
            if (safeTime <= 0) {
                lives--;
                safeTime = SAFE_TIME;
                hurtTime = 15;
                burst(player.x + player.width / 2, player.y + player.height / 2, 20, GREEN);
                bang(400, 0.8);
            }
            return false;
        }
        return true;
    });

    powerUps = powerUps.filter(function (powerUp) {
        powerUp.y += 2;
        if (overlaps(powerUp, player)) {
            pickUp(powerUp.type);
            return false;
        }
        return powerUp.y < HEIGHT;
    });

    // The aliens win if they get down to your ship.
    const landed = aliens.some(function (alien) {
        return alien.y + alien.height >= player.y;
    });

    if (lives <= 0 || landed) {
        screen = "gameOver";
    } else if (aliens.length === 0) {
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

function glow(color) {
    ctx.shadowColor = color;
    ctx.shadowBlur = GLOW;
}

// Draw a picture from SPRITES, stretched to fill the box "thing": every
// 1 is a small rectangle.
function drawSprite(picture, thing, color) {
    const rows = picture.length;
    const columns = picture[0].length;
    const w = thing.width / columns;
    const h = thing.height / rows;
    glow(color);
    ctx.fillStyle = color;
    picture.forEach(function (line, r) {
        for (let c = 0; c < columns; c++) {
            if (line[c] === "1") {
                ctx.fillRect(thing.x + c * w, thing.y + r * h, w + 0.3, h + 0.3);
            }
        }
    });
    ctx.shadowBlur = 0;
}

// An alien is 3 pixels wide for every column of its picture, so they are
// a little narrower than their box, and don't touch.
function drawAlien(alien) {
    const picture = SPRITES[alien.kind][frame];
    const width = picture[0].length * 3;
    drawSprite(picture, { x: alien.x + (alien.width - width) / 2, y: alien.y, width: width, height: alien.height }, "white");
}

// An alien bullet wiggles: a zigzag that moves as it falls.
function drawAlienBullet(bullet) {
    glow("white");
    ctx.strokeStyle = "white";
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (let i = 0; i <= 4; i++) {
        const side = ((i + Math.floor(bullet.y / 6)) % 2) * 4 - 2;
        const x = bullet.x + bullet.width / 2 + side;
        const y = bullet.y + i * bullet.height / 4;
        if (i === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
    }
    ctx.stroke();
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

// When you are hit, the edges of the screen glow red for a moment.
function drawHurt() {
    const edge = ctx.createRadialGradient(WIDTH / 2, HEIGHT / 2, HEIGHT * 0.45, WIDTH / 2, HEIGHT / 2, WIDTH * 0.65);
    edge.addColorStop(0, "rgba(255, 0, 0, 0)");
    edge.addColorStop(1, "rgba(255, 0, 0, 0.4)");
    ctx.fillStyle = edge;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
}

function drawHud() {
    drawText("Score " + score, 16, 26, 18, null, "left");
    drawText("Level " + level, WIDTH / 2, 26, 16, "#999999");
    // The lives: a little cannon for each.
    for (let i = 0; i < lives; i++) {
        drawSprite(SPRITES.cannon[0], { x: WIDTH - 40 - i * 32, y: 12, width: 26, height: 14 }, GREEN);
    }
    // Seconds left of a power-up, in its own color.
    let y = 50;
    if (speedTime > 0) {
        drawText("speed " + Math.ceil(speedTime / 60), WIDTH - 16, y, 15, POWER_UPS[0].color, "right");
        y += 20;
    }
    if (rapidTime > 0) {
        drawText("rapid " + Math.ceil(rapidTime / 60), WIDTH - 16, y, 15, POWER_UPS[1].color, "right");
    }
}

function drawWorld() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    stars.forEach(function (star) {
        star.brightness = Math.min(0.6, Math.max(0.05, star.brightness + (Math.random() - 0.5) * 0.04));
        ctx.fillStyle = "rgba(255, 255, 255, " + star.brightness + ")";
        ctx.beginPath();
        ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fill();
    });
    if (!gameStarted) {
        return;
    }

    // The ground, a green line under the cannon.
    ctx.fillStyle = GREEN;
    ctx.fillRect(0, HEIGHT - 6, WIDTH, 2);

    // After a hit the cannon blinks: red and green every 6 steps.
    const blink = safeTime > 0 && Math.floor(safeTime / 6) % 2 === 0;
    drawSprite(SPRITES.cannon[0], player, blink ? "#ff4444" : GREEN);

    aliens.forEach(drawAlien);
    booms.forEach(function (boom) {
        drawSprite(SPRITES.boom[0], { x: boom.x + 2, y: boom.y, width: 36, height: boom.height }, "white");
    });
    ctx.fillStyle = GREEN;
    shields.forEach(function (block) {
        ctx.fillRect(block.x, block.y, block.width, block.height);
    });
    glow("white");
    ctx.fillStyle = "white";
    bullets.forEach(function (bullet) {
        ctx.fillRect(bullet.x + 1, bullet.y, 2, bullet.height);
    });
    ctx.shadowBlur = 0;
    alienBullets.forEach(drawAlienBullet);
    powerUps.forEach(function (powerUp) {
        const kind = POWER_UPS.find(function (k) { return k.type === powerUp.type; });
        drawPowerUp(kind, powerUp.x + powerUp.width / 2, powerUp.y + powerUp.height / 2, 10);
    });
    drawSparks();

    if (hurtTime > 0) {
        drawHurt();
    }
    drawHud();
}

// A message over the game: the game is dimmed behind it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.7)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawText(title, WIDTH / 2, HEIGHT / 2 - 50, 40);
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 30, 18, "#bbbbbb");
    });
}

// The menu: the title, the three kinds of aliens, and the choices.
function drawMenu() {
    ctx.fillStyle = "rgba(0, 0, 0, 0.75)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawText("Invasion", WIDTH / 2, 110, 52);
    const menuFrame = Math.floor(steps / 40) % 2;
    ["eye", "beetle", "jelly"].forEach(function (kind, i) {
        const width = SPRITES[kind][0][0].length * 3;
        drawSprite(SPRITES[kind][menuFrame], { x: WIDTH / 2 - 90 + i * 90 - width / 2, y: 150, width: width, height: 20 }, "white");
    });
    MENU_ITEMS.forEach(function (item, index) {
        const chosen = index === menuIndex;
        drawText((chosen ? "> " : "  ") + item + "  ", WIDTH / 2, 245 + index * 42, 24, chosen ? null : "#777777");
    });
    drawText("Arrow keys and Enter to choose", WIDTH / 2, HEIGHT - 50, 16, "#999999");
    drawText((gameStarted ? "Esc: back to the game   " : "") + "M: sound " + (sound ? "on" : "off"), WIDTH / 2, HEIGHT - 25, 16, "#999999");
}

function drawPowerUpHelp() {
    drawMessage("Power-ups", []);
    POWER_UPS.forEach(function (kind, index) {
        const y = HEIGHT / 2 + index * 40;
        drawPowerUp(kind, WIDTH / 2 - 180, y - 6, 12);
        drawText(kind.text, WIDTH / 2 - 150, y, 18, null, "left");
    });
    drawText("Esc: back", WIDTH / 2, HEIGHT - 25, 16, "#999999");
}

function draw() {
    drawWorld();

    if (screen === "menu") {
        drawMenu();
    } else if (screen === "controls") {
        drawMessage("Controls", ["Move: arrow left / right", "Shoot: Space", "Pause: P      Menu: Esc", "Sound: M", "", "Esc: back"]);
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
