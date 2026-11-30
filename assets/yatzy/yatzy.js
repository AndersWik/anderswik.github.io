/*
 * Yatzy: the Scandinavian dice game. Roll five dice up to three times a
 * turn, keeping the ones you like, and then put the dice in one of the 15
 * boxes on the score sheet. Every box is used once. After 15 rounds, the
 * highest total wins.
 *
 * Play alone, against the computer, or with friends on the same screen.
 * The computer keeps the dice that are most alike, goes for a straight
 * when it is close to one, and picks the box that is best for its dice
 * compared to what that box usually gets.
 */

// --- Settings ------------------------------------------------------------

const ROLLS = 3;              // rolls per turn
const BONUS_AT = 63;          // the upper boxes must add up to this...
const BONUS = 50;             // ...to get this bonus
const COMPUTER_DELAY = 900;   // ms between the computer's actions
const SAVE_KEY = "yatzy";

// Where the pips are on each face, in a 3 x 3 grid numbered 1 to 9, as in Sic Bo.
const PIPS = { 1: [5], 2: [3, 7], 3: [3, 5, 7], 4: [1, 3, 7, 9], 5: [1, 3, 5, 7, 9], 6: [1, 3, 4, 6, 7, 9] };

// Who plays, for every choice in the drop-down list.
const MODES = {
    solo: [{ name: "You", type: "human" }],
    computer: [{ name: "You", type: "human" }, { name: "Computer", type: "computer" }],
    pvp: [{ name: "Player 1", type: "human" }, { name: "Player 2", type: "human" }],
    pvp4: [{ name: "P1", type: "human" }, { name: "P2", type: "human" }, { name: "P3", type: "human" }, { name: "P4", type: "human" }]
};

// --- Counting the dice ---------------------------------------------------

// How many of each number: counts[6] is how many sixes.
function countDice(dice) {
    const counts = [0, 0, 0, 0, 0, 0, 0];
    dice.forEach(function (value) {
        counts[value]++;
    });
    return counts;
}

function sum(dice) {
    return dice.reduce(function (total, value) {
        return total + value;
    }, 0);
}

// The highest number there are at least "size" of, or 0 if there is none.
function highestGroup(dice, size) {
    const counts = countDice(dice);
    for (let value = 6; value >= 1; value--) {
        if (counts[value] >= size) {
            return value;
        }
    }
    return 0;
}

// --- The boxes on the score sheet ---------------------------------------

// Every box: its name, and a function that says what the dice give in it.
// "upper" marks Ones to Sixes, which count towards the bonus.
const BOXES = [
    { id: "ones", name: "Ones", upper: 1 },
    { id: "twos", name: "Twos", upper: 2 },
    { id: "threes", name: "Threes", upper: 3 },
    { id: "fours", name: "Fours", upper: 4 },
    { id: "fives", name: "Fives", upper: 5 },
    { id: "sixes", name: "Sixes", upper: 6 },
    {
        id: "pair", name: "One pair", score: function (dice) {
            return highestGroup(dice, 2) * 2;
        }
    },
    {
        id: "twoPairs", name: "Two pairs", score: function (dice) {
            // Two different numbers with at least two of each.
            const counts = countDice(dice);
            const pairs = [];
            for (let value = 6; value >= 1; value--) {
                if (counts[value] >= 2) {
                    pairs.push(value);
                }
            }
            return pairs.length >= 2 ? (pairs[0] + pairs[1]) * 2 : 0;
        }
    },
    {
        id: "three", name: "Three of a kind", score: function (dice) {
            return highestGroup(dice, 3) * 3;
        }
    },
    {
        id: "four", name: "Four of a kind", score: function (dice) {
            return highestGroup(dice, 4) * 4;
        }
    },
    {
        id: "small", name: "Small straight", score: function (dice) {
            return sortedText(dice) === "12345" ? 15 : 0;
        }
    },
    {
        id: "large", name: "Large straight", score: function (dice) {
            return sortedText(dice) === "23456" ? 20 : 0;
        }
    },
    {
        id: "house", name: "Full house", score: function (dice) {
            // Three of one number and two of another: the sizes of the
            // groups, sorted, are 2 and 3.
            const groups = countDice(dice).filter(function (n) { return n > 0; }).sort();
            return groups.join() === "2,3" ? sum(dice) : 0;
        }
    },
    { id: "chance", name: "Chance", score: sum },
    {
        id: "yatzy", name: "Yatzy", score: function (dice) {
            return highestGroup(dice, 5) > 0 ? 50 : 0;
        }
    }
];

