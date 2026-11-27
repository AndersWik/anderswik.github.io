/*
 * Volleyball: two players, one on each side of the net. Bounce the ball
 * over the net with your head. If the ball lands on your side, the other
 * player gets the point and serves. First to five wins. Play against the
 * computer, or against a friend on the same keyboard.
 *
 *   1 player    arrows or A / D to move, up or W to jump
 *   2 players   left: A / D and W, right: arrows
 *   P / Esc     pause / menu
 *   M           sound on / off
 *
 * It looks like a cartoon browser game from around the year 2000: a sunny
 * beach, shiny players with eyes that follow the ball, chunky outlined
 * letters, and a boing at every header.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;        // one update step, in milliseconds
const WIN_SCORE = 5;
const GROUND = 340;            // y of the sand
const NET = { x: 400, top: 280, width: 10 };
const PLAYER_RADIUS = 40;
const PLAYER_SPEED = 5;
const JUMP_SPEED = -8;
const PLAYER_GRAVITY = 0.3;
const BALL_RADIUS = 10;
const BALL_GRAVITY = 0.15;
const MAX_BALL_SPEED = 10;
const SERVE_TIME = 60;         // steps the ball hangs still before a serve
const HORIZON = 250;           // where the sea meets the sky
const FONT = "'Trebuchet MS', Verdana, sans-serif";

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

// Each player can move between minX and maxX: their own half.
const left = { x: 200, y: GROUND, dy: 0, score: 0, color: "#e53935", minX: PLAYER_RADIUS, maxX: NET.x - NET.width / 2 - PLAYER_RADIUS };
const right = { x: 600, y: GROUND, dy: 0, score: 0, color: "#1e88e5", minX: NET.x + NET.width / 2 + PLAYER_RADIUS, maxX: WIDTH - PLAYER_RADIUS };
const ball = { x: 0, y: 0, dx: 0, dy: 0, angle: 0 };   // angle: how far it has spun
let serveTimer = 0;

const keys = {};       // keys held down right now
let steps = 0;         // steps since the page opened, for things that move by themselves
let puffs = [];        // sand thrown up where the ball lands: { x, y, dx, dy, life }
let pop = null;        // a message that pops up after a point: { text, color, time }
let sound = true;      // M turns the sound off and on
let audio = null;      // the AudioContext, made at the first key press
let noise = null;      // half a second of noise, for the thud in the sand

// Clouds drift slowly across the sky, and come back at the other side.
const clouds = [
    { x: 120, y: 60, size: 1 }, { x: 420, y: 95, size: 0.7 }, { x: 690, y: 50, size: 0.85 }
];

// Grains of sand: dots at random places, worked out once so they stay put.
const grains = [];
for (let i = 0; i < 160; i++) {
    grains.push({ x: Math.random() * WIDTH, y: GROUND + 4 + Math.random() * (HEIGHT - GROUND - 6), dark: Math.random() < 0.5 });
}

const MENU_ITEMS = ["1 player", "2 players", "Controls"];

// --- Starting ------------------------------------------------------------

function newGame(withTwoPlayers) {
    twoPlayers = withTwoPlayers;
    left.score = 0;
    right.score = 0;
    gameStarted = true;
    serve(Math.random() < 0.5 ? left : right);
    screen = "playing";
}

// The ball hangs still above the server for a second, then drops.
function serve(player) {
    left.x = 200;
    right.x = 600;
    ball.x = player.x;
    ball.y = 100;
    ball.dx = 0;
    ball.dy = 0;
    serveTimer = SERVE_TIME;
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

// A soft thud: noise with only the deep sound let through.
function thud() {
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
    filter.frequency.value = 350;
    volume.gain.setValueAtTime(0.5, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + 0.25);
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
    source.stop(audio.currentTime + 0.25);
}

// The referee's whistle: two high notes, quickly one after the other.
function whistle() {
    [2600, 2200, 2600].forEach(function (note, i) {
        tone(note, note, 0.09, "sine", 0.12, i * 0.1);
    });
}

// A little fanfare for the winner: up a chord, and a long last note.
function fanfare() {
    [523, 659, 784, 1047].forEach(function (note, i) {
        tone(note, note, i === 3 ? 0.6 : 0.15, "triangle", 0.25, i * 0.15);
    });
}

// --- Players -------------------------------------------------------------

function anyHeld(list) {
    return list.some(function (key) {
        return keys[key];
    });
}

// Move left or right, jump, and fall back down.
function movePlayer(player, goLeft, goRight, jump) {
    if (goLeft) {
        player.x -= PLAYER_SPEED;
    }
    if (goRight) {
        player.x += PLAYER_SPEED;
    }
    player.x = Math.min(player.maxX, Math.max(player.minX, player.x));

    if (jump && player.y === GROUND) {
        player.dy = JUMP_SPEED;
    }
    player.y += player.dy;
    player.dy += PLAYER_GRAVITY;
    if (player.y >= GROUND) {
        player.y = GROUND;
        player.dy = 0;
    }
}

// The computer stands a little to the right of the ball, so the ball
// bounces off its left side, towards the net. It jumps when the ball is
// coming down close above it.
function moveComputer(player) {
    let target = 600;   // its place when the ball is on the other side
    if (ball.x > NET.x) {
        target = ball.x + 15;
    }
    const goLeft = player.x > target + 3;
    const goRight = player.x < target - 3;
    const above = Math.abs(ball.x - player.x) < 50 && ball.y < player.y - 50 && ball.y > player.y - 160;
    movePlayer(player, goLeft, goRight, above && ball.dy > 0);
}

// --- The ball ------------------------------------------------------------

// Bounce off a player's round head. Push the ball out of the head, turn
// its speed around along the line from the head's center, and add some of
// the player's own movement, so a jumping player hits harder.
function bounceOffPlayer(player) {
    const dx = ball.x - player.x;
    const dy = ball.y - player.y;
    const distance = Math.hypot(dx, dy);
    if (distance >= PLAYER_RADIUS + BALL_RADIUS || dy > 0 || distance === 0) {
        return;
    }
    const nx = dx / distance;
    const ny = dy / distance;
    tone(260, 620, 0.12, "sine", 0.25);   // boing!
    ball.x = player.x + nx * (PLAYER_RADIUS + BALL_RADIUS);
    ball.y = player.y + ny * (PLAYER_RADIUS + BALL_RADIUS);

    const along = ball.dx * nx + ball.dy * ny;
    if (along < 0) {
        ball.dx -= 2 * along * nx;
        ball.dy -= 2 * along * ny;
    }
    ball.dy += player.dy * 0.5;
    ball.dx += nx * 2;
    ball.dy += ny * 2;

    const speed = Math.hypot(ball.dx, ball.dy);
    if (speed > MAX_BALL_SPEED) {
        ball.dx *= MAX_BALL_SPEED / speed;
        ball.dy *= MAX_BALL_SPEED / speed;
    }
}

function bounceOffNet() {
    const netLeft = NET.x - NET.width / 2 - BALL_RADIUS;
    const netRight = NET.x + NET.width / 2 + BALL_RADIUS;
    if (ball.x < netLeft || ball.x > netRight || ball.y < NET.top - BALL_RADIUS) {
        return;
    }
    tone(160, 110, 0.08, "square", 0.06);   // thunk
    if (ball.y < NET.top) {
        ball.dy = -Math.abs(ball.dy);   // on top of the net: up
    } else if (ball.x < NET.x) {
        ball.x = netLeft;               // the left side: back left
        ball.dx = -Math.abs(ball.dx);
    } else {
        ball.x = netRight;
        ball.dx = Math.abs(ball.dx);
    }
}

function moveBall() {
    if (serveTimer > 0) {
        serveTimer--;
        return;
    }
    ball.x += ball.dx;
    ball.y += ball.dy;
    ball.dy += BALL_GRAVITY;
    ball.angle += ball.dx * 0.05;   // it spins the way it flies

    // The side walls: set the direction away from the wall.
    if (ball.x < BALL_RADIUS) {
        ball.dx = Math.abs(ball.dx);
    } else if (ball.x > WIDTH - BALL_RADIUS) {
        ball.dx = -Math.abs(ball.dx);
    }

    bounceOffNet();
    bounceOffPlayer(left);
    bounceOffPlayer(right);

    // On the ground: a point to the other side, who serves next.
    if (ball.y > GROUND - BALL_RADIUS) {
        const winner = ball.x < NET.x ? right : left;
        winner.score++;
        sandPuff(ball.x);
        thud();
        whistle();
        pop = { text: playerName(winner) + " scores!", color: winner.color, time: 70 };
        if (winner.score === WIN_SCORE) {
            screen = "gameOver";
            fanfare();
        } else {
            serve(winner);
        }
    }
}

// Sand flies up where the ball lands, and falls back.
function sandPuff(x) {
    for (let i = 0; i < 16; i++) {
        puffs.push({ x: x, y: GROUND, dx: (Math.random() - 0.5) * 4, dy: -1 - Math.random() * 3, life: 1 });
    }
}

// Clouds, sand and the pop-up keep moving on every screen but the pause.
function moveScenery() {
    clouds.forEach(function (cloud) {
        cloud.x += 0.15 * cloud.size;
        if (cloud.x > WIDTH + 80) {
            cloud.x = -80;
        }
    });
    puffs.forEach(function (puff) {
        puff.x += puff.dx;
        puff.y += puff.dy;
        puff.dy += 0.15;
        puff.life -= 0.025;
    });
    puffs = puffs.filter(function (puff) { return puff.life > 0; });
    if (pop !== null) {
        pop.time--;
        if (pop.time <= 0) {
            pop = null;
        }
    }
}

function playerName(player) {
    if (player === left) {
        return twoPlayers ? "Red" : "You";
    }
    return twoPlayers ? "Blue" : "CPU";
}

// --- Update --------------------------------------------------------------

function update() {
    if (twoPlayers) {
        movePlayer(left, anyHeld(["a", "A"]), anyHeld(["d", "D"]), anyHeld(["w", "W"]));
        movePlayer(right, keys.ArrowLeft, keys.ArrowRight, keys.ArrowUp);
    } else {
        movePlayer(left, anyHeld(["a", "A", "ArrowLeft"]), anyHeld(["d", "D", "ArrowRight"]), anyHeld(["w", "W", "ArrowUp"]));
        moveComputer(right);
    }
    moveBall();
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

function drawSky() {
    // The sky goes from deep blue at the top to a warm peach at the sea.
    const sky = ctx.createLinearGradient(0, 0, 0, HORIZON);
    sky.addColorStop(0, "#2f7fd1");
    sky.addColorStop(0.6, "#8fd0f5");
    sky.addColorStop(1, "#ffe1b0");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, WIDTH, HORIZON);

    // The sun, with a soft glow round it.
    const sun = ctx.createRadialGradient(660, 110, 10, 660, 110, 90);
    sun.addColorStop(0, "rgba(255, 250, 200, 1)");
    sun.addColorStop(0.35, "rgba(255, 220, 120, 0.9)");
    sun.addColorStop(1, "rgba(255, 220, 120, 0)");
    ctx.fillStyle = sun;
    ctx.beginPath();
    ctx.arc(660, 110, 90, 0, Math.PI * 2);
    ctx.fill();

    clouds.forEach(drawCloud);

    // The sea, with sparkles that come and go.
    const sea = ctx.createLinearGradient(0, HORIZON, 0, 300);
    sea.addColorStop(0, "#2a8fc4");
    sea.addColorStop(1, "#5cc3dd");
    ctx.fillStyle = sea;
    ctx.fillRect(0, HORIZON, WIDTH, 300 - HORIZON);
    ctx.fillStyle = "rgba(255, 255, 255, 0.7)";
    for (let i = 0; i < 14; i++) {
        const x = (i * 97 + steps * 0.3) % WIDTH;
        const y = HORIZON + 8 + (i * 37) % 40;
        if ((Math.floor(steps / 20) + i) % 3 !== 0) {
            ctx.fillRect(x, y, 14, 2);
        }
    }

    // The beach behind the court, then the sand you play on.
    ctx.fillStyle = "#f3dcaa";
    ctx.fillRect(0, 300, WIDTH, GROUND - 300);
    const sand = ctx.createLinearGradient(0, GROUND, 0, HEIGHT);
    sand.addColorStop(0, "#f0d39b");
    sand.addColorStop(1, "#d6ae6c");
    ctx.fillStyle = sand;
    ctx.fillRect(0, GROUND, WIDTH, HEIGHT - GROUND);
    grains.forEach(function (grain) {
        ctx.fillStyle = grain.dark ? "rgba(150, 110, 60, 0.35)" : "rgba(255, 255, 255, 0.4)";
        ctx.fillRect(grain.x, grain.y, 2, 2);
    });

    drawPalm(40, 1);
    drawPalm(WIDTH - 40, -1);
}

// A cloud is a few white circles that overlap.
function drawCloud(cloud) {
    const s = cloud.size;
    ctx.fillStyle = "rgba(255, 255, 255, 0.9)";
    [[0, 0, 28], [30, -10, 34], [62, 0, 26], [30, 8, 26]].forEach(function (c) {
        ctx.beginPath();
        ctx.arc(cloud.x + c[0] * s, cloud.y + c[1] * s, c[2] * s, 0, Math.PI * 2);
        ctx.fill();
    });
}

// A palm tree at the edge of the beach: a curved trunk, and leaves that
// sway a little in the wind. "lean" is 1 to lean right, -1 to lean left.
function drawPalm(x, lean) {
    const topX = x + lean * 40;
    const topY = 130;
    ctx.strokeStyle = "#8a5a2b";
    ctx.lineWidth = 12;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(x, GROUND - 20);
    ctx.quadraticCurveTo(x - lean * 10, 220, topX, topY);
    ctx.stroke();
    const sway = Math.sin(steps / 50) * 0.06;
    ctx.fillStyle = "#2f9a4a";
    [-2.6, -1.9, -1.2, -0.5, 0.2].forEach(function (angle) {
        ctx.save();
        ctx.translate(topX, topY);
        ctx.rotate((lean > 0 ? angle : -Math.PI - angle) + sway);
        ctx.beginPath();
        ctx.ellipse(38, 0, 42, 9, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    });
}

// The net: a post with a mesh and a white band at the top.
function drawNet() {
    const left = NET.x - NET.width / 2;
    ctx.fillStyle = "rgba(0, 0, 0, 0.15)";
    ctx.fillRect(left + 6, GROUND - 4, NET.width + 10, 6);   // its shadow
    ctx.fillStyle = "#6b7280";
    ctx.fillRect(left, NET.top, NET.width, GROUND - NET.top);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.5)";
    ctx.lineWidth = 1;
    for (let y = NET.top + 8; y < GROUND; y += 6) {
        ctx.beginPath();
        ctx.moveTo(left, y);
        ctx.lineTo(left + NET.width, y);
        ctx.stroke();
    }
    ctx.fillStyle = "white";
    ctx.fillRect(left - 2, NET.top, NET.width + 4, 6);
}

// A shadow on the sand: smaller and lighter the higher the thing is.
function drawShadow(x, height, size) {
    const scale = Math.max(0.3, 1 - height / 300);
    ctx.fillStyle = "rgba(0, 0, 0, " + 0.25 * scale + ")";
    ctx.beginPath();
    ctx.ellipse(x, GROUND + 4, size * scale, size * 0.25 * scale, 0, 0, Math.PI * 2);
    ctx.fill();
}

// A player: a shiny half-ball with a dark outline, a highlight, and one
// big eye on the side of the net that looks at the ball.
function drawPlayer(player) {
    const r = PLAYER_RADIUS;
    drawShadow(player.x, GROUND - player.y, r);
    const shine = ctx.createRadialGradient(player.x - r * 0.4, player.y - r * 0.7, 4, player.x, player.y - r * 0.3, r * 1.2);
    shine.addColorStop(0, "white");
    shine.addColorStop(0.25, player.color);
    shine.addColorStop(1, player === left ? "#8e1c1a" : "#0d4a8f");
    ctx.fillStyle = shine;
    ctx.beginPath();
    ctx.arc(player.x, player.y, r, Math.PI, 0);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = "#16233d";
    ctx.lineWidth = 3;
    ctx.stroke();

    // The eye faces the net: to the right for the left player.
    const facing = player === left ? 1 : -1;
    const eyeX = player.x + facing * r * 0.45;
    const eyeY = player.y - r * 0.55;
    ctx.fillStyle = "white";
    ctx.beginPath();
    ctx.arc(eyeX, eyeY, 10, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    // The pupil moves towards the ball, but stays inside the eye.
    const look = Math.atan2(ball.y - eyeY, ball.x - eyeX);
    ctx.fillStyle = "#16233d";
    ctx.beginPath();
    ctx.arc(eyeX + Math.cos(look) * 4.5, eyeY + Math.sin(look) * 4.5, 4.5, 0, Math.PI * 2);
    ctx.fill();
}

// The ball: white and yellow, with three curved lines between its panels,
// turned by how far it has spun.
function drawBall() {
    drawShadow(ball.x, GROUND - ball.y, BALL_RADIUS);
    const r = BALL_RADIUS;
    const fill = ctx.createRadialGradient(ball.x - 3, ball.y - 3, 1, ball.x, ball.y, r);
    fill.addColorStop(0, "white");
    fill.addColorStop(1, "#ffd95a");
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, r, 0, Math.PI * 2);
    ctx.fill();
    ctx.save();
    ctx.translate(ball.x, ball.y);
    ctx.rotate(ball.angle);
    ctx.strokeStyle = "#2f6fc0";
    ctx.lineWidth = 1.5;
    for (let i = 0; i < 3; i++) {
        ctx.rotate(Math.PI * 2 / 3);
        ctx.beginPath();
        ctx.arc(r * 0.9, 0, r * 0.9, Math.PI * 0.6, Math.PI * 1.4);
        ctx.stroke();
    }
    ctx.restore();
    ctx.strokeStyle = "#16233d";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, r, 0, Math.PI * 2);
    ctx.stroke();
}

// A glossy panel, like the buttons of the time: a gradient, a dark
// outline, and a light shine across the top half.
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

// A scoreboard: the player's name, and a little ball for each point.
function drawScore(player, x) {
    const dark = player === left ? "#a32422" : "#145aa8";
    drawPanel(x, 14, 210, 34, player.color, dark);
    ctx.font = "bold italic 16px " + FONT;
    ctx.textAlign = "left";
    ctx.fillStyle = "white";
    ctx.fillText(playerName(player).toUpperCase(), x + 14, 37);
    for (let i = 0; i < WIN_SCORE; i++) {
        const cx = x + 90 + i * 24;
        ctx.fillStyle = i < player.score ? "#ffd95a" : "rgba(0, 0, 0, 0.3)";
        ctx.beginPath();
        ctx.arc(cx, 31, 8, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "#16233d";
        ctx.lineWidth = 1.5;
        ctx.stroke();
    }
}

function drawPuffs() {
    puffs.forEach(function (puff) {
        ctx.fillStyle = "rgba(214, 174, 108, " + puff.life + ")";
        ctx.beginPath();
        ctx.arc(puff.x, puff.y, 3, 0, Math.PI * 2);
        ctx.fill();
    });
}

// "Red scores!" pops up big, bounces to its size, and fades away.
function drawPop() {
    if (pop === null || screen !== "playing") {
        return;
    }
    const age = 70 - pop.time;
    const scale = age < 12 ? 0.5 + Math.sin(age / 12 * Math.PI * 0.75) * 0.7 : 1;
    ctx.save();
    ctx.globalAlpha = Math.min(1, pop.time / 15);
    ctx.translate(WIDTH / 2, 140);
    ctx.scale(scale, scale);
    drawText(pop.text, 0, 0, 44, pop.color);
    ctx.restore();
}

function drawWorld() {
    drawSky();
    drawNet();

    if (!gameStarted) {
        return;
    }

    drawPlayer(left);
    drawPlayer(right);
    drawBall();
    drawPuffs();
    drawScore(left, 20);
    drawScore(right, WIDTH - 230);
    drawPop();
}

// A dark see-through panel in the middle, with a message on it.
function drawMessage(title, lines) {
    ctx.fillStyle = "rgba(10, 25, 60, 0.55)";
    ctx.beginPath();
    ctx.roundRect(150, 70, WIDTH - 300, HEIGHT - 140, 20);
    ctx.fill();
    drawText(title, WIDTH / 2, HEIGHT / 2 - 40, 40, "#ffd23f");
    lines.forEach(function (line, index) {
        drawText(line, WIDTH / 2, HEIGHT / 2 + index * 28, 17);
    });
}

// The menu: the big title, and the choices. The chosen one sits on a
// shiny orange button.
function drawMenu() {
    ctx.fillStyle = "rgba(10, 25, 60, 0.45)";
    ctx.beginPath();
    ctx.roundRect(200, 30, WIDTH - 400, HEIGHT - 60, 20);
    ctx.fill();
    drawTitle("Volleyball", WIDTH / 2, 105, 64);
    MENU_ITEMS.forEach(function (item, index) {
        const y = 165 + index * 46;
        if (index === menuIndex) {
            drawPanel(WIDTH / 2 - 110, y - 26, 220, 36, "#ffb347", "#e8691a");
        }
        drawText(item, WIDTH / 2, y, 22, index === menuIndex ? "white" : "#d6e6ff");
    });
    ctx.font = "bold 14px " + FONT;
    ctx.fillStyle = "white";
    ctx.textAlign = "center";
    ctx.fillText("Arrow keys and Enter to choose   ·   M: sound " + (sound ? "on" : "off"), WIDTH / 2, HEIGHT - 55);
    if (gameStarted) {
        ctx.fillText("Esc: back to the game", WIDTH / 2, HEIGHT - 37);
    }
}

function winnerText() {
    if (!twoPlayers) {
        return left.score === WIN_SCORE ? "You win!" : "The computer wins";
    }
    return left.score === WIN_SCORE ? "Red wins!" : "Blue wins!";
}

function draw() {
    drawWorld();

    if (screen === "menu") {
        drawMenu();
    } else if (screen === "controls") {
        drawMessage("Controls", [
            "1 player: arrows or A / D to move, up or W to jump",
            "2 players: left A / D and W, right arrows",
            "Pause: P      Menu: Esc",
            "Sound: M",
            "Esc: back"
        ]);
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
        steps++;
        if (screen === "playing") {
            update();
        }
        if (screen !== "paused") {
            moveScenery();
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
