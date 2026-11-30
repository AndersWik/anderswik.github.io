/*
 * Dice roller: roll one to six dice with 4, 6, 8, 10, 12 or 20 sides, the
 * dice of board games and role-playing games. Each kind has its own shape
 * and color, drawn as SVG.
 */

// --- Settings ------------------------------------------------------------

// Each kind of die: its outline as points in a 100 by 100 box, the lines on
// its face, and its colors.
const KINDS = {
    4: { shape: "50,8 94,88 6,88", lines: "", fill: ["#ff7a6b", "#c0392b"], ink: "#ffffff", y: 62 },
    6: { shape: "", lines: "", fill: ["#ffffff", "#e6e1d6"], ink: "#1c1c1c", y: 50 },
    8: { shape: "50,4 92,50 50,96 8,50", lines: "8,50 92,50", fill: ["#7cb3ff", "#1d4fa8"], ink: "#ffffff", y: 50 },
    10: { shape: "50,4 92,42 50,96 8,42", lines: "8,42 50,62 92,42 M50,62 50,96", fill: ["#6ee7a8", "#15803d"], ink: "#ffffff", y: 40 },
    12: { shape: "50,4 94,36 77,92 23,92 6,36", lines: "", fill: ["#c4a5ff", "#6d28d9"], ink: "#ffffff", y: 54 },
    20: { shape: "50,3 92,27 92,73 50,97 8,73 8,27", lines: "50,22 82,74 18,74 50,22 M50,3 50,22 M92,27 82,74 M92,73 82,74 M8,27 18,74 M8,73 18,74 M50,97 50,74", fill: ["#ffc46b", "#d97706"], ink: "#3b2300", y: 56 }
};
const ROLL_TIME = 700;       // ms, the same as the tumble animation in the CSS
const MAX_DICE = 6;
const HISTORY = 6;
const SAVE_KEY = "choose-dice";

// --- Elements on the page ------------------------------------------------

const diceBox = document.getElementById("dice");
const totalText = document.getElementById("total");
const typesBox = document.getElementById("types");
const countText = document.getElementById("count");
const fewerButton = document.getElementById("fewer");
const moreButton = document.getElementById("more");
const rollButton = document.getElementById("roll");
const historyList = document.getElementById("history");

// --- State ---------------------------------------------------------------

let sides = 6;
let count = 2;
let values = [];
let rolling = false;
let history = [];
let audio = null;
let idCount = 0;         // for unique gradient ids in the SVGs

// A whole number from 1 to sides, all equally likely.
function roll(n) {
    return Math.floor(Math.random() * n) + 1;
}

// --- Drawing a die ----------------------------------------------------------

// A die as SVG: its shape filled with a soft gradient, the lines of its
// edges, and its number, or for a six-sided die, its dots.
function dieSvg(n, value) {
    const kind = KINDS[n];
    const id = "g" + (idCount++);
    let body;
    if (n === 6) {
        body = '<rect x="6" y="6" width="88" height="88" rx="16" fill="url(#' + id + ')" stroke="rgba(0,0,0,0.25)" stroke-width="2"/>';
    } else {
        body = '<polygon points="' + kind.shape + '" fill="url(#' + id + ')" stroke="rgba(0,0,0,0.3)" stroke-width="2" stroke-linejoin="round"/>';
    }
    const lines = kind.lines ? '<path d="M' + kind.lines + '" fill="none" stroke="rgba(255,255,255,0.35)" stroke-width="1.5"/>' : "";
    let face = "";
    if (value !== null) {
        if (n === 6) {
            face = pips(value);
        } else {
            const size = n === 4 ? 26 : String(value).length > 1 ? 26 : 32;
            const underline = (value === 6 || value === 9) && n > 6 ? '<line x1="44" x2="56" y1="' + (kind.y + 16) + '" y2="' + (kind.y + 16) + '" stroke="' + kind.ink + '" stroke-width="2"/>' : "";
            face = '<text x="50" y="' + kind.y + '" font-size="' + size + '" fill="' + kind.ink + '">' + value + "</text>" + underline;
        }
    }
    return '<svg viewBox="0 0 100 100" aria-hidden="true"><defs><linearGradient id="' + id + '" x1="0" y1="0" x2="1" y2="1">' +
        '<stop offset="0" stop-color="' + kind.fill[0] + '"/><stop offset="1" stop-color="' + kind.fill[1] + '"/></linearGradient></defs>' +
        body + lines + face + "</svg>";
}

// The dots of a six-sided die.
function pips(value) {
    const spots = {
        1: [[50, 50]], 2: [[28, 28], [72, 72]], 3: [[28, 28], [50, 50], [72, 72]],
        4: [[28, 28], [72, 28], [28, 72], [72, 72]], 5: [[28, 28], [72, 28], [50, 50], [28, 72], [72, 72]],
        6: [[28, 26], [72, 26], [28, 50], [72, 50], [28, 74], [72, 74]]
    };
    return spots[value].map(function ([x, y]) {
        return '<circle cx="' + x + '" cy="' + y + '" r="8" fill="' + (value === 1 ? "#c0392b" : "#1c1c1c") + '"/>';
    }).join("");
}

