/*
 * Code: crack a secret code of colored pegs. After each guess, small pegs
 * say how close it was: a black one for each peg of the right color in the
 * right place, a white one for each right color in the wrong place.
 *
 * Or make a code yourself, and let the computer crack it. The computer
 * always guesses a code that fits every answer so far: of all the codes
 * that would have given the same answers, it picks one at random.
 *
 * The game is better known as Mastermind, a name that belongs to a toy
 * company, and is older than that as "Bulls and Cows", played with numbers.
 */

// --- Settings ------------------------------------------------------------

const COLORS = [
    { name: "red", color: "#e53935" },
    { name: "blue", color: "#1e6fd9" },
    { name: "green", color: "#2e9e4f" },
    { name: "yellow", color: "#f2c500" },
    { name: "purple", color: "#8e4fd0" },
    { name: "orange", color: "#f57c00" },
    { name: "pink", color: "#ff6fae" },
    { name: "white", color: "#f4f4f4" }
];

// Pegs in a code, colors to choose from, and guesses you get.
const LEVELS = {
    normal: { pegs: 4, colors: 6, rows: 10 },
    hard: { pegs: 5, colors: 8, rows: 12 },
    computer: { pegs: 4, colors: 6, rows: 10 }
};
const COMPUTER_DELAY = 900;   // ms between the computer's guesses
const SAVE_KEY = "code";

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const boardBox = byId("board");
const paletteBox = byId("palette");
const undoButton = byId("undo");
const checkButton = byId("check");
const statusText = byId("status");
const statsText = byId("stats");
const restartButton = byId("restart");
const modeSelect = byId("mode");

// --- State ---------------------------------------------------------------

let level = LEVELS.normal;
let secret = [];      // the code to crack: a list of color numbers
let guesses = [];     // { code, black, white } for every guess so far
let current = [];     // the pegs put in the row you are filling in
let state = "guess";  // "guess", "make" (your code), "computer", "won", "lost"
let computerTimer = null;
let stats = {};       // games and guesses for each level, saved

// --- Scoring a guess -----------------------------------------------------

// How close is a guess to the code? Black: the right color in the right
// place. White: a color that is in the code, but somewhere else.
function score(guess, code) {
    let black = 0;
    const guessLeft = {};   // colors not matched in place, counted
    const codeLeft = {};
    guess.forEach(function (color, i) {
        if (color === code[i]) {
            black++;
        } else {
            guessLeft[color] = (guessLeft[color] || 0) + 1;
            codeLeft[code[i]] = (codeLeft[code[i]] || 0) + 1;
        }
    });
    // A color can only be white as many times as it is in both.
    let white = 0;
    Object.keys(guessLeft).forEach(function (color) {
        white += Math.min(guessLeft[color], codeLeft[color] || 0);
    });
    return { black: black, white: white };
}

function randomCode() {
    const code = [];
    for (let i = 0; i < level.pegs; i++) {
        code.push(Math.floor(Math.random() * level.colors));
    }
    return code;
}

// --- The computer --------------------------------------------------------

// Every possible code: 6 colors in 4 places is 6 x 6 x 6 x 6 = 1296 codes.
// Count from 0 to 1295 in base 6, and each digit is a peg.
function allCodes() {
    const codes = [];
    const total = Math.pow(level.colors, level.pegs);
    for (let n = 0; n < total; n++) {
        const code = [];
        let rest = n;
        for (let i = 0; i < level.pegs; i++) {
            code.push(rest % level.colors);
            rest = Math.floor(rest / level.colors);
        }
        codes.push(code);
    }
    return codes;
}

// The codes that would have given exactly the same answers to every guess
// so far. The secret code is always one of them.
function possibleCodes() {
    return allCodes().filter(function (code) {
        return guesses.every(function (guess) {
            const result = score(guess.code, code);
            return result.black === guess.black && result.white === guess.white;
        });
    });
}

function computerGuess() {
    // A good first guess: two of one color and two of another.
    if (guesses.length === 0) {
        return [0, 0, 1, 1];
    }
    const possible = possibleCodes();
    return possible[Math.floor(Math.random() * possible.length)];
}

