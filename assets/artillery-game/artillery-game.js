/*
 * Artillery: two tanks take turns shooting at each other. Set the angle
 * and the power, mind the wind, and fire. Four hits and the other tank
 * is out.
 *
 *   Arrow left/right   change the angle
 *   Space              hold to change the power, let go to fire
 *   Enter              fire
 *   P / Esc            pause / menu
 *   M                  sound on / off
 *
 * The sliders and the Fire button under the canvas do the same thing.
 *
 * It looks like a cartoon computer game from around the year 2000:
 * colorful landscapes, chunky outlined letters, fireballs and smoke.
 */

// --- Settings ------------------------------------------------------------

const GROUND_Y = 500;       // the ground; the tanks stand on it
const GRAVITY = 0.5;        // added to the shell's downward speed every step
const POWER_SCALE = 0.2;    // slider power 50 -> speed 10
const DAMAGE = 25;          // health lost per hit
const STEP = 1000 / 60;     // one update step, in milliseconds

const FONT = "'Trebuchet MS', Verdana, sans-serif";

// Each landscape: the sky from top to bottom, what is in it, three layers
// of hills from far to near, and the grass and earth of the ground.
const LANDSCAPES = [
    { name: "night", sky: ["#0b1633", "#2c4a7a"], light: "moon", stars: true,
        hills: ["#2c3e5c", "#24344d", "#1d2a3e"], grass: "#3f7d4f", earth: "#3b2f2a" },
    { name: "sunset", sky: ["#5a2a6e", "#ff9a5a"], light: "sun", stars: false,
        hills: ["#a0587a", "#7d3f63", "#5a2d4a"], grass: "#7a8f3a", earth: "#5c3a2a" },
    { name: "day", sky: ["#3a8fe0", "#cfeeff"], light: "sun", stars: false, clouds: true,
        hills: ["#9cc7a4", "#6fae7c", "#4f9460"], grass: "#5fbf4a", earth: "#8a5a32" }
];

// Stars for the night sky, at places worked out once.
const STARS = [];
for (let i = 0; i < 60; i++) {
    STARS.push({ x: Math.random() * 800, y: Math.random() * 300, size: Math.random() < 0.2 ? 2 : 1 });
}

// --- Elements on the page ------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

const angleSlider = document.getElementById("angleSlider");
const powerSlider = document.getElementById("powerSlider");
const angleText = document.getElementById("angleValue");
const powerText = document.getElementById("powerValue");
const fireButton = document.getElementById("fireBtn");

// --- State ---------------------------------------------------------------

let screen = "menu";    // menu, controls, playing, paused, gameOver
let menuIndex = 0;
let gameStarted = false;

let tanks = [];
let player = 0;         // whose turn it is: 0 or 1
let shell = null;       // the flying shell, or null
let wind = 0;
let shots = 0;          // shots fired; the wind changes every second shot
let winner = 0;
let landscape = LANDSCAPES[0];
let hills = [];

let chargingPower = false;  // Space is held down
let powerGoingUp = true;

const MENU_ITEMS = ["Start", "Controls"];

let steps = 0;          // steps since the page opened, for things that move by themselves
let smoke = [];         // smoke puffs, from the shell's trail and explosions: { x, y, size, life }
let blasts = [];        // fireballs: { x, y, time }
let dirt = [];          // bits of earth thrown up: { x, y, dx, dy, life }
let pops = [];          // "-25!" above a tank that was hit: { x, y, time }
let shake = 0;          // steps left of the screen shaking after a hit
let sound = true;       // M turns the sound off and on
let audio = null;       // the AudioContext, made at the first key press or click
let noise = null;       // half a second of noise, for booms

// --- Helpers -------------------------------------------------------------

function randomWind() {
    return Math.random() * 3 - 1.5; // from -1.5 to +1.5
}

// A row of random points for one layer of hills.
function makeHills(height, roughness) {
    const points = [];
    for (let i = 0; i <= 40; i++) {
        points.push({
            x: (i / 40) * WIDTH,
            y: HEIGHT - height - Math.random() * height * roughness
        });
    }
    return points;
}

