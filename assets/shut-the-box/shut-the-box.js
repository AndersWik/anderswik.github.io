/*
 * Shut the Box: roll the dice and shut tiles that add up to the roll. When
 * no open tiles add up to it, the turn is over, and the open tiles are the
 * score: lower is better, and 0 is shutting the box.
 *
 * The open tiles are kept as one number: bit 0 for tile 1, bit 1 for tile
 * 2, and so on. With 9 tiles there are only 512 such numbers, so the
 * computer can work out the best play for every one of them.
 */

// --- Settings ------------------------------------------------------------

const TILES = 9;
const ALL = (1 << TILES) - 1;          // all 9 bits set: every tile open
const HIGH = (1 << 6) | (1 << 7) | (1 << 8);   // the 7, 8 and 9
const STEP_PAUSE = 800;                // ms between the computer's moves

const tilesBox = document.getElementById("tiles");
const diceBox = document.getElementById("dice");
const statusText = document.getElementById("status");
const scoreLine = document.getElementById("scoreline");
const roll2Button = document.getElementById("roll2");
const roll1Button = document.getElementById("roll1");
const hintButton = document.getElementById("hint");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let open = ALL;          // the open tiles, as bits
let picked = 0;          // the tiles you have picked, as bits
let dice = [];
let roll = 0;            // the dice added up, or 0 before rolling
let phase = "roll";      // "roll", "pick", "between", "over"
let players = [];        // { name, computer, score }
let current = 0;
let hint = 0;            // tiles to glow for a hint, as bits
let game = 0;            // goes up with every new game, to stop old timers

// --- Tiles as bits ---------------------------------------------------------

function isOpen(mask, tile) {
    return (mask & (1 << (tile - 1))) !== 0;
}

// The tiles of a mask added up: tile 1 is bit 0, worth 1, and so on.
const SUMS = [];
for (let mask = 0; mask <= ALL; mask++) {
    let sum = 0;
    for (let tile = 1; tile <= TILES; tile++) {
        if (isOpen(mask, tile)) {
            sum += tile;
        }
    }
    SUMS.push(sum);
}

// Every way to shut open tiles that add up to the roll: each a mask of the
// tiles to shut. (c - 1) & mask steps through every part of the mask.
function choices(mask, total) {
    const result = [];
    for (let c = mask; c > 0; c = (c - 1) & mask) {
        if (SUMS[c] === total) {
            result.push(c);
        }
    }
    return result;
}

function oneDieAllowed(mask) {
    return (mask & HIGH) === 0;
}

// --- The best play -----------------------------------------------------------

// The chance of each total with two dice: 1 way to roll 2, 6 ways to roll 7.
const TWO_DICE = [];
for (let a = 1; a <= 6; a++) {
    for (let b = 1; b <= 6; b++) {
        TWO_DICE[a + b] = (TWO_DICE[a + b] || 0) + 1 / 36;
    }
}
const ONE_DIE = [0, 1 / 6, 1 / 6, 1 / 6, 1 / 6, 1 / 6, 1 / 6];

const memo = new Map();

// The score to expect from these open tiles, playing as well as possible:
// for each roll, the best choice, weighted by how likely the roll is.
function expected(mask) {
    if (mask === 0) {
        return 0;
    }
    if (memo.has(mask)) {
        return memo.get(mask);
    }
    let best = rollValue(mask, TWO_DICE);
    if (oneDieAllowed(mask)) {
        best = Math.min(best, rollValue(mask, ONE_DIE));
    }
    memo.set(mask, best);
    return best;
}

function rollValue(mask, chances) {
    let value = 0;
    chances.forEach(function (chance, total) {
        if (!chance) {
            return;
        }
        const options = choices(mask, total);
        // No way to shut tiles: the turn ends, and the open tiles count.
        value += chance * (options.length === 0 ? SUMS[mask] : Math.min.apply(null, options.map(function (c) {
            return expected(mask & ~c);
        })));
    });
    return value;
}

// The best tiles to shut for a roll: the ones that leave the lowest
// expected score.
function bestChoice(mask, total) {
    let best = 0;
    choices(mask, total).forEach(function (c) {
        if (best === 0 || expected(mask & ~c) < expected(mask & ~best)) {
            best = c;
        }
    });
    return best;
}

// Roll one die, when allowed, if that leaves a lower expected score.
function bestDice(mask) {
    return oneDieAllowed(mask) && rollValue(mask, ONE_DIE) < rollValue(mask, TWO_DICE) ? 1 : 2;
}

