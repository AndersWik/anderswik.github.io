/*
 * Mines: a gambling twist on Minesweeper. Bombs are hidden among 25 tiles.
 * Turn tiles over one at a time: every gem makes your win bigger, and a
 * bomb loses your bet. Cash out whenever you like.
 *
 * The win after each gem is fair: it is the chance of getting that far
 * turned around. If there is a 1 in 4 chance of finding 3 gems in a row,
 * 3 gems pay 4 times the bet. The casino keeps 3 percent of that.
 */

// --- Settings ------------------------------------------------------------

const TILES = 25;
const START_COINS = 100;
const BET_STEP = 5;
const MAX_BET = 50;
const HOUSE = 0.97;        // the casino keeps 3 percent
const SAVE_KEY = "mines";

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const grid = byId("grid");
const statusText = byId("status");
const betText = byId("bet");
const betMinus = byId("bet-minus");
const betPlus = byId("bet-plus");
const coinsText = byId("coins");
const bombsSelect = byId("bombs");
const nextText = byId("next");
const playButton = byId("play");

// --- State ---------------------------------------------------------------

let coins = START_COINS;
let bet = 10;
let bombs = [];        // the tiles with a bomb, chosen when the round starts
let opened = [];       // the tiles turned over so far
let playing = false;
let hit = null;        // the bomb that was hit, to make it flash
const tiles = [];      // the 25 buttons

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

// --- What a gem is worth -------------------------------------------------

// What the bet is multiplied by after "gems" gems, with "bombCount" bombs.
// The chance of the first tile being a gem is (gems left) / (tiles left),
// and so on for every tile after it. Multiply those chances together, and
// turn the result around: a 1 in 4 chance pays 4 times the bet.
function multiplier(gems, bombCount) {
    let chance = 1;
    for (let i = 0; i < gems; i++) {
        chance *= (TILES - bombCount - i) / (TILES - i);
    }
    return HOUSE / chance;
}

function bombCount() {
    return Number(bombsSelect.value);
}

// What you get if you cash out now.
function cashValue() {
    return Math.floor(bet * multiplier(opened.length, bombCount()));
}

// --- Drawing -------------------------------------------------------------

function buildGrid() {
    for (let i = 0; i < TILES; i++) {
        const tile = document.createElement("button");
        tile.type = "button";
        tile.className = "tile";
        tile.addEventListener("click", function () {
            openTile(i);
        });
        tiles.push(tile);
        grid.appendChild(tile);
    }
}

function showGrid() {
    const over = !playing && (opened.length > 0 || hit !== null);
    tiles.forEach(function (tile, i) {
        const isBomb = bombs.includes(i);
        const isOpen = opened.includes(i) || i === hit;
        tile.className = "tile";
        tile.textContent = "";
        tile.disabled = !playing || isOpen;
        tile.setAttribute("aria-label", "Tile " + (i + 1));
        // Turned tiles show what they are. When the round is over, so do
        // the others, faded.
        if (isOpen || over) {
            tile.classList.add("open", isBomb ? "bomb" : "gem");
            tile.classList.toggle("boom", i === hit);
            tile.classList.toggle("shown", !isOpen);
            tile.textContent = isBomb ? "💣" : "💎";
            tile.setAttribute("aria-label", isBomb ? "Bomb" : "Gem");
        }
    });
}

function showNumbers() {
    betText.textContent = bet;
    coinsText.textContent = coins;
    betMinus.disabled = playing || bet <= BET_STEP;
    betPlus.disabled = playing || bet >= Math.min(MAX_BET, Math.max(coins, BET_STEP));
    bombsSelect.disabled = playing;
    playButton.classList.toggle("cash", playing);
    if (playing) {
        playButton.textContent = "Cash out " + cashValue();
        playButton.disabled = opened.length === 0;   // nothing to cash out yet
    } else {
        playButton.textContent = coins === 0 ? "Start over" : "Start";
        playButton.disabled = false;
    }
    // What the next gem would make the bet: between rounds, the first one.
    const gems = playing ? opened.length + 1 : 1;
    nextText.textContent = gems > TILES - bombCount() ? "" :
        "Next gem: " + multiplier(gems, bombCount()).toFixed(2) + "x";
}

function show() {
    showGrid();
    showNumbers();
}

// --- The game ------------------------------------------------------------

// "count" different tiles: shuffle all 25 (the Fisher-Yates shuffle, as in
// Keno) and take the first ones.
function randomTiles(count) {
    const all = [];
    for (let i = 0; i < TILES; i++) {
        all.push(i);
    }
    for (let i = all.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [all[i], all[j]] = [all[j], all[i]];
    }
    return all.slice(0, count);
}

function start() {
    if (coins === 0) {
        coins = START_COINS;
        bet = 10;
        save();
        statusText.textContent = "You have " + START_COINS + " new coins. Good luck!";
        show();
        return;
    }
    bet = Math.min(bet, coins);
    coins -= bet;
    // The bombs are hidden now, before any tile is turned.
    bombs = randomTiles(bombCount());
    opened = [];
    hit = null;
    playing = true;
    statusText.textContent = "Turn over a tile. Find gems, avoid the bombs!";
    save();
    show();
}

function openTile(i) {
    if (!playing || opened.includes(i)) {
        return;
    }
    if (bombs.includes(i)) {
        hit = i;
        playing = false;
        statusText.textContent = "Boom! You lose " + bet + " coins." + (coins === 0 ? " You are out of coins." : "");
        save();
        show();
        return;
    }
    opened.push(i);
    // Every gem found: cash out by itself.
    if (opened.length === TILES - bombCount()) {
        statusText.textContent = "You found every gem!";
        cashOut();
        return;
    }
    statusText.textContent = opened.length + (opened.length === 1 ? " gem" : " gems") +
        ". Cash out " + cashValue() + ", or keep going?";
    show();
}

function cashOut() {
    const win = cashValue();
    coins += win;
    playing = false;
    statusText.textContent = (opened.length === TILES - bombCount() ? statusText.textContent + " " : "") +
        "You cash out " + win + " coins!";
    save();
    show();
}

function changeBet(change) {
    bet = Math.max(BET_STEP, Math.min(MAX_BET, Math.max(coins, BET_STEP), bet + change));
    save();
    showNumbers();
}

// --- Buttons -------------------------------------------------------------

playButton.addEventListener("click", function () {
    if (playing) {
        cashOut();
    } else {
        start();
    }
});
betMinus.addEventListener("click", function () { changeBet(-BET_STEP); });
betPlus.addEventListener("click", function () { changeBet(BET_STEP); });
bombsSelect.addEventListener("change", showNumbers);

// --- Start ---------------------------------------------------------------

load();
buildGrid();
show();
