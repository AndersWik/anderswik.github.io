/*
 * Tux Shooter: penguins pop up in doors and windows. Shoot the bad guys
 * before they disappear, but don't shoot the civilians.
 *
 *   click   shoot (6 bullets)
 *   Space   reload
 *   P       pause
 *   Esc     menu
 *   M       sound on / off
 *
 * The game is drawn on a <canvas>. A loop runs about 60 times a second:
 * it updates the game a fixed number of steps, then draws everything.
 * "screen" says what is shown: the menu, the game, the pause text...
 *
 * The level data (the scenes, the penguins and where they pop up) is in
 * levels.js. Everything is drawn with code, in a modern cartoon style:
 * soft gradients for light and shade, and no pictures.
 */

// --- Settings ------------------------------------------------------------

const MAX_BULLETS = 6;
const START_LIVES = 3;
const TARGET_TIME = 2000;    // ms a target stays before it hides again
const TARGET_WIDTH = 80;
const TARGET_HEIGHT = 120;
const ENEMY_CHANCE = 0.7;    // 70% of targets are enemies
const STEP = 1000 / 60;      // one update step, in milliseconds
const POP_TIME = 180;        // ms a penguin takes to pop up, or to hide again
const FONT = "system-ui, 'Segoe UI', Roboto, Ubuntu, 'Helvetica Neue', Arial, sans-serif";
const INK = "#1b2238";       // outlines: a very dark blue, softer than black
const RED = "#ff4757";
const GREEN = "#2ed47a";
const GOLD = "#ffc531";

// --- Canvas --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
let ctx = canvas.getContext("2d");    // "let": penguins are drawn on other canvases too
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, controls, briefing, playing, paused, levelDone, won, gameOver
let menuIndex = 0;
let gameStarted = false;

let levelIndex = 0;
let score = 0;
let lives = START_LIVES;
let bullets = MAX_BULLETS;
let targets = [];      // the targets showing right now
let hits = [];         // penguins that were hit, dropping away: { spot, look, isEnemy, x, y, time }
let shots = [];        // where the last shots went: { x, y, time }
let floaters = [];     // "+100" and "-1 ♥" floating up: { x, y, text, color, time }
let spawned = 0;       // targets shown so far this level
let gameTime = 0;      // ms of playing time; stops while paused
let nextSpawnTime = 0;
let hurtUntil = 0;     // show red edges until this time
let steps = 0;         // steps since the page opened, for things that blink and move

let mouseX = WIDTH / 2;
let mouseY = HEIGHT / 2;
let mouseInside = false;
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first click or key press
let noise = null;      // half a second of noise, for the shots

const MENU_ITEMS = ["Start", "Controls"];
const MENU_TOP = 280;  // where the first menu button is
const MENU_GAP = 66;

// Things in the scenes that stay put, or move on their own: stars, the
// city far away, falling snow.
const STARS = [];
for (let i = 0; i < 80; i++) {
    STARS.push({ x: Math.random() * 800, y: Math.random() * 300, size: Math.random() < 0.15 ? 2 : 1.2 });
}
const SKYLINE = [];
for (let x = -20; x < 800; x += 40 + Math.floor(Math.random() * 30)) {
    SKYLINE.push({ x: x, width: 40 + Math.random() * 40, height: 120 + Math.random() * 200 });
}
const SNOW = [];
for (let i = 0; i < 60; i++) {
    SNOW.push({ x: Math.random() * 800, y: Math.random() * 600, size: 1.5 + Math.random() * 2.5, speed: 0.4 + Math.random() * 0.8 });
}

// --- Helpers -------------------------------------------------------------

function randomItem(list) {
    return list[Math.floor(Math.random() * list.length)];
}

function level() {
    return LEVELS[levelIndex];
}

function startGame() {
    levelIndex = 0;
    score = 0;
    lives = START_LIVES;
    gameStarted = true;
    startLevel();
}

// Every level starts with a card that shows who to shoot and who not.
function startLevel() {
    targets = [];
    hits = [];
    shots = [];
    floaters = [];
    spawned = 0;
    bullets = MAX_BULLETS;
    gameTime = 0;
    nextSpawnTime = level().interval;
    hurtUntil = 0;
    screen = "briefing";
}

function nextLevel() {
    levelIndex++;
    startLevel();
}

function loseLife() {
    lives--;
    hurtUntil = gameTime + 250;
}

function addFloater(x, y, text, color) {
    floaters.push({ x: x, y: y, text: text, color: color, time: gameTime });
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

// A bang: a short burst of noise.
function bang() {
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
    filter.frequency.value = 1800;
    volume.gain.setValueAtTime(0.5, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.2);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + 0.2);
}

// A tune: notes one after the other, the last one longer.
function tune(notes) {
    notes.forEach(function (note, i) {
        const last = i === notes.length - 1;
        tone(note, last && notes[0] > note ? note * 0.9 : note, last ? 0.5 : 0.15, "triangle", 0.2, i * 0.15);
    });
}

// Browsers only allow sound after the player has clicked or pressed
// something.
function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// --- Targets -------------------------------------------------------------

function spawnTarget() {
    // Spots that have no target in them right now.
    const freeSpots = level().spots.filter(function (spot) {
        return !targets.some(function (target) {
            return target.spot === spot;
        });
    });
    if (freeSpots.length === 0) {
        return; // try again next step
    }

    const spot = randomItem(freeSpots);
    const isEnemy = Math.random() < ENEMY_CHANCE;

    targets.push({
        spot: spot,
        x: spot.x,
        y: spot.y,
        isEnemy: isEnemy,
        look: randomItem(isEnemy ? level().enemies : level().civilians),
        showTime: gameTime,
        hideTime: gameTime + TARGET_TIME
    });
    spawned++;
    nextSpawnTime = gameTime + level().interval;
    tone(400, 800, 0.08, "sine", 0.1);   // a little pop
}

function isHit(target, x, y) {
    return x >= target.x && x <= target.x + TARGET_WIDTH &&
        y >= target.y && y <= target.y + TARGET_HEIGHT;
}

function shoot(x, y) {
    if (bullets === 0) {
        tone(1200, 1100, 0.03, "square", 0.08);   // click: empty
        return;
    }
    bullets--;
    bang();
    shots.push({ x: x, y: y, time: gameTime });

    // Look from the last target, which is drawn on top, to the first.
    for (let i = targets.length - 1; i >= 0; i--) {
        const target = targets[i];
        if (isHit(target, x, y)) {
            if (target.isEnemy) {
                score += 100;
                addFloater(x, y - 24, "+100", GOLD);
                tone(300, 120, 0.15, "square", 0.12);    // bonk
                tone(1320, 1320, 0.12, "sine", 0.1, 0.1); // and a ding
            } else {
                loseLife();
                addFloater(x, y - 24, "-1 ♥", RED);
                tone(500, 200, 0.4, "triangle", 0.2);    // oh no
            }
            hits.push({ spot: target.spot, look: target.look, isEnemy: target.isEnemy, x: x, y: y, time: gameTime });
            targets.splice(i, 1);
            return;
        }
    }
}

function reload() {
    bullets = MAX_BULLETS;
    tone(900, 700, 0.04, "square", 0.08);         // click
    tone(600, 500, 0.06, "square", 0.08, 0.12);   // clack
}

// --- Update --------------------------------------------------------------

// One step of the game: only runs while playing.
function update() {
    gameTime += STEP;

    if (spawned < level().targets && gameTime >= nextSpawnTime) {
        spawnTarget();
    }

    // Enemies that hide again before they are shot cost a life.
    targets = targets.filter(function (target) {
        if (gameTime < target.hideTime) {
            return true;
        }
        if (target.isEnemy) {
            loseLife();
            addFloater(target.x + TARGET_WIDTH / 2, target.y + 10, "-1 ♥", RED);
            tone(500, 200, 0.4, "triangle", 0.2);
        }
        return false;
    });

    hits = hits.filter(function (hit) {
        return gameTime < hit.time + 600;
    });
    shots = shots.filter(function (shot) {
        return gameTime < shot.time + 300;
    });
    floaters = floaters.filter(function (floater) {
        return gameTime < floater.time + 900;
    });

    if (lives <= 0) {
        screen = "gameOver";
        tune([392, 370, 349, 330]);   // wah, wah, wah, wahhh
    } else if (spawned === level().targets && targets.length === 0) {
        screen = levelIndex === LEVELS.length - 1 ? "won" : "levelDone";
        tune(screen === "won" ? [523, 659, 784, 1047] : [523, 659, 784]);
    }
}

// --- Drawing: shapes, light and text -----------------------------------------

function circle(x, y, radius) {
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
}

// A shape with a dark outline: fill it, then stroke it.
function fillAndOutline(fill, width) {
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.strokeStyle = INK;
    ctx.lineWidth = width || 2;
    ctx.stroke();
}

// Paint the current shape in a color, lit from above: a soft shine at the
// top, a little shade at the bottom, and a dark outline round it. "top"
// and "bottom" are where the shape starts and ends.
function paint(color, top, bottom, width) {
    ctx.fillStyle = color;
    ctx.fill();
    const light = ctx.createLinearGradient(0, top, 0, bottom);
    light.addColorStop(0, "rgba(255, 255, 255, 0.4)");
    light.addColorStop(0.45, "rgba(255, 255, 255, 0)");
    light.addColorStop(1, "rgba(0, 0, 0, 0.28)");
    ctx.fillStyle = light;
    ctx.fill();
    ctx.strokeStyle = INK;
    ctx.lineWidth = width || 2;
    ctx.stroke();
}

function starPath(x, y, radius) {
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
        const r = i % 2 === 0 ? radius : radius * 0.45;
        const angle = -Math.PI / 2 + i * Math.PI / 5;
        ctx.lineTo(x + Math.cos(angle) * r, y + Math.sin(angle) * r);
    }
    ctx.closePath();
}

function heartPath(x, y, size) {
    ctx.beginPath();
    ctx.moveTo(x, y + size * 0.75);
    ctx.bezierCurveTo(x - size * 1.1, y + size * 0.1, x - size * 0.9, y - size * 0.8, x, y - size * 0.3);
    ctx.bezierCurveTo(x + size * 0.9, y - size * 0.8, x + size * 1.1, y + size * 0.1, x, y + size * 0.75);
}

// Bold, clean letters with a soft shadow.
function drawText(text, x, y, size, color, align) {
    ctx.save();
    ctx.font = "800 " + size + "px " + FONT;
    ctx.textAlign = align || "center";
    ctx.shadowColor = "rgba(0, 0, 0, 0.35)";
    ctx.shadowBlur = 6;
    ctx.shadowOffsetY = 2;
    ctx.fillStyle = color || "white";
    ctx.fillText(text, x, y);
    ctx.restore();
}