// The upper boxes all work the same way, so their function is made here:
// the sum of the dice with that number.
BOXES.forEach(function (box) {
    if (box.upper) {
        box.score = function (dice) {
            return countDice(dice)[box.upper] * box.upper;
        };
    }
});

function sortedText(dice) {
    return dice.slice().sort().join("");
}

// --- Elements on the page ------------------------------------------------

const diceBox = document.getElementById("dice");
const rollButton = document.getElementById("roll");
const statusText = document.getElementById("status");
const sheet = document.getElementById("sheet");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let players = [];        // { name, type, scores: { ones: 3, ... } }
let turn = 0;            // players[turn] is playing
let dice = [1, 2, 3, 4, 5];
let kept = [false, false, false, false, false];
let rollsLeft = ROLLS;
let gameOver = false;
let lastBox = null;      // the box that was just filled, to light it up
let computerTimer = null;
let best = 0;            // the best total when playing alone
let newBest = false;     // true if the game that just ended beat it

// --- Totals --------------------------------------------------------------

function upperSum(player) {
    let total = 0;
    BOXES.forEach(function (box) {
        if (box.upper && player.scores[box.id] !== undefined) {
            total += player.scores[box.id];
        }
    });
    return total;
}

function bonus(player) {
    return upperSum(player) >= BONUS_AT ? BONUS : 0;
}

function total(player) {
    let all = bonus(player);
    BOXES.forEach(function (box) {
        all += player.scores[box.id] || 0;
    });
    return all;
}

function isFree(player, id) {
    return player.scores[id] === undefined;
}

// --- Playing -------------------------------------------------------------

function current() {
    return players[turn];
}

// Roll every die that isn't kept.
function rollDice() {
    for (let i = 0; i < 5; i++) {
        if (!kept[i]) {
            dice[i] = Math.floor(Math.random() * 6) + 1;
        }
    }
    rollsLeft--;
}

// Put the dice in a box, and go on to the next player.
function scoreIn(id) {
    const box = BOXES.find(function (b) { return b.id === id; });
    current().scores[id] = box.score(dice);
    lastBox = { player: turn, id: id };
    turn = (turn + 1) % players.length;
    rollsLeft = ROLLS;
    kept = [false, false, false, false, false];
    // The game is over when the last player has filled all 15 boxes.
    gameOver = players.every(function (player) {
        return Object.keys(player.scores).length === BOXES.length;
    });
}

// --- The computer --------------------------------------------------------

// What a box usually gets. The computer compares its dice to this, so it
// doesn't use up a good box for a poor score. For the upper boxes it is
// three of that number, which is what the bonus needs.
const USUAL = { pair: 9, twoPairs: 15, three: 12, four: 10, small: 10, large: 12, house: 16, chance: 23, yatzy: 10 };

// How good a box is for these dice: the score, minus what the box usually
// gets. A 0 costs what the box could have got, so the computer gives up
// the box it needs least.
function boxValue(box, player) {
    const score = box.score(dice);
    const usual = box.upper ? box.upper * 3 : USUAL[box.id];
    if (score === 0) {
        return -usual;
    }
    // Three or more of a number in its upper box keeps the bonus in reach.
    if (box.upper && score >= usual) {
        return score - usual + 10;
    }
    // Chance is kept for a bad turn late in the game.
    if (box.id === "chance" && Object.keys(player.scores).length < 12) {
        return score - usual - 8;
    }
    return score - usual;
}

function bestBox(player) {
    let bestId = null;
    let bestValue = -Infinity;
    BOXES.forEach(function (box) {
        if (isFree(player, box.id)) {
            const value = boxValue(box, player);
            if (value > bestValue) {
                bestValue = value;
                bestId = box.id;
            }
        }
    });
    return bestId;
}