// --- The computer at each level ------------------------------------------------

function computerChoice(mask, total, level) {
    const options = choices(mask, total);
    if (level === "hard") {
        return bestChoice(mask, total);
    }
    if (level === "medium") {
        // A simple rule of thumb: shut the biggest tiles you can.
        return options.reduce(function (a, b) {
            return highest(b) > highest(a) || (highest(b) === highest(a) && count(b) < count(a)) ? b : a;
        });
    }
    return options[Math.floor(Math.random() * options.length)];
}

function computerDice(mask, level) {
    if (level === "hard") {
        return bestDice(mask);
    }
    return oneDieAllowed(mask) && SUMS[mask] <= 6 ? 1 : 2;
}

function highest(mask) {
    return 31 - Math.clz32(mask);
}

function count(mask) {
    let n = 0;
    for (let m = mask; m > 0; m &= m - 1) {
        n++;
    }
    return n;
}

// --- The game ------------------------------------------------------------------

function newGame() {
    game++;
    const mode = modeSelect.value;
    if (mode === "solo") {
        players = [{ name: "You" }];
    } else if (mode === "pvp") {
        players = [{ name: "Player 1" }, { name: "Player 2" }];
    } else {
        players = [{ name: "You" }, { name: "Computer", computer: mode }];
    }
    current = 0;
    startTurn();
}

function player() {
    return players[current];
}

function startTurn() {
    open = ALL;
    picked = 0;
    roll = 0;
    dice = [];
    hint = 0;
    phase = "roll";
    const p = player();
    say(p.computer ? "The computer's turn." : (p.name === "You" ? "Your" : p.name + "'s") + " turn: roll the dice.");
    show();
    if (p.computer) {
        computerStep();
    }
}

function say(text) {
    statusText.textContent = text;
}

function rollDice(n) {
    if (phase !== "roll") {
        return;
    }
    dice = n === 1 ? [rollDie()] : [rollDie(), rollDie()];
    roll = dice.reduce(function (a, b) { return a + b; }, 0);
    picked = 0;
    hint = 0;
    rattle();
    if (choices(open, roll).length === 0) {
        endTurn();
        return;
    }
    phase = "pick";
    if (!player().computer) {
        say("You rolled " + roll + ". Shut tiles that add up to " + roll + ".");
    }
    show(true);
}

function rollDie() {
    return 1 + Math.floor(Math.random() * 6);
}

// Shut the picked tiles, once they add up to the roll.
function shut(mask) {
    open &= ~mask;
    picked = 0;
    hint = 0;
    roll = 0;
    clack();
    if (open === 0) {
        endTurn();
        return;
    }
    phase = "roll";
    if (!player().computer) {
        say("Roll again" + (oneDieAllowed(open) ? ": with one die or two." : "."));
    }
    show();
}

// No tiles add up to the roll, or every tile is shut: the turn's score.
function endTurn() {
    const p = player();
    p.score = SUMS[open];
    const who = p.name === "You" ? "You" : p.name;
    let text = open === 0 ? who + " shut the box! 🎉 Score 0." :
        (roll ? "No tiles add up to " + roll + ". " : "") + who + " scored " + p.score + ".";
    if (players.length === 1) {
        const best = bestScore();
        if (best === null || p.score < best) {
            saveBest(p.score);
            text += best === null ? "" : " A new best!";
        } else {
            text += " Your best is " + best + ".";
        }
    }
    phase = "between";
    show(true);
    current++;
    if (current < players.length) {
        say(text + " Next: " + player().name + ".");
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game) {
                startTurn();
            }
        }, 2200);
        return;
    }
    phase = "over";
    if (players.length > 1) {
        const [a, b] = players;
        const winner = a.score < b.score ? a : b;
        text += " " + (a.score === b.score ? "A tie!" : winner.name === "You" ? "You win!" : winner.name + " wins!");
    }
    say(text);
    show();
}

// The computer plays a step at a time: roll, then pick, then shut.
function computerStep() {
    const thisGame = game;
    const level = player().computer;
    setTimeout(function () {
        if (thisGame !== game || phase !== "roll") {
            return;
        }
        const n = computerDice(open, level);
        rollDice(n);
        if (phase !== "pick") {
            return;   // the roll ended its turn
        }
        say("The computer rolled " + roll + (n === 1 ? " with one die." : "."));
        const choice = computerChoice(open, roll, level);
        setTimeout(function () {
            if (thisGame !== game) {
                return;
            }
            picked = choice;
            show();
            setTimeout(function () {
                if (thisGame === game) {
                    shut(choice);
                    if (phase === "roll") {
                        computerStep();
                    }
                }
            }, STEP_PAUSE);
        }, STEP_PAUSE);
    }, STEP_PAUSE);
}

