/*
 * Wardens: a tower defence game. Blobs march along a winding path; build
 * towers beside it to stop them before they reach the end. Hold out for 20
 * waves to win.
 *
 * The field is a grid of 40-pixel squares. The path is a list of corner
 * squares; a blob only needs to know how far along the path it is, and
 * where that is on the field is worked out from the corners.
 */

// --- Settings ------------------------------------------------------------

const STEP = 1000 / 60;      // one update, in ms
const TILE = 40;
const COLS = 10;
const ROWS = 13;
const HUD = 40;              // the bar at the top, with gold, lives and wave
const WAVES = 20;
const START_GOLD = 160;
const START_LIVES = 20;
const SELL_BACK = 0.7;       // a sold tower gives back this much of its cost

// The paths: the corner squares, [column, row], from where the blobs come
// in to where they leave. The first and last are just off the field.
const MAPS = {
    meadow: [[1, -1], [1, 2], [8, 2], [8, 5], [2, 5], [2, 8], [8, 8], [8, 11], [4, 11], [4, 13]],
    canyon: [[4, -1], [4, 3], [1, 3], [1, 9], [5, 9], [5, 6], [8, 6], [8, 13]]
};

// The towers, at their three levels: what each costs, how far it reaches,
// how many updates between shots, and how much a shot hurts.
const TOWERS = {
    dart: {
        name: "Dart", color: "#3b82f6",
        levels: [
            { cost: 50, range: 95, rate: 30, damage: 6 },
            { cost: 40, range: 105, rate: 26, damage: 10 },
            { cost: 70, range: 115, rate: 22, damage: 16 }
        ]
    },
    cannon: {
        name: "Cannon", color: "#6b7280",
        levels: [
            { cost: 90, range: 85, rate: 75, damage: 14, splash: 35 },
            { cost: 75, range: 90, rate: 70, damage: 24, splash: 40 },
            { cost: 120, range: 95, rate: 65, damage: 38, splash: 45 }
        ]
    },
    frost: {
        name: "Frost", color: "#38bdf8",
        levels: [
            { cost: 70, range: 75, rate: 45, damage: 2, slow: 0.5 },
            { cost: 60, range: 85, rate: 45, damage: 3, slow: 0.4 },
            { cost: 90, range: 95, rate: 45, damage: 5, slow: 0.3 }
        ]
    },
    sniper: {
        name: "Sniper", color: "#a855f7",
        levels: [
            { cost: 120, range: 190, rate: 100, damage: 45 },
            { cost: 100, range: 210, rate: 95, damage: 80 },
            { cost: 150, range: 230, rate: 90, damage: 130 }
        ]
    }
};

// The blobs: health, speed in pixels an update, armor (taken off every
// hit, except a sniper's), gold for stopping one, and lives lost if it gets
// through.
const BLOBS = {
    grunt: { hp: 30, speed: 0.9, armor: 0, gold: 5, leak: 1, size: 11, color: "#4ade80" },
    runner: { hp: 18, speed: 1.6, armor: 0, gold: 4, leak: 1, size: 9, color: "#facc15" },
    tank: { hp: 110, speed: 0.55, armor: 3, gold: 12, leak: 2, size: 14, color: "#c084fc" },
    boss: { hp: 1200, speed: 0.45, armor: 4, gold: 80, leak: 10, size: 19, color: "#f43f5e" }
};

// --- The canvas ------------------------------------------------------------

const canvas = document.getElementById("field");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

const shopBox = document.getElementById("shop");
const panel = document.getElementById("panel");
const panelName = document.getElementById("panel-name");
const upgradeButton = document.getElementById("upgrade");
const sellButton = document.getElementById("sell");
const statusText = document.getElementById("status");
const waveButton = document.getElementById("wave");
const speedButton = document.getElementById("speed");
const restartButton = document.getElementById("restart");
const mapSelect = document.getElementById("map");

// --- State -----------------------------------------------------------------

