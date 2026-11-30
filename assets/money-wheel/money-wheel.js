/*
 * Money Wheel: a big wheel with 54 places, like the prize wheels in a
 * casino. Put your chip on a symbol and spin. If the wheel stops with your
 * symbol under the pointer, you win: a 1 pays as much as you bet, a 2 twice
 * as much, and so on. The Joker and the Star pay 40 times your bet.
 */

// --- Settings ------------------------------------------------------------

const START_COINS = 100;
const BET_STEP = 5;
const MAX_BET = 50;
const SAVE_KEY = "money-wheel";
const SPIN_TIME = 5500;   // ms

// Every symbol on the wheel: what it pays, how many places it has, and its
// colors. "start" is where its first place goes, as a part of a whole turn,
// so the symbols are mixed nicely round the wheel.
const SYMBOLS = [
    { id: "1", label: "1", pays: 1, count: 24, start: 0.5, color: "#e8b830", text: "#3a2a00" },
    { id: "2", label: "2", pays: 2, count: 15, start: 0.2, color: "#3d7bd9", text: "#ffffff" },
    { id: "5", label: "5", pays: 5, count: 7, start: 0.4, color: "#8e4fd0", text: "#ffffff" },
    { id: "10", label: "10", pays: 10, count: 4, start: 0.7, color: "#2a9d62", text: "#ffffff" },
    { id: "20", label: "20", pays: 20, count: 2, start: 0.1, color: "#d23c3c", text: "#ffffff" },
    { id: "joker", label: "JOKER", pays: 40, count: 1, start: 0.25, color: "#1d1d1d", text: "#f6d77a" },
    { id: "star", label: "★", pays: 40, count: 1, start: 0.75, color: "#f6d77a", text: "#1d1d1d" }
];

// --- The wheel as a list -------------------------------------------------

// The 54 places, in order round the wheel. Each symbol's places are
// spread evenly: its k-th place belongs (k + start) / count of the way
// round. Sorting all places by that puts them in order, mixed.
function buildWheel() {
    const places = [];
    SYMBOLS.forEach(function (symbol) {
        for (let k = 0; k < symbol.count; k++) {
            places.push({ symbol: symbol, at: (k + symbol.start) / symbol.count });
        }
    });
    places.sort(function (a, b) {
        return a.at - b.at;
    });
    return places.map(function (place) {
        return place.symbol;
    });
}

const WHEEL = buildWheel();
const SLICE = Math.PI * 2 / WHEEL.length;

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const canvas = byId("wheel");
const ctx = canvas.getContext("2d");
const spotsBox = byId("spots");
const statusText = byId("status");
const betText = byId("bet");
const betMinus = byId("bet-minus");
const betPlus = byId("bet-plus");
const coinsText = byId("coins");
const spinButton = byId("spin");

const CENTER = canvas.width / 2;
const RADIUS = CENTER - 4;

// The rings of the wheel, as parts of RADIUS, from the outside in.
const RIM = 0.9;         // the wooden rim with its lights is outside this
const PEGS = 0.86;       // the pegs between the places
const LABELS = 0.7;      // the middle of the labels
const HUB = 0.32;        // the gold hub in the middle

// --- State ---------------------------------------------------------------

let coins = START_COINS;
let bet = 10;
let choice = null;     // the id of the symbol your chip is on
let spinning = false;
let wheelAngle = 0;    // how far the wheel is turned
let lights = 0;        // which lights on the rim are on: they chase while spinning

