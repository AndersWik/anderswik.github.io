/*
 * Craps: the casino dice game with two dice.
 *
 *   Pass line   first roll: 7 or 11 wins, 2, 3 or 12 loses. Any other
 *               total is the "point": roll it again before a 7 to win.
 *   Don't pass  the other way round. 12 on the first roll is a draw.
 *   Field       one roll: 3, 4, 9, 10, 11 win, 2 and 12 pay double.
 *
 * Bets that win stay on the table, as in a real casino.
 */

// --- Settings ------------------------------------------------------------

const START_COINS = 100;
const BET_STEP = 5;
const MAX_BET = 50;
const SAVE_KEY = "craps";
const POINT_NUMBERS = [4, 5, 6, 8, 9, 10];
const ROLL_TIME = 900;   // ms, as long as the throw animation

// Where the pips are on each face, in a 3 x 3 grid numbered 1 to 9, as in Sic Bo.
const PIPS = {
    1: [5],
    2: [3, 7],
    3: [3, 5, 7],
    4: [1, 3, 7, 9],
    5: [1, 3, 5, 7, 9],
    6: [1, 3, 4, 6, 7, 9]
};

const BET_NAMES = { pass: "Pass line", dontPass: "Don't pass", field: "Field" };

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const pointsBox = byId("points");
const offPuck = byId("off-puck");
const diceBox = byId("dice");
const dieBoxes = diceBox.querySelectorAll(".die");
const areaButtons = document.querySelectorAll(".area");
const statusText = byId("status");
const betText = byId("bet");
const betMinus = byId("bet-minus");
const betPlus = byId("bet-plus");
const coinsText = byId("coins");
const rollButton = byId("roll");

// --- State ---------------------------------------------------------------

let coins = START_COINS;      // coins in your hand, not on the table
let bet = 10;                 // the size of a chip
let bets = { pass: 0, dontPass: 0, field: 0 };   // the coins on each box
let point = null;             // the point, or null before the first roll
let rolling = false;
let dice = [3, 4];

// --- Saving --------------------------------------------------------------