let path = [];           // the corners, in pixels: the middle of each square
let pathLength = 0;
let pathSquares = new Set();     // "column,row" for every square of the path
let towers = [];         // { type, level, c, r, x, y, cooldown, angle, spent }
let blobs = [];          // { kind, hp, maxHp, speed, armor, d, slow, slowTime, x, y }
let shots = [];          // darts and shells on their way
let effects = [];        // bangs, frost rings, sniper beams: drawn, then gone
let queue = [];          // the blobs of this wave still to come
let spawnTimer = 0;
let gold = START_GOLD;
let lives = START_LIVES;
let wave = 0;
let phase = "build";     // "build", "wave", "over", "won"
let placing = null;      // the tower type you are about to build
let chosen = null;       // the tower you tapped
let hover = null;        // the square under the mouse
let speed = 1;
let audio = null;

// --- The path ----------------------------------------------------------------

function center(c, r) {
    return { x: c * TILE + TILE / 2, y: HUD + r * TILE + TILE / 2 };
}

// The path in pixels, its length, and every square it goes through.
function setUpPath(name) {
    const corners = MAPS[name];
    path = corners.map(function ([c, r]) { return center(c, r); });
    pathLength = 0;
    pathSquares = new Set();
    for (let k = 1; k < corners.length; k++) {
        pathLength += Math.hypot(path[k].x - path[k - 1].x, path[k].y - path[k - 1].y);
        const [c1, r1] = corners[k - 1];
        const [c2, r2] = corners[k];
        const steps = Math.max(Math.abs(c2 - c1), Math.abs(r2 - r1));
        for (let s = 0; s <= steps; s++) {
            pathSquares.add((c1 + Math.sign(c2 - c1) * s) + "," + (r1 + Math.sign(r2 - r1) * s));
        }
    }
}

// Where on the field a blob is, after going a distance d along the path.
function pointAt(d) {
    for (let k = 1; k < path.length; k++) {
        const a = path[k - 1];
        const b = path[k];
        const length = Math.hypot(b.x - a.x, b.y - a.y);
        if (d <= length) {
            return { x: a.x + (b.x - a.x) * d / length, y: a.y + (b.y - a.y) * d / length };
        }
        d -= length;
    }
    return path[path.length - 1];
}

// --- Waves ---------------------------------------------------------------------

// The blobs of a wave: more of them every wave, runners from wave 3, tanks
// from wave 5, and a boss in waves 10 and 20.
function makeWave(n) {
    const list = [];
    const count = 6 + 2 * n;
    for (let k = 0; k < count; k++) {
        let kind = "grunt";
        if (n >= 3 && k % 3 === 1) {
            kind = "runner";
        }
        if (n >= 5 && k % 5 === 4) {
            kind = "tank";
        }
        list.push(kind);
    }
    if (n % 10 === 0) {
        list.push("boss");
    }
    return list;
}

// Blobs get tougher every wave.
function toughness(n) {
    return 1 + 0.22 * (n - 1) + 0.012 * (n - 1) * (n - 1);
}

function spawn(kind) {
    const b = BLOBS[kind];
    const hp = Math.round(b.hp * toughness(wave));
    const start = pointAt(0);
    blobs.push({ kind: kind, hp: hp, maxHp: hp, speed: b.speed, armor: b.armor, d: 0, slow: 1, slowTime: 0, x: start.x, y: start.y });
}

function startWave() {
    if (phase !== "build") {
        return;
    }
    startAudio();
    wave++;
    queue = makeWave(wave);
    spawnTimer = 0;
    phase = "wave";
    say("Wave " + wave + (wave % 10 === 0 ? ": a boss is coming!" : "."));
    updateButtons();
}

// --- Hurting blobs ---------------------------------------------------------------

// Armor takes some of every hit, but never all of it. A sniper's shot goes
// straight through.
function hurt(blob, damage, piercing) {
    if (blob.hp <= 0) {
        return;
    }
    blob.hp -= piercing ? damage : Math.max(1, damage - blob.armor);
    if (blob.hp <= 0) {
        gold += BLOBS[blob.kind].gold;
        effects.push({ kind: "pop", x: blob.x, y: blob.y, color: BLOBS[blob.kind].color, time: 0, length: 18 });
        pop();
    }
}

// The blob in reach that is furthest along the path: the most dangerous one.
function target(tower, range) {
    let best = null;
    blobs.forEach(function (b) {
        if (b.hp > 0 && Math.hypot(b.x - tower.x, b.y - tower.y) <= range && (!best || b.d > best.d)) {
            best = b;
        }
    });
    return best;
}

// --- One update ----------------------------------------------------------------