function newGame() {
    tanks = [
        { x: 100, y: GROUND_Y, color: "#4caf50", dark: "#1f6b2a", health: 100, angle: 45, power: 50, direction: 1 },
        { x: 700, y: GROUND_Y, color: "#4a8be0", dark: "#1d4f9a", health: 100, angle: 45, power: 50, direction: -1 }
    ];
    player = 0;
    shell = null;
    shots = 0;
    wind = randomWind();
    landscape = LANDSCAPES[Math.floor(Math.random() * LANDSCAPES.length)];
    hills = [makeHills(300, 0.4), makeHills(250, 0.5), makeHills(200, 0.6)];
    smoke = [];
    blasts = [];
    dirt = [];
    pops = [];
    gameStarted = true;
    screen = "playing";
    showSettings();
}

// Move the sliders and labels to the current tank's angle and power.
function showSettings() {
    const tank = tanks[player];
    angleSlider.value = tank.angle;
    powerSlider.value = tank.power;
    angleText.textContent = tank.angle + "°";
    powerText.textContent = tank.power;
}

function setAngle(angle) {
    tanks[player].angle = Math.min(90, Math.max(0, angle));
    showSettings();
}

function setPower(power) {
    tanks[player].power = Math.min(100, Math.max(10, power));
    showSettings();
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

// A boom: noise that fades out, with only the deep sound let through.
function boom(pitch, seconds) {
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
    volume.gain.setValueAtTime(0.5, audio.currentTime);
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

// --- Explosions ------------------------------------------------------------

// A shell lands: a fireball, earth thrown up, smoke, and a boom. A hit on
// a tank also shakes the screen, clangs, and shows the damage.
function explode(x, y, hitTank) {
    blasts.push({ x: x, y: y, time: 0 });
    for (let i = 0; i < 18; i++) {
        dirt.push({ x: x, y: y, dx: (Math.random() - 0.5) * 6, dy: -2 - Math.random() * 5, life: 1 });
    }
    for (let i = 0; i < 6; i++) {
        smoke.push({ x: x + (Math.random() - 0.5) * 30, y: y - Math.random() * 20, size: 10 + Math.random() * 10, life: 1 });
    }
    boom(hitTank ? 500 : 800, hitTank ? 1 : 0.5);
    if (hitTank) {
        shake = 20;
        tone(900, 600, 0.3, "triangle", 0.15);   // clang
        pops.push({ x: hitTank.x, y: hitTank.y - 50, time: 60 });
    }
}

// Smoke, fireballs, dirt and pop-ups keep going on every screen but the
// pause.
function moveEffects() {
    smoke.forEach(function (puff) {
        puff.y -= 0.4;
        puff.x += wind * 0.3;
        puff.size += 0.3;
        puff.life -= 0.012;
    });
    smoke = smoke.filter(function (puff) { return puff.life > 0; });
    blasts.forEach(function (blast) { blast.time++; });
    blasts = blasts.filter(function (blast) { return blast.time < 30; });
    dirt.forEach(function (bit) {
        bit.x += bit.dx;
        bit.y += bit.dy;
        bit.dy += 0.25;
        bit.life -= 0.02;
    });
    dirt = dirt.filter(function (bit) { return bit.life > 0 && bit.y < GROUND_Y + 10; });
    pops.forEach(function (pop) { pop.time--; pop.y -= 0.5; });
    pops = pops.filter(function (pop) { return pop.time > 0; });
    if (shake > 0) {
        shake--;
    }
}

// --- Shooting ------------------------------------------------------------

function fire() {
    if (screen !== "playing" || shell !== null) {
        return;
    }
    const tank = tanks[player];
    const radians = tank.angle * Math.PI / 180;
    const speed = tank.power * POWER_SCALE;

    // cos gives the sideways part of the speed, sin the upward part.
    // Up is minus on a canvas, because y counts down from the top.
    shell = {
        x: tank.x,
        y: tank.y - 10,
        dx: Math.cos(radians) * speed * tank.direction,
        dy: -Math.sin(radians) * speed,
        target: tanks[1 - player]
    };
    boom(250, 0.4);                              // the shot
    tone(1400, 500, 1.4, "sine", 0.05, 0.2);    // the shell whistles as it flies
}

function hitsTank(x, y, tank) {
    return Math.abs(x - tank.x) < 14 && y > tank.y - 14 && y < tank.y + 4;
}

// The shot is over: next player's turn.
function endTurn() {
    shell = null;
    shots++;
    if (shots % 2 === 0) {
        wind = randomWind();
    }
    player = 1 - player;
    showSettings();
}

// --- Update --------------------------------------------------------------

function update() {
    // Holding Space moves the power up and down between 10 and 100.
    if (chargingPower && shell === null) {
        const power = tanks[player].power;
        if (power >= 100) {
            powerGoingUp = false;
        } else if (power <= 10) {
            powerGoingUp = true;
        }
        setPower(power + (powerGoingUp ? 1 : -1));
    }

    if (shell === null) {
        return;
    }

    shell.dy += GRAVITY;
    shell.dx += wind * 0.01;
    shell.x += shell.dx;
    shell.y += shell.dy;
    // A small puff of smoke behind the shell every other step: its trail.
    if (steps % 2 === 0) {
        smoke.push({ x: shell.x, y: shell.y, size: 4, life: 0.6 });
    }

    // A fast shell moves up to 30 pixels a step and could jump over the
    // tank, so landing right next to it counts as a hit too.
    const landed = shell.y >= GROUND_Y;
    const landedOnTank = landed && Math.abs(shell.x - shell.target.x) < 16;

    if (hitsTank(shell.x, shell.y, shell.target) || landedOnTank) {
        explode(shell.x, Math.min(shell.y, GROUND_Y), shell.target);
        shell.target.health -= DAMAGE;
        if (shell.target.health <= 0) {
            winner = player;
            shell = null;
            screen = "gameOver";
            // A fanfare for the winner: up a chord, and a long last note.
            [523, 659, 784, 1047].forEach(function (note, i) {
                tone(note, note, i === 3 ? 0.6 : 0.15, "triangle", 0.25, 0.5 + i * 0.15);
            });
            return;
        }
        endTurn();
    } else if (landed || shell.x < 0 || shell.x > WIDTH) {
        if (landed) {
            explode(shell.x, GROUND_Y, null);
        }
        endTurn(); // missed
    }
}

// --- Drawing -------------------------------------------------------------

// Chunky, slanted letters with a thick dark outline and a drop shadow,
// the way games of the time wrote their text.
function drawText(text, x, y, size, color) {
    ctx.font = "bold italic " + size + "px " + FONT;
    ctx.textAlign = "center";
    ctx.lineJoin = "round";
    ctx.lineWidth = Math.max(3, size / 7);
    ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
    ctx.fillText(text, x + size / 14, y + size / 14);   // the drop shadow
    ctx.strokeStyle = "#16233d";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = color || "white";
    ctx.fillText(text, x, y);
}

// The big title: the same letters, filled with a gradient, yellow to orange.
function drawTitle(text, x, y, size) {
    const fill = ctx.createLinearGradient(0, y - size, 0, y);
    fill.addColorStop(0, "#fff7a8");
    fill.addColorStop(0.5, "#ffd23f");
    fill.addColorStop(1, "#ff8c1a");
    drawText(text, x, y, size, fill);
}

// A glossy panel: a gradient, a dark outline, and a light shine across
// the top half.
function drawPanel(x, y, width, height, top, bottom) {
    const fill = ctx.createLinearGradient(0, y, 0, y + height);
    fill.addColorStop(0, top);
    fill.addColorStop(1, bottom);
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.roundRect(x, y, width, height, height / 2);
    ctx.fill();
    ctx.strokeStyle = "#16233d";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.fillStyle = "rgba(255, 255, 255, 0.35)";
    ctx.beginPath();
    ctx.roundRect(x + 4, y + 2, width - 8, height / 2 - 2, height / 4);
    ctx.fill();
}

function drawLandscape() {
    const sky = ctx.createLinearGradient(0, 0, 0, GROUND_Y);
    sky.addColorStop(0, landscape.sky[0]);
    sky.addColorStop(1, landscape.sky[1]);
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    if (landscape.stars) {
        STARS.forEach(function (star, i) {
            // Every star twinkles in its own rhythm.
            ctx.fillStyle = "rgba(255, 255, 255, " + (0.5 + 0.5 * Math.sin(steps / 20 + i)) + ")";
            ctx.fillRect(star.x, star.y, star.size, star.size);
        });
    }
    if (landscape.light === "moon") {
        drawLight(620, 110, 32, "#f4f1d8", "rgba(244, 241, 216, 0)");
    } else if (landscape.name === "sunset") {
        drawLight(560, 260, 60, "#ffd27a", "rgba(255, 150, 80, 0)");
    } else {
        drawLight(640, 90, 36, "#fff3b0", "rgba(255, 240, 150, 0)");
    }
    if (landscape.clouds) {
        [[120, 80, 1], [330, 120, 0.7], [520, 60, 0.85]].forEach(function (c) {
            const x = (c[0] + steps * 0.1 * c[2]) % (WIDTH + 160) - 80;
            drawCloud(x, c[1], c[2]);
        });
    }

    // Three layers of hills, far to near, each with a lighter edge on top,
    // as if the light comes from above.
    hills.forEach(function (points, index) {
        ctx.beginPath();
        ctx.moveTo(0, HEIGHT);
        points.forEach(function (point) {
            ctx.lineTo(point.x, point.y);
        });
        ctx.lineTo(WIDTH, HEIGHT);
        ctx.closePath();
        ctx.fillStyle = landscape.hills[index];
        ctx.fill();
        ctx.beginPath();
        points.forEach(function (point, i) {
            if (i === 0) {
                ctx.moveTo(point.x, point.y);
            } else {
                ctx.lineTo(point.x, point.y);
            }
        });
        ctx.strokeStyle = "rgba(255, 255, 255, 0.18)";
        ctx.lineWidth = 2;
        ctx.stroke();
    });

    // The ground: earth with small stones, and a strip of grass on top.
    ctx.fillStyle = landscape.earth;
    ctx.fillRect(0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y);
    ctx.fillStyle = "rgba(0, 0, 0, 0.2)";
    for (let i = 0; i < 60; i++) {
        ctx.fillRect((i * 137) % WIDTH, GROUND_Y + 14 + (i * 53) % (HEIGHT - GROUND_Y - 18), 4, 3);
    }
    ctx.fillStyle = landscape.grass;
    ctx.fillRect(0, GROUND_Y, WIDTH, 8);
    ctx.fillStyle = "rgba(255, 255, 255, 0.25)";
    ctx.fillRect(0, GROUND_Y, WIDTH, 2);
}

// The sun or the moon: a disc with a soft glow round it.
function drawLight(x, y, radius, color, fade) {
    const glow = ctx.createRadialGradient(x, y, radius * 0.6, x, y, radius * 2.5);
    glow.addColorStop(0, color);
    glow.addColorStop(1, fade);
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(x, y, radius * 2.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fill();
}

// A cloud is a few white circles that overlap.
function drawCloud(x, y, size) {
    ctx.fillStyle = "rgba(255, 255, 255, 0.9)";
    [[0, 0, 26], [28, -10, 32], [58, 0, 24], [28, 8, 24]].forEach(function (c) {
        ctx.beginPath();
        ctx.arc(x + c[0] * size, y + c[1] * size, c[2] * size, 0, Math.PI * 2);
        ctx.fill();
    });
}

// A cartoon tank: treads with wheels, a shaded body, a round turret, and
// the barrel at the tank's angle. The tank whose turn it is has a
// bouncing arrow over it.
function drawTank(tank, isActive) {
    const x = tank.x;
    const y = tank.y;
    const radians = tank.angle * Math.PI / 180;
    ctx.strokeStyle = "#16233d";
    ctx.lineWidth = 2;

    // The barrel, behind the turret: a thick outlined line.
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(x, y - 16);
    ctx.lineTo(x + Math.cos(radians) * 30 * tank.direction, y - 16 - Math.sin(radians) * 30);
    ctx.lineWidth = 8;
    ctx.stroke();
    ctx.strokeStyle = tank.color;
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.strokeStyle = "#16233d";
    ctx.lineWidth = 2;

    // The turret: a dome.
    const shine = ctx.createLinearGradient(0, y - 26, 0, y - 10);
    shine.addColorStop(0, "white");
    shine.addColorStop(0.3, tank.color);
    shine.addColorStop(1, tank.dark);
    ctx.fillStyle = shine;
    ctx.beginPath();
    ctx.arc(x, y - 14, 9, Math.PI, 0);
    ctx.fill();
    ctx.stroke();

    // The body: wider at the top than at the bottom.
    ctx.beginPath();
    ctx.moveTo(x - 18, y - 14);
    ctx.lineTo(x + 18, y - 14);
    ctx.lineTo(x + 15, y - 7);
    ctx.lineTo(x - 15, y - 7);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // The treads, and three wheels in them.
    ctx.fillStyle = "#2d2d33";
    ctx.beginPath();
    ctx.roundRect(x - 17, y - 8, 34, 9, 4.5);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#8a8f99";
    [-10, 0, 10].forEach(function (dx) {
        ctx.beginPath();
        ctx.arc(x + dx, y - 3.5, 2.5, 0, Math.PI * 2);
        ctx.fill();
    });

    if (isActive) {
        // A yellow arrow that bobs up and down.
        const bob = Math.sin(steps / 8) * 4;
        ctx.fillStyle = "#ffd23f";
        ctx.beginPath();
        ctx.moveTo(x, y - 34 + bob);
        ctx.lineTo(x - 9, y - 46 + bob);
        ctx.lineTo(x + 9, y - 46 + bob);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
    }
}

// A name panel in the corner: the player's color, name and health. The
// player whose turn it is gets a yellow outline.
function drawPlayerPanel(tank, index, x) {
    if (index === player && screen === "playing") {
        ctx.strokeStyle = "#ffd23f";
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.roundRect(x - 3, 11, 206, 50, 25);
        ctx.stroke();
    }
    drawPanel(x, 14, 200, 44, tank.color, tank.dark);
    ctx.font = "bold italic 15px " + FONT;
    ctx.textAlign = "left";
    ctx.fillStyle = "white";
    ctx.fillText("PLAYER " + (index + 1), x + 16, 33);
    // The health bar: dark, then from red to green by how much is left.
    ctx.fillStyle = "rgba(0, 0, 0, 0.4)";
    ctx.fillRect(x + 16, 39, 168, 9);
    ctx.fillStyle = tank.health > 50 ? "#7dff6a" : tank.health > 25 ? "#ffd23f" : "#ff5a4a";
    ctx.fillRect(x + 16, 39, 168 * tank.health / 100, 9);
    ctx.strokeStyle = "#16233d";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(x + 16, 39, 168, 9);
}

// The wind: a panel at the top, with an arrow that points the way it
// blows. A longer arrow is a stronger wind.
function drawWind() {
    const centerX = WIDTH / 2;
    drawPanel(centerX - 90, 14, 180, 44, "#f2f6ff", "#b8c7e0");
    ctx.font = "bold italic 13px " + FONT;
    ctx.textAlign = "center";
    ctx.fillStyle = "#16233d";
    ctx.fillText("WIND " + Math.abs(wind).toFixed(2), centerX, 31);
    const length = 10 + Math.abs(wind) * 40;
    const direction = wind < 0 ? -1 : 1;
    ctx.strokeStyle = "#16233d";
    ctx.fillStyle = "#16233d";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(centerX - direction * length / 2, 45);
    ctx.lineTo(centerX + direction * length / 2, 45);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(centerX + direction * (length / 2 + 8), 45);
    ctx.lineTo(centerX + direction * length / 2, 40);
    ctx.lineTo(centerX + direction * length / 2, 50);
    ctx.closePath();
    ctx.fill();
}

function drawEffects() {
    smoke.forEach(function (puff) {
        ctx.fillStyle = "rgba(200, 200, 200, " + puff.life * 0.5 + ")";
        ctx.beginPath();
        ctx.arc(puff.x, puff.y, puff.size, 0, Math.PI * 2);
        ctx.fill();
    });
    // A fireball grows fast, then fades: white in the middle, orange to red.
    blasts.forEach(function (blast) {
        const radius = 10 + blast.time * 1.6;
        const fire = ctx.createRadialGradient(blast.x, blast.y, 0, blast.x, blast.y, radius);
        fire.addColorStop(0, "rgba(255, 255, 220, " + (1 - blast.time / 30) + ")");
        fire.addColorStop(0.4, "rgba(255, 190, 60, " + (1 - blast.time / 30) + ")");
        fire.addColorStop(1, "rgba(220, 60, 20, 0)");
        ctx.fillStyle = fire;
        ctx.beginPath();
        ctx.arc(blast.x, blast.y, radius, 0, Math.PI * 2);
        ctx.fill();
    });
    ctx.fillStyle = landscape.earth;
    dirt.forEach(function (bit) {
        ctx.globalAlpha = bit.life;
        ctx.fillRect(bit.x - 2, bit.y - 2, 4, 4);
    });
    ctx.globalAlpha = 1;
    pops.forEach(function (pop) {
        ctx.globalAlpha = Math.min(1, pop.time / 20);
        drawText("-" + DAMAGE + "!", pop.x, pop.y, 26, "#ff5a4a");
    });
    ctx.globalAlpha = 1;
}

// The shell: a dark ball with a little shine on it.
function drawShell() {
    ctx.fillStyle = "#222222";
    ctx.beginPath();
    ctx.arc(shell.x, shell.y, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255, 255, 255, 0.7)";
    ctx.beginPath();
    ctx.arc(shell.x - 1.5, shell.y - 1.5, 1.3, 0, Math.PI * 2);
    ctx.fill();
}

// A dark see-through panel in the middle, with a message on it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(10, 25, 60, 0.55)";
    ctx.beginPath();
    ctx.roundRect(170, 170, WIDTH - 340, 240, 20);
    ctx.fill();
    drawText(title, WIDTH / 2, HEIGHT / 2 - 50, 42, "#ffd23f");
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 30, 18);
    });
}