// --- Saving --------------------------------------------------------------

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved) {
            coins = saved.coins;
            bet = saved.bet;
        }
    } catch (error) {
        // Nothing saved: start with 100 coins.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ coins: coins, bet: bet }));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

// --- Drawing the wheel ---------------------------------------------------

// A point at an angle and a distance from the center (a part of RADIUS).
function pointAt(angle, distance) {
    return {
        x: CENTER + Math.cos(angle) * RADIUS * distance,
        y: CENTER + Math.sin(angle) * RADIUS * distance
    };
}

function circle(x, y, radius, fill) {
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fillStyle = fill;
    ctx.fill();
}

function drawWheel() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // The wooden rim.
    const wood = ctx.createRadialGradient(CENTER, CENTER, RADIUS * 0.85, CENTER, CENTER, RADIUS);
    wood.addColorStop(0, "#4a2a12");
    wood.addColorStop(0.5, "#9a6434");
    wood.addColorStop(1, "#4a2a12");
    circle(CENTER, CENTER, RADIUS, wood);

    // The places: a slice each, in its symbol's color, with a white line
    // between them.
    WHEEL.forEach(function (symbol, index) {
        const start = wheelAngle + index * SLICE;
        ctx.beginPath();
        ctx.moveTo(CENTER, CENTER);
        ctx.arc(CENTER, CENTER, RADIUS * RIM, start, start + SLICE);
        ctx.closePath();
        ctx.fillStyle = symbol.color;
        ctx.fill();
        ctx.strokeStyle = "rgba(255, 255, 255, 0.85)";
        ctx.lineWidth = 1.5;
        ctx.stroke();

        // The label reads along the slice, from the middle out.
        ctx.save();
        ctx.translate(CENTER, CENTER);
        ctx.rotate(start + SLICE / 2);
        ctx.fillStyle = symbol.text;
        ctx.font = "bold " + (symbol.label.length > 2 ? 12 : 17) + "px Arial";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(symbol.label, RADIUS * LABELS, 0);
        ctx.restore();
    });

    // A shine over the top half, as if a lamp shines on the wheel.
    const shine = ctx.createLinearGradient(0, CENTER - RADIUS, 0, CENTER + RADIUS);
    shine.addColorStop(0, "rgba(255, 255, 255, 0.25)");
    shine.addColorStop(0.5, "rgba(255, 255, 255, 0)");
    shine.addColorStop(1, "rgba(0, 0, 0, 0.15)");
    circle(CENTER, CENTER, RADIUS * RIM, shine);

    // A gold peg between every two places.
    WHEEL.forEach(function (symbol, index) {
        const peg = pointAt(wheelAngle + index * SLICE, PEGS);
        circle(peg.x, peg.y, 3, "#f6d77a");
    });

    // Lights round the rim. While the wheel spins, every third one is on,
    // and they chase round.
    for (let i = 0; i < 36; i++) {
        const light = pointAt(i * Math.PI * 2 / 36, 0.95);
        const on = !spinning || (i + lights) % 3 === 0;
        circle(light.x, light.y, 4, on ? "#fff3c0" : "#7a5a2a");
    }

    // The hub in the middle.
    const hub = ctx.createRadialGradient(CENTER - 15, CENTER - 15, 4, CENTER, CENTER, RADIUS * HUB);
    hub.addColorStop(0, "#fff3c0");
    hub.addColorStop(0.6, "#e8b455");
    hub.addColorStop(1, "#9a6a1c");
    circle(CENTER, CENTER, RADIUS * HUB, hub);
    ctx.fillStyle = "#6b4423";
    ctx.font = "bold 40px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("$", CENTER, CENTER + 2);

    drawPointer();
}

// The pointer at the top is a leather flap. When a peg goes past, it
// pushes the flap aside, and the flap falls back.
function drawPointer() {
    // Where the pointer is between two pegs, from 0 (just passed one) to 1.
    const between = (((-Math.PI / 2 - wheelAngle) % SLICE) + SLICE) % SLICE / SLICE;
    const push = spinning ? Math.max(0, 1 - between / 0.35) * 0.4 : 0;
    ctx.save();
    ctx.translate(CENTER, 6);
    ctx.rotate(push);
    ctx.beginPath();
    ctx.moveTo(-12, 0);
    ctx.lineTo(12, 0);
    ctx.lineTo(0, 40);
    ctx.closePath();
    ctx.fillStyle = "#b3202a";
    ctx.fill();
    ctx.strokeStyle = "#f6d77a";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();
    circle(CENTER, 6, 6, "#f6d77a");
}

// --- The symbols to bet on -----------------------------------------------

function buildSpots() {
    SYMBOLS.forEach(function (symbol) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "spot";
        button.dataset.id = symbol.id;
        button.style.backgroundColor = symbol.color;
        button.style.color = symbol.text;
        button.innerHTML = (symbol.id === "joker" ? "J" : symbol.label) +
            "<small>pays " + symbol.pays + "</small>";
        button.setAttribute("aria-label", (symbol.id === "joker" ? "Joker" : symbol.id === "star" ? "Star" : symbol.label) +
            ", pays " + symbol.pays + " to 1");
        button.addEventListener("click", function () {
            choose(symbol.id);
        });
        spotsBox.appendChild(button);
    });
}