// The big titles: thick letters like a sticker, with a darker side under
// them and a gradient from yellow to orange.
function drawTitle(text, x, y, size) {
    ctx.save();
    ctx.font = "900 " + size + "px " + FONT;
    ctx.textAlign = "center";
    ctx.shadowColor = "rgba(0, 0, 0, 0.4)";
    ctx.shadowBlur = 18;
    ctx.shadowOffsetY = 8;
    ctx.fillStyle = "#b8401c";
    const depth = Math.round(size / 12);
    ctx.fillText(text, x, y + depth);
    ctx.shadowColor = "transparent";
    for (let i = depth - 1; i > 0; i--) {
        ctx.fillText(text, x, y + i);
    }
    const fill = ctx.createLinearGradient(0, y - size * 0.75, 0, y);
    fill.addColorStop(0, "#fff4b0");
    fill.addColorStop(0.5, "#ffc531");
    fill.addColorStop(1, "#ff8a1c");
    ctx.fillStyle = fill;
    ctx.fillText(text, x, y);
    ctx.restore();
}

// A see-through dark pill, for the score, the level and the lives.
function drawPill(x, y, width, height) {
    ctx.save();
    ctx.shadowColor = "rgba(0, 0, 0, 0.25)";
    ctx.shadowBlur = 10;
    ctx.shadowOffsetY = 3;
    ctx.fillStyle = "rgba(16, 22, 44, 0.66)";
    ctx.beginPath();
    ctx.roundRect(x, y, width, height, height / 2);
    ctx.fill();
    ctx.restore();
    ctx.strokeStyle = "rgba(255, 255, 255, 0.15)";
    ctx.lineWidth = 1.5;
    ctx.stroke();
}

// A dark card with round corners, for menus and messages.
function drawCard(x, y, width, height) {
    ctx.save();
    ctx.shadowColor = "rgba(0, 0, 0, 0.45)";
    ctx.shadowBlur = 30;
    ctx.shadowOffsetY = 10;
    const fill = ctx.createLinearGradient(0, y, 0, y + height);
    fill.addColorStop(0, "rgba(38, 48, 94, 0.95)");
    fill.addColorStop(1, "rgba(20, 26, 56, 0.95)");
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.roundRect(x, y, width, height, 28);
    ctx.fill();
    ctx.restore();
    ctx.strokeStyle = "rgba(255, 255, 255, 0.14)";
    ctx.lineWidth = 2;
    ctx.stroke();
}

// A big rounded button. The chosen one is gold, with a darker edge under
// it, so it looks raised.
function drawButton(text, x, y, width, height, chosen) {
    if (chosen) {
        ctx.fillStyle = "#c9701c";
        ctx.beginPath();
        ctx.roundRect(x, y + 5, width, height, 16);
        ctx.fill();
        const face = ctx.createLinearGradient(0, y, 0, y + height);
        face.addColorStop(0, "#ffe27a");
        face.addColorStop(1, "#ffb22e");
        ctx.fillStyle = face;
    } else {
        ctx.fillStyle = "rgba(255, 255, 255, 0.08)";
    }
    ctx.beginPath();
    ctx.roundRect(x, y, width, height, 16);
    ctx.fill();
    if (!chosen) {
        ctx.strokeStyle = "rgba(255, 255, 255, 0.18)";
        ctx.lineWidth = 2;
        ctx.stroke();
    }
    ctx.save();
    ctx.font = "800 24px " + FONT;
    ctx.textAlign = "center";
    ctx.fillStyle = chosen ? "#4a2400" : "#cdd6f6";
    ctx.fillText(text, x + width / 2, y + height / 2 + 8);
    ctx.restore();
}

// A key on the keyboard, like Space or Esc.
function drawKey(text, x, y) {
    ctx.font = "800 15px " + FONT;
    const width = Math.max(34, ctx.measureText(text).width + 20);
    ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
    ctx.beginPath();
    ctx.roundRect(x - width / 2, y - 18, width, 30, 8);
    ctx.fill();
    ctx.fillStyle = "#eef2ff";
    ctx.beginPath();
    ctx.roundRect(x - width / 2, y - 20, width, 27, 8);
    ctx.fill();
    ctx.fillStyle = "#1b2238";
    ctx.textAlign = "center";
    ctx.fillText(text, x, y - 1);
}

// --- Drawing: a penguin ------------------------------------------------------

// The outline of the head and body in one: a round head on a pear-shaped
// body.
function bodyPath() {
    ctx.beginPath();
    ctx.moveTo(40, 14);
    ctx.bezierCurveTo(58, 14, 68, 26, 68, 42);
    ctx.bezierCurveTo(68, 52, 66, 58, 68, 64);
    ctx.bezierCurveTo(76, 80, 76, 104, 62, 113);
    ctx.quadraticCurveTo(40, 121, 18, 113);
    ctx.bezierCurveTo(4, 104, 4, 80, 12, 64);
    ctx.bezierCurveTo(14, 58, 12, 52, 12, 42);
    ctx.bezierCurveTo(12, 26, 22, 14, 40, 14);
    ctx.closePath();
}

// A flipper from the shoulder at (x, y), turned by "angle": 0 is straight
// up, Math.PI straight down.
function drawFlipper(x, y, angle, length, colors) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);
    ctx.beginPath();
    ctx.ellipse(0, -length / 2, 7.5, length / 2, 0, 0, Math.PI * 2);
    const fill = ctx.createLinearGradient(-7, 0, 7, 0);
    fill.addColorStop(0, colors[0]);
    fill.addColorStop(1, colors[2]);
    fillAndOutline(fill, 2.2);
    ctx.restore();
}