function computerStep() {
    addGuess(computerGuess());
    show();
    if (state === "computer") {
        computerTimer = setTimeout(computerStep, COMPUTER_DELAY);
    }
}

// --- Playing -------------------------------------------------------------

// Score a guess against the secret, and see if the game is over.
function addGuess(code) {
    const result = score(code, secret);
    guesses.push({ code: code, black: result.black, white: result.white });
    const n = guesses.length;
    const computer = state === "computer";
    if (result.black === level.pegs) {
        state = "won";
        statusText.textContent = computer ? "The computer cracked your code in " + n + (n === 1 ? " guess." : " guesses.") :
            "You cracked the code in " + n + (n === 1 ? " guess!" : " guesses!");
        if (!computer) {
            record(true, n);
        }
    } else if (n === level.rows) {
        state = "lost";
        statusText.textContent = computer ? "The computer couldn't crack your code. You win!" :
            "Out of rows! The code is shown at the top.";
        if (!computer) {
            record(false, n);
        }
    } else {
        statusText.textContent = (computer ? "The computer's guess: " : "") +
            result.black + " black, " + result.white + " white." + (computer ? "" : " Try again.");
    }
}

function addPeg(color) {
    if ((state !== "guess" && state !== "make") || current.length === level.pegs || color >= level.colors) {
        return;
    }
    current.push(color);
    show(true);
}

function undo() {
    if (state === "guess" || state === "make") {
        current.pop();
        show();
    }
}

function check() {
    if (current.length < level.pegs) {
        statusText.textContent = "Fill all " + level.pegs + " holes first.";
        return;
    }
    if (state === "make") {
        // Your code is set: now the computer guesses.
        secret = current;
        current = [];
        state = "computer";
        statusText.textContent = "The computer is thinking...";
        show();
        computerTimer = setTimeout(computerStep, COMPUTER_DELAY);
    } else if (state === "guess") {
        const code = current;
        current = [];
        addGuess(code);
        show();
    }
}

// --- Saving --------------------------------------------------------------

// For each level: games played, games won, and guesses in the games won.
function record(won, guessCount) {
    const key = modeSelect.value;
    const s = stats[key] || { played: 0, won: 0, guesses: 0 };
    s.played++;
    if (won) {
        s.won++;
        s.guesses += guessCount;
    }
    stats[key] = s;
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify(stats));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

function load() {
    try {
        stats = JSON.parse(localStorage.getItem(SAVE_KEY)) || {};
    } catch (error) {
        stats = {};
    }
}

// --- Drawing -------------------------------------------------------------

function pegElement(color, fresh) {
    const peg = document.createElement("span");
    peg.className = "peg" + (fresh ? " new" : "");
    peg.style.backgroundColor = COLORS[color].color;
    peg.setAttribute("role", "img");
    peg.setAttribute("aria-label", COLORS[color].name);
    return peg;
}

// A row of holes, with pegs in some of them. "fresh" makes the last peg
// drop in.
function holesElement(code, fresh) {
    const holes = document.createElement("div");
    holes.className = "holes";
    for (let i = 0; i < level.pegs; i++) {
        if (code[i] !== undefined) {
            holes.appendChild(pegElement(code[i], fresh && i === code.length - 1));
        } else {
            const hole = document.createElement("span");
            hole.className = "hole";
            holes.appendChild(hole);
        }
    }
    return holes;
}

// The small black and white pegs: blacks first, then whites, then empty.
function feedbackElement(guess) {
    const box = document.createElement("div");
    box.className = "feedback" + (level.pegs > 4 ? " wide" : "");
    for (let i = 0; i < level.pegs; i++) {
        const key = document.createElement("span");
        key.className = "key";
        if (guess && i < guess.black) {
            key.classList.add("black");
        } else if (guess && i < guess.black + guess.white) {
            key.classList.add("white");
        }
        box.appendChild(key);
    }
    if (guess) {
        box.setAttribute("aria-label", guess.black + " black, " + guess.white + " white");
    }
    return box;
}

