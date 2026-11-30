/*
 * Nim: take sticks, as many as you like, but from one row at a time. In the
 * usual game the player who takes the last stick loses; in the other, wins.
 *
 * Nim has a famous trick: write the rows in binary and add the columns
 * without carrying, which is XOR. The player who can make that zero can
 * always win. The hard computer does exactly that.
 */

// --- Settings ------------------------------------------------------------

const COMPUTER_PAUSE = 900;  // ms the computer shows which sticks it takes

// How often the computer plays the perfect move. Otherwise it takes a
// random number from a random row.
const LEVELS = { easy: 0.2, medium: 0.6, hard: 1 };

const rowsBox = document.getElementById("rows");
const statusText = document.getElementById("status");
const takeButton = document.getElementById("take");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");
const ruleSelect = document.getElementById("rule");
const startSelect = document.getElementById("start");
const binaryBox = document.getElementById("binary");

// --- State ---------------------------------------------------------------

let rows = [];           // how many sticks are left in each row
let turn = "you";        // "you" or "them": the computer, or your friend
let starter = "them";    // who started the last game: the next one is the other
let picked = null;       // { row, count }: the sticks you have picked
let over = false;
let score = { you: 0, them: 0 };
let game = 0;            // goes up with every new game, to stop old timers

function computerPlays() {
    return modeSelect.value !== "pvp";
}

function names() {
    return computerPlays() ? { you: "You", them: "The computer" } : { you: "Player 1", them: "Player 2" };
}

function other(side) {
    return side === "you" ? "them" : "you";
}

// --- The maths -----------------------------------------------------------

// The nim-sum: the rows added in binary without carrying. That is XOR, ^
// in JavaScript: a column's bit is 1 if it has an odd number of ones.
function nimSum(list) {
    return list.reduce(function (sum, n) { return sum ^ n; }, 0);
}

// The perfect move, { row, take }, or null if every move loses against a
// perfect player.
function bestMove(list, lastLoses) {
    const big = list.filter(function (n) { return n > 1; }).length;
    if (lastLoses && big <= 1) {
        // The end of the "last loses" game: leave an odd number of single
        // sticks, so the other player has to take the last one.
        const ones = list.filter(function (n) { return n === 1; }).length;
        if (big === 1) {
            const row = list.findIndex(function (n) { return n > 1; });
            const keep = ones % 2 === 0 ? 1 : 0;
            return { row: row, take: list[row] - keep };
        }
        // Only single sticks: good if there is an even number of them.
        return ones % 2 === 0 ? { row: list.findIndex(function (n) { return n === 1; }), take: 1 } : null;
    }
    // Otherwise: make the nim-sum zero. A row whose own bits cover the
    // highest 1 of the sum can be cut down to row ^ sum, which does it.
    const sum = nimSum(list);
    if (sum === 0) {
        return null;
    }
    for (let row = 0; row < list.length; row++) {
        const target = list[row] ^ sum;
        if (target < list[row]) {
            return { row: row, take: list[row] - target };
        }
    }
    return null;
}

// A random move: any number from any row that has sticks.
function randomMove(list) {
    const rowsLeft = [];
    list.forEach(function (n, row) {
        if (n > 0) {
            rowsLeft.push(row);
        }
    });
    const row = rowsLeft[Math.floor(Math.random() * rowsLeft.length)];
    return { row: row, take: 1 + Math.floor(Math.random() * Math.min(3, list[row])) };
}

// The computer: the perfect move as often as its level says, and a random
// one otherwise, or when there is no good move.
function computerMove() {
    const best = bestMove(rows, ruleSelect.value === "misere");
    if (best && Math.random() < LEVELS[modeSelect.value]) {
        return best;
    }
    return randomMove(rows);
}

// --- The game ------------------------------------------------------------

function startRows() {
    if (startSelect.value === "random") {
        const count = 3 + Math.floor(Math.random() * 2);
        return Array.from({ length: count }, function () { return 1 + Math.floor(Math.random() * 7); });
    }
    return startSelect.value.split(",").map(Number);
}

function newGame() {
    game++;
    rows = startRows();
    picked = null;
    over = false;
    starter = other(starter);
    turn = starter;
    showScore();
    show();
    nextTurn();
}