// A penguin in an 80 x 120 box with (0, 0) at its top left. "look" says
// what it wears and holds (see levels.js). A hit one is dizzy.
function drawPenguin(look, dizzy) {
    ctx.lineJoin = "round";
    ctx.lineCap = "round";
    const scared = look.face === "scared";
    // Light, middle and dark: a grey suit, or the penguin's own dark blue.
    const colors = look.suit ? ["#7a7f8f", "#454956", "#262830"] : ["#5d6f9c", "#2b3657", "#151b2f"];

    // Feet.
    [26, 54].forEach(function (x) {
        ctx.beginPath();
        ctx.ellipse(x, 115, 12, 5, 0, 0, Math.PI * 2);
        paint("#ff9b2e", 110, 120, 2);
    });

    // The flippers behind the body: both up in the air when scared, so
    // civilians are easy to tell from enemies. An enemy has one down, and
    // holds a snowball up high or a weapon in front.
    if (scared) {
        drawFlipper(16, 66, -0.5, 34, colors);
        drawFlipper(64, 66, 0.5, 34, colors);
    } else {
        drawFlipper(15, 70, Math.PI + 0.3, 30, colors);
        if (look.hold === "snowball") {
            drawFlipper(62, 66, 0.45, 32, colors);
            drawHeld(look);
        } else if (!look.hold) {
            drawFlipper(65, 70, Math.PI - 0.3, 30, colors);
        }
    }

    // The body, lit from the top left, with a cool light along its right
    // edge: the same path again, moved a little to the left, and drawn
    // only inside the body.
    const body = ctx.createRadialGradient(30, 32, 4, 40, 70, 72);
    body.addColorStop(0, colors[0]);
    body.addColorStop(0.45, colors[1]);
    body.addColorStop(1, colors[2]);
    bodyPath();
    ctx.fillStyle = body;
    ctx.fill();
    ctx.save();
    ctx.clip();
    ctx.translate(-3, 0);
    bodyPath();
    ctx.strokeStyle = "rgba(160, 200, 255, 0.45)";
    ctx.lineWidth = 6;
    ctx.stroke();
    ctx.restore();

    if (look.suit) {
        drawSuit(look);
    } else {
        // The white belly, a little shaded at the bottom.
        const belly = ctx.createLinearGradient(0, 64, 0, 114);
        belly.addColorStop(0, "#ffffff");
        belly.addColorStop(1, "#c9d3e6");
        ctx.beginPath();
        ctx.ellipse(40, 89, 23, 25, 0, 0, Math.PI * 2);
        ctx.fillStyle = belly;
        ctx.fill();
    }
    bodyPath();
    ctx.strokeStyle = INK;
    ctx.lineWidth = 2.5;
    ctx.stroke();

    // A shine on the top of the head.
    ctx.fillStyle = "rgba(255, 255, 255, 0.22)";
    ctx.beginPath();
    ctx.ellipse(28, 24, 9, 4.5, -0.6, 0, Math.PI * 2);
    ctx.fill();

    // The white face, like a heart round the eyes.
    const face = ctx.createLinearGradient(0, 28, 0, 66);
    face.addColorStop(0, "#ffffff");
    face.addColorStop(1, "#dbe3f0");
    ctx.fillStyle = face;
    ctx.beginPath();
    ctx.arc(30, 41, 13.5, 0, Math.PI * 2);
    ctx.arc(50, 41, 13.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(17, 45);
    ctx.quadraticCurveTo(40, 74, 63, 45);
    ctx.fill();

    drawFace(look, dizzy);
    if (look.scarf) {
        drawScarf(look.scarf);
    }
    if (look.hat) {
        drawHat(look);
    } else {
        drawTuft(colors);
    }

    // A weapon in front, held in a flipper pointing forward.
    if (!scared && look.hold && look.hold !== "snowball") {
        drawHeld(look);
        drawFlipper(56, 76, 1.15, 26, colors);
    }

}

// Stars going round the head of a hit penguin.
function drawDizzyStars() {
    for (let i = 0; i < 3; i++) {
        const angle = steps / 8 + i * Math.PI * 2 / 3;
        starPath(40 + Math.cos(angle) * 24, 10 + Math.sin(angle) * 6, 6);
        fillAndOutline(GOLD, 1.5);
    }
}

// A penguin is a lot of shapes, and up to eight of them are drawn 60 times
// a second. So each look is drawn only once, on a hidden canvas of its
// own, and after that the game just copies that picture. It is drawn three
// times as big, so it stays sharp in the windows, where it is shown bigger.
const PICTURE_SCALE = 3;
const PICTURE_EDGE = 20;   // room round the box, for hats and weapons
const pictures = new Map();

function penguinPicture(look, dizzy) {
    const key = JSON.stringify(look) + dizzy;
    if (!pictures.has(key)) {
        const picture = document.createElement("canvas");
        picture.width = (TARGET_WIDTH + PICTURE_EDGE * 2) * PICTURE_SCALE;
        picture.height = (TARGET_HEIGHT + PICTURE_EDGE * 2) * PICTURE_SCALE;
        const gameContext = ctx;
        ctx = picture.getContext("2d");
        ctx.scale(PICTURE_SCALE, PICTURE_SCALE);
        ctx.translate(PICTURE_EDGE, PICTURE_EDGE);
        drawPenguin(look, dizzy);
        ctx = gameContext;
        pictures.set(key, picture);
    }
    return pictures.get(key);
}

// Copy a penguin's picture into its 80 x 120 box at (0, 0).
function stampPenguin(look, dizzy) {
    ctx.drawImage(penguinPicture(look, dizzy), -PICTURE_EDGE, -PICTURE_EDGE,
        TARGET_WIDTH + PICTURE_EDGE * 2, TARGET_HEIGHT + PICTURE_EDGE * 2);
    if (dizzy) {
        drawDizzyStars();
    }
}

// Eyes, brows and beak. Enemies glare with red eyes; civilians have big
// scared eyes, pink cheeks and a drop of sweat. A hit penguin has X eyes.
function drawFace(look, dizzy) {
    const scared = look.face === "scared";
    [-1, 1].forEach(function (side) {
        const x = 40 + side * 10;
        const y = 41;
        if (dizzy) {
            ctx.strokeStyle = INK;
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(x - 5, y - 5);
            ctx.lineTo(x + 5, y + 5);
            ctx.moveTo(x + 5, y - 5);
            ctx.lineTo(x - 5, y + 5);
            ctx.stroke();
            return;
        }
        ctx.beginPath();
        ctx.ellipse(x, y, scared ? 8 : 7.5, scared ? 9.5 : 8, 0, 0, Math.PI * 2);
        fillAndOutline("white", 1.8);

        if (scared) {
            // Small pupils: scared stiff.
            circle(x - side * 0.5, y + 1, 3.2);
            ctx.fillStyle = INK;
            ctx.fill();
        } else {
            // A red iris, looking in towards the middle.
            const iris = ctx.createRadialGradient(x - side * 1.5, y + 0.5, 1, x - side * 1.5, y + 1.5, 5);
            iris.addColorStop(0, "#ff6b6b");
            iris.addColorStop(1, "#a3122a");
            circle(x - side * 1.5, y + 1.5, 4.6);
            ctx.fillStyle = iris;
            ctx.fill();
            circle(x - side * 1.5, y + 1.5, 2.2);
            ctx.fillStyle = "#1b0a10";
            ctx.fill();
        }
        // Two shines, so the eyes look wet and alive.
        ctx.fillStyle = "white";
        circle(x - side * 1.5 - 1.6, y - 1.2, 1.6);
        ctx.fill();
        circle(x - side * 1.5 + 1.4, y + 2.8, 0.8);
        ctx.fill();

        if (scared) {
            // Worried brows: higher in the middle.
            ctx.strokeStyle = INK;
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(x + side * 8, y - 12);
            ctx.quadraticCurveTo(x, y - 17, x - side * 6, y - 16);
            ctx.stroke();
        } else {
            // A lid over the top of the eye, lower in the middle, and a
            // thick brow over it.
            ctx.save();
            ctx.beginPath();
            ctx.ellipse(x, y, 7.5, 8, 0, 0, Math.PI * 2);
            ctx.clip();
            ctx.beginPath();
            ctx.moveTo(x - side * 9, y - 1);
            ctx.lineTo(x + side * 9, y - 7);
            ctx.lineTo(x + side * 9, y - 12);
            ctx.lineTo(x - side * 9, y - 12);
            ctx.closePath();
            ctx.fillStyle = "#d4dcea";
            ctx.fill();
            ctx.restore();
            ctx.strokeStyle = INK;
            ctx.lineWidth = 1.8;
            ctx.beginPath();
            ctx.moveTo(x - side * 7.5, y - 1.6);
            ctx.lineTo(x + side * 7.5, y - 6.4);
            ctx.stroke();
            ctx.lineWidth = 4.5;
            ctx.beginPath();
            ctx.moveTo(x + side * 10, y - 13);
            ctx.lineTo(x - side * 6, y - 5);
            ctx.stroke();
        }
    });

    if (scared && !dizzy) {
        ctx.fillStyle = "rgba(255, 110, 150, 0.5)";
        [21, 59].forEach(function (x) {
            ctx.beginPath();
            ctx.ellipse(x, 52, 5, 3, 0, 0, Math.PI * 2);
            ctx.fill();
        });
        // A drop of sweat on the side of the head.
        const drop = ctx.createLinearGradient(0, 18, 0, 32);
        drop.addColorStop(0, "#e8f7ff");
        drop.addColorStop(1, "#6cc4f5");
        ctx.beginPath();
        ctx.moveTo(67, 18);
        ctx.quadraticCurveTo(73, 28, 67, 31);
        ctx.quadraticCurveTo(61, 28, 67, 18);
        fillAndOutline(drop, 1.5);
    }

    if (look.eyepatch && !dizzy) {
        ctx.strokeStyle = INK;
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(13, 29);
        ctx.lineTo(67, 47);
        ctx.stroke();
        ctx.beginPath();
        ctx.ellipse(50, 41, 9, 8.5, 0, 0, Math.PI * 2);
        paint("#23232b", 32, 50, 2);
    }

    // The beak: closed in a frown when angry, open when scared or hit.
    const orange = ctx.createLinearGradient(0, 44, 0, 60);
    orange.addColorStop(0, "#ffc05a");
    orange.addColorStop(1, "#f0801a");
    if (scared || dizzy) {
        ctx.beginPath();
        ctx.ellipse(40, 56, 6, 5, 0, 0, Math.PI * 2);
        fillAndOutline("#7a1f2b", 1.8);
        ctx.fillStyle = "#ff7a8a";
        ctx.beginPath();
        ctx.ellipse(40, 59, 3.5, 2, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.beginPath();
        ctx.moveTo(31, 50);
        ctx.quadraticCurveTo(40, 43, 49, 50);
        ctx.quadraticCurveTo(40, 54, 31, 50);
        fillAndOutline(orange, 1.8);
    } else {
        ctx.beginPath();
        ctx.moveTo(31, 52);
        ctx.quadraticCurveTo(40, 44, 49, 52);
        ctx.quadraticCurveTo(40, 60, 31, 52);
        fillAndOutline(orange, 1.8);
        ctx.strokeStyle = INK;
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(33, 54);
        ctx.quadraticCurveTo(40, 50, 47, 54);
        ctx.stroke();
    }
    ctx.fillStyle = "rgba(255, 255, 255, 0.6)";
    ctx.beginPath();
    ctx.ellipse(37, 48.5, 3, 1.3, -0.3, 0, Math.PI * 2);
    ctx.fill();
}

// A few feathers sticking up on top of a head without a hat.
function drawTuft(colors) {
    ctx.beginPath();
    ctx.moveTo(34, 16);
    ctx.quadraticCurveTo(33, 4, 41, 2);
    ctx.quadraticCurveTo(38, 8, 42, 15);
    ctx.quadraticCurveTo(45, 7, 51, 7);
    ctx.quadraticCurveTo(46, 11, 46, 17);
    ctx.closePath();
    paint(colors[1], 2, 17, 2);
}

// A striped suit with a white shirt, lapels and a tie.
function drawSuit(look) {
    ctx.save();
    bodyPath();
    ctx.clip();
    ctx.strokeStyle = "rgba(255, 255, 255, 0.13)";
    ctx.lineWidth = 1;
    for (let x = 9; x < 74; x += 6) {
        ctx.beginPath();
        ctx.moveTo(x, 60);
        ctx.lineTo(x, 120);
        ctx.stroke();
    }
    ctx.restore();
    ctx.beginPath();
    ctx.moveTo(27, 62);
    ctx.lineTo(40, 98);
    ctx.lineTo(53, 62);
    ctx.closePath();
    paint("#f4f1ea", 62, 98, 1.8);
    [-1, 1].forEach(function (side) {
        ctx.beginPath();
        ctx.moveTo(40 + side * 13, 62);
        ctx.lineTo(40 + side * 20, 70);
        ctx.lineTo(40 + side * 5, 92);
        ctx.closePath();
        paint("#3a3d48", 62, 92, 1.5);
    });
    ctx.beginPath();
    ctx.moveTo(40, 64);
    ctx.lineTo(45, 70);
    ctx.lineTo(42, 88);
    ctx.lineTo(40, 92);
    ctx.lineTo(38, 88);
    ctx.lineTo(35, 70);
    ctx.closePath();
    paint(look.tie || "#d42020", 64, 92, 1.5);
    // A white handkerchief in the breast pocket.
    ctx.beginPath();
    ctx.moveTo(56, 80);
    ctx.lineTo(59, 75);
    ctx.lineTo(62, 79);
    ctx.lineTo(65, 76);
    ctx.lineTo(65, 81);
    ctx.closePath();
    fillAndOutline("white", 1.2);
}

// A knitted scarf: a band round the neck and a tail hanging down.
function drawScarf(color) {
    ctx.beginPath();
    ctx.roundRect(45, 62, 12, 26, 4);
    paint(color, 62, 88, 2);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.45)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(47, 72);
    ctx.lineTo(55, 72);
    ctx.moveTo(47, 80);
    ctx.lineTo(55, 80);
    ctx.stroke();
    ctx.strokeStyle = INK;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    for (let x = 47.5; x < 56; x += 3) {
        ctx.moveTo(x, 88);
        ctx.lineTo(x, 92);
    }
    ctx.stroke();
    ctx.beginPath();
    ctx.roundRect(13, 57, 54, 12, 6);
    paint(color, 57, 69, 2);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.45)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let x = 22; x < 62; x += 9) {
        ctx.moveTo(x, 59);
        ctx.lineTo(x, 67);
    }
    ctx.stroke();
}