// The menu: the big title, and the choices. The chosen one sits on a
// shiny orange button.
function drawMenu() {
    ctx.fillStyle = "rgba(10, 25, 60, 0.45)";
    ctx.beginPath();
    ctx.roundRect(200, 120, WIDTH - 400, 320, 20);
    ctx.fill();
    drawTitle("Artillery", WIDTH / 2, 210, 70);
    MENU_ITEMS.forEach(function (item, index) {
        const y = 280 + index * 50;
        if (index === menuIndex) {
            drawPanel(WIDTH / 2 - 110, y - 27, 220, 38, "#ffb347", "#e8691a");
        }
        drawText(item, WIDTH / 2, y, 24, index === menuIndex ? "white" : "#d6e6ff");
    });
    ctx.font = "bold 14px " + FONT;
    ctx.fillStyle = "white";
    ctx.textAlign = "center";
    ctx.fillText("Arrow keys and Enter to choose   ·   M: sound " + (sound ? "on" : "off"), WIDTH / 2, 415);
}

function drawControls() {
    ctx.fillStyle = "rgba(10, 25, 60, 0.55)";
    ctx.beginPath();
    ctx.roundRect(150, 100, WIDTH - 300, 400, 20);
    ctx.fill();
    drawText("Controls", WIDTH / 2, 160, 40, "#ffd23f");
    const lines = [
        ["Angle", "Arrow left / right"],
        ["Power and fire", "Hold Space, let go"],
        ["Fire", "Enter"],
        ["Pause", "P"],
        ["Menu", "Esc"],
        ["Sound", "M"]
    ];
    lines.forEach(function (line, index) {
        drawText(line[0], WIDTH / 2 - 120, 230 + index * 36, 18, "#d6e6ff");
        drawText(line[1], WIDTH / 2 + 120, 230 + index * 36, 18);
    });
    drawText("Esc: back", WIDTH / 2, 470, 16, "#d6e6ff");
}

