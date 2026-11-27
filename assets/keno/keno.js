/*
 * Keno: pick 1 to 10 of the numbers 1 to 80. The game draws 20 numbers,
 * and every number you picked that is drawn is a hit. What you win depends
 * on how many numbers you picked and how many of them were hits.
 */

// --- Settings ------------------------------------------------------------

const NUMBERS = 80;
const DRAWS = 20;
const MAX_PICKS = 10;
const START_COINS = 100;
const MAX_BET = 10;
const SAVE_KEY = "keno";
const DRAW_TIME = 120;   // ms between two drawn numbers

// The pay table: for each number of picks, what each number of hits pays
// for a bet of 1. Hits that aren't listed pay nothing. With 10 picks, even
// 0 hits pays: it is hard to miss all of them.
const PAYTABLE = {
    1: { 1: 3 },
    2: { 2: 15 },
    3: { 2: 2, 3: 46 },
    4: { 2: 1, 3: 8, 4: 120 },
    5: { 3: 3, 4: 22, 5: 600 },
    6: { 3: 1, 4: 8, 5: 100, 6: 1800 },
    7: { 3: 1, 4: 4, 5: 20, 6: 300, 7: 5000 },
    8: { 4: 2, 5: 12, 6: 100, 7: 1500, 8: 10000 },
    9: { 4: 1, 5: 6, 6: 50, 7: 350, 8: 4000, 9: 10000 },
    10: { 0: 3, 5: 3, 6: 20, 7: 140, 8: 1000, 9: 5000, 10: 10000 }
};

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const board = byId("board");
const statusText = byId("status");
const betText = byId("bet");
const betMinus = byId("bet-minus");
const betPlus = byId("bet-plus");
const coinsText = byId("coins");
const quickButton = byId("quick");
const clearButton = byId("clear");
const playButton = byId("play");
const paytable = byId("paytable");

// --- State ---------------------------------------------------------------

let coins = START_COINS;
let bet = 1;
let picks = [];       // the numbers you picked
let drawn = [];       // the numbers drawn so far
let drawing = false;
let lastHits = null;  // hits in the last game, to light up the pay table
const numberButtons = [];   // numberButtons[n] is the button for the number n

// --- Saving --------------------------------------------------------------