function drawHat(look) {
    const color = look.hatColor;
    if (look.hat === "beanie") {
        ctx.beginPath();
        ctx.moveTo(12, 34);
        ctx.bezierCurveTo(12, 4, 68, 4, 68, 34);
        ctx.closePath();
        paint(color, 8, 34, 2.2);
        // Knitted ribs, then the folded edge.
        ctx.strokeStyle = "rgba(0, 0, 0, 0.15)";
        ctx.lineWidth = 2;
        ctx.beginPath();
        for (let x = 20; x < 64; x += 7) {
            ctx.moveTo(x, 28);
            ctx.quadraticCurveTo(40 + (x - 40) * 0.6, 14, 40 + (x - 40) * 0.3, 10);
        }
        ctx.stroke();
        ctx.beginPath();
        ctx.roundRect(10, 27, 60, 11, 5.5);
        paint(color, 27, 38, 2.2);
        ctx.strokeStyle = "rgba(0, 0, 0, 0.18)";
        ctx.beginPath();
        for (let x = 16; x < 66; x += 5) {
            ctx.moveTo(x, 30);
            ctx.lineTo(x, 35);
        }
        ctx.stroke();
        // A fluffy pompom: puffs drawn with a thick outline first, then
        // filled, so only the outside edge shows.
        const puffs = [[40, 6, 6], [34, 3, 4], [46, 3, 4], [35, 10, 4], [45, 10, 4], [40, 0, 4]];
        ctx.strokeStyle = INK;
        ctx.lineWidth = 4;
        puffs.forEach(function (p) {
            circle(p[0], p[1], p[2]);
            ctx.stroke();
        });
        ctx.fillStyle = "#f8f4ea";
        puffs.forEach(function (p) {
            circle(p[0], p[1], p[2]);
            ctx.fill();
        });
    } else if (look.hat === "fedora") {
        ctx.beginPath();
        ctx.ellipse(40, 31, 37, 7.5, 0, 0, Math.PI * 2);
        paint(color, 24, 38, 2.2);
        ctx.beginPath();
        ctx.moveTo(18, 31);
        ctx.bezierCurveTo(17, 14, 22, 4, 30, 6);
        ctx.quadraticCurveTo(40, 11, 50, 6);
        ctx.bezierCurveTo(58, 4, 63, 14, 62, 31);
        ctx.closePath();
        paint(color, 4, 31, 2.2);
        // The band, and the front of the brim over the bottom of the crown.
        ctx.save();
        ctx.clip();
        ctx.fillStyle = "#16161b";
        ctx.fillRect(10, 22, 60, 6);
        ctx.restore();
        ctx.beginPath();
        ctx.ellipse(40, 31, 37, 7.5, 0, 0, Math.PI);
        paint(color, 31, 39, 2.2);
    } else if (look.hat === "tricorn") {
        ctx.beginPath();
        ctx.moveTo(4, 28);
        ctx.quadraticCurveTo(40, -14, 76, 28);
        ctx.quadraticCurveTo(40, 16, 4, 28);
        ctx.closePath();
        paint("#26262f", 0, 28, 2.2);
        ctx.strokeStyle = "#f0c05a";
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(9, 26);
        ctx.quadraticCurveTo(40, 15, 71, 26);
        ctx.stroke();
        drawSkull(40, 11, 0.55);
    } else if (look.hat === "bandana") {
        ctx.beginPath();
        ctx.arc(40, 34, 26, Math.PI * 1.05, Math.PI * 1.95);
        ctx.lineTo(63, 32);
        ctx.lineTo(17, 32);
        ctx.closePath();
        paint(color, 8, 32, 2.2);
        ctx.fillStyle = "rgba(255, 255, 255, 0.9)";
        [[28, 20], [40, 14], [52, 20], [22, 28], [34, 27], [47, 27], [58, 28]].forEach(function (d) {
            circle(d[0], d[1], 2);
            ctx.fill();
        });
        // The knot and its two tails, at the side.
        ctx.beginPath();
        ctx.moveTo(63, 26);
        ctx.lineTo(76, 20);
        ctx.lineTo(73, 31);
        ctx.closePath();
        ctx.moveTo(63, 30);
        ctx.lineTo(74, 38);
        ctx.lineTo(66, 40);
        ctx.closePath();
        paint(color, 20, 40, 2);
    } else if (look.hat === "bow") {
        [-1, 1].forEach(function (side) {
            ctx.beginPath();
            ctx.moveTo(52, 15);
            ctx.bezierCurveTo(52 + side * 6, 2, 52 + side * 16, 6, 52 + side * 13, 15);
            ctx.bezierCurveTo(52 + side * 16, 24, 52 + side * 6, 28, 52, 15);
            paint(color, 4, 26, 2);
        });
        circle(52, 15, 4);
        paint(color, 11, 19, 2);
    }
}

// A little skull and crossbones, for the pirates' hats and flag.
function drawSkull(x, y, size) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size, size);
    ctx.strokeStyle = "white";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-12, 4);
    ctx.lineTo(12, 18);
    ctx.moveTo(12, 4);
    ctx.lineTo(-12, 18);
    ctx.stroke();
    ctx.fillStyle = "white";
    circle(0, 0, 9);
    ctx.fill();
    ctx.fillRect(-5, 6, 10, 6);
    ctx.fillStyle = "#1f1f26";
    ctx.beginPath();
    ctx.arc(-3.5, -1, 2.5, 0, Math.PI * 2);
    ctx.arc(3.5, -1, 2.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
}

// What an enemy holds: a snowball up high, or a weapon pointing forward.
function drawHeld(look) {
    if (look.hold === "snowball") {
        const snow = ctx.createRadialGradient(68, 23, 2, 72, 28, 12);
        snow.addColorStop(0, "white");
        snow.addColorStop(1, "#b9dcf2");
        circle(72, 28, 11);
        fillAndOutline(snow, 2);
        ctx.fillStyle = "rgba(90, 150, 200, 0.5)";
        [[76, 31], [70, 33], [77, 25]].forEach(function (d) {
            circle(d[0], d[1], 1.3);
            ctx.fill();
        });
        return;
    }
    ctx.save();
    if (look.hold === "pistol") {
        ctx.translate(76, 60);
        ctx.rotate(-0.15);
        ctx.beginPath();
        ctx.roundRect(-4, -2, 9, 16, 3);
        paint("#5a3b26", -2, 14, 1.8);
        ctx.beginPath();
        ctx.roundRect(-6, -9, 24, 9, 3);
        paint("#8a93a3", -9, 0, 1.8);
        circle(16, -4.5, 2);
        ctx.fillStyle = INK;
        ctx.fill();
    } else if (look.hold === "flintlock") {
        ctx.translate(72, 62);
        ctx.rotate(-0.25);
        ctx.beginPath();
        ctx.moveTo(-6, 14);
        ctx.quadraticCurveTo(-8, 2, 2, -2);
        ctx.lineTo(24, -4);
        ctx.lineTo(24, 1);
        ctx.lineTo(4, 4);
        ctx.quadraticCurveTo(2, 10, 2, 15);
        ctx.closePath();
        paint("#8a5a2b", -4, 15, 1.8);
        ctx.beginPath();
        ctx.roundRect(2, -8, 22, 5, 2);
        paint("#d9ac4f", -8, -3, 1.6);
        // The wide mouth of the barrel.
        ctx.beginPath();
        ctx.moveTo(23, -9);
        ctx.lineTo(29, -12);
        ctx.lineTo(29, -1);
        ctx.lineTo(23, -2);
        ctx.closePath();
        paint("#d9ac4f", -12, -1, 1.6);
    } else if (look.hold === "tommygun") {
        ctx.translate(62, 66);
        ctx.rotate(-0.12);
        ctx.beginPath();
        ctx.roundRect(-16, -4, 14, 9, 3);
        paint("#8a5a2b", -4, 5, 1.6);
        ctx.beginPath();
        ctx.roundRect(-4, -8, 28, 10, 3);
        paint("#4a4e5a", -8, 2, 1.8);
        ctx.beginPath();
        ctx.roundRect(22, -6, 10, 6, 2);
        paint("#2c2f38", -6, 0, 1.6);
        ctx.strokeStyle = "rgba(255, 255, 255, 0.35)";
        ctx.lineWidth = 1;
        ctx.beginPath();
        for (let x = 24; x < 32; x += 2.5) {
            ctx.moveTo(x, -5);
            ctx.lineTo(x, -1);
        }
        ctx.stroke();
        // The round drum of bullets under it.
        circle(6, 8, 8);
        paint("#3a3d48", 0, 16, 1.8);
        circle(6, 8, 3);
        ctx.fillStyle = "#6b7080";
        ctx.fill();
    } else if (look.hold === "sword") {
        // A curved cutlass, shining along its edge, with a gold guard.
        const steel = ctx.createLinearGradient(66, 0, 86, 0);
        steel.addColorStop(0, "#ffffff");
        steel.addColorStop(1, "#9aa6b8");
        ctx.beginPath();
        ctx.moveTo(72, 62);
        ctx.quadraticCurveTo(88, 36, 80, 4);
        ctx.quadraticCurveTo(77, 34, 65, 58);
        ctx.closePath();
        fillAndOutline(steel, 1.8);
        ctx.strokeStyle = "rgba(255, 255, 255, 0.9)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(72, 52);
        ctx.quadraticCurveTo(80, 36, 79, 16);
        ctx.stroke();
        ctx.beginPath();
        ctx.ellipse(68, 60, 9, 3.5, -0.5, 0, Math.PI * 2);
        paint("#f0c05a", 56, 64, 1.8);
    }
    ctx.restore();
}

// --- Drawing: the scenes -----------------------------------------------------

function drawSky(stops) {
    const sky = ctx.createLinearGradient(0, 0, 0, HEIGHT);
    stops.forEach(function (stop) {
        sky.addColorStop(stop[0], stop[1]);
    });
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
}

// A soft round glow; "color" is "red, green, blue".
function drawGlow(x, y, radius, color, strength) {
    const glow = ctx.createRadialGradient(x, y, 0, x, y, radius);
    glow.addColorStop(0, "rgba(" + color + ", " + (strength || 0.6) + ")");
    glow.addColorStop(1, "rgba(" + color + ", 0)");
    ctx.fillStyle = glow;
    circle(x, y, radius);
    ctx.fill();
}

// A cloud: round puffs with a flat bottom, white on top and "shade" below.
function drawCloud(x, y, size, shade) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size, size);
    ctx.beginPath();
    ctx.rect(-80, -60, 160, 80);
    ctx.clip();
    const fill = ctx.createLinearGradient(0, -36, 0, 20);
    fill.addColorStop(0, "#ffffff");
    fill.addColorStop(1, shade);
    ctx.fillStyle = fill;
    [[-34, 10, 20], [-8, -6, 28], [24, 0, 24], [46, 12, 16]].forEach(function (c) {
        circle(c[0], c[1], c[2]);
        ctx.fill();
    });
    ctx.restore();
}

// Hills or mountains far away: a line of points, filled down to "bottom".
function drawRange(points, bottom, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.moveTo(points[0][0], bottom);
    points.forEach(function (p) {
        ctx.lineTo(p[0], p[1]);
    });
    ctx.lineTo(points[points.length - 1][0], bottom);
    ctx.closePath();
    ctx.fill();
}

// A shape through the points, with the corners rounded off.
function smoothShape(points) {
    ctx.beginPath();
    ctx.moveTo(points[0][0], points[0][1]);
    for (let i = 1; i < points.length - 1; i++) {
        const middleX = (points[i][0] + points[i + 1][0]) / 2;
        const middleY = (points[i][1] + points[i + 1][1]) / 2;
        ctx.quadraticCurveTo(points[i][0], points[i][1], middleX, middleY);
    }
    const last = points[points.length - 1];
    ctx.lineTo(last[0], last[1]);
    ctx.closePath();
}

function polygon(points) {
    ctx.beginPath();
    points.forEach(function (p) {
        ctx.lineTo(p[0], p[1]);
    });
    ctx.closePath();
}

// The sea from "top" down, with little ripples of light that drift along.
function drawSea(top, light, dark) {
    const sea = ctx.createLinearGradient(0, top, 0, HEIGHT);
    sea.addColorStop(0, light);
    sea.addColorStop(1, dark);
    ctx.fillStyle = sea;
    ctx.fillRect(0, top, WIDTH, HEIGHT - top);
    ctx.fillStyle = "rgba(255, 255, 255, 0.28)";
    for (let i = 0; i < 18; i++) {
        const y = top + 8 + (i * 29) % (HEIGHT - top - 10);
        const x = (i * 131 + steps * (0.2 + (i % 3) * 0.12)) % (WIDTH + 120) - 60;
        ctx.beginPath();
        ctx.roundRect(x, y, 24 + (i * 17) % 40, 3, 1.5);
        ctx.fill();
    }
}

const ICEBERG = [[70, 560], [100, 430], [130, 330], [122, 230], [180, 110], [250, 50], [330, 28], [420, 20],
    [510, 38], [590, 84], [642, 180], [632, 280], [672, 380], [712, 470], [742, 560]];

