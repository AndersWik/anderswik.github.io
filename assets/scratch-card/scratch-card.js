/*
 * Scratch Card: buy a card, and scratch off the silver to see nine
 * symbols. Three of the same win the prize for that symbol.
 *
 * The silver is a <canvas> on top of the symbols. Scratching erases it:
 * drawing with globalCompositeOperation "destination-out" makes pixels
 * see-through instead of painting them.
 */

// --- Settings ------------------------------------------------------------

const START_COINS = 100;
const PRICE = 5;
const SAVE_KEY = "scratch-card";
const BRUSH = 34;          // how wide a scratch is, in canvas pixels
const DONE_AT = 0.6;       // when 60 percent of the silver is gone, show the rest

// The symbols, what three of them pay, and how often a card wins that
// prize. A card loses the rest of the time: 72 percent. On average a card
// pays back 4.60 of its 5 coins.
const PRIZES = [
    { symbol: "🍒", pays: 10, chance: 0.2 },
    { symbol: "🍋", pays: 20, chance: 0.06 },
    { symbol: "🔔", pays: 50, chance: 0.016 },
    { symbol: "💎", pays: 100, chance: 0.004 },
    { symbol: "7️⃣", pays: 500, chance: 0.0004 }
];

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const cellsBox = byId("cells");
const foil = byId("foil");
const ctx = foil.getContext("2d", { willReadFrequently: true });
const prizesList = byId("prizes");
const statusText = byId("status");
const coinsText = byId("coins");
const buyButton = byId("buy");
const revealButton = byId("reveal");

// --- State ---------------------------------------------------------------

let coins = START_COINS;
let card = [];          // the nine prizes on the card, from PRIZES
let winner = null;      // the prize that is three times on the card, or null
let state = "empty";    // "empty": no card yet, "scratching", "done"
let lastPoint = null;   // where the last scratch was, to draw a line from it
let moves = 0;          // scratches since we last checked how much is gone

// --- Saving --------------------------------------------------------------

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved) {
            coins = saved.coins;
        }
    } catch (error) {
        // Nothing saved: start with 100 coins.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ coins: coins }));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

// --- Making a card -------------------------------------------------------

function shuffle(list) {
    for (let i = list.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [list[i], list[j]] = [list[j], list[i]];
    }
    return list;
}

// Decide first if the card wins, and what. Roll a number from 0 to 1 and
// walk through the prizes: each takes its chance of the line from 0 to 1.
function pickWinner() {
    let roll = Math.random();
    for (const prize of PRIZES) {
        if (roll < prize.chance) {
            return prize;
        }
        roll -= prize.chance;
    }
    return null;
}

// Then make a card that shows it: three of the winning symbol, and the
// other places filled with other symbols, never more than two of each.
function makeCard() {
    winner = pickWinner();
    const cells = [];
    const others = [];
    PRIZES.forEach(function (prize) {
        if (prize === winner) {
            cells.push(prize, prize, prize);
        } else {
            others.push(prize, prize);   // at most two of every other symbol
        }
    });
    shuffle(others);
    while (cells.length < 9) {
        cells.push(others.pop());
    }
    return shuffle(cells);
}

// --- Drawing -------------------------------------------------------------

function showCells() {
    cellsBox.innerHTML = "";
    card.forEach(function (prize) {
        const cell = document.createElement("div");
        cell.className = "cell";
        cell.innerHTML = '<span class="symbol">' + prize.symbol + '</span><span class="amount">' + prize.pays + "</span>";
        cellsBox.appendChild(cell);
    });
}

function showPrizes() {
    PRIZES.forEach(function (prize) {
        const item = document.createElement("li");
        item.textContent = prize.symbol + " " + prize.pays;
        prizesList.appendChild(item);
    });
}

// The silver: a grey gradient, fine diagonal lines, and text on top.
function drawFoil() {
    const size = foil.width;
    ctx.globalCompositeOperation = "source-over";
    const silver = ctx.createLinearGradient(0, 0, size, size);
    silver.addColorStop(0, "#e9e9ee");
    silver.addColorStop(0.5, "#a9abb3");
    silver.addColorStop(1, "#d7d8de");
    ctx.fillStyle = silver;
    ctx.fillRect(0, 0, size, size);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.35)";
    ctx.lineWidth = 1;
    for (let i = -size; i < size; i += 6) {
        ctx.beginPath();
        ctx.moveTo(i, 0);
        ctx.lineTo(i + size, size);
        ctx.stroke();
    }
    ctx.fillStyle = "#6b6d78";
    ctx.font = "bold 22px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(state === "empty" ? "BUY A CARD" : "SCRATCH HERE", size / 2, size / 2);
    ctx.font = "40px Arial";
    ctx.fillText("★", size / 2, size / 2 - 44);
    ctx.fillText("★", size / 2, size / 2 + 46);
}

