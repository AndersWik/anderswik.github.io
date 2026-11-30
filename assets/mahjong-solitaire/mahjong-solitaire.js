/*
 * Mahjong Solitaire: clear a pile of mahjong tiles by taking away matching
 * pairs of free tiles. A tile is free when no tile lies on it, and it has
 * no neighbor on its left or on its right.
 *
 * Every game can be won: the tiles are dealt by taking pairs of free places
 * away from the full layout, one pair at a time, and giving each pair the
 * same tile. The order they were dealt in is a way to clear the pile.
 */

// --- Settings ------------------------------------------------------------

const TW = 34;               // a tile's face, in pixels
const TH = 44;
const DEPTH = 5;             // how much a tile above is shifted up and left
const UX = TW / 2;           // places are counted in half tiles
const UY = TH / 2;

// The layouts: rectangles of tiles on each layer, [layer, column, row,
// columns, rows], in whole tiles. A column or row of .5 is half a tile over.
const LAYOUTS = {
    pyramid: [
        [0, 0, 0, 10, 7],
        [1, 1, 1, 8, 5],
        [2, 2, 2, 6, 3],
        [3, 3, 3, 4, 1]
    ],
    fortress: [
        [0, 0, 0, 10, 1], [0, 0, 7, 10, 1], [0, 0, 1, 1, 6], [0, 9, 1, 1, 6],
        [0, 2, 2, 6, 4],
        [1, 2, 2, 6, 4], [1, 0, 0, 2, 2], [1, 8, 0, 2, 2], [1, 0, 6, 2, 2], [1, 8, 6, 2, 2],
        [2, 3, 3, 4, 2], [2, 0.5, 0.5, 1, 1], [2, 8.5, 0.5, 1, 1], [2, 0.5, 6.5, 1, 1], [2, 8.5, 6.5, 1, 1],
        [3, 4, 3.5, 2, 1]
    ]
};

// The 42 kinds of tile: 0-8 dots, 9-17 bamboo, 18-26 characters, 27-30
// the winds, 31-33 the dragons, 34-37 the flowers and 38-41 the seasons.
const WINDS = ["東", "南", "西", "北"];
const WIND_LETTERS = ["E", "S", "W", "N"];
const NUMERALS = ["一", "二", "三", "四", "五", "六", "七", "八", "九"];
const CJK = '"Noto Sans CJK SC", "Noto Serif CJK SC", "Microsoft YaHei", "PingFang SC", "Hiragino Sans", "SimSun", serif';

const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;

const leftText = document.getElementById("left");
const movesText = document.getElementById("moves");
const timeText = document.getElementById("time");
const statusText = document.getElementById("status");
const hintButton = document.getElementById("hint");
const undoButton = document.getElementById("undo");
const shuffleButton = document.getElementById("shuffle");
const restartButton = document.getElementById("restart");
const layoutSelect = document.getElementById("layout");

// --- State ---------------------------------------------------------------

let tiles = [];          // { x, y, z, type, gone }: x and y in half tiles
let picked = null;
let hinted = [];
let history = [];        // the pairs taken, for Undo
let moves = 0;
let startTime = 0;       // when the first pair was taken
let finished = false;
let originX = 0;         // where the layout starts on the canvas, to center it
let originY = 0;

// --- Matching and free tiles ------------------------------------------------

// Flowers match flowers, and seasons match seasons. Other tiles match only
// their own kind.
function group(type) {
    if (type >= 38) {
        return 38;
    }
    if (type >= 34) {
        return 34;
    }
    return type;
}

function matches(a, b) {
    return a !== b && group(a.type) === group(b.type);
}

// Is a tile free among a list of tiles? Nothing on top of it, and either
// side open. Two tiles overlap if they are less than a whole tile apart.
function isFree(t, list) {
    let left = false;
    let right = false;
    for (const o of list) {
        if (o === t) {
            continue;
        }
        const overlapY = Math.abs(o.y - t.y) < 2;
        if (o.z === t.z + 1 && Math.abs(o.x - t.x) < 2 && overlapY) {
            return false;   // something on top
        }
        if (o.z === t.z && overlapY) {
            if (o.x === t.x - 2) {
                left = true;
            }
            if (o.x === t.x + 2) {
                right = true;
            }
        }
    }
    return !left || !right;
}

function remaining() {
    return tiles.filter(function (t) { return !t.gone; });
}

