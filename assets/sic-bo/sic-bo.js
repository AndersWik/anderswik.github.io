/*
 * Sic Bo: an old Chinese dice game. Three dice are shaken under a glass
 * dome, and you bet on what they will show: small or big, a total, three of
 * the same, or a number.
 */

// --- Settings ------------------------------------------------------------

const START_COINS = 100;
const BET_STEP = 5;
const MAX_BET = 50;
const SAVE_KEY = "sic-bo";
const ROLL_TIME = 1200;   // ms the dome is shaken

// Where the pips are on each face, in a 3 x 3 grid numbered 1 to 9:
//   1 2 3
//   4 5 6
//   7 8 9
const PIPS = {
    1: [5],
    2: [1, 9],
    3: [1, 5, 9],
    4: [1, 3, 7, 9],
    5: [1, 3, 5, 7, 9],
    6: [1, 3, 4, 6, 7, 9]
};

// What a bet on a total pays: the rarer the total, the more.
const TOTAL_PAYS = { 4: 60, 5: 30, 6: 17, 7: 12, 8: 8, 9: 6, 10: 6, 11: 6, 12: 6, 13: 8, 14: 12, 15: 17, 16: 30, 17: 60 };

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const shaker = byId("shaker");
const dieBoxes = shaker.querySelectorAll(".die");
const board = byId("board");
const statusText = byId("status");
const betText = byId("bet");
const betMinus = byId("bet-minus");
const betPlus = byId("bet-plus");
const coinsText = byId("coins");
const rollButton = byId("roll");

// --- State ---------------------------------------------------------------

let coins = START_COINS;
let bet = 10;
let choice = null;      // the bet your chip is on, from BETS below
let rolling = false;
let dice = [1, 2, 3];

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

// --- The dice ------------------------------------------------------------

function rollDie() {
    return 1 + Math.floor(Math.random() * 6);
}

function sum(list) {
    return list[0] + list[1] + list[2];
}

function isTriple(list) {
    return list[0] === list[1] && list[1] === list[2];
}

// Show a number on a die: one pip for each place in PIPS, put in its row
// and column of the grid.
function showDie(box, value) {
    box.innerHTML = "";
    box.classList.toggle("red", value === 1 || value === 4);
    box.setAttribute("role", "img");
    box.setAttribute("aria-label", "A die showing " + value);
    PIPS[value].forEach(function (place) {
        const pip = document.createElement("span");
        pip.className = "pip";
        pip.style.gridRow = Math.ceil(place / 3);
        pip.style.gridColumn = (place - 1) % 3 + 1;
        box.appendChild(pip);
    });
}

function showDice() {
    dieBoxes.forEach(function (box, i) {
        showDie(box, dice[i]);
    });
}

// --- The bets ------------------------------------------------------------

// Every bet on the table. "wins" gets the three dice and returns how many
// times the bet it pays: 0 if it loses.
const BETS = [];

function addBet(label, small, className, wins) {
    BETS.push({ label: label, small: small, className: className, wins: wins });
}

function buildBets() {
    addBet("Small", "4 to 10, pays 1", "wide", function (d) {
        return sum(d) <= 10 && !isTriple(d) ? 1 : 0;
    });
    addBet("Any triple", "pays 30", "wide", function (d) {
        return isTriple(d) ? 30 : 0;
    });
    addBet("Big", "11 to 17, pays 1", "wide", function (d) {
        return sum(d) >= 11 && !isTriple(d) ? 1 : 0;
    });
    for (let total = 4; total <= 17; total++) {
        addBet(String(total), "pays " + TOTAL_PAYS[total], "", function (d) {
            return sum(d) === total ? TOTAL_PAYS[total] : 0;
        });
    }
    // A number pays once for every die that shows it.
    for (let number = 1; number <= 6; number++) {
        addBet(number, "", "number-bet", function (d) {
            return d.filter(function (value) { return value === number; }).length;
        });
    }
}