function draw() {
    if (hills.length === 0) {
        // Before the first game: a landscape for the menu.
        hills = [makeHills(300, 0.4), makeHills(250, 0.5), makeHills(200, 0.6)];
    }
    ctx.save();
    if (shake > 0) {
        // Shake the whole picture a little, less and less.
        ctx.translate((Math.random() - 0.5) * shake * 0.6, (Math.random() - 0.5) * shake * 0.6);
    }
    drawLandscape();

    if (screen === "menu") {
        drawMenu();
        ctx.restore();
        return;
    }
    if (screen === "controls") {
        drawControls();
        ctx.restore();
        return;
    }

    tanks.forEach(function (tank, index) {
        drawTank(tank, index === player && screen === "playing" && shell === null);
    });
    if (shell !== null) {
        drawShell();
    }
    drawEffects();
    drawPlayerPanel(tanks[0], 0, 16);
    drawPlayerPanel(tanks[1], 1, WIDTH - 216);
    drawWind();

    if (screen === "paused") {
        drawMessage("Pause", ["Press P to go on"]);
    } else if (screen === "gameOver") {
        drawMessage("Player " + (winner + 1) + " wins!", ["Press Enter to play again", "Press Esc for the menu"]);
    }
    ctx.restore();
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
            moveEffects();
        }
        leftover -= STEP;
    }

    draw();
    requestAnimationFrame(gameLoop);
}