function freeTiles() {
    const list = remaining();
    return list.filter(function (t) { return isFree(t, list); });
}

// A pair you could take now, or null.
function findPair() {
    const free = freeTiles();
    for (let i = 0; i < free.length; i++) {
        for (let j = i + 1; j < free.length; j++) {
            if (matches(free[i], free[j])) {
                return [free[i], free[j]];
            }
        }
    }
    return null;
}

// --- Dealing so it can be won --------------------------------------------------

// The places of a layout, in half tiles.
function places(name) {
    const list = [];
    LAYOUTS[name].forEach(function ([z, col, row, cols, rows]) {
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                list.push({ x: (col + c) * 2, y: (row + r) * 2, z: z });
            }
        }
    });
    return list;
}

// The tiles as pairs: two pairs of every kind, and the flowers and the
// seasons in pairs of two different ones.
function allPairs() {
    const pairs = [];
    for (let type = 0; type < 34; type++) {
        pairs.push([type, type], [type, type]);
    }
    pairs.push([34, 35], [36, 37], [38, 39], [40, 41]);
    return shuffle(pairs);
}

function shuffle(list) {
    for (let i = list.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [list[i], list[j]] = [list[j], list[i]];
    }
    return list;
}

// Deal pairs onto places: again and again, take two places that are free
// among the places still empty-handed, and give them a pair. If no two are
// free, start again. The order of the pairs is a way to win.
function deal(spots, pairs) {
    for (let attempt = 0; attempt < 200; attempt++) {
        const left = spots.map(function (s) { return { x: s.x, y: s.y, z: s.z }; });
        const done = [];
        let k = 0;
        let stuck = false;
        while (left.length > 0) {
            const free = left.filter(function (s) { return isFree(s, left); });
            if (free.length < 2) {
                stuck = true;
                break;
            }
            shuffle(free);
            const [a, b] = free;
            a.type = pairs[k][0];
            b.type = pairs[k][1];
            k++;
            left.splice(left.indexOf(a), 1);
            left.splice(left.indexOf(b), 1);
            done.push(a, b);
        }
        if (!stuck) {
            return done;
        }
    }
    return null;
}

// --- The game --------------------------------------------------------------------

function newGame() {
    const spots = places(layoutSelect.value);
    const dealt = deal(spots, allPairs().slice(0, spots.length / 2));
    tiles = dealt.map(function (t) { return { x: t.x, y: t.y, z: t.z, type: t.type, gone: false }; });
    // Draw the low tiles first, and each layer from the top left.
    tiles.sort(function (a, b) { return a.z - b.z || a.y - b.y || a.x - b.x; });
    // Center the layout on the canvas.
    const maxX = Math.max.apply(null, tiles.map(function (t) { return t.x; })) + 2;
    const maxY = Math.max.apply(null, tiles.map(function (t) { return t.y; })) + 2;
    originX = (WIDTH - maxX * UX) / 2 + DEPTH;
    originY = (HEIGHT - maxY * UY) / 2 + DEPTH;
    picked = null;
    hinted = [];
    history = [];
    moves = 0;
    startTime = 0;
    finished = false;
    say("Tap a free tile, then its match.");
    show();
}

function say(text) {
    statusText.textContent = text;
}

// Tap a tile: pick it, take a pair, or pick another one.
function tap(t) {
    if (finished) {
        return;
    }
    hinted = [];
    if (!isFree(t, remaining())) {
        say("That tile isn't free: it is covered, or has neighbors on both sides.");
        bump();
        show();
        return;
    }
    if (picked === t) {
        picked = null;
    } else if (picked && matches(picked, t)) {
        take(picked, t);
        return;
    } else {
        picked = t;
    }
    show();
}

function take(a, b) {
    a.gone = true;
    b.gone = true;
    history.push([a, b]);
    picked = null;
    moves++;
    if (!startTime) {
        startTime = Date.now();
    }
    click();
    if (remaining().length === 0) {
        finished = true;
        const seconds = Math.round((Date.now() - startTime) / 1000);
        const best = bestTime();
        if (!best || seconds < best) {
            saveBest(seconds);
        }
        say("Cleared in " + clock(seconds) + "! 🎉" + (best && seconds >= best ? " Your best is " + clock(best) + "." : " A new best."));
        show();
        return;
    }
    if (!findPair()) {
        say("No more pairs to take. Press Shuffle, or Undo.");
    } else {
        say(remaining().length + " tiles left.");
    }
    show();
}

