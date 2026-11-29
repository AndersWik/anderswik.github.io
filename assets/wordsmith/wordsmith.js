/*
 * Wordsmith: a word game. Put letters on a 9 by 9 board to make words that
 * cross the words already there, against the computer. Every game has a new
 * board: the bonus squares are put in new places, the same way round each
 * corner.
 *
 * The words come from the ENABLE list, a public-domain word list, cut down
 * to words of 2 to 9 letters by _scripts/make-wordlist.py.
 */

// --- Settings ------------------------------------------------------------

const SIZE = 9;
const MIDDLE = 4;            // the start square is in the middle
const RACK = 6;              // letters in a hand
const FULL_RACK_BONUS = 20;  // for using all six letters in one move
const COMPUTER_PAUSE = 700;

// How many points each letter is worth, and how many of it are in the bag:
// 72 letters in all. The common letters are worth least.
const VALUES = {
    a: 1, e: 1, i: 1, o: 1, n: 1, r: 1, t: 1, s: 1, l: 1,
    d: 2, u: 2, g: 2, h: 2,
    c: 3, m: 3, p: 3, b: 3, y: 3,
    f: 4, w: 4, k: 4, v: 4,
    j: 6, x: 6,
    q: 8, z: 8
};
const COUNTS = {
    e: 9, a: 6, i: 5, o: 5, n: 4, r: 4, t: 4, s: 4, l: 3,
    d: 3, u: 3, g: 2, h: 2, c: 2, m: 2, p: 2, b: 2, y: 2,
    f: 1, w: 1, k: 1, v: 1, j: 1, x: 1, q: 1, z: 1
};

const boardBox = document.getElementById("board");
const rackBox = document.getElementById("rack");
const statusText = document.getElementById("status");
const playButton = document.getElementById("play");
const recallButton = document.getElementById("recall");
const mixButton = document.getElementById("mix");
const swapButton = document.getElementById("swap");
const passButton = document.getElementById("pass");
const restartButton = document.getElementById("restart");
const levelSelect = document.getElementById("level");
const bagText = document.getElementById("bag");

// --- State ---------------------------------------------------------------

let words = null;        // every allowed word, in a Set
let prefixes = null;     // every start of a word: "ca", "cat" for "cats"
let board = [];          // board[row][col]: a letter, or null
let bonus = [];          // bonus[row][col]: "", "dl", "tl", "dw" or "start"
let bag = [];
let racks = { you: [], them: [] };
let score = { you: 0, them: 0 };
let fresh = [];          // your letters on the board this turn: { r, c, letter, from }
let picked = -1;         // the rack letter you picked, or -1
let lastMove = [];       // the computer's last letters, to show them
let turn = "you";
let passes = 0;          // turns in a row without letters played
let over = false;
let game = 0;            // goes up with every new game, to stop old timers

// --- The words ---------------------------------------------------------------

function loadWords() {
    return fetch("/assets/wordsmith/words.txt")
        .then(function (response) { return response.text(); })
        .then(function (text) {
            words = new Set(text.split("\n").filter(Boolean));
            // Every start of every word, so a search can stop as soon as no
            // word starts that way.
            prefixes = new Set();
            words.forEach(function (w) {
                for (let n = 1; n < w.length; n++) {
                    prefixes.add(w.slice(0, n));
                }
            });
        });
}

// --- The board ---------------------------------------------------------------------

// The bonus squares, in new places every game: each one picked in one
// corner of the board and copied to the other three, turned round the middle.
function makeBonuses() {
    bonus = [];
    for (let r = 0; r < SIZE; r++) {
        bonus.push(new Array(SIZE).fill(""));
    }
    bonus[MIDDLE][MIDDLE] = "start";
    const kinds = ["dw", "tl", "dl", "dl"];
    kinds.forEach(function (kind) {
        for (let tries = 0; tries < 100; tries++) {
            const r = Math.floor(Math.random() * 5);
            const c = Math.floor(Math.random() * 5);
            const turned = [[r, c], [c, SIZE - 1 - r], [SIZE - 1 - r, SIZE - 1 - c], [SIZE - 1 - c, r]];
            if (turned.every(function ([a, b]) { return bonus[a][b] === "" && Math.abs(a - MIDDLE) + Math.abs(b - MIDDLE) > 1; })) {
                turned.forEach(function ([a, b]) { bonus[a][b] = kind; });
                return;
            }
        }
    });
}