// --- Keyboard, sliders and button ----------------------------------------

document.addEventListener("keydown", function (event) {
    // Arrow keys on a focused slider move the slider; don't do it twice.
    if (event.target.tagName === "INPUT") {
        return;
    }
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
            if (MENU_ITEMS[menuIndex] === "Start") {
                newGame();
            } else {
                screen = "controls";
            }
        } else if (key === "Escape" && gameStarted) {
            screen = "paused";
        }
    } else if (screen === "controls") {
        if (key === "Escape") {
            screen = "menu";
        }
    } else if (screen === "playing") {
        if (key === "ArrowLeft") {
            setAngle(tanks[player].angle - 1);
        } else if (key === "ArrowRight") {
            setAngle(tanks[player].angle + 1);
        } else if (key === " ") {
            chargingPower = true;
        } else if (key === "Enter") {
            fire();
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
    } else if (screen === "gameOver") {
        if (key === "Enter") {
            newGame();
        } else if (key === "Escape") {
            gameStarted = false;
            screen = "menu";
        }
    }
});

// Letting go of Space fires, but only if Space was pressed in the game.
document.addEventListener("keyup", function (event) {
    if (event.key === " " && chargingPower) {
        chargingPower = false;
        fire();
    }
});

angleSlider.addEventListener("input", function () {
    if (tanks.length > 0) {
        setAngle(Number(angleSlider.value));
    }
});

powerSlider.addEventListener("input", function () {
    if (tanks.length > 0) {
        setPower(Number(powerSlider.value));
    }
});

fireButton.addEventListener("click", function () {
    startAudio();
    fire();
});

// --- Start ---------------------------------------------------------------

requestAnimationFrame(gameLoop);