function undo() {
    const last = history.pop();
    if (!last || finished) {
        return;
    }
    last[0].gone = false;
    last[1].gone = false;
    moves--;
    picked = null;
    hinted = [];
    say("Put back.");
    show();
}

function hint() {
    const pair = findPair();
    hinted = pair || [];
    picked = null;
    say(pair ? "Here's a pair." : "No pairs left: press Shuffle.");
    show();
}

// Mix the tiles that are left, dealt again so that they can still be won.
function reshuffle() {
    const left = remaining();
    if (left.length === 0) {
        return;
    }
    // The tiles left, as pairs of matching kinds.
    const byGroup = {};
    left.forEach(function (t) {
        (byGroup[group(t.type)] = byGroup[group(t.type)] || []).push(t.type);
    });
    const pairs = [];
    Object.values(byGroup).forEach(function (types) {
        for (let i = 0; i + 1 < types.length; i += 2) {
            pairs.push([types[i], types[i + 1]]);
        }
    });
    const dealt = deal(left, shuffle(pairs));
    if (!dealt) {
        say("These tiles can't be shuffled into a pile that can be cleared. Try Undo.");
        return;
    }
    dealt.forEach(function (d) {
        tiles.find(function (t) { return !t.gone && t.x === d.x && t.y === d.y && t.z === d.z; }).type = d.type;
    });
    picked = null;
    hinted = [];
    moves++;
    say("Shuffled.");
    show();
}

// --- The best time, for each layout ----------------------------------------------

function clock(seconds) {
    return Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
}

function bestKey() {
    return "mahjong-solitaire-best-" + layoutSelect.value;
}

function bestTime() {
    try {
        return Number(localStorage.getItem(bestKey())) || 0;
    } catch (e) {
        return 0;
    }
}

function saveBest(seconds) {
    try {
        localStorage.setItem(bestKey(), String(seconds));
    } catch (e) {
        // No saving in this browser: the game works without it.
    }
}

// --- Sound -----------------------------------------------------------------------

let audio = null;

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