// Level 1: a big iceberg in the sea, with caves.
function drawIceScene() {
    drawSky([[0, "#4aa3ea"], [0.55, "#a8dcfa"], [1, "#e6f7ff"]]);
    drawGlow(670, 110, 150, "255, 250, 220", 0.8);
    circle(670, 110, 34);
    ctx.fillStyle = "#fffbe6";
    ctx.fill();
    drawCloud(90, 120, 1.1, "#cfe6f7");
    drawCloud(700, 250, 0.8, "#cfe6f7");
    drawCloud(560, 60, 0.55, "#cfe6f7");

    // Icy mountains far away, paler the further away they are.
    drawRange([[0, 440], [70, 392], [150, 420], [230, 372], [300, 410], [380, 386], [470, 418], [560, 360],
        [640, 404], [720, 378], [800, 412]], 500, "#d6edf9");
    drawRange([[0, 470], [90, 440], [170, 462], [260, 432], [350, 466], [450, 446], [560, 470], [660, 438],
        [800, 462]], 500, "#b4dbf2");
    drawSea(496, "#3aa0d8", "#155f97");

    // The iceberg: lit from the top left, with flat faces of ice.
    const ice = ctx.createLinearGradient(150, 30, 700, 560);
    ice.addColorStop(0, "#f4fcff");
    ice.addColorStop(1, "#86c3ea");
    smoothShape(ICEBERG);
    ctx.fillStyle = ice;
    ctx.fill();
    ctx.save();
    ctx.clip();
    ctx.fillStyle = "rgba(255, 255, 255, 0.45)";
    polygon([[120, 60], [330, 10], [300, 180], [210, 250], [90, 250]]);
    ctx.fill();
    ctx.fillStyle = "rgba(255, 255, 255, 0.22)";
    polygon([[330, 10], [520, 20], [420, 170], [300, 180]]);
    ctx.fill();
    ctx.fillStyle = "rgba(30, 100, 170, 0.2)";
    polygon([[590, 60], [760, 60], [760, 570], [610, 570], [585, 330], [620, 190]]);
    ctx.fill();
    ctx.fillStyle = "rgba(30, 100, 170, 0.12)";
    polygon([[60, 380], [140, 380], [150, 570], [60, 570]]);
    ctx.fill();
    // Snow on top, ending in a wavy edge.
    ctx.fillStyle = "white";
    ctx.beginPath();
    ctx.moveTo(100, 0);
    ctx.lineTo(700, 0);
    ctx.lineTo(700, 120);
    for (let x = 700; x >= 100; x -= 20) {
        const top = x < 420 ? 20 + (420 - x) * 0.55 : 20 + (x - 420) * 0.4;
        ctx.lineTo(x, top + 26 + Math.sin(x / 23) * 6);
    }
    ctx.closePath();
    ctx.fill();
    // Under the water, the ice is bluer.
    ctx.fillStyle = "rgba(30, 130, 200, 0.45)";
    ctx.fillRect(0, 542, WIDTH, 60);
    ctx.restore();
    smoothShape(ICEBERG);
    ctx.strokeStyle = "#2b4a70";
    ctx.lineWidth = 2.5;
    ctx.stroke();
    // Foam where the iceberg meets the sea.
    ctx.strokeStyle = "rgba(255, 255, 255, 0.85)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let x = 80; x <= 735; x += 6) {
        ctx.lineTo(x, 542 + Math.sin(x / 9 + steps / 12) * 2);
    }
    ctx.stroke();
}

// The hull of the ship: straight on top, curved at the bottom.
function hullPath() {
    ctx.beginPath();
    ctx.moveTo(50, 320);
    ctx.lineTo(750, 320);
    ctx.quadraticCurveTo(730, 500, 640, 530);
    ctx.lineTo(160, 530);
    ctx.quadraticCurveTo(70, 500, 50, 320);
    ctx.closePath();
}

// Level 2: a pirate ship on the sea, at sunset.
function drawShipScene() {
    drawSky([[0, "#3557b8"], [0.4, "#b678b4"], [0.68, "#ffa46b"], [0.78, "#ffd890"]]);
    drawGlow(650, 456, 200, "255, 200, 120", 0.7);
    const sun = ctx.createLinearGradient(0, 410, 0, 470);
    sun.addColorStop(0, "#fff2b0");
    sun.addColorStop(1, "#ffa040");
    circle(650, 454, 40);
    ctx.fillStyle = sun;
    ctx.fill();
    drawCloud(110, 130, 1, "#f2b6c4");
    drawCloud(560, 110, 0.75, "#f2b6c4");

    // An island far away, with palm trees.
    drawRange([[0, 470], [20, 456], [70, 444], [130, 450], [170, 470]], 470, "#6a4c7c");
    [[60, 446, -0.2], [104, 448, 0.15]].forEach(function (palm) {
        ctx.strokeStyle = "#6a4c7c";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(palm[0], palm[1]);
        ctx.quadraticCurveTo(palm[0] + palm[2] * 20, palm[1] - 20, palm[0] + palm[2] * 40, palm[1] - 34);
        ctx.stroke();
        ctx.lineWidth = 4;
        for (let i = 0; i < 5; i++) {
            const angle = Math.PI * (1.05 + i * 0.22);
            const topX = palm[0] + palm[2] * 40;
            const topY = palm[1] - 34;
            ctx.beginPath();
            ctx.moveTo(topX, topY);
            ctx.quadraticCurveTo(topX + Math.cos(angle) * 12, topY + Math.sin(angle) * 12 - 4, topX + Math.cos(angle) * 20, topY + Math.sin(angle) * 20 + 6);
            ctx.stroke();
        }
    });
    // Two seagulls gliding past.
    ctx.strokeStyle = "rgba(60, 40, 80, 0.7)";
    ctx.lineWidth = 2;
    [[0, 170], [300, 200]].forEach(function (bird) {
        const x = (bird[0] + steps * 0.5) % 900 - 50;
        const y = bird[1] + Math.sin(steps / 20 + bird[0]) * 6;
        const flap = Math.sin(steps / 6 + bird[0]) * 3;
        ctx.beginPath();
        ctx.moveTo(x - 9, y - flap);
        ctx.quadraticCurveTo(x - 4, y - 5, x, y);
        ctx.quadraticCurveTo(x + 4, y - 5, x + 9, y - flap);
        ctx.stroke();
    });

    drawSea(468, "#f0a07a", "#253f80");
    // The sun shines on the water in a line of light.
    ctx.fillStyle = "rgba(255, 225, 160, 0.6)";
    for (let y = 476, i = 0; y < HEIGHT; y += 10, i++) {
        const width = 70 - i * 3 + Math.sin(steps / 10 + i) * 8;
        ctx.beginPath();
        ctx.roundRect(650 - width / 2, y, width, 3, 1.5);
        ctx.fill();
    }

    // Ropes from the top of the mast to the ends of the ship.
    ctx.strokeStyle = "#4a3020";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(300, 70);
    ctx.lineTo(60, 314);
    ctx.moveTo(300, 70);
    ctx.lineTo(740, 314);
    ctx.stroke();

    // The mast and a big sail, behind the cabins, and the flag on top.
    ctx.beginPath();
    ctx.rect(294, 62, 12, 278);
    paint("#7a4a22", 62, 340, 2);
    ctx.beginPath();
    ctx.moveTo(196, 106);
    ctx.quadraticCurveTo(300, 126, 404, 106);
    ctx.quadraticCurveTo(424, 170, 404, 236);
    ctx.quadraticCurveTo(300, 222, 196, 236);
    ctx.quadraticCurveTo(184, 170, 196, 106);
    const sail = ctx.createLinearGradient(196, 0, 410, 0);
    sail.addColorStop(0, "#fffaf0");
    sail.addColorStop(1, "#e2cfae");
    fillAndOutline(sail, 2.5);
    ctx.strokeStyle = "rgba(120, 90, 50, 0.3)";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    [250, 300, 350].forEach(function (x) {
        ctx.moveTo(x, 116);
        ctx.quadraticCurveTo(x + 6, 170, x, 226);
    });
    ctx.stroke();
    // A patch, sewn on.
    ctx.fillStyle = "#e8d3a8";
    ctx.fillRect(340, 180, 26, 22);
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = "#8a6a3a";
    ctx.strokeRect(340, 180, 26, 22);
    ctx.setLineDash([]);

    // The flag at the top of the mast waves: its free end goes up and down.
    const wave = Math.sin(steps / 10) * 4;
    ctx.beginPath();
    ctx.moveTo(306, 64);
    ctx.quadraticCurveTo(340, 60 + wave, 372, 68 + wave);
    ctx.lineTo(372, 102 + wave);
    ctx.quadraticCurveTo(340, 94 + wave, 306, 98);
    ctx.closePath();
    paint("#23232b", 60, 104, 2);
    drawSkull(339, 78 + wave / 2, 0.8);

    // The hull: planks of wood, curved at the bottom, with a gold stripe.
    const wood = ctx.createLinearGradient(0, 320, 0, 530);
    wood.addColorStop(0, "#b8814c");
    wood.addColorStop(1, "#5e3a1c");
    hullPath();
    ctx.fillStyle = wood;
    ctx.fill();
    ctx.save();
    ctx.clip();
    ctx.strokeStyle = "rgba(50, 25, 10, 0.35)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (let y = 344; y < 530; y += 20) {
        ctx.moveTo(40, y);
        ctx.lineTo(760, y);
    }
    ctx.stroke();
    const gold = ctx.createLinearGradient(0, 330, 0, 338);
    gold.addColorStop(0, "#ffe08a");
    gold.addColorStop(1, "#b8862b");
    ctx.fillStyle = gold;
    ctx.fillRect(40, 330, 720, 8);
    // Darker and wet near the water.
    ctx.fillStyle = "rgba(20, 40, 80, 0.4)";
    ctx.fillRect(40, 506, 720, 30);
    ctx.restore();
    hullPath();
    ctx.strokeStyle = INK;
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.beginPath();
    ctx.rect(44, 310, 712, 12);
    paint("#8a5a2b", 310, 322, 2);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.8)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let x = 130; x <= 670; x += 6) {
        ctx.lineTo(x, 516 + Math.sin(x / 10 + steps / 10) * 2);
    }
    ctx.stroke();

    // Barrels on the deck.
    [[262, 290, 26], [478, 288, 32]].forEach(function (b) {
        ctx.beginPath();
        ctx.roundRect(b[0], b[1], b[2], 322 - b[1], 6);
        paint("#9a6434", b[1], 322, 2);
        ctx.strokeStyle = "#4a4e5a";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(b[0] + 1, b[1] + 8);
        ctx.lineTo(b[0] + b[2] - 1, b[1] + 8);
        ctx.moveTo(b[0] + 1, 314);
        ctx.lineTo(b[0] + b[2] - 1, 314);
        ctx.stroke();
    });

    // Three cabins on the deck, each with a lantern.
    [[110, 130, 150, 200], [330, 182, 140, 150], [520, 160, 160, 170]].forEach(function (c) {
        ctx.beginPath();
        ctx.rect(c[0], c[1], c[2], c[3]);
        paint("#b07a46", c[1], c[1] + c[3], 2.5);
        ctx.save();
        ctx.clip();
        ctx.strokeStyle = "rgba(60, 30, 10, 0.25)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let x = c[0] + 14; x < c[0] + c[2]; x += 14) {
            ctx.moveTo(x, c[1]);
            ctx.lineTo(x, c[1] + c[3]);
        }
        ctx.stroke();
        ctx.restore();
        ctx.beginPath();
        ctx.roundRect(c[0] - 10, c[1] - 12, c[2] + 20, 14, 4);
        paint("#6b3f1c", c[1] - 12, c[1] + 2, 2);
        const lanternX = c[0] + c[2] - 12;
        const lanternY = c[1] + 22;
        drawGlow(lanternX, lanternY, 30, "255, 200, 90", 0.7);
        ctx.beginPath();
        ctx.roundRect(lanternX - 5, lanternY - 8, 10, 16, 3);
        fillAndOutline("#ffd86b", 1.5);
        ctx.strokeStyle = INK;
        ctx.beginPath();
        ctx.moveTo(lanternX, lanternY - 8);
        ctx.lineTo(lanternX, c[1] + 2);
        ctx.stroke();
    });
}

