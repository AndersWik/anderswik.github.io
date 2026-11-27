/*
 * Cave Flyer: fly a ship through a cave that scrolls past from right to
 * left. The roof and the floor are mountains drawn with one white line:
 * touch the line and the game is over. From level 2, rocks fly at you.
 * Shoot them, or fly round them. Every level is faster, with more rocks.
 *
 *   arrow keys   fly up, down, back and forward
 *   space        shoot
 *   P            pause
 *   Esc          menu
 *   M            sound on / off
 *
 * It looks like an old arcade game: thin glowing lines on black, with
 * stars far away that drift slowly past through the cave.
 *
 * The cave is a list of points, one every SEGMENT pixels, each with the
 * height of the roof and the floor there. Every step all the points move
 * left; new ones are made at the right as the old ones leave at the left.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;          // one update step, in milliseconds
const SEGMENT = 20;              // pixels between two points of the cave
const LEVEL_STEPS = 60 * 30;     // a level lasts 30 seconds
const SHIP_SPEED = 4;            // pixels a step, in every direction
const BULLET_SPEED = 10;
const FIRE_DELAY = 12;           // steps between two shots
const SAFE_START = 8;            // the first new cave points are straight and wide too
const TOP = 44;                  // the mountains stay below the score at the top...
const MARGIN = 12;               // ...and above the bottom of the screen
const BEST_KEY = "cave-flyer-best";
const GLOW = 8;                  // how far the light spreads round the lines
const STAR_SPEED = 0.25;         // the stars move this part of the cave's speed: far away

// The ship is a triangle that points right, as in Rock Blaster: its corners,
// seen from the middle of the ship.
const SHIP_SHAPE = [[18, 0], [-14, -10], [-14, 10]];

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, playing, paused, levelDone, gameOver
let gameStarted = false;
let keys = {};

let level = 1;
let score = 0;
let best = loadBest();
let steps = 0;         // steps into this level
let ship = null;
let cave = [];         // { x, top, bottom }
let center = 0;        // the middle of the cave, as it winds
let gap = 0;           // the height of the cave
let rocks = [];        // { x, y, vx, vy, radius, corners }
let rocksLeft = 0;     // rocks still to come this level
let bullets = [];      // { x, y }
let reload = 0;        // steps until the next shot
let sparks = [];       // bits flying out of a broken rock: { x, y, dx, dy, life }
let debris = [];       // the three sides of a crashed ship: { x, y, dx, dy, angle, spin, length }
let crashTime = 0;     // when the ship crashed, to show the crash before "Game over"
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first key press
let noise = null;      // half a second of noise, for the explosions

// Stars far away, behind the cave. They drift left slowly, and come back
// at the right.
const stars = [];
for (let i = 0; i < 70; i++) {
    stars.push({ x: Math.random() * WIDTH, y: Math.random() * HEIGHT, size: Math.random() < 0.2 ? 2 : 1 });
}

// --- How hard is a level? ------------------------------------------------

// Everything that changes from level to level, in one place.
function levelSettings(n) {
    return {
        speed: 2 + (n - 1) * 0.6,                  // pixels the cave moves each step
        rocks: n === 1 ? 0 : 4 + (n - 2) * 3,      // no rocks on level 1
        rockSpeed: 1.5 + n * 0.3,                  // on top of the cave's speed
        minGap: Math.max(120, 200 - n * 8),        // the narrowest the cave gets
        maxGap: Math.max(190, 320 - n * 10),       // and the widest
        roughness: 18 + n * 3                      // how much the mountains go up and down
    };
}

// --- Starting --------------------------------------------------------------

function newGame() {
    level = 1;
    score = 0;
    gameStarted = true;
    startLevel();
}

function startLevel() {
    const settings = levelSettings(level);
    steps = 0;
    ship = { x: 120, y: HEIGHT / 2 };
    rocks = [];
    bullets = [];
    sparks = [];
    debris = [];
    reload = 0;
    rocksLeft = settings.rocks;

    // A new cave, starting straight and wide so you get a calm start.
    center = (TOP + HEIGHT - MARGIN) / 2;
    gap = settings.maxGap;
    cave = [];
    for (let x = 0; x <= WIDTH + SEGMENT; x += SEGMENT) {
        cave.push({ x: x, top: center - gap / 2, bottom: center + gap / 2 });
    }
    screen = "playing";
}

// --- Sound ---------------------------------------------------------------

// A tone that slides from one pitch to another, and fades out.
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

// An explosion: noise that fades out. "pitch" is how much of the high
// sound is let through: low for a deep boom.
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
    source.loop = true;   // a long boom can be longer than the noise
    filter.type = "lowpass";
    filter.frequency.value = pitch;
    volume.gain.setValueAtTime(0.4, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + seconds);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + seconds);
}

// --- Sparks and debris -----------------------------------------------------

function burst(x, y, count, speed) {
    for (let i = 0; i < count; i++) {
        const angle = random(0, Math.PI * 2);
        const v = random(0.5, 1) * speed;
        sparks.push({ x: x, y: y, dx: Math.cos(angle) * v, dy: Math.sin(angle) * v, life: 1 });
    }
}

// The ship breaks into its three sides, which tumble away from the middle.
function breakShip() {
    for (let i = 0; i < SHIP_SHAPE.length; i++) {
        const [ax, ay] = SHIP_SHAPE[i];
        const [bx, by] = SHIP_SHAPE[(i + 1) % SHIP_SHAPE.length];
        const mx = (ax + bx) / 2;
        const my = (ay + by) / 2;
        debris.push({
            x: ship.x + mx, y: ship.y + my,
            dx: mx * 0.08 + random(-0.5, 0.5), dy: my * 0.08 + random(-0.5, 0.5),
            angle: Math.atan2(by - ay, bx - ax), spin: random(-0.15, 0.15),
            length: Math.hypot(bx - ax, by - ay)
        });
    }
    burst(ship.x, ship.y, 24, 3);
}

// Sparks and debris keep moving after a crash, so this runs on every
// screen but the pause.
function moveSparks() {
    sparks.forEach(function (spark) {
        spark.x += spark.dx;
        spark.y += spark.dy;
        spark.life -= 0.025;
    });
    sparks = sparks.filter(function (spark) { return spark.life > 0; });
    debris.forEach(function (piece) {
        piece.x += piece.dx;
        piece.y += piece.dy;
        piece.angle += piece.spin;
        piece.dx *= 0.98;
        piece.dy *= 0.98;
    });
}

// --- The cave ------------------------------------------------------------

function random(min, max) {
    return min + Math.random() * (max - min);
}

// The next point of the cave, a little to the right of the last one. The
// middle and the height of the cave both wander a little, at random, but
// stay inside the screen.
function newCavePoint(x) {
    const settings = levelSettings(level);
    const made = steps * settings.speed / SEGMENT;   // about how many points this level has made
    if (made > SAFE_START) {
        // The cave may never climb or fall faster than the ship can follow.
        // While the cave moves one SEGMENT, the ship can move SHIP_SPEED
        // pixels up or down every step; 0.6 leaves some room to spare.
        const maxStep = SHIP_SPEED * (SEGMENT / settings.speed) * 0.6;
        center += Math.max(-maxStep, Math.min(maxStep, random(-1, 1) * settings.roughness));
        gap += random(-1, 1) * 12;
    }
    gap = Math.min(settings.maxGap, Math.max(settings.minGap, gap));
    center = Math.min(HEIGHT - MARGIN - gap / 2, Math.max(TOP + gap / 2, center));
    // A small spike on each line makes them look more like mountains.
    return {
        x: x,
        top: center - gap / 2 + random(-6, 6),
        bottom: center + gap / 2 + random(-6, 6)
    };
}

// The height of the roof and the floor at any x, between two points:
// a straight line from one point to the next (linear interpolation).
function caveAt(x) {
    for (let i = 0; i < cave.length - 1; i++) {
        const a = cave[i];
        const b = cave[i + 1];
        if (x >= a.x && x <= b.x) {
            const t = (x - a.x) / (b.x - a.x);
            return { top: a.top + (b.top - a.top) * t, bottom: a.bottom + (b.bottom - a.bottom) * t };
        }
    }
    return { top: 0, bottom: HEIGHT };
}

function moveCave(speed) {
    cave.forEach(function (point) {
        point.x -= speed;
    });
    // Points that have left at the left are thrown away...
    while (cave.length > 2 && cave[1].x < 0) {
        cave.shift();
    }
    // ...and new ones are made at the right.
    while (cave[cave.length - 1].x < WIDTH + SEGMENT) {
        cave.push(newCavePoint(cave[cave.length - 1].x + SEGMENT));
    }
}

// --- The ship ------------------------------------------------------------

// Points round the edge of the ship, to test for hits: the three corners
// and some points along each side, so a sharp mountain top can't slip in
// between two corners.
function shipPoints() {
    const points = [];
    for (let i = 0; i < SHIP_SHAPE.length; i++) {
        const [ax, ay] = SHIP_SHAPE[i];
        const [bx, by] = SHIP_SHAPE[(i + 1) % SHIP_SHAPE.length];
        for (let t = 0; t < 1; t += 0.125) {
            points.push({ x: ship.x + ax + (bx - ax) * t, y: ship.y + ay + (by - ay) * t });
        }
    }
    return points;
}

function moveShip() {
    if (keys.ArrowUp) {
        ship.y -= SHIP_SPEED;
    }
    if (keys.ArrowDown) {
        ship.y += SHIP_SPEED;
    }
    if (keys.ArrowLeft) {
        ship.x -= SHIP_SPEED;
    }
    if (keys.ArrowRight) {
        ship.x += SHIP_SPEED;
    }
    // Not out of the back or the front of the screen. Up and down there is
    // no need: the mountains are in the way.
    ship.x = Math.max(14, Math.min(WIDTH - 18, ship.x));
}

function shoot() {
    if (reload > 0) {
        return;
    }
    bullets.push({ x: ship.x + 18, y: ship.y });
    reload = FIRE_DELAY;
    tone(1200, 300, 0.1, "square", 0.04);
}

// --- Rocks ---------------------------------------------------------------

// A rock comes in from the right, somewhere in the cave. Its corners are
// at random distances from its middle, so every rock has its own shape.
function spawnRock() {
    const settings = levelSettings(level);
    const radius = random(12, 26);
    const at = caveAt(WIDTH - SEGMENT);
    const corners = [];
    for (let i = 0; i < 10; i++) {
        corners.push(radius * random(0.7, 1.1));
    }
    rocks.push({
        x: WIDTH + radius,
        y: random(at.top + radius + 10, at.bottom - radius - 10),
        vx: -(settings.speed + settings.rockSpeed * random(0.8, 1.3)),
        vy: random(-0.5, 0.5),
        radius: radius,
        corners: corners,
        turn: random(0, Math.PI * 2)
    });
}

// When should the next rock come? Spread them over the level, but not
// in the first and last three seconds.
function rockDue() {
    const settings = levelSettings(level);
    if (rocksLeft === 0) {
        return false;
    }
    const start = 180;
    const end = LEVEL_STEPS - 180;
    const sent = settings.rocks - rocksLeft;
    return steps >= start + sent * (end - start) / settings.rocks;
}

// --- Update ----------------------------------------------------------------

function crash() {
    crashTime = performance.now();
    breakShip();
    bang(500, 1.2);
    score = Math.floor(score);
    if (score > (best || 0)) {
        best = score;
        try {
            localStorage.setItem(BEST_KEY, String(best));
        } catch (error) {
            // Not saved, but the game still works.
        }
    }
    screen = "gameOver";
}

function update() {
    const settings = levelSettings(level);
    steps++;
    score += settings.speed / 10;   // points for distance flown
    reload = Math.max(0, reload - 1);

    moveCave(settings.speed);
    stars.forEach(function (star) {
        star.x -= settings.speed * STAR_SPEED;
        if (star.x < 0) {
            star.x += WIDTH;
        }
    });
    moveShip();
    if (keys[" "]) {
        shoot();
    }

    if (rockDue()) {
        spawnRock();
        rocksLeft--;
    }
    rocks.forEach(function (rock) {
        rock.x += rock.vx;
        rock.y += rock.vy;
        rock.turn += 0.02;
    });
    rocks = rocks.filter(function (rock) { return rock.x > -rock.radius; });

    // Bullets fly right, and stop at the mountains or a rock.
    bullets.forEach(function (bullet) {
        bullet.x += BULLET_SPEED;
    });
    bullets = bullets.filter(function (bullet) {
        const at = caveAt(bullet.x);
        if (bullet.x > WIDTH || bullet.y <= at.top || bullet.y >= at.bottom) {
            return false;
        }
        const hit = rocks.find(function (rock) {
            return Math.hypot(rock.x - bullet.x, rock.y - bullet.y) < rock.radius;
        });
        if (hit) {
            rocks = rocks.filter(function (rock) { return rock !== hit; });
            score += 50;
            burst(hit.x, hit.y, Math.round(hit.radius / 2), 2.5);
            bang(1200, 0.3);
            return false;
        }
        return true;
    });

    // Did the ship touch a mountain or a rock?
    const touched = shipPoints().some(function (p) {
        const at = caveAt(p.x);
        if (p.y <= at.top || p.y >= at.bottom) {
            return true;
        }
        return rocks.some(function (rock) {
            return Math.hypot(rock.x - p.x, rock.y - p.y) < rock.radius * 0.85;
        });
    });
    if (touched) {
        crash();
        return;
    }

    if (steps >= LEVEL_STEPS) {
        score += level * 100;
        level++;
        screen = "levelDone";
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

function drawStars() {
    stars.forEach(function (star) {
        ctx.fillStyle = star.size === 2 ? "rgba(255, 255, 255, 0.6)" : "rgba(255, 255, 255, 0.35)";
        ctx.fillRect(star.x, star.y, star.size, star.size);
    });
}

// The rock above the roof or below the floor: from the line out to the
// edge of the screen, filled with a dark grey, so the cave looks solid.
function fillRock(side, edge) {
    ctx.beginPath();
    ctx.moveTo(cave[0].x, edge);
    cave.forEach(function (point) {
        ctx.lineTo(point.x, point[side]);
    });
    ctx.lineTo(cave[cave.length - 1].x, edge);
    ctx.closePath();
    ctx.fillStyle = "#15151c";
    ctx.fill();
}

// One white line through the points: the roof or the floor.
function drawLine(side) {
    ctx.beginPath();
    cave.forEach(function (point, i) {
        if (i === 0) {
            ctx.moveTo(point.x, point[side]);
        } else {
            ctx.lineTo(point.x, point[side]);
        }
    });
    glow("rgba(255, 255, 255, 0.8)");
    ctx.strokeStyle = "white";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.shadowBlur = 0;
}

function drawShip() {
    ctx.beginPath();
    SHIP_SHAPE.forEach(function (corner, i) {
        if (i === 0) {
            ctx.moveTo(ship.x + corner[0], ship.y + corner[1]);
        } else {
            ctx.lineTo(ship.x + corner[0], ship.y + corner[1]);
        }
    });
    ctx.closePath();
    glow("rgba(255, 255, 255, 0.9)");
    ctx.strokeStyle = "white";
    ctx.lineWidth = 2;
    ctx.stroke();

    if (screen === "playing") {
        // A flickering flame behind the ship.
        const flame = random(8, 14);
        glow("orange");
        ctx.beginPath();
        ctx.moveTo(ship.x - 14, ship.y - 5);
        ctx.lineTo(ship.x - 14 - flame, ship.y);
        ctx.lineTo(ship.x - 14, ship.y + 5);
        ctx.strokeStyle = "orange";
        ctx.stroke();
    }
    ctx.shadowBlur = 0;
}

// The three sides of a crashed ship, each a line turning round its middle.
function drawDebris() {
    glow("rgba(255, 120, 100, 0.9)");
    ctx.strokeStyle = "#ff8a75";
    ctx.lineWidth = 2;
    debris.forEach(function (piece) {
        const dx = Math.cos(piece.angle) * piece.length / 2;
        const dy = Math.sin(piece.angle) * piece.length / 2;
        ctx.beginPath();
        ctx.moveTo(piece.x - dx, piece.y - dy);
        ctx.lineTo(piece.x + dx, piece.y + dy);
        ctx.stroke();
    });
    ctx.shadowBlur = 0;
}

function drawSparks() {
    sparks.forEach(function (spark) {
        ctx.fillStyle = "rgba(255, 220, 160, " + spark.life + ")";
        ctx.fillRect(spark.x - 1.5, spark.y - 1.5, 3, 3);
    });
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
    ctx.fillStyle = "#15151c";
    ctx.fill();
    glow("rgba(200, 200, 200, 0.8)");
    ctx.strokeStyle = "#c8c8c8";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.shadowBlur = 0;
}

function drawHud() {
    drawText("Score " + Math.floor(score), 20, 28, 18, null, "left");
    drawText("Level " + level, 220, 28, 18, "#999999", "left");
    // How far through the level: a thin frame that fills up.
    ctx.fillStyle = "white";
    ctx.fillRect(WIDTH - 168, 18, 146 * Math.min(1, steps / LEVEL_STEPS), 8);
    ctx.strokeStyle = "white";
    ctx.lineWidth = 1;
    ctx.strokeRect(WIDTH - 170.5, 15.5, 151, 13);
}

function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.65)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawText(title, WIDTH / 2, HEIGHT / 2 - 50, 40);
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 30, 18, "#bbbbbb");
    });
}

// The menu: a still cave behind the text, like a title screen.
function drawMenu() {
    drawText("Cave Flyer", WIDTH / 2, HEIGHT / 2 - 80, 56);
    const lines = [
        "Fly through the cave. Don't touch the walls.",
        "From level 2, rocks fly at you: shoot them or fly round them."
    ];
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 - 20 + index * 28, 16, "#bbbbbb");
    });
    // "Press Enter" blinks, once a second.
    if (Math.floor(performance.now() / 500) % 2 === 0) {
        drawText("> Press Enter to start", WIDTH / 2, HEIGHT / 2 + 70, 22);
    }
    const bottom = [];
    if (best !== null) {
        bottom.push("Best " + best);
    }
    bottom.push("M: sound " + (sound ? "on" : "off"));
    if (gameStarted) {
        bottom.push("Esc: back to the game");
    }
    drawText(bottom.join("    "), WIDTH / 2, HEIGHT - 30, 16, "#999999");
}

function draw() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawStars();

    if (screen === "menu") {
        drawMenu();
        return;
    }

    fillRock("top", 0);
    fillRock("bottom", HEIGHT);
    drawLine("top");
    drawLine("bottom");
    rocks.forEach(drawRock);
    drawSparks();
    glow("white");
    ctx.fillStyle = "white";
    bullets.forEach(function (bullet) {
        ctx.fillRect(bullet.x - 4, bullet.y - 1, 8, 2);
    });
    ctx.shadowBlur = 0;
    if (screen === "gameOver") {
        drawDebris();
    } else {
        drawShip();
    }
    drawHud();

    if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "levelDone") {
        const next = levelSettings(level);
        drawMessage("Level " + (level - 1) + " done!", [
            "Next: faster, with " + next.rocks + " rocks",
            "Press Enter for level " + level
        ]);
    } else if (screen === "gameOver" && performance.now() - crashTime > 1000) {
        // First a second to see the ship break up, then the message.
        drawMessage("Game over", [
            "Score " + Math.floor(score) + "   Level " + level,
            "Best " + best,
            "Enter: play again   Esc: menu"
        ]);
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
        if (screen !== "paused") {
            moveSparks();
        }
        leftover -= STEP;
    }

    draw();
    requestAnimationFrame(gameLoop);
}

// --- Keyboard ------------------------------------------------------------

function loadBest() {
    try {
        const saved = Number(localStorage.getItem(BEST_KEY));
        return saved > 0 ? saved : null;
    } catch (error) {
        return null;
    }
}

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

requestAnimationFrame(gameLoop);