function update() {
    if (phase !== "wave") {
        return;
    }
    // New blobs, one at a time.
    if (queue.length > 0 && --spawnTimer <= 0) {
        const kind = queue.shift();
        spawn(kind);
        spawnTimer = kind === "runner" ? 26 : kind === "boss" ? 90 : 40;
    }

    // The blobs move on. Slowed ones move slower, until the frost wears off.
    blobs.forEach(function (b) {
        if (b.slowTime > 0 && --b.slowTime === 0) {
            b.slow = 1;
        }
        b.d += b.speed * b.slow;
        const p = pointAt(b.d);
        b.x = p.x;
        b.y = p.y;
        if (b.d >= pathLength) {
            lives = Math.max(0, lives - BLOBS[b.kind].leak);
            b.hp = 0;
            b.leaked = true;
            leak();
        }
    });

    towers.forEach(fire);
    moveShots();
    blobs = blobs.filter(function (b) { return b.hp > 0; });
    effects.forEach(function (e) { e.time++; });
    effects = effects.filter(function (e) { return e.time < e.length; });

    if (lives <= 0) {
        phase = "over";
        saveBest();
        say("The blobs got through in wave " + wave + ". Game over.");
        updateButtons();
        return;
    }
    // The wave is over when every blob is out, and stopped or through.
    if (queue.length === 0 && blobs.length === 0) {
        shots = [];
        if (wave === WAVES) {
            phase = "won";
            saveBest();
            say("You held out for all " + WAVES + " waves, with " + lives + (lives === 1 ? " life" : " lives") + " left! 🎉");
            cheer();
        } else {
            const bonus = 20 + 3 * wave;
            gold += bonus;
            phase = "build";
            say("Wave " + wave + " done: " + bonus + " gold bonus. Build, then start the next wave.");
        }
        updateButtons();
    }
}

// A tower shoots when it's ready and something is in reach.
function fire(t) {
    const stats = TOWERS[t.type].levels[t.level];
    if (t.cooldown > 0) {
        t.cooldown--;
        return;
    }
    if (t.type === "frost") {
        // A frost pulse: every blob in reach is slowed, and hurt a little.
        const inReach = blobs.filter(function (b) { return b.hp > 0 && Math.hypot(b.x - t.x, b.y - t.y) <= stats.range; });
        if (inReach.length === 0) {
            return;
        }
        inReach.forEach(function (b) {
            b.slow = Math.min(b.slow, stats.slow);
            b.slowTime = 60;
            hurt(b, stats.damage, false);
        });
        effects.push({ kind: "ring", x: t.x, y: t.y, radius: stats.range, time: 0, length: 20 });
        t.cooldown = stats.rate;
        return;
    }
    const b = target(t, stats.range);
    if (!b) {
        return;
    }
    t.angle = Math.atan2(b.y - t.y, b.x - t.x);
    t.cooldown = stats.rate;
    if (t.type === "sniper") {
        // A sniper hits at once: a beam, straight through armor.
        hurt(b, stats.damage, true);
        effects.push({ kind: "beam", x: t.x, y: t.y, tx: b.x, ty: b.y, time: 0, length: 10 });
        zap();
    } else if (t.type === "dart") {
        shots.push({ kind: "dart", x: t.x, y: t.y, target: b, speed: 7, damage: stats.damage });
        twang();
    } else {
        // A shell flies to where the blob will be when it lands.
        const flight = Math.hypot(b.x - t.x, b.y - t.y) / 4;
        const ahead = pointAt(Math.min(pathLength, b.d + b.speed * b.slow * flight));
        shots.push({ kind: "shell", x: t.x, y: t.y, tx: ahead.x, ty: ahead.y, speed: 4, damage: stats.damage, splash: stats.splash });
        boom(0.08);
    }
}

function moveShots() {
    shots.forEach(function (s) {
        // A dart follows its blob; a shell flies to a spot on the ground.
        const tx = s.kind === "dart" ? s.target.x : s.tx;
        const ty = s.kind === "dart" ? s.target.y : s.ty;
        const distance = Math.hypot(tx - s.x, ty - s.y);
        if (distance <= s.speed) {
            s.done = true;
            if (s.kind === "dart") {
                hurt(s.target, s.damage, false);
            } else {
                blobs.forEach(function (b) {
                    if (Math.hypot(b.x - tx, b.y - ty) <= s.splash) {
                        hurt(b, s.damage, false);
                    }
                });
                effects.push({ kind: "bang", x: tx, y: ty, radius: s.splash, time: 0, length: 14 });
                boom(0.2);
            }
            return;
        }
        s.x += (tx - s.x) / distance * s.speed;
        s.y += (ty - s.y) / distance * s.speed;
        if (s.kind === "dart" && s.target.hp <= 0) {
            s.done = true;   // its blob is gone
        }
    });
    shots = shots.filter(function (s) { return !s.done; });
}