// Level 3: a brick club in gangster town, at night.
function drawCityScene() {
    drawSky([[0, "#0c0f2e"], [0.55, "#2a1f58"], [1, "#6a3070"]]);
    STARS.forEach(function (star, i) {
        ctx.fillStyle = "rgba(255, 255, 255, " + (0.4 + 0.4 * Math.sin(steps / 25 + i)) + ")";
        ctx.fillRect(star.x, star.y, star.size, star.size);
    });
    drawGlow(52, 160, 80, "220, 220, 255", 0.35);
    circle(52, 160, 26);
    ctx.fillStyle = "#f4f1dc";
    ctx.fill();
    ctx.fillStyle = "rgba(180, 175, 150, 0.5)";
    [[44, 152, 6], [60, 168, 4], [58, 150, 3]].forEach(function (c) {
        circle(c[0], c[1], c[2]);
        ctx.fill();
    });

    // The city far away: two rows of dark blocks with lit windows.
    SKYLINE.forEach(function (building, i) {
        const far = i % 2 === 0;
        const height = building.height * (far ? 1.15 : 0.8);
        ctx.fillStyle = far ? "#2c2456" : "#1c1838";
        ctx.fillRect(building.x, 592 - height, building.width, height);
        ctx.fillStyle = far ? "rgba(255, 220, 140, 0.35)" : "rgba(255, 210, 120, 0.6)";
        for (let y = 592 - height + 12; y < 580; y += 18) {
            for (let x = building.x + 8; x < building.x + building.width - 8; x += 14) {
                if ((x * 7 + y * 3 + i) % 5 === 0) {
                    ctx.fillRect(x, y, 5, 7);
                }
            }
        }
    });

    // Street lamps on both sides, with a cone of light.
    [50, 750].forEach(function (x) {
        const cone = ctx.createLinearGradient(0, 330, 0, 592);
        cone.addColorStop(0, "rgba(255, 220, 140, 0.4)");
        cone.addColorStop(1, "rgba(255, 220, 140, 0.05)");
        ctx.fillStyle = cone;
        polygon([[x - 8, 336], [x + 8, 336], [x + 50, 592], [x - 50, 592]]);
        ctx.fill();
        ctx.beginPath();
        ctx.rect(x - 4, 340, 8, 252);
        paint("#2a2d3a", 340, 592, 1.5);
        drawGlow(x, 330, 40, "255, 220, 140", 0.8);
        ctx.beginPath();
        ctx.roundRect(x - 12, 318, 24, 18, 6);
        fillAndOutline("#ffe7a8", 2);
    });

    // The club: red brick, darker at the sides, with a stone edge on top.
    const brick = ctx.createLinearGradient(0, 110, 0, 590);
    brick.addColorStop(0, "#b04a32");
    brick.addColorStop(1, "#6e2818");
    ctx.beginPath();
    ctx.rect(100, 110, 600, 485);
    ctx.fillStyle = brick;
    ctx.fill();
    ctx.save();
    ctx.clip();
    // All the lines between the bricks in one path: much faster to draw.
    ctx.strokeStyle = "rgba(40, 10, 5, 0.3)";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    for (let y = 120, row = 0; y < 595; y += 14, row++) {
        ctx.moveTo(100, y);
        ctx.lineTo(700, y);
        for (let x = 100 + (row % 2) * 15; x < 700; x += 30) {
            ctx.moveTo(x, y);
            ctx.lineTo(x, y + 14);
        }
    }
    ctx.stroke();
    const sides = ctx.createLinearGradient(100, 0, 700, 0);
    sides.addColorStop(0, "rgba(20, 0, 30, 0.45)");
    sides.addColorStop(0.2, "rgba(20, 0, 30, 0)");
    sides.addColorStop(0.8, "rgba(20, 0, 30, 0)");
    sides.addColorStop(1, "rgba(20, 0, 30, 0.45)");
    ctx.fillStyle = sides;
    ctx.fillRect(100, 110, 600, 485);
    ctx.restore();
    ctx.beginPath();
    ctx.rect(100, 110, 600, 485);
    ctx.strokeStyle = INK;
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.beginPath();
    ctx.rect(88, 94, 624, 20);
    paint("#d8cfbd", 94, 114, 2);
    ctx.fillStyle = "rgba(0, 0, 0, 0.18)";
    for (let x = 96; x < 708; x += 16) {
        ctx.fillRect(x, 106, 8, 8);
    }

    // The sign over the street, in neon that flickers now and then.
    const on = Math.floor(steps / 12) % 17 !== 0;
    ctx.beginPath();
    ctx.roundRect(326, 466, 148, 64, 12);
    paint("#1a1424", 466, 530, 2.5);
    ctx.save();
    ctx.shadowColor = "#ff4fb0";
    ctx.shadowBlur = on ? 20 : 0;
    ctx.strokeStyle = on ? "#ff7cc8" : "#6a3a58";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(334, 474, 132, 48, 8);
    ctx.stroke();
    ctx.font = "900 italic 34px " + FONT;
    ctx.textAlign = "center";
    ctx.fillStyle = on ? "#ffd0ec" : "#6a3a58";
    ctx.fillText("CLUB", 400, 510);
    ctx.restore();

    // Lamps on the wall beside the doors.
    [148, 272, 528, 652].forEach(function (x) {
        drawGlow(x, 484, 34, "255, 210, 120", 0.6);
        ctx.beginPath();
        ctx.roundRect(x - 5, 474, 10, 18, 4);
        fillAndOutline("#ffe08a", 1.5);
    });

    // The pavement.
    ctx.fillStyle = "#4a4e5e";
    ctx.fillRect(0, 590, WIDTH, 10);
    ctx.fillStyle = "#6b7084";
    ctx.fillRect(0, 590, WIDTH, 3);
}

function drawScene() {
    const scene = level().scene;
    if (scene === "ice") {
        drawIceScene();
    } else if (scene === "ship") {
        drawShipScene();
    } else {
        drawCityScene();
    }
}

// Snow falls on the iceberg, in front of everything.
function drawWeather() {
    if (level().scene !== "ice") {
        return;
    }
    ctx.fillStyle = "rgba(255, 255, 255, 0.85)";
    SNOW.forEach(function (flake, i) {
        const y = (flake.y + steps * flake.speed) % 620 - 10;
        const x = (flake.x + Math.sin(steps / 40 + i) * 12 + 800) % 800;
        circle(x, y, flake.size);
        ctx.fill();
    });
}

// --- Drawing: doors and windows -----------------------------------------------

// The opening a target pops up in: a little bigger than its box. Caves in
// the ice and doors have a round top.
function openingPath(spot) {
    const x = spot.x - 8;
    const y = spot.y - 8;
    const width = TARGET_WIDTH + 16;
    const height = TARGET_HEIGHT + 16;
    const scene = level().scene;
    ctx.beginPath();
    if (scene === "ice") {
        ctx.moveTo(x, y + height);
        ctx.lineTo(x, y + width / 2);
        ctx.arc(x + width / 2, y + width / 2, width / 2, Math.PI, 0);
        ctx.lineTo(x + width, y + height);
        ctx.closePath();
    } else if (spot.place === "door") {
        const round = scene === "ship" ? 30 : 12;
        ctx.roundRect(x, y, width, height, [round, round, 0, 0]);
    } else {
        ctx.roundRect(x, y, width, height, 6);
    }
}

// What you see in an opening when nobody is there.
function openingInside(spot) {
    const scene = level().scene;
    let colors = ["#2a1a10", "#4a2e1a"];     // inside the ship
    if (scene === "ice") {
        colors = ["#103052", "#2a6c9a"];
    } else if (scene === "city") {
        // Windows of the club are lit, warm yellow; the doors are dark.
        colors = spot.place === "window" ? ["#ffe7a6", "#f0a24a"] : ["#1c1220", "#3a2232"];
    }
    const inside = ctx.createLinearGradient(0, spot.y - 8, 0, spot.y + TARGET_HEIGHT + 8);
    inside.addColorStop(0, colors[0]);
    inside.addColorStop(1, colors[1]);
    return inside;
}

// Things inside an opening, behind the penguin: blinds in the club's
// windows.
function drawOpeningBack(spot) {
    if (level().scene === "city" && spot.place === "window") {
        ctx.fillStyle = "rgba(160, 100, 40, 0.35)";
        for (let y = spot.y - 8; y < spot.y + 22; y += 6) {
            ctx.fillRect(spot.x - 8, y, TARGET_WIDTH + 16, 3);
        }
    }
}

// A red glow behind an enemy: danger! It pulses a little.
function drawDanger(spot, strength) {
    const x = spot.x + TARGET_WIDTH / 2;
    const y = spot.y + (spot.place === "window" ? 40 : 60);
    const pulse = 0.8 + 0.2 * Math.sin(steps / 5);
    const glow = ctx.createRadialGradient(x, y, 10, x, y, 90);
    glow.addColorStop(0, "rgba(255, 50, 70, " + 0.8 * strength * pulse + ")");
    glow.addColorStop(1, "rgba(255, 50, 70, 0)");
    ctx.save();
    openingPath(spot);
    ctx.clip();
    ctx.fillStyle = glow;
    ctx.fillRect(spot.x - 10, spot.y - 10, TARGET_WIDTH + 20, TARGET_HEIGHT + 20);
    ctx.restore();
}

// A soft shadow at the top of the opening, so the penguin is inside it.
function drawOpeningShade(spot) {
    const shade = ctx.createLinearGradient(0, spot.y - 8, 0, spot.y + 24);
    shade.addColorStop(0, "rgba(0, 0, 0, 0.45)");
    shade.addColorStop(1, "rgba(0, 0, 0, 0)");
    ctx.save();
    openingPath(spot);
    ctx.clip();
    ctx.fillStyle = shade;
    ctx.fillRect(spot.x - 8, spot.y - 8, TARGET_WIDTH + 16, 32);
    ctx.restore();
}