function newBag() {
    const letters = [];
    Object.keys(COUNTS).forEach(function (letter) {
        for (let k = 0; k < COUNTS[letter]; k++) {
            letters.push(letter);
        }
    });
    for (let i = letters.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [letters[i], letters[j]] = [letters[j], letters[i]];
    }
    return letters;
}

function refill(rack) {
    while (rack.length < RACK && bag.length > 0) {
        rack.push(bag.pop());
    }
}

function inside(r, c) {
    return r >= 0 && r < SIZE && c >= 0 && c < SIZE;
}

// --- Checking and scoring a move -----------------------------------------------------------

// A move is a list of letters put on empty squares: { r, c, letter }. This
// finds every word it makes, checks them, and adds up the points. It gives
// { ok, points, words } or { ok: false, why }.
function evaluateMove(placed) {
    if (placed.length === 0) {
        return { ok: false, why: "" };
    }
    const at = new Map(placed.map(function (p) { return [p.r + "," + p.c, p.letter]; }));
    const letterAt = function (r, c) {
        return inside(r, c) ? at.get(r + "," + c) || board[r][c] : null;
    };
    const sameRow = placed.every(function (p) { return p.r === placed[0].r; });
    const sameCol = placed.every(function (p) { return p.c === placed[0].c; });
    if (!sameRow && !sameCol) {
        return { ok: false, why: "Put your letters in one row or one column." };
    }
    // The word along a line through a square: back to its first letter,
    // then forward to its last.
    const wordAt = function (r, c, dr, dc) {
        while (letterAt(r - dr, c - dc)) {
            r -= dr;
            c -= dc;
        }
        const cells = [];
        while (letterAt(r, c)) {
            cells.push({ r: r, c: c, letter: letterAt(r, c), isNew: at.has(r + "," + c) });
            r += dr;
            c += dc;
        }
        return cells;
    };
    // The main word goes the way the letters are laid; for one letter, the
    // way that makes a word.
    let dr = sameRow ? 0 : 1;
    let dc = sameRow ? 1 : 0;
    if (placed.length === 1 && wordAt(placed[0].r, placed[0].c, 0, 1).length < 2) {
        dr = 1;
        dc = 0;
    }
    const main = wordAt(placed[0].r, placed[0].c, dr, dc);
    // No gaps: every new letter must be in the main word.
    if (!placed.every(function (p) { return main.some(function (m) { return m.r === p.r && m.c === p.c; }); })) {
        return { ok: false, why: "Your letters must make one word, with no gaps." };
    }
    const found = main.length >= 2 ? [main] : [];
    placed.forEach(function (p) {
        const cross = wordAt(p.r, p.c, dc, dr);
        if (cross.length >= 2) {
            found.push(cross);
        }
    });
    if (found.length === 0) {
        return { ok: false, why: "A word needs at least two letters." };
    }
    // The first word covers the middle; later ones touch a letter already there.
    const empty = board.every(function (row) { return row.every(function (x) { return !x; }); });
    if (empty) {
        if (!at.has(MIDDLE + "," + MIDDLE)) {
            return { ok: false, why: "The first word must cover the gold square in the middle." };
        }
    } else if (!found.some(function (cells) { return cells.some(function (x) { return !x.isNew; }); })) {
        return { ok: false, why: "Your word must touch a word on the board." };
    }
    let points = 0;
    const list = [];
    for (const cells of found) {
        const text = cells.map(function (x) { return x.letter; }).join("");
        if (!words.has(text)) {
            return { ok: false, why: "\"" + text.toUpperCase() + "\" isn't in the word list." };
        }
        // Bonus squares count only for letters put on them in this move.
        let sum = 0;
        let times = 1;
        cells.forEach(function (x) {
            const b = x.isNew ? bonus[x.r][x.c] : "";
            sum += VALUES[x.letter] * (b === "dl" ? 2 : b === "tl" ? 3 : 1);
            if (b === "dw" || b === "start") {
                times *= 2;
            }
        });
        points += sum * times;
        list.push(text);
    }
    if (placed.length === RACK) {
        points += FULL_RACK_BONUS;
    }
    return { ok: true, points: points, words: list };
}