// --- Building ------------------------------------------------------------------

function towerAt(c, r) {
    return towers.find(function (t) { return t.c === c && t.r === r; });
}

function canBuild(c, r) {
    return c >= 0 && c < COLS && r >= 0 && r < ROWS && !pathSquares.has(c + "," + r) && !towerAt(c, r);
}

function build(type, c, r) {
    const cost = TOWERS[type].levels[0].cost;
    if (!canBuild(c, r) || gold < cost) {
        return false;
    }
    gold -= cost;
    const p = center(c, r);
    towers.push({ type: type, level: 0, c: c, r: r, x: p.x, y: p.y, cooldown: 0, angle: -Math.PI / 2, spent: cost });
    clunk();
    return true;
}

function upgrade(t) {
    const next = TOWERS[t.type].levels[t.level + 1];
    if (!next || gold < next.cost) {
        return;
    }
    gold -= next.cost;
    t.spent += next.cost;
    t.level++;
    clunk();
    showPanel();
}

function sell(t) {
    gold += Math.floor(t.spent * SELL_BACK);
    towers = towers.filter(function (x) { return x !== t; });
    chosen = null;
    showPanel();
}

// --- The game --------------------------------------------------------------------

function newGame() {
    setUpPath(mapSelect.value);
    towers = [];
    blobs = [];
    shots = [];
    effects = [];
    queue = [];
    gold = START_GOLD;
    lives = START_LIVES;
    wave = 0;
    phase = "build";
    placing = null;
    chosen = null;
    say("Build some towers by the path, then start the first wave.");
    makeShop();
    showPanel();
    updateButtons();
}

function say(text) {
    statusText.textContent = text;
}

function updateButtons() {
    waveButton.disabled = phase !== "build";
    waveButton.textContent = wave === 0 ? "Start" : "Next wave";
    speedButton.textContent = "Speed ×" + speed;
    Array.from(shopBox.children).forEach(function (button) {
        button.disabled = gold < TOWERS[button.dataset.type].levels[0].cost || phase === "over" || phase === "won";
        button.classList.toggle("chosen", button.dataset.type === placing);
    });
}

// The shop: a button for each tower, with its price.
function makeShop() {
    shopBox.innerHTML = "";
    Object.keys(TOWERS).forEach(function (type) {
        const tower = TOWERS[type];
        const button = document.createElement("button");
        button.type = "button";
        button.dataset.type = type;
        button.innerHTML = "<i></i><span></span><small></small>";
        button.querySelector("i").style.setProperty("--tower", tower.color);
        button.querySelector("span").textContent = tower.name;
        button.querySelector("small").textContent = tower.levels[0].cost + " gold";
        button.addEventListener("click", function () {
            startAudio();
            placing = placing === type ? null : type;
            chosen = null;
            showPanel();
            updateButtons();
            if (placing) {
                say("Tap a grass square to build a " + tower.name.toLowerCase() + " tower.");
            }
        });
        shopBox.appendChild(button);
    });
}

// The panel for the tower you tapped: upgrade, or sell.
function showPanel() {
    if (!chosen) {
        panel.hidden = true;
        return;
    }
    const tower = TOWERS[chosen.type];
    const next = tower.levels[chosen.level + 1];
    panel.hidden = false;
    panelName.textContent = tower.name + ", level " + (chosen.level + 1);
    upgradeButton.textContent = next ? "Upgrade: " + next.cost + " gold" : "Top level";
    upgradeButton.disabled = !next || gold < next.cost;
    sellButton.textContent = "Sell: +" + Math.floor(chosen.spent * SELL_BACK);
}

// --- Saving the best wave, for each map -------------------------------------------

function bestKey() {
    return "wardens-best-" + mapSelect.value;
}

function bestWave() {
    try {
        return Number(localStorage.getItem(bestKey())) || 0;
    } catch (e) {
        return 0;
    }
}