// The frame round an opening, drawn after the penguin, so it is in front.
function drawFrame(spot) {
    const scene = level().scene;
    const x = spot.x - 8;
    const y = spot.y - 8;
    const width = TARGET_WIDTH + 16;
    const height = TARGET_HEIGHT + 16;

    if (scene === "ice") {
        // A rim of light ice, icicles hanging from the top, and snow at
        // the bottom.
        openingPath(spot);
        ctx.strokeStyle = "#e6f6ff";
        ctx.lineWidth = 8;
        ctx.stroke();
        ctx.strokeStyle = "#2b4a70";
        ctx.lineWidth = 2;
        ctx.stroke();
        const middleX = x + width / 2;
        const middleY = y + width / 2;
        [1.2, 1.36, 1.5, 1.62, 1.8].forEach(function (a, i) {
            const angle = Math.PI * a;
            const baseX = middleX + Math.cos(angle) * (width / 2 - 2);
            const baseY = middleY + Math.sin(angle) * (width / 2 - 2);
            const length = 9 + (i % 2) * 7;
            polygon([[baseX - 4, baseY], [baseX + 4, baseY], [baseX, baseY + length]]);
            fillAndOutline("#e6f6ff", 1.5);
        });
        ctx.beginPath();
        ctx.ellipse(middleX, y + height, width / 2 + 10, 8, 0, 0, Math.PI * 2);
        fillAndOutline("white", 2);
        return;
    }

    if (scene === "city" && spot.place === "window") {
        // Red velvet curtains at the sides, in front of the penguin.
        [-1, 1].forEach(function (side) {
            const edge = side === -1 ? x : x + width;
            ctx.beginPath();
            ctx.moveTo(edge, y);
            ctx.lineTo(edge - side * 18, y);
            ctx.quadraticCurveTo(edge - side * 8, y + height / 2, edge - side * 14, y + height);
            ctx.lineTo(edge, y + height);
            ctx.closePath();
            paint("#b0203a", y, y + height, 1.5);
        });
    }

    // A frame: wood on the ship, light stone in the city.
    openingPath(spot);
    ctx.strokeStyle = INK;
    ctx.lineWidth = 12;
    ctx.stroke();
    ctx.strokeStyle = scene === "city" ? (spot.place === "window" ? "#e8dcc4" : "#3a2a26") : "#8a5a2b";
    ctx.lineWidth = 8;
    ctx.stroke();
    ctx.save();
    ctx.translate(-2, -2);
    openingPath(spot);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.25)";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();

    if (scene === "ship" && spot.place === "window") {
        // A gun port: the lid is open, held up above it.
        polygon([[x - 6, y - 8], [x + width + 6, y - 8], [x + width - 4, y - 24], [x + 4, y - 24]]);
        paint("#7a4a22", y - 24, y - 8, 2);
    } else if (scene === "city" && spot.place === "window") {
        // A stone sill under the window and a keystone over it.
        ctx.beginPath();
        ctx.roundRect(x - 12, y + height + 2, width + 24, 10, 3);
        paint("#e8dcc4", y + height + 2, y + height + 12, 2);
        polygon([[x + width / 2 - 9, y - 10], [x + width / 2 + 9, y - 10], [x + width / 2 + 6, y + 4], [x + width / 2 - 6, y + 4]]);
        paint("#e8dcc4", y - 10, y + 4, 2);
    }
}

// --- Drawing: the targets ------------------------------------------------------

// How far a penguin has risen: 0 is hidden, 1 is up. It overshoots a
// little and settles back, which makes it pop.
function popHeight(target) {
    const t = Math.min(1, (gameTime - target.showTime) / POP_TIME);
    const k = t - 1;
    const up = 1 + 2.6 * k * k * k + 1.6 * k * k;
    const down = (target.hideTime - gameTime) / POP_TIME;
    return Math.max(0, Math.min(up, down));
}

// A penguin in its opening, risen "up" (0 to 1). In a window it is drawn
// bigger and higher, so only its top half shows above the sill. Anything
// outside the opening is cut off.
function drawInOpening(spot, look, up, dizzy) {
    ctx.save();
    openingPath(spot);
    ctx.clip();
    const drop = (1 - up) * (TARGET_HEIGHT + 20);
    if (spot.place === "window") {
        ctx.translate(spot.x - 20, spot.y + 4 + drop);
        ctx.scale(1.5, 1.5);
    } else {
        ctx.translate(spot.x, spot.y + drop);
    }
    stampPenguin(look, dizzy);
    ctx.restore();
}

function drawTargets() {
    level().spots.forEach(function (spot) {
        openingPath(spot);
        ctx.fillStyle = openingInside(spot);
        ctx.fill();
        drawOpeningBack(spot);
        targets.forEach(function (target) {
            if (target.spot === spot) {
                const up = popHeight(target);
                if (target.isEnemy) {
                    drawDanger(spot, Math.min(1, up));
                }
                drawInOpening(spot, target.look, up, false);
            }
        });
        hits.forEach(function (hit) {
            if (hit.spot === spot) {
                // Knocked down: it drops out of sight in half a second.
                const up = Math.max(0, 1 - (gameTime - hit.time) / 500);
                drawInOpening(spot, hit.look, up, hit.isEnemy);
            }
        });
        drawOpeningShade(spot);
        drawFrame(spot);
    });
}

// What happens where you shoot: a ring where the bullet went, feathers
// flying off a penguin you hit, and points floating up.
function drawEffects() {
    shots.forEach(function (shot) {
        const age = gameTime - shot.time;
        ctx.strokeStyle = "rgba(255, 255, 255, " + Math.max(0, 1 - age / 250) + ")";
        ctx.lineWidth = 3;
        circle(shot.x, shot.y, 6 + age / 8);
        ctx.stroke();
    });
    hits.forEach(function (hit) {
        const age = gameTime - hit.time;
        if (age < 120) {
            starPath(hit.x, hit.y, 16 + age / 4);
            ctx.fillStyle = "rgba(255, 240, 160, " + (1 - age / 120) + ")";
            ctx.fill();
        }
        ctx.globalAlpha = Math.max(0, 1 - age / 600);
        for (let i = 0; i < 7; i++) {
            const angle = i * 0.9 + hit.time % 7;
            const distance = age * 0.1 * (1 + (i % 3) * 0.3);
            const x = hit.x + Math.cos(angle) * distance;
            const y = hit.y + Math.sin(angle) * distance + age * age * 0.0001;
            ctx.save();
            ctx.translate(x, y);
            ctx.rotate(angle + age / 100);
            ctx.beginPath();
            ctx.ellipse(0, 0, 6, 2.5, 0, 0, Math.PI * 2);
            fillAndOutline(i % 2 === 0 ? "#2b3657" : "white", 1);
            ctx.restore();
        }
        ctx.globalAlpha = 1;
    });
    floaters.forEach(function (floater) {
        const age = gameTime - floater.time;
        const grow = Math.max(0.01, Math.min(1, age / 120));
        ctx.save();
        ctx.globalAlpha = Math.max(0, Math.min(1, (900 - age) / 300));
        ctx.translate(floater.x, floater.y - age * 0.05);
        ctx.scale(grow, grow);
        ctx.font = "900 30px " + FONT;
        ctx.textAlign = "center";
        ctx.lineJoin = "round";
        ctx.lineWidth = 6;
        ctx.strokeStyle = "rgba(20, 20, 40, 0.8)";
        ctx.strokeText(floater.text, 0, 0);
        ctx.fillStyle = floater.color;
        ctx.fillText(floater.text, 0, 0);
        ctx.restore();
    });
}

// When you lose a life, the edges of the screen glow red for a moment.
function drawHurt() {
    const edge = ctx.createRadialGradient(WIDTH / 2, HEIGHT / 2, HEIGHT * 0.4, WIDTH / 2, HEIGHT / 2, WIDTH * 0.62);
    edge.addColorStop(0, "rgba(255, 0, 0, 0)");
    edge.addColorStop(1, "rgba(255, 0, 0, 0.45)");
    ctx.fillStyle = edge;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
}

function drawWorld() {
    drawScene();
    if (gameStarted) {
        drawTargets();
        drawEffects();
    }
    drawWeather();
    if (gameTime < hurtUntil) {
        drawHurt();
    }
}

// --- Drawing: score, lives, bullets and the crosshair -----------------------------

// A bullet standing up: a brass case and a copper tip. Used ones are just
// an outline.
function drawBullet(x, y, full) {
    ctx.beginPath();
    ctx.moveTo(x, y + 30);
    ctx.lineTo(x, y + 12);
    ctx.quadraticCurveTo(x, y, x + 6, y);
    ctx.quadraticCurveTo(x + 12, y, x + 12, y + 12);
    ctx.lineTo(x + 12, y + 30);
    ctx.closePath();
    if (!full) {
        ctx.strokeStyle = "rgba(255, 255, 255, 0.25)";
        ctx.lineWidth = 1.5;
        ctx.stroke();
        return;
    }
    const brass = ctx.createLinearGradient(x, 0, x + 12, 0);
    brass.addColorStop(0, "#fff0b0");
    brass.addColorStop(0.5, "#e8b24a");
    brass.addColorStop(1, "#a8761f");
    ctx.fillStyle = brass;
    ctx.fill();
    ctx.save();
    ctx.clip();
    const copper = ctx.createLinearGradient(x, 0, x + 12, 0);
    copper.addColorStop(0, "#ffb88a");
    copper.addColorStop(1, "#b0582a");
    ctx.fillStyle = copper;
    ctx.fillRect(x, y, 12, 11);
    ctx.restore();
}

function drawHud() {
    // Score, top left, with a gold star.
    drawPill(16, 14, 170, 44);
    starPath(42, 36, 12);
    paint(GOLD, 24, 48, 1.5);
    drawText(String(score), 62, 45, 24, "white", "left");

    // The level in the middle, with a bar that fills as the targets go by.
    drawPill(WIDTH / 2 - 130, 14, 260, 44);
    drawText("Level " + (levelIndex + 1) + " · " + level().name, WIDTH / 2, 38, 16);
    ctx.fillStyle = "rgba(255, 255, 255, 0.18)";
    ctx.beginPath();
    ctx.roundRect(WIDTH / 2 - 90, 45, 180, 5, 2.5);
    ctx.fill();
    const done = (spawned - targets.length) / level().targets;
    if (done > 0) {
        ctx.fillStyle = GOLD;
        ctx.beginPath();
        ctx.roundRect(WIDTH / 2 - 90, 45, 180 * done, 5, 2.5);
        ctx.fill();
    }

    // Lives, top right.
    drawPill(WIDTH - 156, 14, 140, 44);
    for (let i = 0; i < START_LIVES; i++) {
        heartPath(WIDTH - 118 + i * 40, 36, 13);
        if (i < lives) {
            paint(RED, 24, 48, 1.5);
        } else {
            ctx.fillStyle = "rgba(255, 255, 255, 0.15)";
            ctx.fill();
        }
    }

    // The bullets left, bottom left.
    drawPill(16, HEIGHT - 62, 24 + MAX_BULLETS * 20, 48);
    for (let i = 0; i < MAX_BULLETS; i++) {
        drawBullet(30 + i * 20, HEIGHT - 53, i < bullets);
    }
    if (bullets === 0) {
        const pulse = 1 + 0.05 * Math.sin(steps / 4);
        ctx.save();
        ctx.translate(WIDTH / 2, HEIGHT - 42);
        ctx.scale(pulse, pulse);
        ctx.fillStyle = RED;
        ctx.beginPath();
        ctx.roundRect(-150, -22, 300, 44, 22);
        ctx.fill();
        ctx.restore();
        drawText("Press Space to reload!", WIDTH / 2, HEIGHT - 35, 20);
    }
}

