/*
 * Missile Command: enemy missiles fall towards your cities. Click to fire
 * a rocket from the launcher. It explodes where you clicked, and the
 * explosion destroys every enemy missile that flies into it. Save as many
 * cities as you can. Five levels, each with more and faster missiles.
 *
 *   click     fire
 *   P / Esc   pause / menu
 *   M         sound on / off
 *
 * It looks like an old arcade game: thin glowing lines on a starry night,
 * with flickering explosions, as in Asteroids.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;        // one update step, in milliseconds
const LAST_LEVEL = 5;
const GROUND = 450;            // y of the ground
const CITY_X = [100, 200, 300, 500, 600, 700];
const LAUNCHER_X = 400;
const ROCKET_SPEED = 6;
const EXPLOSION_SIZE = 40;     // biggest radius of an explosion
const SPAWN_TIME = 60;         // steps between enemy missiles
const GLOW = 8;                // how far the light spreads round the lines
// An explosion flickers through these colors, as in the arcade game.
const FLASH = ["#ffffff", "#ffee55", "#ffaa33", "#ff5533"];

// --- Elements on the page ------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

// --- State ---------------------------------------------------------------

let screen = "menu";   // menu, playing, paused, levelDone, won, gameOver
let gameStarted = false;

let level = 1;
let score = 0;
let bonus = 0;         // points for the cities saved this level
let cities = [];       // { x, alive }
let rockets = [];      // yours, on the way up
let enemies = [];      // enemy missiles, on the way down
let explosions = [];
let enemiesLeft = 0;   // enemy missiles still to come this level
let spawnTimer = 0;
let sparks = [];       // bits flying out when a city is hit: { x, y, dx, dy, life }
let mouse = null;      // where the mouse is on the canvas, for the crosshair
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first click or key press
let noise = null;      // half a second of noise, for the explosions

// The stars only twinkle, they never move. Only in the sky, above the
// cities.
const stars = [];
for (let i = 0; i < 90; i++) {
    stars.push({
        x: Math.random() * WIDTH,
        y: Math.random() * (GROUND - 60),
        radius: Math.random() * 1.5,
        brightness: Math.random()
    });
}

// --- Starting ------------------------------------------------------------

function newGame() {
    score = 0;
    level = 1;
    gameStarted = true;
    startLevel();
}

// Every level starts with all cities rebuilt.
function startLevel() {
    cities = CITY_X.map(function (x) {
        return { x: x, alive: true };
    });
    rockets = [];
    enemies = [];
    explosions = [];
    sparks = [];
    enemiesLeft = 15 + level * 5;
    spawnTimer = SPAWN_TIME;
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

// Browsers only allow sound after the player has clicked or pressed
// something.
function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// --- Missiles ------------------------------------------------------------

// Something that flies in a straight line from (x, y) to (targetX,
// targetY) at "speed" pixels a step. dx and dy are worked out once.
function newMissile(x, y, targetX, targetY, speed) {
    const distance = Math.hypot(targetX - x, targetY - y);
    return {
        startX: x,
        startY: y,
        x: x,
        y: y,
        targetX: targetX,
        targetY: targetY,
        dx: (targetX - x) / distance * speed,
        dy: (targetY - y) / distance * speed
    };
}

// Move one step. Returns true when it has got to its target.
function fly(missile) {
    missile.x += missile.dx;
    missile.y += missile.dy;
    return Math.hypot(missile.targetX - missile.x, missile.targetY - missile.y) <= Math.hypot(missile.dx, missile.dy);
}

function spawnEnemy() {
    const alive = cities.filter(function (city) {
        return city.alive;
    });
    const target = alive[Math.floor(Math.random() * alive.length)];
    const speed = 0.4 + level * 0.15;
    enemies.push(newMissile(Math.random() * WIDTH, 0, target.x, GROUND, speed));
    enemiesLeft--;
}

function fire(x, y) {
    // Not below the top of the cities: you would hit your own.
    y = Math.min(y, GROUND - 30);
    rockets.push(newMissile(LAUNCHER_X, GROUND - 20, x, y, ROCKET_SPEED));
    tone(300, 900, 0.25, "sawtooth", 0.04);
}

// --- Update --------------------------------------------------------------

// One step of the game: about 1/60 of a second.
function update() {
    spawnTimer--;
    if (spawnTimer <= 0 && enemiesLeft > 0) {
        spawnEnemy();
        spawnTimer = SPAWN_TIME;
    }

    // A rocket that gets to where you clicked explodes there.
    rockets = rockets.filter(function (rocket) {
        if (fly(rocket)) {
            explosions.push({ x: rocket.targetX, y: rocket.targetY, radius: 1, growing: true });
            bang(900, 0.6);
            return false;
        }
        return true;
    });

    // Explosions grow to full size, then shrink away.
    explosions = explosions.filter(function (explosion) {
        explosion.radius += explosion.growing ? 1.5 : -1;
        if (explosion.radius >= EXPLOSION_SIZE) {
            explosion.growing = false;
        }
        return explosion.radius > 0;
    });

    enemies = enemies.filter(function (enemy) {
        // Inside an explosion: destroyed.
        const hit = explosions.some(function (explosion) {
            return Math.hypot(enemy.x - explosion.x, enemy.y - explosion.y) < explosion.radius;
        });
        if (hit) {
            score += 25;
            return false;
        }
        // At the ground: the city there is destroyed.
        if (fly(enemy)) {
            cities.forEach(function (city) {
                if (city.x === enemy.targetX && city.alive) {
                    city.alive = false;
                    cityHit(city);
                }
            });
            return false;
        }
        return true;
    });

    sparks.forEach(function (spark) {
        spark.x += spark.dx;
        spark.y += spark.dy;
        spark.dy += 0.05;   // they fall back down a little
        spark.life -= 0.02;
    });
    sparks = sparks.filter(function (spark) { return spark.life > 0; });

    const citiesLeft = cities.filter(function (city) {
        return city.alive;
    }).length;

    if (citiesLeft === 0) {
        screen = "gameOver";
    } else if (enemiesLeft === 0 && enemies.length === 0) {
        bonus = citiesLeft * 100;
        score += bonus;
        screen = level === LAST_LEVEL ? "won" : "levelDone";
        // Three notes going up: well done!
        [523, 659, 784].forEach(function (note, i) {
            tone(note, note, 0.15, "square", 0.05, i * 0.12);
        });
    }
}

// A city falls: a deep boom, and sparks fly up out of it.
function cityHit(city) {
    bang(300, 1);
    for (let i = 0; i < 20; i++) {
        const angle = -Math.PI * (0.15 + Math.random() * 0.7);   // upwards
        const speed = 1 + Math.random() * 2.5;
        sparks.push({ x: city.x, y: GROUND - 10, dx: Math.cos(angle) * speed, dy: Math.sin(angle) * speed, life: 1 });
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
        // Change the brightness a little, up or down, every frame.
        star.brightness += (Math.random() - 0.5) * 0.05;
        star.brightness = Math.min(1, Math.max(0.1, star.brightness));
        ctx.fillStyle = "rgba(255, 255, 255, " + star.brightness + ")";
        ctx.beginPath();
        ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fill();
    });
}

// A missile is a line from where it started to where it is now, its
// trail, with a bright dot at its head.
function drawMissile(missile, color) {
    glow(color);
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(missile.startX, missile.startY);
    ctx.lineTo(missile.x, missile.y);
    ctx.stroke();
    ctx.fillStyle = "white";
    ctx.fillRect(missile.x - 1.5, missile.y - 1.5, 3, 3);
    ctx.shadowBlur = 0;
}

// An X where a rocket will explode, as in the arcade game.
function drawTarget(rocket) {
    const x = rocket.targetX;
    const y = rocket.targetY;
    glow("#55ddff");
    ctx.strokeStyle = "#55ddff";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(x - 5, y - 5);
    ctx.lineTo(x + 5, y + 5);
    ctx.moveTo(x + 5, y - 5);
    ctx.lineTo(x - 5, y + 5);
    ctx.stroke();
    ctx.shadowBlur = 0;
}

// A city is three buildings, drawn as glowing outlines with a few lit
// windows. A destroyed one is a pile of rubble.
function drawCity(city) {
    const buildings = [[-20, 15, 12], [-6, 25, 12], [8, 18, 12]];   // left, height, width
    if (city.alive) {
        glow("rgba(120, 220, 255, 0.8)");
        ctx.strokeStyle = "#78dcff";
        ctx.lineWidth = 2;
        buildings.forEach(function (b) {
            ctx.strokeRect(city.x + b[0], GROUND - b[1], b[2], b[1]);
        });
        ctx.shadowBlur = 0;
        ctx.fillStyle = "#ffee88";
        buildings.forEach(function (b) {
            for (let y = GROUND - b[1] + 5; y < GROUND - 4; y += 7) {
                ctx.fillRect(city.x + b[0] + 4, y, 4, 3);
            }
        });
    } else {
        glow("rgba(255, 80, 60, 0.6)");
        ctx.strokeStyle = "#a04030";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(city.x - 22, GROUND);
        ctx.lineTo(city.x - 14, GROUND - 6);
        ctx.lineTo(city.x - 6, GROUND - 3);
        ctx.lineTo(city.x + 2, GROUND - 9);
        ctx.lineTo(city.x + 12, GROUND - 4);
        ctx.lineTo(city.x + 22, GROUND);
        ctx.stroke();
        ctx.shadowBlur = 0;
    }
}

function drawGround() {
    ctx.fillStyle = "#0a0f24";
    ctx.fillRect(0, GROUND, WIDTH, HEIGHT - GROUND);
    glow("rgba(70, 120, 255, 0.9)");
    ctx.strokeStyle = "#4a7dff";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(0, GROUND);
    ctx.lineTo(LAUNCHER_X - 30, GROUND);
    ctx.lineTo(LAUNCHER_X - 12, GROUND - 22);   // the launcher: a mound with a flat top
    ctx.lineTo(LAUNCHER_X + 12, GROUND - 22);
    ctx.lineTo(LAUNCHER_X + 30, GROUND);
    ctx.lineTo(WIDTH, GROUND);
    ctx.stroke();
    ctx.shadowBlur = 0;
}

// An explosion is a ball that flickers through the FLASH colors, a new
// one every few frames, with a soft glow round it.
function drawExplosion(explosion, index) {
    const color = FLASH[(Math.floor(performance.now() / 60) + index) % FLASH.length];
    ctx.shadowColor = color;
    ctx.shadowBlur = 20;
    ctx.fillStyle = color;
    ctx.globalAlpha = 0.85;
    ctx.beginPath();
    ctx.arc(explosion.x, explosion.y, explosion.radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
}

function drawSparks() {
    sparks.forEach(function (spark) {
        ctx.fillStyle = "rgba(255, 170, 90, " + spark.life + ")";
        ctx.fillRect(spark.x - 1.5, spark.y - 1.5, 3, 3);
    });
}

// A crosshair where the mouse is.
function drawCrosshair() {
    if (mouse === null) {
        return;
    }
    glow("white");
    ctx.strokeStyle = "white";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(mouse.x - 10, mouse.y);
    ctx.lineTo(mouse.x - 3, mouse.y);
    ctx.moveTo(mouse.x + 3, mouse.y);
    ctx.lineTo(mouse.x + 10, mouse.y);
    ctx.moveTo(mouse.x, mouse.y - 10);
    ctx.lineTo(mouse.x, mouse.y - 3);
    ctx.moveTo(mouse.x, mouse.y + 3);
    ctx.lineTo(mouse.x, mouse.y + 10);
    ctx.stroke();
    ctx.shadowBlur = 0;
}

function drawHud() {
    drawText("Score " + score, 16, 28, 18, null, "left");
    drawText("Level " + level, 16, 50, 15, "#999999", "left");
    drawText("Incoming " + (enemiesLeft + enemies.length), WIDTH - 16, 28, 15, "#ff7766", "right");
}

function drawWorld() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawStars();
    drawGround();
    cities.forEach(drawCity);

    rockets.forEach(function (rocket) {
        drawMissile(rocket, "#55ddff");
        drawTarget(rocket);
    });
    enemies.forEach(function (enemy) {
        drawMissile(enemy, "#ff4433");
    });
    explosions.forEach(drawExplosion);
    drawSparks();
}

// A message over the game: the game is dimmed behind it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.65)";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawText(title, WIDTH / 2, HEIGHT / 2 - 60, 40);
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 30, 18, "#bbbbbb");
    });
}

// The menu: the night sky and the cities, with the title over them.
function drawMenu() {
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    drawStars();
    drawGround();
    CITY_X.forEach(function (x) {
        drawCity({ x: x, alive: true });
    });
    drawText("Missile Command", WIDTH / 2, 150, 52);
    drawText("Click to fire. Save your cities!", WIDTH / 2, 205, 18, "#bbbbbb");
    // "Press Enter" blinks: half a second on, half a second off.
    if (Math.floor(performance.now() / 500) % 2 === 0) {
        drawText("> Press Enter to start", WIDTH / 2, 275, 22);
    }
    drawText((gameStarted ? "Esc: back to the game   " : "") + "M: sound " + (sound ? "on" : "off"), WIDTH / 2, 330, 15, "#999999");
}

function draw() {
    if (screen === "menu") {
        drawMenu();
        drawCrosshair();   // the mouse pointer is hidden, so always show where it is
        return;
    }
    drawWorld();
    drawHud();

    if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "levelDone") {
        drawMessage("Level " + level + " done!", ["Cities saved: " + bonus + " points", "Press Enter for the next level"]);
    } else if (screen === "won") {
        drawMessage("You win!", ["Score: " + score, "Press Enter to play again", "Press Esc for the menu"]);
    } else if (screen === "gameOver") {
        drawMessage("The end", ["All your cities are gone", "Score: " + score, "Press Enter to play again", "Press Esc for the menu"]);
    }
    drawCrosshair();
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

// The canvas can be shown smaller than 800x500 on a small screen. Convert
// from position on the screen to position in the canvas.
function canvasPosition(event) {
    const box = canvas.getBoundingClientRect();
    return {
        x: (event.clientX - box.left) * (WIDTH / box.width),
        y: (event.clientY - box.top) * (HEIGHT / box.height)
    };
}

canvas.addEventListener("mousemove", function (event) {
    mouse = canvasPosition(event);
});

canvas.addEventListener("mouseleave", function () {
    mouse = null;
});

canvas.addEventListener("click", function (event) {
    startAudio();
    if (screen === "playing") {
        const position = canvasPosition(event);
        fire(position.x, position.y);
    }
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

// --- Start ---------------------------------------------------------------

requestAnimationFrame(gameLoop);