function nextTurn() {
    const n = names()[turn];
    if (computerPlays() && turn === "them") {
        statusText.textContent = "The computer is thinking…";
        const move = computerMove();
        const thisGame = game;
        setTimeout(function () {
            if (thisGame !== game) {
                return;
            }
            picked = { row: move.row, count: move.take };
            show();
            setTimeout(function () {
                if (thisGame === game) {
                    take();
                }
            }, COMPUTER_PAUSE);
        }, 500);
        return;
    }
    statusText.textContent = (n === "You" ? "Your" : n + "'s") + " turn: pick sticks from one row.";
}

// Take the picked sticks. Then the game may be over, or it's the other
// player's turn.
function take() {
    if (!picked || over) {
        return;
    }
    const row = picked.row;
    const count = picked.count;
    // Let the taken sticks fade before they are gone from the list.
    const sticks = rowsBox.children[row].children;
    for (let k = rows[row] - count; k < rows[row]; k++) {
        sticks[k].classList.add("gone");
        sticks[k].classList.remove("picked");
    }
    rows[row] -= count;
    picked = null;
    takeButton.disabled = true;
    const n = names();
    const who = turn;
    if (rows.every(function (r) { return r === 0; })) {
        over = true;
        const lastLoses = ruleSelect.value === "misere";
        const winner = lastLoses ? other(who) : who;
        score[winner]++;
        showScore();
        statusText.textContent = (n[who] === "You" ? "You took" : n[who] + " took") + " the last stick: " +
            (n[winner] === "You" ? "you win! 🎉" : n[winner].toLowerCase() + " wins.");
        setTimeout(show, 300);
        return;
    }
    turn = other(turn);
    setTimeout(function () {
        show();
        nextTurn();
    }, 300);
}

function showScore() {
    const n = names();
    document.getElementById("score-you").textContent = score.you;
    document.getElementById("score-them").textContent = score.them;
    document.getElementById("name-you").textContent = n.you;
    document.getElementById("name-them").textContent = computerPlays() ? "Computer" : n.them;
}

// --- Showing it ------------------------------------------------------------

function yourTurn() {
    return !over && !(computerPlays() && turn === "them");
}

// The rows of sticks, as buttons. A click picks the stick and the ones after
// it in the row; a second click on a picked stick takes them.
function show() {
    rowsBox.innerHTML = "";
    rows.forEach(function (count, row) {
        const line = document.createElement("div");
        line.className = "row";
        for (let k = 0; k < count; k++) {
            const stick = document.createElement("button");
            stick.type = "button";
            stick.className = "stick";
            stick.setAttribute("aria-label", "Row " + (row + 1) + ", stick " + (k + 1));
            if (picked && picked.row === row && k >= count - picked.count) {
                stick.classList.add("picked");
            }
            stick.disabled = !yourTurn();
            stick.addEventListener("click", function () {
                clickStick(row, k);
            });
            line.appendChild(stick);
        }
        rowsBox.appendChild(line);
    });
    takeButton.disabled = !(picked && yourTurn());
    takeButton.textContent = picked && yourTurn() ? "Take " + picked.count : "Take";
    showBinary();
}

function clickStick(row, k) {
    if (!yourTurn()) {
        return;
    }
    const count = rows[row] - k;
    if (picked && picked.row === row && picked.count === count) {
        take();
        return;
    }
    picked = { row: row, count: count };
    show();
}

// The trick, shown: each row in binary, and how many ones each column has.
function showBinary() {
    binaryBox.innerHTML = "";
    const cell = function (text, className) {
        const span = document.createElement("span");
        span.textContent = text;
        if (className) {
            span.className = className;
        }
        binaryBox.appendChild(span);
    };
    cell("", "label");
    ["4", "2", "1"].forEach(function (b) { cell(b, "head"); });
    rows.forEach(function (n, row) {
        cell("Row " + (row + 1) + ": " + n, "label");
        [4, 2, 1].forEach(function (bit) { cell(n & bit ? "1" : "0"); });
    });
    cell("Ones", "label");
    [4, 2, 1].forEach(function (bit) {
        const ones = rows.filter(function (n) { return n & bit; }).length;
        cell(String(ones), ones % 2 === 0 ? "even" : "odd");
    });
}

takeButton.addEventListener("click", take);
restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", function () {
    score = { you: 0, them: 0 };
    newGame();
});
ruleSelect.addEventListener("change", newGame);
startSelect.addEventListener("change", newGame);

// --- Start -------------------------------------------------------------------

newGame();