// --- The computer's moves ----------------------------------------------------------------

// Every move the computer can make with its letters. Along every row and
// column, from every square that starts a word, it lays letters one by one,
// and only goes on while the letters so far start some word.
function allMoves(rack) {
    const moves = [];
    [[0, 1], [1, 0]].forEach(function ([dr, dc]) {
        for (let line = 0; line < SIZE; line++) {
            for (let start = 0; start < SIZE; start++) {
                const r0 = dr ? start : line;
                const c0 = dr ? line : start;
                if (inside(r0 - dr, c0 - dc) && board[r0 - dr][c0 - dc]) {
                    continue;   // a word can't start just after a letter
                }
                extend(r0, c0, dr, dc, "", rack.slice(), [], moves);
            }
        }
    });
    return moves;
}

function extend(r, c, dr, dc, sofar, rack, placed, moves) {
    if (!inside(r, c)) {
        return;
    }
    const tryLetter = function (letter, isNew) {
        const word = sofar + letter;
        if (!words.has(word) && !prefixes.has(word)) {
            return;
        }
        const next = isNew ? placed.concat([{ r: r, c: c, letter: letter }]) : placed;
        const ends = !inside(r + dr, c + dc) || !board[r + dr][c + dc];
        if (ends && words.has(word) && next.length > 0) {
            const result = evaluateMove(next);
            if (result.ok) {
                moves.push({ placed: next, points: result.points, words: result.words });
            }
        }
        if (prefixes.has(word)) {
            const rest = isNew ? rack.filter(function (x, k) { return k !== rack.indexOf(letter); }) : rack;
            extend(r + dr, c + dc, dr, dc, word, rest, next, moves);
        }
    };
    if (board[r][c]) {
        tryLetter(board[r][c], false);
        return;
    }
    new Set(rack).forEach(function (letter) {
        tryLetter(letter, true);
    });
}

// The best move scores most. Medium and easy take a move further down the
// list, easy preferring short words.
function computerMove(level) {
    const moves = allMoves(racks.them).sort(function (a, b) { return b.points - a.points; });
    if (moves.length === 0) {
        return null;
    }
    if (level === "hard") {
        return moves[0];
    }
    if (level === "medium") {
        return moves[Math.floor(moves.length * 0.2 * Math.random())];
    }
    const short = moves.filter(function (m) { return m.placed.length <= 3; });
    const list = short.length ? short : moves;
    return list[Math.floor(list.length * (0.3 + 0.5 * Math.random()))];
}

// --- Turns --------------------------------------------------------------------------------

function newGame() {
    game++;
    makeBonuses();
    board = [];
    for (let r = 0; r < SIZE; r++) {
        board.push(new Array(SIZE).fill(null));
    }
    bag = newBag();
    racks = { you: [], them: [] };
    refill(racks.you);
    refill(racks.them);
    score = { you: 0, them: 0 };
    fresh = [];
    picked = -1;
    lastMove = [];
    turn = "you";
    passes = 0;
    over = false;
    say("Your turn: make a word over the gold square.");
    show();
}

function say(text) {
    statusText.textContent = text;
}