// --- Your clicks -------------------------------------------------------------

function yourTurn() {
    return !player().computer && (phase === "roll" || phase === "pick");
}

function clickTile(tile) {
    if (phase !== "pick" || !yourTurn() || !isOpen(open, tile)) {
        return;
    }
    picked ^= 1 << (tile - 1);
    const sum = SUMS[picked];
    if (sum === roll) {
        shut(picked);
        return;
    }
    say(sum > roll ? "That's " + sum + ": too much for " + roll + ". Click a tile to put it back." :
        "You rolled " + roll + ". Picked " + sum + " so far.");
    show();
}

function showHint() {
    if (!yourTurn()) {
        return;
    }
    if (phase === "roll") {
        say(bestDice(open) === 1 ? "Roll one die: it gives the better chance here." : "Roll two dice.");
        return;
    }
    hint = bestChoice(open, roll);
    picked = 0;
    say("Shut the glowing tiles: they leave the best chance of a low score.");
    show();
}

// --- Saving the best score -------------------------------------------------------

function bestScore() {
    try {
        const best = localStorage.getItem("shut-the-box-best");
        return best === null ? null : Number(best);
    } catch (e) {
        return null;
    }
}

function saveBest(score) {
    try {
        localStorage.setItem("shut-the-box-best", String(score));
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

function tone(type, from, to, seconds, loudness, delay = 0) {
    if (!audio) {
        return;
    }
    const start = audio.currentTime + delay;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(from, start);
    osc.frequency.exponentialRampToValueAtTime(to, start + seconds);
    volume.gain.setValueAtTime(loudness, start);
    volume.gain.exponentialRampToValueAtTime(0.001, start + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(start);
    osc.stop(start + seconds);
}

function rattle() {
    for (let k = 0; k < 5; k++) {
        tone("square", 700 + Math.random() * 600, 300, 0.03, 0.05, k * 0.05);
    }
}

// A wooden tile flipping down.
function clack() {
    tone("triangle", 600, 250, 0.08, 0.25);
}

// --- Showing it --------------------------------------------------------------------

// The dots of a die, as places in a 3 by 3 grid, counted from the top left.
const DOTS = { 1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8] };

function show(rolled) {
    tilesBox.innerHTML = "";
    for (let tile = 1; tile <= TILES; tile++) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "tile";
        button.textContent = tile;
        if (!isOpen(open, tile)) {
            button.classList.add("shut");
            button.setAttribute("aria-label", tile + ", shut");
        }
        if (isOpen(picked, tile)) {
            button.classList.add("picked");
        }
        if (isOpen(hint, tile)) {
            button.classList.add("hint");
        }
        button.disabled = !isOpen(open, tile) || phase !== "pick" || !yourTurn();
        button.addEventListener("click", function () {
            clickTile(tile);
        });
        tilesBox.appendChild(button);
    }
    diceBox.innerHTML = "";
    dice.forEach(function (value) {
        const die = document.createElement("div");
        die.className = "die" + (rolled ? " rolling" : "");
        die.setAttribute("aria-label", "A die showing " + value);
        for (let k = 0; k < 9; k++) {
            const spot = document.createElement("i");
            die.appendChild(DOTS[value].includes(k) ? document.createElement("span") : spot);
        }
        diceBox.appendChild(die);
    });
    const mine = yourTurn() && phase === "roll";
    roll2Button.disabled = !mine;
    roll1Button.disabled = !mine || !oneDieAllowed(open);
    hintButton.disabled = !yourTurn();
    scoreLine.textContent = players.length === 1 ?
        (bestScore() === null ? "Shut all nine tiles for a perfect 0." : "Your best: " + bestScore()) :
        players.map(function (p, n) {
            return p.name + ": " + (p.score === undefined ? (n === current && phase !== "over" ? "playing" : "–") : p.score);
        }).join("   ·   ");
}

roll2Button.addEventListener("click", function () {
    startAudio();
    rollDice(2);
});
roll1Button.addEventListener("click", function () {
    startAudio();
    rollDice(1);
});
hintButton.addEventListener("click", showHint);
restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// --- Start -------------------------------------------------------------------------

newGame();