// The chip, with the bet on it, on the symbol you chose.
function showChip() {
    spotsBox.querySelectorAll(".spot").forEach(function (button) {
        let chip = button.querySelector(".chip");
        if (button.dataset.id === choice) {
            if (!chip) {
                chip = document.createElement("span");
                chip.className = "chip";
                button.appendChild(chip);
            }
            chip.textContent = bet;
        } else if (chip) {
            chip.remove();
        }
    });
}

function showNumbers() {
    betText.textContent = bet;
    coinsText.textContent = coins;
    betMinus.disabled = spinning || bet <= BET_STEP;
    betPlus.disabled = spinning || bet >= Math.min(MAX_BET, Math.max(coins, BET_STEP));
    spinButton.disabled = spinning;
    spinButton.textContent = coins === 0 ? "Start over" : "Spin";
    spotsBox.querySelectorAll(".spot").forEach(function (button) {
        button.disabled = spinning;
    });
    showChip();
}

// --- Spinning ------------------------------------------------------------

// Starts fast and slows down to a stop: 0 at the start, 1 at the end.
function easeOut(t) {
    return 1 - Math.pow(1 - t, 4);
}

function spin() {
    if (coins === 0) {
        coins = START_COINS;
        bet = 10;
        save();
        statusText.textContent = "You have " + START_COINS + " new coins. Good luck!";
        showNumbers();
        return;
    }
    if (choice === null) {
        statusText.textContent = "Click a symbol first, to put your chip on it.";
        return;
    }
    bet = Math.min(bet, coins);
    coins -= bet;
    spinning = true;
    statusText.textContent = "Round and round it goes...";
    spotsBox.querySelectorAll(".spot").forEach(function (button) {
        button.classList.remove("winner");
    });
    showNumbers();

    // Pick the place first, then turn the wheel so it stops under the
    // pointer at the top (-90 degrees), somewhere inside the place, after
    // four whole turns.
    const index = Math.floor(Math.random() * WHEEL.length);
    const inside = 0.15 + Math.random() * 0.7;
    const startAngle = wheelAngle;
    let target = -Math.PI / 2 - (index + inside) * SLICE;
    while (target < startAngle) {
        target += Math.PI * 2;
    }
    target += Math.PI * 2 * 4;

    let startTime = null;
    function animate(now) {
        if (startTime === null) {
            startTime = now;
        }
        const t = Math.min(1, (now - startTime) / SPIN_TIME);
        wheelAngle = startAngle + (target - startAngle) * easeOut(t);
        lights = Math.floor(now / 120);
        drawWheel();
        if (t < 1) {
            requestAnimationFrame(animate);
        } else {
            finish(WHEEL[index]);
        }
    }
    requestAnimationFrame(animate);
}

function finish(symbol) {
    spinning = false;
    drawWheel();
    spotsBox.querySelector('.spot[data-id="' + symbol.id + '"]').classList.add("winner");
    const name = symbol.id === "joker" ? "the Joker" : symbol.id === "star" ? "the Star" : "a " + symbol.label;
    let text = "It stopped on " + name + ". ";
    if (symbol.id === choice) {
        const win = bet * symbol.pays;
        coins += bet + win;   // the bet back, and the win
        text += "You win " + win + " coins!";
    } else {
        text += "You lose." + (coins === 0 ? " You are out of coins." : "");
    }
    statusText.textContent = text;
    save();
    showNumbers();
}

function choose(id) {
    if (spinning) {
        return;
    }
    choice = id;
    showChip();
    statusText.textContent = "Press Spin!";
}

function changeBet(change) {
    bet = Math.max(BET_STEP, Math.min(MAX_BET, Math.max(coins, BET_STEP), bet + change));
    save();
    showNumbers();
}

// --- Buttons -------------------------------------------------------------

spinButton.addEventListener("click", spin);
betMinus.addEventListener("click", function () { changeBet(-BET_STEP); });
betPlus.addEventListener("click", function () { changeBet(BET_STEP); });

// --- Start ---------------------------------------------------------------

load();
buildSpots();
showNumbers();
drawWheel();