// Which dice to keep before the next roll.
function computerKeep(player) {
    const counts = countDice(dice);

    // Close to a straight: four different numbers in a row. Keep one of each.
    if (isFree(player, "small") || isFree(player, "large")) {
        for (const run of [[2, 3, 4, 5], [1, 2, 3, 4], [3, 4, 5, 6]]) {
            if (run.every(function (value) { return counts[value] > 0; })) {
                const used = [];
                return dice.map(function (value) {
                    const keep = run.includes(value) && !used.includes(value);
                    if (keep) {
                        used.push(value);
                    }
                    return keep;
                });
            }
        }
    }

    // Otherwise keep the number there are most of, the highest one if there
    // is a tie. A number whose upper box is still free counts a little more.
    let target = 6;
    let bestScore = -1;
    for (let value = 1; value <= 6; value++) {
        const upperFree = isFree(player, BOXES[value - 1].id);
        const score = counts[value] * 10 + value + (upperFree ? 3 : 0);
        if (score > bestScore) {
            bestScore = score;
            target = value;
        }
    }
    return dice.map(function (value) {
        return value === target;
    });
}

// Is this good enough to stop rolling? A Yatzy, a straight or a full house
// that the sheet still has room for.
function computerHappy(player) {
    return ["yatzy", "large", "small", "house"].some(function (id) {
        const box = BOXES.find(function (b) { return b.id === id; });
        return isFree(player, id) && box.score(dice) > 0;
    });
}

// One action at a time, with a pause in between, so you can follow it.
function computerStep() {
    const player = current();
    if (rollsLeft === ROLLS || (rollsLeft > 0 && !computerHappy(player))) {
        if (rollsLeft < ROLLS) {
            kept = computerKeep(player);
            show();
        }
        computerTimer = setTimeout(function () {
            rollDice();
            show(true);
            computerTimer = setTimeout(computerStep, COMPUTER_DELAY);
        }, rollsLeft < ROLLS ? COMPUTER_DELAY : 0);
        return;
    }
    scoreIn(bestBox(player));
    afterScore();
}

// --- Drawing -------------------------------------------------------------

function showDie(box, value) {
    box.innerHTML = "";
    PIPS[value].forEach(function (place) {
        const pip = document.createElement("span");
        pip.className = "pip";
        pip.style.gridRow = Math.ceil(place / 3);
        pip.style.gridColumn = (place - 1) % 3 + 1;
        box.appendChild(pip);
    });
}

// Draw the five dice. "rolled" makes the dice that were just rolled tumble.
function showDice(rolled) {
    diceBox.innerHTML = "";
    const human = current().type === "human" && !gameOver;
    diceBox.classList.toggle("waiting", rollsLeft === ROLLS);
    dice.forEach(function (value, i) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "die-button";
        button.classList.toggle("kept", kept[i]);
        // Dice can be kept between rolls: after the first, before the last.
        button.disabled = !human || rollsLeft === ROLLS || rollsLeft === 0;
        button.setAttribute("aria-label", "Die showing " + value + (kept[i] ? ", kept" : ""));
        button.setAttribute("aria-pressed", kept[i] ? "true" : "false");
        button.addEventListener("click", function () {
            kept[i] = !kept[i];
            showDice(false);
        });
        const die = document.createElement("div");
        die.className = "die";
        if (rolled && !kept[i]) {
            die.classList.add("rolling");
        }
        showDie(die, value);
        const tag = document.createElement("span");
        tag.className = "keep-tag";
        tag.textContent = "KEEP";
        button.append(die, tag);
        diceBox.appendChild(button);
    });
}