function tone(from, to, seconds, loudness) {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(from, now);
    osc.frequency.exponentialRampToValueAtTime(to, now + seconds);
    volume.gain.setValueAtTime(loudness, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(now);
    osc.stop(now + seconds);
}

function click() {
    tone(1400, 900, 0.07, 0.15);
}

function bump() {
    tone(200, 150, 0.1, 0.1);
}

// --- Drawing the tiles ---------------------------------------------------------------

// Where a tile's face is on the canvas: higher layers sit up and to the left.
function faceAt(t) {
    return { x: originX + t.x * UX - t.z * DEPTH, y: originY + t.y * UY - t.z * DEPTH };
}

// Where n dots or sticks go on a face, in a box from 0 to 1.
function spots(n) {
    const grids = {
        1: [[0.5, 0.5]],
        2: [[0.5, 0.28], [0.5, 0.72]],
        3: [[0.25, 0.22], [0.5, 0.5], [0.75, 0.78]],
        4: [[0.3, 0.3], [0.7, 0.3], [0.3, 0.7], [0.7, 0.7]],
        5: [[0.28, 0.25], [0.72, 0.25], [0.5, 0.5], [0.28, 0.75], [0.72, 0.75]],
        6: [[0.3, 0.22], [0.7, 0.22], [0.3, 0.5], [0.7, 0.5], [0.3, 0.78], [0.7, 0.78]],
        7: [[0.22, 0.16], [0.5, 0.26], [0.78, 0.36], [0.3, 0.62], [0.7, 0.62], [0.3, 0.84], [0.7, 0.84]],
        8: [[0.3, 0.14], [0.7, 0.14], [0.3, 0.38], [0.7, 0.38], [0.3, 0.62], [0.7, 0.62], [0.3, 0.86], [0.7, 0.86]],
        9: [[0.22, 0.2], [0.5, 0.2], [0.78, 0.2], [0.22, 0.5], [0.5, 0.5], [0.78, 0.5], [0.22, 0.8], [0.5, 0.8], [0.78, 0.8]]
    };
    return grids[n];
}

function drawFace(type, x, y) {
    const w = TW;
    const h = TH;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    if (type < 9) {
        // Dots: circles in blue, green and red, with a ring.
        const n = type + 1;
        const colors = ["#1d4ed8", "#15803d", "#b91c1c"];
        const r = n === 1 ? 9 : n <= 4 ? 5.2 : 4.2;
        spots(n).forEach(function ([sx, sy], k) {
            ctx.fillStyle = colors[(k + n) % 3];
            ctx.beginPath();
            ctx.arc(x + 3 + sx * (w - 6), y + 3 + sy * (h - 6), r, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = "#fffaf0";
            ctx.beginPath();
            ctx.arc(x + 3 + sx * (w - 6), y + 3 + sy * (h - 6), r * 0.4, 0, Math.PI * 2);
            ctx.fill();
        });
    } else if (type < 18) {
        // Bamboo: green sticks with a joint in the middle; the 1 is one big red-green stick.
        const n = type - 8;
        const stick = function (cx, cy, len, color) {
            ctx.fillStyle = color;
            ctx.beginPath();
            ctx.roundRect(cx - 2.2, cy - len / 2, 4.4, len, 2);
            ctx.fill();
            ctx.fillStyle = "rgba(255, 255, 255, 0.6)";
            ctx.fillRect(cx - 2.2, cy - 0.6, 4.4, 1.2);
        };
        if (n === 1) {
            stick(x + w / 2, y + h / 2, h - 12, "#b91c1c");
            ctx.fillStyle = "#15803d";
            ctx.beginPath();
            ctx.arc(x + w / 2, y + 10, 4, 0, Math.PI * 2);
            ctx.fill();
        } else {
            const len = n <= 4 ? 13 : n <= 6 ? 11 : 9;
            spots(n).forEach(function ([sx, sy], k) {
                stick(x + 3 + sx * (w - 6), y + 3 + sy * (h - 6), len, k % 4 === 3 ? "#b91c1c" : "#15803d");
            });
        }
    } else if (type < 27) {
        // Characters: the number in Chinese, and 萬 in red under it.
        ctx.fillStyle = "#1e3a8a";
        ctx.font = "bold 13px " + CJK;
        ctx.fillText(NUMERALS[type - 18], x + w / 2, y + 13);
        ctx.fillStyle = "#b91c1c";
        ctx.font = "bold 15px " + CJK;
        ctx.fillText("萬", x + w / 2, y + 30);
        corner(String(type - 17), x, y);
    } else if (type < 31) {
        ctx.fillStyle = "#1f2937";
        ctx.font = "bold 22px " + CJK;
        ctx.fillText(WINDS[type - 27], x + w / 2, y + h / 2 + 2);
        corner(WIND_LETTERS[type - 27], x, y);
    } else if (type === 31) {
        ctx.fillStyle = "#b91c1c";
        ctx.font = "bold 22px " + CJK;
        ctx.fillText("中", x + w / 2, y + h / 2 + 2);
    } else if (type === 32) {
        ctx.fillStyle = "#15803d";
        ctx.font = "bold 20px " + CJK;
        ctx.fillText("發", x + w / 2, y + h / 2 + 2);
    } else if (type === 33) {
        // The white dragon: an empty blue frame.
        ctx.strokeStyle = "#1d4ed8";
        ctx.lineWidth = 2;
        ctx.strokeRect(x + 7, y + 8, w - 14, h - 16);
    } else if (type < 38) {
        // Flowers: five petals, in a color for each.
        const color = ["#db2777", "#ea580c", "#7c3aed", "#0891b2"][type - 34];
        for (let k = 0; k < 5; k++) {
            const a = k * Math.PI * 2 / 5;
            ctx.fillStyle = color;
            ctx.beginPath();
            ctx.ellipse(x + w / 2 + Math.cos(a) * 6, y + h / 2 + Math.sin(a) * 6, 5, 3.2, a, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.fillStyle = "#facc15";
        ctx.beginPath();
        ctx.arc(x + w / 2, y + h / 2, 3, 0, Math.PI * 2);
        ctx.fill();
        corner(String(type - 33), x, y);
    } else {
        // Seasons: a sun with rays, in a color for each.
        const color = ["#65a30d", "#f59e0b", "#c2410c", "#0ea5e9"][type - 38];
        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(x + w / 2, y + h / 2, 6, 0, Math.PI * 2);
        ctx.fill();
        for (let k = 0; k < 8; k++) {
            const a = k * Math.PI / 4;
            ctx.beginPath();
            ctx.moveTo(x + w / 2 + Math.cos(a) * 9, y + h / 2 + Math.sin(a) * 9);
            ctx.lineTo(x + w / 2 + Math.cos(a) * 13, y + h / 2 + Math.sin(a) * 13);
            ctx.stroke();
        }
        corner(String(type - 37), x, y);
    }
    ctx.textBaseline = "alphabetic";
}

// A small letter or number in the top corner, readable without Chinese.
function corner(text, x, y) {
    ctx.fillStyle = "#6b7280";
    ctx.font = "bold 8px Arial";
    ctx.textAlign = "left";
    ctx.fillText(text, x + 3, y + 6);
    ctx.textAlign = "center";
}

// A tile: its thick side, its ivory face, and a gold or green edge when
// picked or hinted. Tiles that aren't free are a little darker.
function drawTile(t, free) {
    const f = faceAt(t);
    ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
    ctx.beginPath();
    ctx.roundRect(f.x + DEPTH + 2, f.y + DEPTH + 2, TW, TH, 5);
    ctx.fill();
    ctx.fillStyle = "#c8a86b";
    ctx.beginPath();
    ctx.roundRect(f.x + DEPTH, f.y + DEPTH, TW, TH, 5);
    ctx.fill();
    const face = ctx.createLinearGradient(f.x, f.y, f.x + TW, f.y + TH);
    face.addColorStop(0, "#fffdf6");
    face.addColorStop(1, "#ece3cc");
    ctx.fillStyle = face;
    ctx.beginPath();
    ctx.roundRect(f.x, f.y, TW, TH, 5);
    ctx.fill();
    ctx.strokeStyle = "rgba(0, 0, 0, 0.25)";
    ctx.lineWidth = 1;
    ctx.stroke();
    drawFace(t.type, f.x, f.y);
    if (!free) {
        ctx.fillStyle = "rgba(60, 40, 10, 0.18)";
        ctx.beginPath();
        ctx.roundRect(f.x, f.y, TW, TH, 5);
        ctx.fill();
    }
    const edge = t === picked ? "#f59e0b" : hinted.includes(t) ? "#22c55e" : null;
    if (edge) {
        ctx.strokeStyle = edge;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.roundRect(f.x - 1, f.y - 1, TW + 2, TH + 2, 6);
        ctx.stroke();
    }
}

function draw() {
    const felt = ctx.createRadialGradient(WIDTH / 2, HEIGHT / 2, 40, WIDTH / 2, HEIGHT / 2, WIDTH);
    felt.addColorStop(0, "#2f6f5a");
    felt.addColorStop(1, "#173d32");
    ctx.fillStyle = felt;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    const list = remaining();
    list.forEach(function (t) {
        drawTile(t, isFree(t, list));
    });
}

function show() {
    draw();
    const left = remaining().length;
    leftText.textContent = left + " tiles";
    movesText.textContent = moves + (moves === 1 ? " move" : " moves");
    undoButton.disabled = history.length === 0 || finished;
    hintButton.disabled = finished;
    shuffleButton.disabled = finished;
    shuffleButton.classList.toggle("needed", !finished && left > 0 && !findPair());
    tick();
}

function tick() {
    const seconds = startTime && !finished ? Math.round((Date.now() - startTime) / 1000) : 0;
    const best = bestTime();
    timeText.textContent = (startTime && !finished ? clock(seconds) : "0:00") + (best ? " (best " + clock(best) + ")" : "");
}

setInterval(function () {
    if (startTime && !finished) {
        tick();
    }
}, 1000);

// --- Taps -----------------------------------------------------------------------------

// The tile under a point: the top one, so check from the last drawn.
canvas.addEventListener("click", function (event) {
    startAudio();
    const box = canvas.getBoundingClientRect();
    const x = (event.clientX - box.left) * WIDTH / box.width;
    const y = (event.clientY - box.top) * HEIGHT / box.height;
    const list = remaining();
    for (let i = list.length - 1; i >= 0; i--) {
        const f = faceAt(list[i]);
        if (x >= f.x && x < f.x + TW && y >= f.y && y < f.y + TH) {
            tap(list[i]);
            return;
        }
    }
});

hintButton.addEventListener("click", hint);
undoButton.addEventListener("click", undo);
shuffleButton.addEventListener("click", reshuffle);
restartButton.addEventListener("click", newGame);
layoutSelect.addEventListener("change", newGame);

// --- Start ------------------------------------------------------------------------------

newGame();