// Play your letters, if they make a good move.
function playYours() {
    if (turn !== "you" || over) {
        return;
    }
    const result = evaluateMove(fresh);
    if (!result.ok) {
        say(result.why);
        return;
    }
    fresh.forEach(function (p) { board[p.r][p.c] = p.letter; });
    racks.you = racks.you.filter(function (x, k) { return !fresh.some(function (p) { return p.from === k; }); });
    refill(racks.you);
    score.you += result.points;
    say("You played " + result.words.map(function (w) { return w.toUpperCase(); }).join(", ") + " for " + result.points + " points." +
        (fresh.length === RACK ? " All six letters! 🎉" : ""));
    fresh = [];
    picked = -1;
    passes = 0;
    chime();
    endTurn();
}

function computerTurn() {
    const move = computerMove(levelSelect.value);
    if (!move) {
        if (bag.length >= RACK) {
            swapLetters("them");
            say("The computer swaps its letters.");
        } else {
            passes++;
            say("The computer passes.");
        }
        endTurn();
        return;
    }
    move.placed.forEach(function (p) {
        board[p.r][p.c] = p.letter;
        racks.them.splice(racks.them.indexOf(p.letter), 1);
    });
    refill(racks.them);
    score.them += move.points;
    lastMove = move.placed;
    passes = 0;
    say("The computer played " + move.words.map(function (w) { return w.toUpperCase(); }).join(", ") + " for " + move.points + " points. Your turn.");
    chime();
    endTurn();
}

// The game ends when the bag is empty and a hand is used up, or when
// nobody has played for two rounds.
function endTurn() {
    const player = turn;
    if ((bag.length === 0 && racks[player].length === 0) || passes >= 4) {
        finish(bag.length === 0 && racks[player].length === 0 ? player : null);
        return;
    }
    turn = player === "you" ? "them" : "you";
    show();
    if (turn === "them") {
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game) {
                computerTurn();
            }
        }, COMPUTER_PAUSE);
    }
}

// Letters left in a hand are taken off its score, and given to the player
// who used up their hand.
function finish(out) {
    over = true;
    const left = { you: handValue(racks.you), them: handValue(racks.them) };
    score.you -= left.you;
    score.them -= left.them;
    if (out) {
        score[out] += left.you + left.them;
    }
    const text = score.you > score.them ? "You win, " + score.you + " to " + score.them + "! 🎉" :
        score.you < score.them ? "The computer wins, " + score.them + " to " + score.you + "." : "A tie, " + score.you + " each!";
    say("Game over. " + text);
    show();
}

function handValue(rack) {
    return rack.reduce(function (sum, x) { return sum + VALUES[x]; }, 0);
}

function swapLetters(player) {
    bag.push.apply(bag, racks[player]);
    racks[player] = [];
    for (let i = bag.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [bag[i], bag[j]] = [bag[j], bag[i]];
    }
    refill(racks[player]);
    passes++;
}

// --- Your taps ------------------------------------------------------------------------------

function tapRack(k) {
    if (turn !== "you" || over || fresh.some(function (p) { return p.from === k; })) {
        return;
    }
    picked = picked === k ? -1 : k;
    show();
}

function tapSquare(r, c) {
    if (turn !== "you" || over) {
        return;
    }
    const mine = fresh.findIndex(function (p) { return p.r === r && p.c === c; });
    if (mine >= 0) {
        fresh.splice(mine, 1);   // back to the rack
    } else if (!board[r][c] && picked >= 0) {
        fresh.push({ r: r, c: c, letter: racks.you[picked], from: picked });
        picked = -1;
        click();
    }
    preview();
    show();
}

// While you lay letters, the Play button shows what they are worth.
function preview() {
    const result = evaluateMove(fresh);
    if (fresh.length === 0) {
        say("Your turn.");
    } else if (result.ok) {
        say(result.words.map(function (w) { return w.toUpperCase(); }).join(", ") + ": " + result.points + " points.");
    } else if (result.why) {
        say(result.why);
    }
}

function recall() {
    fresh = [];
    picked = -1;
    say("Your turn.");
    show();
}

function mix() {
    if (fresh.length > 0 || turn !== "you") {
        return;
    }
    for (let i = racks.you.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [racks.you[i], racks.you[j]] = [racks.you[j], racks.you[i]];
    }
    picked = -1;
    show();
}

// --- Sound -----------------------------------------------------------------------------------