// The bets on the table and the point are saved too, so a reload in the
// middle of a round doesn't lose them.
function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved) {
            coins = saved.coins;
            bet = saved.bet;
            bets = saved.bets;
            point = saved.point;
        }
    } catch (error) {
        // Nothing saved: start with 100 coins.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ coins: coins, bet: bet, bets: bets, point: point }));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

// --- Drawing -------------------------------------------------------------

function showDie(box, value) {
    box.innerHTML = "";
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

// The six point boxes. The white ON puck sits on the point; without a
// point, the black OFF puck waits by the dice.
function showPoints() {
    pointsBox.innerHTML = "";
    POINT_NUMBERS.forEach(function (number) {
        const box = document.createElement("div");
        box.className = "point-box";
        box.textContent = number;
        if (number === point) {
            const puck = document.createElement("span");
            puck.className = "puck on";
            puck.textContent = "ON";
            box.appendChild(puck);
        }
        pointsBox.appendChild(box);
    });
    offPuck.hidden = point !== null;
}

function showNumbers() {
    betText.textContent = bet;
    coinsText.textContent = coins;
    betMinus.disabled = bet <= BET_STEP;
    betPlus.disabled = bet >= MAX_BET;
    const nothingLeft = coins === 0 && onTable() === 0;
    rollButton.textContent = nothingLeft ? "Start over" : "Roll";
    rollButton.disabled = rolling;
    areaButtons.forEach(function (button) {
        const name = button.dataset.bet;
        button.disabled = rolling;
        // A chip with the coins on it, on every box that has a bet.
        let chip = button.querySelector(".chip");
        if (bets[name] > 0) {
            if (!chip) {
                chip = document.createElement("span");
                chip.className = "chip";
                button.appendChild(chip);
            }
            chip.textContent = bets[name];
        } else if (chip) {
            chip.remove();
        }
    });
    showPoints();
}

function onTable() {
    return bets.pass + bets.dontPass + bets.field;
}

// --- Betting -------------------------------------------------------------

// Click a box: put a chip on it, or take it back if there is one.
function clickArea(name) {
    if (rolling) {
        return;
    }
    // Once there is a point, Pass line and Don't pass bets are locked.
    if (point !== null && (name === "pass" || name === "dontPass")) {
        statusText.textContent = "The point is " + point + ": " + BET_NAMES[name] +
            " bets can't be put on or taken back until it is decided.";
        return;
    }
    if (bets[name] > 0) {
        coins += bets[name];
        bets[name] = 0;
        statusText.textContent = "You took your chip back from " + BET_NAMES[name] + ".";
    } else if (coins === 0) {
        statusText.textContent = "You have no coins left to bet.";
    } else {
        const amount = Math.min(bet, coins);
        coins -= amount;
        bets[name] = amount;
        statusText.textContent = amount + " on " + BET_NAMES[name] + ". Press Roll!";
    }
    save();
    showNumbers();
}

// --- Rolling -------------------------------------------------------------

function roll() {
    if (coins === 0 && onTable() === 0) {
        coins = START_COINS;
        point = null;
        save();
        statusText.textContent = "You have " + START_COINS + " new coins. Good luck!";
        showNumbers();
        return;
    }
    if (onTable() === 0) {
        statusText.textContent = "Put a chip on the table first.";
        return;
    }
    rolling = true;
    dice = [1 + Math.floor(Math.random() * 6), 1 + Math.floor(Math.random() * 6)];
    showDice();
    areaButtons.forEach(function (button) {
        button.classList.remove("winner");
    });
    // Start the throw again: take the class off, make the browser notice
    // (reading offsetWidth does that), and put it back.
    diceBox.classList.remove("rolling");
    void diceBox.offsetWidth;
    diceBox.classList.add("rolling");
    statusText.textContent = "Rolling...";
    showNumbers();
    setTimeout(settle, ROLL_TIME);
}

// A bet wins: pay as much as it, times "times", and leave the bet on the table.
function win(name, times) {
    coins += bets[name] * times;
    document.querySelector('.area[data-bet="' + name + '"]').classList.add("winner");
    return BET_NAMES[name] + " wins " + bets[name] * times + ". ";
}

function lose(name) {
    bets[name] = 0;
    return BET_NAMES[name] + " loses. ";
}

function settle() {
    rolling = false;
    const total = dice[0] + dice[1];
    let text = "";

    // The Field is decided on every roll.
    if (bets.field > 0) {
        if (total === 2 || total === 12) {
            text += win("field", 2);
        } else if ([3, 4, 9, 10, 11].includes(total)) {
            text += win("field", 1);
        } else {
            text += lose("field");
        }
    }

    if (point === null) {
        // The first roll, the "come-out roll".
        if (total === 7 || total === 11) {
            text = "Come-out roll: " + total + "! " + text;
            if (bets.pass > 0) { text += win("pass", 1); }
            if (bets.dontPass > 0) { text += lose("dontPass"); }
        } else if (total === 2 || total === 3 || total === 12) {
            text = "Come-out roll: " + total + ", craps! " + text;
            if (bets.pass > 0) { text += lose("pass"); }
            if (bets.dontPass > 0) {
                // 12 is a draw for Don't pass: the bet just stays.
                text += total === 12 ? "Don't pass is a draw. " : win("dontPass", 1);
            }
        } else {
            point = total;
            text = "The point is " + total + ". Roll " + total + " again before a 7! " + text;
        }
    } else if (total === point) {
        text = "You rolled the point, " + total + "! " + text;
        if (bets.pass > 0) { text += win("pass", 1); }
        if (bets.dontPass > 0) { text += lose("dontPass"); }
        point = null;
    } else if (total === 7) {
        text = "Seven out! " + text;
        if (bets.pass > 0) { text += lose("pass"); }
        if (bets.dontPass > 0) { text += win("dontPass", 1); }
        point = null;
    } else {
        text = "Rolled " + total + ". The point is still " + point + ". " + text;
    }

    if (coins === 0 && onTable() === 0) {
        text += "You are out of coins.";
    }
    statusText.textContent = text;
    save();
    showNumbers();
}

function changeBet(change) {
    bet = Math.max(BET_STEP, Math.min(MAX_BET, bet + change));
    save();
    showNumbers();
}

// --- Buttons -------------------------------------------------------------

areaButtons.forEach(function (button) {
    button.addEventListener("click", function () {
        clickArea(button.dataset.bet);
    });
});
rollButton.addEventListener("click", roll);
betMinus.addEventListener("click", function () { changeBet(-BET_STEP); });
betPlus.addEventListener("click", function () { changeBet(BET_STEP); });

// --- Start ---------------------------------------------------------------

load();
showDice();
showNumbers();
if (point !== null) {
    statusText.textContent = "The point is " + point + ". Press Roll!";
}