function saveBest() {
    const reached = phase === "won" ? WAVES : wave - 1;
    try {
        if (reached > bestWave()) {
            localStorage.setItem(bestKey(), String(reached));
        }
    } catch (e) {
        // No saving in this browser: the game works without it.
    }
}

// --- Sound -----------------------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

function tone(type, from, to, seconds, loudness) {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(from, now);
    osc.frequency.exponentialRampToValueAtTime(to, now + seconds);
    volume.gain.setValueAtTime(loudness, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(now);
    osc.stop(now + seconds);
}

function twang() { tone("triangle", 900, 600, 0.05, 0.04); }
function boom(loudness) { tone("sine", 140, 50, 0.25, loudness); }
function zap() { tone("sawtooth", 1800, 300, 0.12, 0.05); }
function pop() { tone("sine", 500, 900, 0.07, 0.07); }
function leak() { tone("square", 220, 110, 0.3, 0.08); }
function clunk() { tone("square", 300, 200, 0.06, 0.08); }
function cheer() {
    [523, 659, 784, 1047].forEach(function (f, k) {
        setTimeout(function () { tone("triangle", f, f, 0.2, 0.12); }, k * 110);
    });
}

// --- Drawing -------------------------------------------------------------------------

function drawField() {
    // Grass, in a soft checker; the path, sandy, with a darker edge.
    for (let r = 0; r < ROWS; r++) {
        for (let c = 0; c < COLS; c++) {
            const y = HUD + r * TILE;
            if (pathSquares.has(c + "," + r)) {
                ctx.fillStyle = "#e3c98f";
            } else {
                ctx.fillStyle = (c + r) % 2 === 0 ? "#7cc46a" : "#72bb60";
            }
            ctx.fillRect(c * TILE, y, TILE, TILE);
        }
    }
    ctx.strokeStyle = "rgba(120, 90, 40, 0.35)";
    ctx.lineWidth = TILE - 6;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";
    ctx.beginPath();
    path.forEach(function (p, k) {
        if (k === 0) {
            ctx.moveTo(p.x, p.y);
        } else {
            ctx.lineTo(p.x, p.y);
        }
    });
    ctx.stroke();
    ctx.strokeStyle = "#ecd6a2";
    ctx.lineWidth = TILE - 14;
    ctx.stroke();
}

function drawTower(t) {
    const tower = TOWERS[t.type];
    const stats = tower.levels[t.level];
    // The stone base, the colored body, and the barrel, aimed at its last target.
    ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
    ctx.beginPath();
    ctx.arc(t.x + 2, t.y + 3, 16, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#d6d3cc";
    ctx.beginPath();
    ctx.arc(t.x, t.y, 16, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = tower.color;
    ctx.beginPath();
    ctx.arc(t.x, t.y, 11, 0, Math.PI * 2);
    ctx.fill();
    if (t.type === "frost") {
        // Frost has no barrel: a crystal that points every way.
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 2;
        for (let k = 0; k < 3; k++) {
            const a = k * Math.PI / 3;
            ctx.beginPath();
            ctx.moveTo(t.x - Math.cos(a) * 8, t.y - Math.sin(a) * 8);
            ctx.lineTo(t.x + Math.cos(a) * 8, t.y + Math.sin(a) * 8);
            ctx.stroke();
        }
    } else {
        ctx.save();
        ctx.translate(t.x, t.y);
        ctx.rotate(t.angle);
        ctx.fillStyle = "#2b2b30";
        const length = t.type === "sniper" ? 20 : t.type === "cannon" ? 14 : 15;
        const width = t.type === "cannon" ? 9 : 4;
        ctx.fillRect(0, -width / 2, length, width);
        ctx.restore();
    }
    // Gold dots for the level.
    ctx.fillStyle = "#ffd23f";
    for (let k = 0; k <= t.level; k++) {
        ctx.beginPath();
        ctx.arc(t.x - 6 + k * 6, t.y + 13, 2.2, 0, Math.PI * 2);
        ctx.fill();
    }
    if (t === chosen) {
        drawRange(t.x, t.y, stats.range, "rgba(255, 255, 255, 0.18)");
    }
}

function drawRange(x, y, range, fill) {
    ctx.fillStyle = fill;
    ctx.strokeStyle = "rgba(255, 255, 255, 0.7)";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.arc(x, y, range, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
}

// A blob: a round body with two eyes looking the way it goes, and a health
// bar once it's hurt. Slowed blobs turn icy blue.
function drawBlob(b) {
    const kind = BLOBS[b.kind];
    const ahead = pointAt(b.d + 4);
    const look = Math.atan2(ahead.y - b.y, ahead.x - b.x);
    const wobble = Math.sin(b.d * 0.3) * 1.2;
    ctx.fillStyle = "rgba(0, 0, 0, 0.2)";
    ctx.beginPath();
    ctx.ellipse(b.x + 2, b.y + kind.size * 0.7, kind.size, kind.size * 0.4, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = b.slow < 1 ? "#9adcf5" : kind.color;
    ctx.beginPath();
    ctx.ellipse(b.x, b.y, kind.size + wobble, kind.size - wobble, 0, 0, Math.PI * 2);
    ctx.fill();
    if (b.armor > 0) {
        ctx.strokeStyle = "rgba(60, 40, 80, 0.6)";
        ctx.lineWidth = 3;
        ctx.stroke();
    }
    [-1, 1].forEach(function (side) {
        const ex = b.x + Math.cos(look) * kind.size * 0.4 - Math.sin(look) * side * kind.size * 0.35;
        const ey = b.y + Math.sin(look) * kind.size * 0.4 + Math.cos(look) * side * kind.size * 0.35;
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(ex, ey, kind.size * 0.25, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#1a1a1a";
        ctx.beginPath();
        ctx.arc(ex + Math.cos(look) * 1.5, ey + Math.sin(look) * 1.5, kind.size * 0.12, 0, Math.PI * 2);
        ctx.fill();
    });
    if (b.hp < b.maxHp) {
        const w = kind.size * 2;
        ctx.fillStyle = "rgba(0, 0, 0, 0.5)";
        ctx.fillRect(b.x - w / 2, b.y - kind.size - 8, w, 4);
        ctx.fillStyle = b.hp / b.maxHp > 0.4 ? "#22c55e" : "#ef4444";
        ctx.fillRect(b.x - w / 2, b.y - kind.size - 8, w * Math.max(0, b.hp) / b.maxHp, 4);
    }
}

function drawShots() {
    shots.forEach(function (s) {
        if (s.kind === "dart") {
            const a = Math.atan2(s.target.y - s.y, s.target.x - s.x);
            ctx.strokeStyle = "#1e3a8a";
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(s.x - Math.cos(a) * 6, s.y - Math.sin(a) * 6);
            ctx.lineTo(s.x, s.y);
            ctx.stroke();
        } else {
            ctx.fillStyle = "#26262b";
            ctx.beginPath();
            ctx.arc(s.x, s.y, 4, 0, Math.PI * 2);
            ctx.fill();
        }
    });
}

function drawEffects() {
    effects.forEach(function (e) {
        const t = e.time / e.length;
        ctx.globalAlpha = 1 - t;
        if (e.kind === "bang") {
            ctx.fillStyle = "#ffb347";
            ctx.beginPath();
            ctx.arc(e.x, e.y, e.radius * (0.4 + 0.6 * t), 0, Math.PI * 2);
            ctx.fill();
        } else if (e.kind === "ring") {
            ctx.strokeStyle = "#bfefff";
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.arc(e.x, e.y, e.radius * t, 0, Math.PI * 2);
            ctx.stroke();
        } else if (e.kind === "beam") {
            ctx.strokeStyle = "#e9d5ff";
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(e.x, e.y);
            ctx.lineTo(e.tx, e.ty);
            ctx.stroke();
        } else if (e.kind === "pop") {
            ctx.fillStyle = e.color;
            for (let k = 0; k < 6; k++) {
                const a = k * Math.PI / 3;
                ctx.beginPath();
                ctx.arc(e.x + Math.cos(a) * 16 * t, e.y + Math.sin(a) * 16 * t, 3, 0, Math.PI * 2);
                ctx.fill();
            }
        }
        ctx.globalAlpha = 1;
    });
}

// Where you could build: a ghost tower with its reach, green or red.
function drawGhost() {
    if (!placing || !hover) {
        return;
    }
    const p = center(hover.c, hover.r);
    const ok = canBuild(hover.c, hover.r);
    drawRange(p.x, p.y, TOWERS[placing].levels[0].range, ok ? "rgba(255, 255, 255, 0.15)" : "rgba(255, 60, 60, 0.2)");
    ctx.globalAlpha = 0.6;
    ctx.fillStyle = ok ? TOWERS[placing].color : "#ef4444";
    ctx.beginPath();
    ctx.arc(p.x, p.y, 14, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 1;
}

// The bar at the top: gold, lives and wave.
function drawHud() {
    ctx.fillStyle = "#1f2937";
    ctx.fillRect(0, 0, WIDTH, HUD);
    ctx.font = "bold 16px Arial";
    ctx.textBaseline = "middle";
    ctx.textAlign = "left";
    ctx.fillStyle = "#fcd34d";
    ctx.fillText("● " + gold, 12, HUD / 2);
    ctx.fillStyle = "#fb7185";
    ctx.fillText("♥ " + lives, 110, HUD / 2);
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "right";
    ctx.fillText("Wave " + wave + " / " + WAVES, WIDTH - 12, HUD / 2);
    ctx.textBaseline = "alphabetic";
}

function draw() {
    drawField();
    drawGhost();
    towers.forEach(drawTower);
    blobs.forEach(drawBlob);
    drawShots();
    drawEffects();
    drawHud();
    if (phase === "over" || phase === "won") {
        ctx.fillStyle = "rgba(0, 0, 0, 0.45)";
        ctx.fillRect(0, HUD, WIDTH, HEIGHT - HUD);
        ctx.fillStyle = phase === "won" ? "#fcd34d" : "#ffffff";
        ctx.font = "bold 34px Arial";
        ctx.textAlign = "center";
        ctx.fillText(phase === "won" ? "You win!" : "Game over", WIDTH / 2, HEIGHT / 2);
        ctx.font = "16px Arial";
        ctx.fillText("Best on this map: wave " + bestWave(), WIDTH / 2, HEIGHT / 2 + 30);
    }
}

// --- The loop ----------------------------------------------------------------------

let lastTime = performance.now();
let leftover = 0;

function gameLoop(now) {
    leftover += Math.min(now - lastTime, 250);
    lastTime = now;
    while (leftover >= STEP) {
        for (let k = 0; k < speed; k++) {
            update();
        }
        leftover -= STEP;
    }
    // The shop and the panel follow the gold, as it changes.
    if (phase === "wave") {
        updateButtons();
        showPanel();
    }
    draw();
    requestAnimationFrame(gameLoop);
}

// --- Tapping the field -------------------------------------------------------------

function squareAt(event) {
    const box = canvas.getBoundingClientRect();
    const x = (event.clientX - box.left) * WIDTH / box.width;
    const y = (event.clientY - box.top) * HEIGHT / box.height;
    return { c: Math.floor(x / TILE), r: Math.floor((y - HUD) / TILE) };
}

canvas.addEventListener("pointerdown", function (event) {
    startAudio();
    const sq = squareAt(event);
    const t = towerAt(sq.c, sq.r);
    if (placing) {
        if (build(placing, sq.c, sq.r)) {
            say("Built. " + (phase === "build" ? "Start the wave when you're ready." : ""));
            placing = null;
        } else if (t) {
            placing = null;
            chosen = t;
        } else {
            say(canBuild(sq.c, sq.r) ? "Not enough gold." : "You can't build there: pick a grass square.");
        }
    } else {
        chosen = t || null;
    }
    hover = null;
    showPanel();
    updateButtons();
});

canvas.addEventListener("pointermove", function (event) {
    if (event.pointerType === "mouse") {
        hover = squareAt(event);
    }
});

canvas.addEventListener("pointerleave", function () {
    hover = null;
});

upgradeButton.addEventListener("click", function () {
    if (chosen) {
        upgrade(chosen);
        updateButtons();
    }
});

sellButton.addEventListener("click", function () {
    if (chosen) {
        sell(chosen);
        updateButtons();
    }
});

waveButton.addEventListener("click", startWave);

speedButton.addEventListener("click", function () {
    speed = speed === 1 ? 2 : 1;
    updateButtons();
});

restartButton.addEventListener("click", newGame);
mapSelect.addEventListener("change", newGame);

// --- Start ---------------------------------------------------------------------------

newGame();
draw();
requestAnimationFrame(gameLoop);