function showBoard(fresh) {
    boardBox.innerHTML = "";

    // The secret code at the top: covered until the game is over, and
    // shown while you make your own code for the computer.
    const top = document.createElement("div");
    top.className = "row secret";
    const label = document.createElement("span");
    label.className = "row-number";
    top.appendChild(label);
    if (state === "make") {
        top.classList.add("now");
        top.appendChild(holesElement(current, fresh));
    } else if (state === "guess") {
        const cover = document.createElement("span");
        cover.className = "cover";
        cover.textContent = "? ? ? ?" + (level.pegs > 4 ? " ?" : "");
        top.appendChild(cover);
    } else {
        top.appendChild(holesElement(secret, false));
    }
    top.appendChild(feedbackElement(null));
    top.lastChild.style.visibility = "hidden";
    boardBox.appendChild(top);

    // The rows, from the last at the top to the first at the bottom, as on
    // a real board.
    for (let r = level.rows - 1; r >= 0; r--) {
        const row = document.createElement("div");
        row.className = "row";
        const number = document.createElement("span");
        number.className = "row-number";
        number.textContent = r + 1;
        row.appendChild(number);
        if (r < guesses.length) {
            row.appendChild(holesElement(guesses[r].code, false));
            row.appendChild(feedbackElement(guesses[r]));
        } else if (r === guesses.length && state === "guess") {
            row.classList.add("now");
            row.appendChild(holesElement(current, fresh));
            row.appendChild(feedbackElement(null));
        } else {
            row.appendChild(holesElement([], false));
            row.appendChild(feedbackElement(null));
        }
        boardBox.appendChild(row);
    }
}

function showPalette() {
    paletteBox.innerHTML = "";
    const typing = state === "guess" || state === "make";
    for (let c = 0; c < level.colors; c++) {
        const button = document.createElement("button");
        button.type = "button";
        button.disabled = !typing || current.length === level.pegs;
        button.setAttribute("aria-label", COLORS[c].name + ", key " + (c + 1));
        const peg = pegElement(c, false);
        peg.removeAttribute("role");
        peg.removeAttribute("aria-label");
        const number = document.createElement("span");
        number.className = "number";
        number.textContent = c + 1;
        button.append(peg, number);
        button.addEventListener("click", function () {
            addPeg(c);
        });
        paletteBox.appendChild(button);
    }
    undoButton.disabled = !typing || current.length === 0;
    checkButton.disabled = !typing || current.length < level.pegs;
    checkButton.textContent = state === "make" ? "Done" : "Check";
}

function showStats() {
    const s = stats[modeSelect.value];
    if (modeSelect.value === "computer" || !s || s.played === 0) {
        statsText.textContent = "";
        return;
    }
    statsText.textContent = "Cracked " + s.won + " of " + s.played + (s.played === 1 ? " game" : " games") +
        (s.won > 0 ? ", in " + (s.guesses / s.won).toFixed(1) + " guesses on average." : ".");
}

function show(fresh) {
    showBoard(fresh);
    showPalette();
    showStats();
}

// --- Buttons and keys ----------------------------------------------------

function newGame() {
    clearTimeout(computerTimer);
    level = LEVELS[modeSelect.value];
    guesses = [];
    current = [];
    if (modeSelect.value === "computer") {
        state = "make";
        secret = [];
        statusText.textContent = "Make a code for the computer to crack, and press Done.";
    } else {
        state = "guess";
        secret = randomCode();
        statusText.textContent = "Crack the code: make a guess, and press Check.";
    }
    show();
}

undoButton.addEventListener("click", undo);
checkButton.addEventListener("click", check);
restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// Keys 1 to 8 put in a color, Backspace takes one away, Enter checks.
document.addEventListener("keydown", function (event) {
    const n = Number(event.key);
    if (n >= 1 && n <= 8) {
        addPeg(n - 1);
    } else if (event.key === "Backspace") {
        event.preventDefault();
        undo();
    } else if (event.key === "Enter" && event.target.tagName !== "BUTTON" && event.target.tagName !== "SELECT") {
        check();
    }
});

// --- Start ---------------------------------------------------------------

load();
newGame();