// The score sheet: a row for every box, a column for every player.
function showSheet() {
    const canPick = current().type === "human" && rollsLeft < ROLLS && !gameOver;
    let html = "<tr><th></th>";
    players.forEach(function (player, p) {
        html += '<th class="' + (p === turn && !gameOver ? "now" : "") + '">' + player.name + "</th>";
    });
    html += "</tr>";
    sheet.innerHTML = html;

    function addRow(name, cell, className) {
        const tr = document.createElement("tr");
        if (className) {
            tr.className = className;
        }
        const label = document.createElement("td");
        label.textContent = name;
        tr.appendChild(label);
        players.forEach(function (player, p) {
            const td = document.createElement("td");
            if (p === turn && !gameOver) {
                td.classList.add("now");
            }
            cell(td, player, p);
            tr.appendChild(td);
        });
        sheet.appendChild(tr);
    }

    function addBox(box) {
        addRow(box.name, function (td, player, p) {
            if (!isFree(player, box.id)) {
                td.textContent = player.scores[box.id];
                if (lastBox && lastBox.player === p && lastBox.id === box.id) {
                    td.classList.add("just");
                }
            } else if (canPick && p === turn) {
                // A free box: a button that shows what it would give.
                const pick = document.createElement("button");
                pick.type = "button";
                pick.className = "pick";
                pick.textContent = box.score(dice);
                pick.setAttribute("aria-label", box.name + ": " + box.score(dice) + " points");
                pick.addEventListener("click", function () {
                    scoreIn(box.id);
                    afterScore();
                });
                td.appendChild(pick);
            }
        });
    }

    BOXES.filter(function (box) { return box.upper; }).forEach(addBox);
    addRow("Sum", function (td, player) {
        td.textContent = upperSum(player);
    }, "total");
    addRow("Bonus (" + BONUS_AT + "+)", function (td, player) {
        td.textContent = bonus(player);
    }, "total");
    BOXES.filter(function (box) { return !box.upper; }).forEach(addBox);
    addRow("Total", function (td, player) {
        td.textContent = total(player);
    }, "total");
}

function showStatus() {
    const player = current();
    rollButton.disabled = gameOver || player.type !== "human" || rollsLeft === 0;
    rollButton.textContent = rollsLeft === ROLLS ? "Roll" : "Roll again (" + rollsLeft + " left)";
    if (gameOver) {
        statusText.textContent = winnerText();
        rollButton.textContent = "Roll";
    } else if (player.type === "computer") {
        statusText.textContent = "The computer is playing...";
    } else if (rollsLeft === ROLLS) {
        statusText.textContent = (players.length > 1 ? player.name + ": " : "") + "Roll the dice.";
    } else if (rollsLeft === 0) {
        statusText.textContent = "Pick a box on the score sheet.";
    } else {
        statusText.textContent = "Click the dice to keep, and roll again, or pick a box.";
    }
}

function winnerText() {
    if (players.length === 1) {
        return "Game over: you got " + total(players[0]) + " points." +
            (newBest ? " A new best!" : " Your best is " + best + ".");
    }
    const top = Math.max.apply(null, players.map(total));
    const winners = players.filter(function (player) { return total(player) === top; });
    if (winners.length > 1) {
        return "A tie, at " + top + " points!";
    }
    return (winners[0].name === "You" ? "You win" : winners[0].name + " wins") + ", with " + top + " points!";
}

function show(rolled) {
    showDice(rolled);
    showSheet();
    showStatus();
}

// After a box is filled: show it, and let the computer play if it is its turn.
function afterScore() {
    // Alone, the best total is saved.
    if (gameOver && players.length === 1) {
        newBest = total(players[0]) > best;
        best = Math.max(best, total(players[0]));
        save();
    }
    show(false);
    if (!gameOver && current().type === "computer") {
        computerTimer = setTimeout(computerStep, COMPUTER_DELAY);
    }
}

// --- Saving --------------------------------------------------------------

// Only the best total alone is saved.
function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved) {
            best = saved.best;
        }
    } catch (error) {
        // Nothing saved yet.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ best: best }));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

// --- Buttons -------------------------------------------------------------

function newGame() {
    clearTimeout(computerTimer);
    players = MODES[modeSelect.value].map(function (who) {
        return { name: who.name, type: who.type, scores: {} };
    });
    turn = 0;
    dice = [1, 2, 3, 4, 5];
    kept = [false, false, false, false, false];
    rollsLeft = ROLLS;
    gameOver = false;
    lastBox = null;
    show(false);
}

rollButton.addEventListener("click", function () {
    if (gameOver || current().type !== "human" || rollsLeft === 0) {
        return;
    }
    rollDice();
    show(true);
});
restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// --- Start ---------------------------------------------------------------

load();
newGame();