function showNumbers() {
    coinsText.textContent = coins;
    buyButton.disabled = state === "scratching";
    buyButton.textContent = coins < PRICE ? "Start over" : "Buy a card";
    revealButton.disabled = state !== "scratching";
}

// --- Scratching ----------------------------------------------------------

// The mouse or finger position, in canvas pixels. The canvas may be shown
// smaller than its 300 x 300 pixels.
function foilPoint(event) {
    const box = foil.getBoundingClientRect();
    return {
        x: (event.clientX - box.left) * (foil.width / box.width),
        y: (event.clientY - box.top) * (foil.height / box.height)
    };
}

// Erase a line from the last point to this one: with "destination-out",
// whatever we draw makes the silver see-through.
function scratch(point) {
    ctx.globalCompositeOperation = "destination-out";
    // The color doesn't matter, but it must be solid: a see-through color
    // would only erase part of the silver.
    ctx.strokeStyle = "black";
    ctx.lineWidth = BRUSH;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(lastPoint.x, lastPoint.y);
    ctx.lineTo(point.x, point.y);
    ctx.stroke();
    lastPoint = point;

    // Checking every pixel is slow, so only every 10th scratch.
    moves++;
    if (moves % 10 === 0 && scratchedPart() >= DONE_AT) {
        reveal();
    }
}

// How much of the silver is gone, from 0 to 1. getImageData gives 4
// numbers per pixel: red, green, blue and alpha (how see-through it is).
// We look at the alpha of every 8th pixel: almost see-through counts as gone.
function scratchedPart() {
    const pixels = ctx.getImageData(0, 0, foil.width, foil.height).data;
    let clear = 0;
    let total = 0;
    for (let i = 3; i < pixels.length; i += 4 * 8) {
        total++;
        if (pixels[i] < 50) {
            clear++;
        }
    }
    return clear / total;
}

foil.addEventListener("pointerdown", function (event) {
    if (state !== "scratching") {
        return;
    }
    // Keep getting the moves, even if the finger slides off the card.
    foil.setPointerCapture(event.pointerId);
    lastPoint = foilPoint(event);
    scratch(lastPoint);
});

foil.addEventListener("pointermove", function (event) {
    if (state === "scratching" && lastPoint !== null) {
        scratch(foilPoint(event));
    }
});

foil.addEventListener("pointerup", function () {
    lastPoint = null;
});

foil.addEventListener("pointercancel", function () {
    lastPoint = null;
});

// --- The game ------------------------------------------------------------

function buy() {
    if (coins < PRICE) {
        coins = START_COINS;
        save();
        statusText.textContent = "You have " + START_COINS + " new coins. Good luck!";
        showNumbers();
        return;
    }
    coins -= PRICE;
    card = makeCard();
    state = "scratching";
    moves = 0;
    showCells();
    // The silver comes back at once, without fading in: a fade would show
    // the new symbols for a moment. Reading offsetWidth makes the browser
    // notice the change before the transition is turned back on.
    foil.style.transition = "none";
    foil.classList.remove("gone");
    void foil.offsetWidth;
    foil.style.transition = "";
    drawFoil();
    statusText.textContent = "Scratch off the silver!";
    save();
    showNumbers();
}

// Take off the rest of the silver, and pay if the card wins.
function reveal() {
    if (state !== "scratching") {
        return;
    }
    state = "done";
    lastPoint = null;
    foil.classList.add("gone");
    if (winner) {
        coins += winner.pays;
        cellsBox.querySelectorAll(".cell").forEach(function (cell, i) {
            cell.classList.toggle("win", card[i] === winner);
        });
        statusText.textContent = "Three " + winner.symbol + "! You win " + winner.pays + " coins!";
    } else {
        statusText.textContent = "No three of the same. Better luck next time!" +
            (coins < PRICE ? " You are out of coins." : "");
    }
    save();
    showNumbers();
}

// --- Buttons -------------------------------------------------------------

buyButton.addEventListener("click", buy);
revealButton.addEventListener("click", reveal);

// --- Start ---------------------------------------------------------------

load();
showPrizes();
drawFoil();
showNumbers();