// --- Rolling ------------------------------------------------------------------

function rollDice() {
    if (rolling) {
        return;
    }
    startAudio();
    rolling = true;
    rollButton.disabled = true;
    values = [];
    for (let k = 0; k < count; k++) {
        values.push(roll(sides));
    }
    rattle();
    // The dice tumble, showing random numbers, and land on their values.
    showDice(true);
    const flicker = setInterval(function () {
        diceBox.querySelectorAll(".die").forEach(function (die) {
            die.innerHTML = dieSvg(sides, roll(sides));
        });
    }, 90);
    setTimeout(function () {
        clearInterval(flicker);
        rolling = false;
        rollButton.disabled = false;
        showDice(false);
        const total = values.reduce(function (a, b) { return a + b; }, 0);
        const line = count + " × D" + sides + ": " + (count > 1 ? values.join(" + ") + " = " + total : total);
        history.unshift(line);
        history = history.slice(0, HISTORY);
        showTotal();
        showHistory();
    }, ROLL_TIME);
}

function showDice(tumbling) {
    diceBox.innerHTML = "";
    diceBox.classList.toggle("many", count > 3);
    const list = values.length === count ? values : new Array(count).fill(null);
    list.forEach(function (value) {
        const die = document.createElement("div");
        die.className = "die" + (tumbling ? " rolling" : "");
        die.style.setProperty("--tilt", (Math.random() * 24 - 12).toFixed(1) + "deg");
        die.setAttribute("role", "img");
        die.setAttribute("aria-label", value === null ? "A " + sides + "-sided die" : "A " + sides + "-sided die showing " + value);
        die.innerHTML = dieSvg(sides, tumbling ? roll(sides) : value);
        diceBox.appendChild(die);
    });
}

function showTotal() {
    if (values.length !== count) {
        totalText.innerHTML = "<small>Press Roll</small>";
        return;
    }
    const total = values.reduce(function (a, b) { return a + b; }, 0);
    totalText.innerHTML = count > 1 ? "Total " + total + "<small>" + values.join(" + ") + "</small>" : "You rolled " + total;
}

function showHistory() {
    historyList.innerHTML = "";
    history.forEach(function (line) {
        const li = document.createElement("li");
        li.textContent = line;
        historyList.appendChild(li);
    });
}

// --- Choosing the dice -----------------------------------------------------------

function makeTypes() {
    typesBox.innerHTML = "";
    Object.keys(KINDS).forEach(function (key) {
        const n = Number(key);
        const button = document.createElement("button");
        button.type = "button";
        button.className = n === sides ? "chosen" : "";
        button.innerHTML = dieSvg(n, null) + "D" + n;
        button.setAttribute("aria-label", n + "-sided die");
        button.addEventListener("click", function () {
            if (!rolling) {
                sides = n;
                values = [];
                choose();
            }
        });
        typesBox.appendChild(button);
    });
}

function choose() {
    makeTypes();
    countText.textContent = count;
    fewerButton.disabled = count <= 1;
    moreButton.disabled = count >= MAX_DICE;
    showDice(false);
    showTotal();
    save();
}

function changeCount(change) {
    if (rolling) {
        return;
    }
    count = Math.max(1, Math.min(MAX_DICE, count + change));
    values = [];
    choose();
}

// --- Saving the choice --------------------------------------------------------------

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved && KINDS[saved.sides] && saved.count >= 1 && saved.count <= MAX_DICE) {
            sides = saved.sides;
            count = saved.count;
        }
    } catch (e) {
        // Nothing saved: two six-sided dice.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ sides: sides, count: count }));
    } catch (e) {
        // Not saved, but the roller still works.
    }
}

// --- Sound -----------------------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// Dice clattering in the tray: a few short clicks.
function rattle() {
    if (!audio) {
        return;
    }
    for (let k = 0; k < 4 + count * 2; k++) {
        const start = audio.currentTime + k * 0.045 + Math.random() * 0.02;
        const osc = audio.createOscillator();
        const volume = audio.createGain();
        osc.type = "square";
        osc.frequency.setValueAtTime(600 + Math.random() * 900, start);
        osc.frequency.exponentialRampToValueAtTime(250, start + 0.03);
        volume.gain.setValueAtTime(0.06, start);
        volume.gain.exponentialRampToValueAtTime(0.001, start + 0.04);
        osc.connect(volume).connect(audio.destination);
        osc.start(start);
        osc.stop(start + 0.05);
    }
}

// --- Connect the page ----------------------------------------------------

rollButton.addEventListener("click", rollDice);
fewerButton.addEventListener("click", function () { changeCount(-1); });
moreButton.addEventListener("click", function () { changeCount(1); });
// Space or Enter rolls too, unless a button has the focus.
document.addEventListener("keydown", function (event) {
    if ((event.key === " " || event.key === "Enter") && event.target === document.body) {
        event.preventDefault();
        rollDice();
    }
});

// --- Start ---------------------------------------------------------------

load();
choose();