let audio = null;

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

function tone(f, seconds, loudness, delay) {
    if (!audio) {
        return;
    }
    const start = audio.currentTime + (delay || 0);
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = "triangle";
    osc.frequency.value = f;
    volume.gain.setValueAtTime(loudness, start);
    volume.gain.exponentialRampToValueAtTime(0.001, start + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(start);
    osc.stop(start + seconds);
}

function click() {
    tone(900, 0.05, 0.12);
}

function chime() {
    tone(660, 0.15, 0.12);
    tone(990, 0.2, 0.1, 0.08);
}

// --- Showing it --------------------------------------------------------------------------------

function tileHtml(letter) {
    return '<span class="tile">' + letter.toUpperCase() + "<small>" + VALUES[letter] + "</small></span>";
}

function show() {
    boardBox.innerHTML = "";
    for (let r = 0; r < SIZE; r++) {
        for (let c = 0; c < SIZE; c++) {
            const square = document.createElement("button");
            square.type = "button";
            square.className = "square" + (bonus[r][c] ? " " + bonus[r][c] : "");
            const mine = fresh.find(function (p) { return p.r === r && p.c === c; });
            const letter = board[r][c] || (mine && mine.letter);
            if (letter) {
                square.innerHTML = tileHtml(letter);
                const tile = square.firstChild;
                if (mine) {
                    tile.classList.add("new");
                } else if (lastMove.some(function (p) { return p.r === r && p.c === c; })) {
                    tile.classList.add("last");
                }
                square.setAttribute("aria-label", letter.toUpperCase());
            } else {
                square.setAttribute("aria-label", { dl: "double letter", tl: "triple letter", dw: "double word", start: "start, double word" }[bonus[r][c]] || "empty");
            }
            square.addEventListener("click", function () {
                startAudio();
                tapSquare(r, c);
            });
            boardBox.appendChild(square);
        }
    }
    rackBox.innerHTML = "";
    racks.you.forEach(function (letter, k) {
        if (fresh.some(function (p) { return p.from === k; })) {
            return;   // it's on the board
        }
        const button = document.createElement("button");
        button.type = "button";
        button.className = k === picked ? "picked" : "";
        button.setAttribute("aria-label", letter.toUpperCase() + ", " + VALUES[letter] + " points");
        button.innerHTML = tileHtml(letter);
        button.addEventListener("click", function () {
            startAudio();
            tapRack(k);
        });
        rackBox.appendChild(button);
    });
    const mineTurn = turn === "you" && !over && words !== null;
    const result = fresh.length ? evaluateMove(fresh) : { ok: false };
    playButton.disabled = !mineTurn || !result.ok;
    playButton.textContent = result.ok ? "Play: " + result.points : "Play";
    recallButton.disabled = !mineTurn || fresh.length === 0;
    mixButton.disabled = !mineTurn || fresh.length > 0;
    swapButton.disabled = !mineTurn || fresh.length > 0 || bag.length < RACK;
    passButton.disabled = !mineTurn;
    document.getElementById("score-you").textContent = score.you;
    document.getElementById("score-them").textContent = score.them;
    bagText.textContent = bag.length + " letters in the bag";
}

playButton.addEventListener("click", playYours);
recallButton.addEventListener("click", recall);
mixButton.addEventListener("click", mix);
swapButton.addEventListener("click", function () {
    if (turn === "you" && !over && bag.length >= RACK) {
        recall();
        swapLetters("you");
        say("You swapped your letters.");
        endTurn();
    }
});
passButton.addEventListener("click", function () {
    if (turn === "you" && !over) {
        recall();
        passes++;
        say("You pass.");
        endTurn();
    }
});
restartButton.addEventListener("click", newGame);

// --- Start --------------------------------------------------------------------------------------

makeBonuses();
board = Array.from({ length: SIZE }, function () { return new Array(SIZE).fill(null); });
show();
loadWords().then(newGame).catch(function () {
    say("The word list couldn't be loaded. Check your connection, and reload the page.");
});