function buildBoard() {
    BETS.forEach(function (oneBet) {
        const button = document.createElement("button");
        button.type = "button";
        if (oneBet.className) {
            button.className = oneBet.className;
        }
        if (typeof oneBet.label === "number") {
            // A number bet shows a small die.
            const die = document.createElement("div");
            die.className = "die";
            showDie(die, oneBet.label);
            button.appendChild(die);
            button.setAttribute("aria-label", "Number " + oneBet.label);
        } else {
            button.innerHTML = oneBet.label + (oneBet.small ? "<small>" + oneBet.small + "</small>" : "");
        }
        button.addEventListener("click", function () {
            choose(oneBet);
        });
        oneBet.button = button;
        board.appendChild(button);
    });
}

function betName(oneBet) {
    if (typeof oneBet.label === "number") {
        return "the number " + oneBet.label;
    }
    return /^\d+$/.test(oneBet.label) ? "a total of " + oneBet.label : oneBet.label;
}

// The chip, with the bet on it, on the box you chose.
function showChip() {
    board.querySelectorAll(".chip").forEach(function (chip) {
        chip.remove();
    });
    if (choice) {
        const chip = document.createElement("span");
        chip.className = "chip";
        chip.textContent = bet;
        choice.button.appendChild(chip);
    }
}

function showNumbers() {
    betText.textContent = bet;
    coinsText.textContent = coins;
    betMinus.disabled = rolling || bet <= BET_STEP;
    betPlus.disabled = rolling || bet >= Math.min(MAX_BET, Math.max(coins, BET_STEP));
    rollButton.disabled = rolling;
    rollButton.textContent = coins === 0 ? "Start over" : "Roll";
    BETS.forEach(function (oneBet) {
        oneBet.button.disabled = rolling;
    });
    showChip();
}

// --- The game ------------------------------------------------------------

function roll() {
    if (coins === 0) {
        coins = START_COINS;
        bet = 10;
        save();
        statusText.textContent = "You have " + START_COINS + " new coins. Good luck!";
        showNumbers();
        return;
    }
    if (choice === null) {
        statusText.textContent = "Click a box on the table first, to put your chip on it.";
        return;
    }
    bet = Math.min(bet, coins);
    coins -= bet;
    rolling = true;
    statusText.textContent = "Shaking...";
    BETS.forEach(function (oneBet) {
        oneBet.button.classList.remove("winner");
    });
    showNumbers();

    // Shake the dome: the dice show new faces every 80 ms, then stop.
    shaker.classList.add("rolling");
    const shaking = setInterval(function () {
        dice = [rollDie(), rollDie(), rollDie()];
        showDice();
    }, 80);
    setTimeout(function () {
        clearInterval(shaking);
        shaker.classList.remove("rolling");
        dice = [rollDie(), rollDie(), rollDie()];
        showDice();
        finish();
    }, ROLL_TIME);
}

function finish() {
    rolling = false;
    // Light up every box that this roll wins, so you can see what it means.
    BETS.forEach(function (oneBet) {
        oneBet.button.classList.toggle("winner", oneBet.wins(dice) > 0);
    });

    let text = dice.join(" + ") + " = " + sum(dice) + (isTriple(dice) ? ", a triple!" : ".") + " ";
    const times = choice.wins(dice);
    if (times > 0) {
        const win = bet * times;
        coins += bet + win;   // the bet back, and the win
        text += "You win " + win + " coins!";
    } else {
        text += "You lose." + (coins === 0 ? " You are out of coins." : "");
    }
    statusText.textContent = text;
    save();
    showNumbers();
}

function choose(oneBet) {
    if (rolling) {
        return;
    }
    choice = oneBet;
    showChip();
    statusText.textContent = "Your bet: " + betName(oneBet) + ". Press Roll!";
}

function changeBet(change) {
    bet = Math.max(BET_STEP, Math.min(MAX_BET, Math.max(coins, BET_STEP), bet + change));
    save();
    showNumbers();
}

// --- Buttons -------------------------------------------------------------

rollButton.addEventListener("click", roll);
betMinus.addEventListener("click", function () { changeBet(-BET_STEP); });
betPlus.addEventListener("click", function () { changeBet(BET_STEP); });

// --- Start ---------------------------------------------------------------

load();
buildBets();
buildBoard();
showDice();
showNumbers();