// Your picks are saved too, so you can come back and play the same numbers.
function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved) {
            coins = saved.coins;
            bet = saved.bet;
            picks = saved.picks;
        }
    } catch (error) {
        // Nothing saved: start with 100 coins.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ coins: coins, bet: bet, picks: picks }));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

// --- Numbers -------------------------------------------------------------

// "count" different random numbers from 1 to NUMBERS: shuffle all of them
// (the Fisher-Yates shuffle) and take the first ones.
function randomNumbers(count) {
    const all = [];
    for (let n = 1; n <= NUMBERS; n++) {
        all.push(n);
    }
    for (let i = all.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [all[i], all[j]] = [all[j], all[i]];
    }
    return all.slice(0, count);
}

function hits() {
    return picks.filter(function (n) {
        return drawn.includes(n);
    }).length;
}

// What you get for "hitCount" hits with your picks, for a bet of 1.
function pays(hitCount) {
    const row = PAYTABLE[picks.length];
    return row && row[hitCount] ? row[hitCount] : 0;
}

// --- Drawing -------------------------------------------------------------

function buildBoard() {
    for (let n = 1; n <= NUMBERS; n++) {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = n;
        button.addEventListener("click", function () {
            togglePick(n);
        });
        numberButtons[n] = button;
        board.appendChild(button);
    }
}

function showBoard() {
    for (let n = 1; n <= NUMBERS; n++) {
        const button = numberButtons[n];
        button.classList.toggle("picked", picks.includes(n));
        button.classList.toggle("drawn", drawn.includes(n));
        button.disabled = drawing;
        button.setAttribute("aria-pressed", picks.includes(n) ? "true" : "false");
    }
}

// The pay table for the number of picks you have now.
function showPaytable() {
    paytable.innerHTML = "";
    const row = PAYTABLE[picks.length];
    if (!row) {
        return;
    }
    paytable.innerHTML = "<tr><th>Hits (of " + picks.length + ")</th><th>You get</th></tr>";
    // Most hits first.
    Object.keys(row).map(Number).sort(function (a, b) { return b - a; }).forEach(function (hitCount) {
        const tr = document.createElement("tr");
        tr.classList.toggle("win", hitCount === lastHits);
        tr.innerHTML = "<td>" + hitCount + "</td><td>" + row[hitCount] * bet + "</td>";
        paytable.appendChild(tr);
    });
}

function showNumbers() {
    betText.textContent = bet;
    coinsText.textContent = coins;
    betMinus.disabled = drawing || bet <= 1;
    betPlus.disabled = drawing || bet >= Math.min(MAX_BET, Math.max(coins, 1));
    quickButton.disabled = drawing;
    clearButton.disabled = drawing || picks.length === 0;
    playButton.disabled = drawing;
    playButton.textContent = coins === 0 ? "Start over" : "Play";
    showBoard();
    showPaytable();
}

// --- Picking -------------------------------------------------------------

function togglePick(n) {
    if (drawing) {
        return;
    }
    // A new pick clears the last draw from the board.
    drawn = [];
    lastHits = null;
    if (picks.includes(n)) {
        picks = picks.filter(function (pick) { return pick !== n; });
    } else if (picks.length < MAX_PICKS) {
        picks.push(n);
    } else {
        statusText.textContent = "You can pick at most " + MAX_PICKS + " numbers.";
        return;
    }
    statusText.textContent = picks.length === 0 ? "Pick 1 to 10 numbers, and press Play." :
        picks.length + (picks.length === 1 ? " number" : " numbers") + " picked. Press Play!";
    save();
    showNumbers();
}

function quickPick() {
    drawn = [];
    lastHits = null;
    picks = randomNumbers(MAX_PICKS);
    statusText.textContent = "10 numbers picked for you. Press Play!";
    save();
    showNumbers();
}

function clearPicks() {
    drawn = [];
    lastHits = null;
    picks = [];
    statusText.textContent = "Pick 1 to 10 numbers, and press Play.";
    save();
    showNumbers();
}

// --- Playing -------------------------------------------------------------

function play() {
    if (coins === 0) {
        coins = START_COINS;
        bet = 1;
        save();
        statusText.textContent = "You have " + START_COINS + " new coins. Good luck!";
        showNumbers();
        return;
    }
    if (picks.length === 0) {
        statusText.textContent = "Pick at least one number first.";
        return;
    }
    bet = Math.min(bet, coins);
    coins -= bet;
    drawing = true;
    drawn = [];
    lastHits = null;
    showNumbers();

    // Draw the numbers one at a time, so you can follow them.
    const result = randomNumbers(DRAWS);
    const timer = setInterval(function () {
        drawn.push(result[drawn.length]);
        statusText.textContent = "Drawn " + drawn.length + " of " + DRAWS + ". Hits: " + hits();
        showBoard();
        if (drawn.length === DRAWS) {
            clearInterval(timer);
            finish();
        }
    }, DRAW_TIME);
}

function finish() {
    drawing = false;
    lastHits = hits();
    const win = pays(lastHits) * bet;
    coins += win;
    let text = "You hit " + lastHits + " of " + picks.length + ". ";
    if (win > 0) {
        text += "You get " + win + (win === 1 ? " coin!" : " coins!");
    } else {
        text += "No win this time." + (coins === 0 ? " You are out of coins." : "");
    }
    statusText.textContent = text;
    save();
    showNumbers();
}

function changeBet(change) {
    bet = Math.max(1, Math.min(MAX_BET, Math.max(coins, 1), bet + change));
    save();
    showNumbers();
}

// --- Buttons -------------------------------------------------------------

playButton.addEventListener("click", play);
quickButton.addEventListener("click", quickPick);
clearButton.addEventListener("click", clearPicks);
betMinus.addEventListener("click", function () { changeBet(-1); });
betPlus.addEventListener("click", function () { changeBet(1); });

// --- Start ---------------------------------------------------------------

load();
buildBoard();
showNumbers();
if (picks.length > 0) {
    statusText.textContent = "Your numbers from last time. Press Play!";
}