// A white crosshair with a soft shadow, so it shows on any background.
// It kicks out a little when you shoot.
function drawCrosshair() {
    if (!mouseInside) {
        return;
    }
    let kick = 0;
    if (screen === "playing" && shots.length > 0) {
        kick = Math.max(0, 8 - (gameTime - shots[shots.length - 1].time) / 15);
    }
    const r = 20 + kick;
    // Four arcs and four short lines, drawn twice: thick and dark, then
    // thin and white on top.
    ctx.beginPath();
    for (let i = 0; i < 4; i++) {
        const start = i * Math.PI / 2 + 0.3;
        ctx.moveTo(mouseX + Math.cos(start) * r, mouseY + Math.sin(start) * r);
        ctx.arc(mouseX, mouseY, r, start, (i + 1) * Math.PI / 2 - 0.3);
    }
    [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(function (d) {
        ctx.moveTo(mouseX + d[0] * (r - 8), mouseY + d[1] * (r - 8));
        ctx.lineTo(mouseX + d[0] * (r + 8), mouseY + d[1] * (r + 8));
    });
    ctx.lineCap = "round";
    ctx.strokeStyle = "rgba(0, 0, 0, 0.45)";
    ctx.lineWidth = 5;
    ctx.stroke();
    ctx.strokeStyle = "white";
    ctx.lineWidth = 2.5;
    ctx.stroke();
    circle(mouseX, mouseY, 3);
    ctx.fillStyle = RED;
    ctx.fill();
}

// --- Drawing: menus and messages -------------------------------------------------

// Darken the game a little behind menus and messages.
function drawDim() {
    ctx.fillStyle = "rgba(8, 12, 30, 0.45)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
}

// A penguin somewhere else and at another size, for the menu and the cards.
function drawPenguinAt(look, x, y, size) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size, size);
    stampPenguin(look, false);
    ctx.restore();
}

function drawMenu() {
    drawDim();
    // A gangster and a pirate on either side of the menu.
    drawPenguinAt(LEVELS[2].enemies[0], 40, 250, 2);
    drawPenguinAt(LEVELS[1].enemies[0], 600, 250, 2);
    drawTitle("Tux Shooter", WIDTH / 2, 170, 80);
    drawText("Shoot the bad guys. Spare the civilians!", WIDTH / 2, 216, 18, "#dbe4ff");
    MENU_ITEMS.forEach(function (item, index) {
        drawButton(item, WIDTH / 2 - 130, MENU_TOP + index * MENU_GAP, 260, 52, index === menuIndex);
    });
    ctx.font = "600 14px " + FONT;
    ctx.fillStyle = "rgba(255, 255, 255, 0.75)";
    ctx.textAlign = "center";
    ctx.fillText("Click, or arrow keys and Enter   ·   M: sound " + (sound ? "on" : "off"), WIDTH / 2, 470);
    if (gameStarted) {
        ctx.fillText("Esc: back to the game", WIDTH / 2, 494);
    }
}

// Which menu button is at (x, y), or -1.
function menuItemAt(x, y) {
    for (let i = 0; i < MENU_ITEMS.length; i++) {
        const top = MENU_TOP + i * MENU_GAP;
        if (x >= WIDTH / 2 - 130 && x <= WIDTH / 2 + 130 && y >= top && y <= top + 52) {
            return i;
        }
    }
    return -1;
}

function chooseMenuItem() {
    if (MENU_ITEMS[menuIndex] === "Start") {
        startGame();
    } else {
        screen = "controls";
    }
}

function drawControls() {
    drawDim();
    drawCard(200, 90, 400, 420);
    drawText("Controls", WIDTH / 2, 150, 34, GOLD);
    const lines = [
        ["Shoot", "Click"],
        ["Reload", "Space"],
        ["Pause", "P"],
        ["Menu", "Esc"],
        ["Sound", "M"]
    ];
    lines.forEach(function (line, index) {
        const y = 210 + index * 46;
        drawText(line[0], WIDTH / 2 - 30, y, 20, "#cdd6f6", "right");
        drawKey(line[1], WIDTH / 2 + 60, y);
    });
    drawText("Esc or click: back", WIDTH / 2, 474, 15, "#9fb0e0");
}

// The card before each level: the penguins to shoot, and the ones to
// leave alone.
function drawBriefing() {
    drawDim();
    drawCard(100, 70, 600, 460);
    drawText("Level " + (levelIndex + 1), WIDTH / 2, 116, 18, "#9fb0e0");
    drawTitle(level().name, WIDTH / 2, 168, 46);
    drawLineup(130, 200, 300, 250, "SHOOT", "+100 each", RED, level().enemies);
    drawLineup(450, 200, 220, 250, "DON'T SHOOT", "-1 ♥ if you hit one", GREEN, level().civilians);
    if (Math.floor(steps / 30) % 2 === 0) {
        drawText("Click or press Enter to start", WIDTH / 2, 498, 18);
    }
}

// A box with a title, a row of penguins and a note under them.
function drawLineup(x, y, width, height, title, note, color, looks) {
    ctx.fillStyle = "rgba(255, 255, 255, 0.05)";
    ctx.beginPath();
    ctx.roundRect(x, y, width, height, 18);
    ctx.fill();
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.roundRect(x + width / 2 - 70, y - 14, 140, 28, 14);
    ctx.fill();
    drawText(title, x + width / 2, y + 6, 15);
    // The penguins in a row, as big as fits, in the middle of the box.
    const size = Math.min(1.3, (width - 20) / (looks.length * 70));
    const step = (width - 20) / looks.length;
    const top = y + 24 + (height - 68 - 120 * size) / 2;
    looks.forEach(function (look, i) {
        drawPenguinAt(look, x + 10 + step * i + (step - 80 * size) / 2, top, size);
    });
    drawText(note, x + width / 2, y + height - 22, 15, "#cdd6f6");
}

function drawMessage(title, lines) {
    drawDim();
    // The card is as high as the lines need, in the middle of the screen.
    const height = 130 + lines.length * 36;
    const top = (HEIGHT - height) / 2;
    drawCard(180, top, 440, height);
    drawTitle(title, WIDTH / 2, top + 76, 52);
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, top + 134 + index * 36, 20, index === 0 ? "white" : "#cdd6f6");
    });
}

function draw() {
    drawWorld();

    if (screen === "menu") {
        drawMenu();
    } else if (screen === "controls") {
        drawControls();
    } else if (screen === "briefing") {
        drawBriefing();
    } else if (screen === "playing") {
        drawHud();
    } else if (screen === "paused") {
        drawMessage("Paused", ["Press P or click to go on", "Esc: menu"]);
    } else if (screen === "levelDone") {
        drawMessage("Level complete!", ["Score: " + score, "Next: " + LEVELS[levelIndex + 1].name, "Press Enter or click"]);
    } else if (screen === "won") {
        drawMessage("You win!", ["Score: " + score, "Press Enter or click to play again", "Esc: menu"]);
    } else if (screen === "gameOver") {
        drawMessage("Game over", ["Score: " + score, "Press Enter or click to play again", "Esc: menu"]);
    }
    drawCrosshair();
}

// --- The loop ------------------------------------------------------------

// requestAnimationFrame calls us before every screen refresh, usually 60
// times a second, but 120 or more on some screens. To make the game run
// at the same speed everywhere, we run one update per 1/60 second that
// has passed, however many frames that is.
let lastTime = performance.now();
let leftover = 0;

function gameLoop(now) {
    // Math.min: after a long break (another tab), don't run hundreds of steps.
    leftover += Math.min(now - lastTime, 250);
    lastTime = now;

    while (leftover >= STEP) {
        steps++;
        if (screen === "playing") {
            update();
        }
        leftover -= STEP;
    }

    draw();
    requestAnimationFrame(gameLoop);
}

// --- Mouse and keyboard --------------------------------------------------

// The canvas can be shown smaller than 800x600 on a small screen. Convert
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
    mouseInside = true;
    if (screen === "menu" && menuItemAt(mouseX, mouseY) !== -1) {
        menuIndex = menuItemAt(mouseX, mouseY);
    }
});

canvas.addEventListener("mouseleave", function () {
    mouseInside = false;
});

// A click shoots while playing. On the other screens it does what Enter
// does.
canvas.addEventListener("click", function (event) {
    startAudio();
    const position = canvasPosition(event);
    if (screen === "playing") {
        shoot(position.x, position.y);
    } else if (screen === "menu") {
        if (menuItemAt(position.x, position.y) !== -1) {
            menuIndex = menuItemAt(position.x, position.y);
            chooseMenuItem();
        }
    } else if (screen === "controls") {
        screen = "menu";
    } else if (screen === "briefing" || screen === "paused") {
        screen = "playing";
    } else if (screen === "levelDone") {
        nextLevel();
    } else if (screen === "won" || screen === "gameOver") {
        startGame();
    }
});

document.addEventListener("keydown", function (event) {
    const key = event.key;
    startAudio();
    if (key === "m" || key === "M") {
        sound = !sound;
    }

    if (screen === "menu") {
        if (key === "ArrowUp") {
            menuIndex = (menuIndex + MENU_ITEMS.length - 1) % MENU_ITEMS.length;
        } else if (key === "ArrowDown") {
            menuIndex = (menuIndex + 1) % MENU_ITEMS.length;
        } else if (key === "Enter") {
            chooseMenuItem();
        } else if (key === "Escape" && gameStarted) {
            screen = "paused";
        }
    } else if (screen === "controls") {
        if (key === "Escape") {
            screen = "menu";
        }
    } else if (screen === "briefing") {
        if (key === "Enter") {
            screen = "playing";
        } else if (key === "Escape") {
            screen = "menu";
        }
    } else if (screen === "playing") {
        if (key === " ") {
            reload();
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
            nextLevel();
        }
    } else if (screen === "won" || screen === "gameOver") {
        if (key === "Enter") {
            startGame();
        } else if (key === "Escape") {
            gameStarted = false;
            screen = "menu";
        }
    }
});

// --- Start ---------------------------------------------------------------

requestAnimationFrame(gameLoop);
