/*
 * Backgammon: race your 15 checkers round the board and off it, before the
 * other player does. You are white, the computer (or a friend) black.
 *
 * The board has 24 points. Each player counts them from their own side:
 * white's 1 point is black's 24 point. A player moves from their 24 point
 * towards their 1 point, then off the board. So the game thinks in "pips"
 * for one side at a time, and turns them into a place on the board only
 * when it needs one.
 */

// --- Settings ------------------------------------------------------------

const WHITE = 1;
const BLACK = -1;
const CHECKERS = 15;
const MOVE_PAUSE = 550;      // ms between the computer's moves
const END_PAUSE = 700;       // ms before the turn passes, after your last move

// How the computer plays at each level: how much luck it adds to its
// choice, and whether it works out the chance that a blot is hit.
const LEVELS = {
    easy: { noise: 25, shots: false },
    medium: { noise: 3, shots: false },
    hard: { noise: 0, shots: true }
};

// --- The board on the canvas ---------------------------------------------

const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");
const WIDTH = canvas.width;
const HEIGHT = canvas.height;
const FRAME = 16;            // the wooden frame
const PW = 44;               // the width of a point
const LEFT = FRAME;          // the left half of the board
const BAR_X = LEFT + 6 * PW; // the bar in the middle
const BAR_W = 44;
const RIGHT = BAR_X + BAR_W; // the right half
const TRAY_X = RIGHT + 6 * PW + 8;
const TRAY_W = WIDTH - FRAME - TRAY_X;
const PH = 205;              // the height of a point
const R = 20;                // the radius of a checker

const statusText = document.getElementById("status");
const rollButton = document.getElementById("roll");
const undoButton = document.getElementById("undo");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

// A position: board[i] is the point that is white's pip i + 1. Plus numbers
// are white checkers, minus numbers black ones. bar and off count the
// checkers of each side that are hit, and taken off.
let pos = null;
let turn = WHITE;
let dice = [];           // the two dice rolled
let left = [];           // the dice still to play: four of them for a double
let phase = "roll";      // "roll", "moving", "computer", "over"
let selected = null;     // the pip of the checker you have picked, or null
let legal = [];          // the moves you may make now
let history = [];        // positions before each of your moves, for Undo
let arrows = [];         // the other player's last moves, drawn on the board
let score = { [WHITE]: 0, [BLACK]: 0 };
let game = 0;            // goes up with every new game, to stop old timers
let endTimer = null;
let audio = null;

function startPosition() {
    const board = new Array(24).fill(0);
    // White: 2 on the 24 point, 5 on the 13, 3 on the 8 and 5 on the 6.
    // Black the same, from its own side.
    [[24, 2], [13, 5], [8, 3], [6, 5]].forEach(function ([pip, n]) {
        board[index(WHITE, pip)] = n;
        board[index(BLACK, pip)] = -n;
    });
    return { board: board, bar: { [WHITE]: 0, [BLACK]: 0 }, off: { [WHITE]: 0, [BLACK]: 0 } };
}

// --- Pips ----------------------------------------------------------------

// Where a side's pip is on the board.
function index(side, pip) {
    return side === WHITE ? pip - 1 : 24 - pip;
}

// The side's pip for a place on the board.
function pipOf(side, i) {
    return side === WHITE ? i + 1 : 24 - i;
}

// How many of the side's checkers are on its pip: minus for the other side's.
function own(p, side, pip) {
    return p.board[index(side, pip)] * side;
}

function copy(p) {
    return { board: p.board.slice(), bar: { ...p.bar }, off: { ...p.off } };
}

// --- The rules -----------------------------------------------------------

// A point the side may land on: not two or more of the other side's.
function open(p, side, pip) {
    return own(p, side, pip) >= -1;
}

// Every checker home: in the last six points, none on the bar.
function allHome(p, side) {
    if (p.bar[side] > 0) {
        return false;
    }
    for (let pip = 7; pip <= 24; pip++) {
        if (own(p, side, pip) > 0) {
            return false;
        }
    }
    return true;
}

// The moves one die allows, each { from, to, die }. From 25 is the bar,
// and to 0 is off the board.
function singleMoves(p, side, die) {
    const moves = [];
    // A checker on the bar must come in first, in the other side's home.
    if (p.bar[side] > 0) {
        if (open(p, side, 25 - die)) {
            moves.push({ from: 25, to: 25 - die, die: die });
        }
        return moves;
    }
    const home = allHome(p, side);
    for (let pip = 24; pip >= 1; pip--) {
        if (own(p, side, pip) <= 0) {
            continue;
        }
        const to = pip - die;
        if (to >= 1) {
            if (open(p, side, to)) {
                moves.push({ from: pip, to: to, die: die });
            }
        } else if (home && (to === 0 || !furtherBack(p, side, pip))) {
            // Off: with the exact number, or a bigger one from the furthest point.
            moves.push({ from: pip, to: 0, die: die });
        }
    }
    return moves;
}

// Is there a checker of the side further from home than the pip?
function furtherBack(p, side, pip) {
    for (let q = pip + 1; q <= 24; q++) {
        if (own(p, side, q) > 0) {
            return true;
        }
    }
    return false;
}

// The position after a move. A single checker of the other side where the
// move lands is hit, and goes to the bar.
function apply(p, side, move) {
    const next = copy(p);
    if (move.from === 25) {
        next.bar[side]--;
    } else {
        next.board[index(side, move.from)] -= side;
    }
    if (move.to === 0) {
        next.off[side]++;
    } else {
        const i = index(side, move.to);
        if (next.board[i] === -side) {
            next.board[i] = 0;
            next.bar[-side]++;
        }
        next.board[i] += side;
    }
    return next;
}

// A short text for a position, to notice when two are the same.
function key(p) {
    return p.board.join(",") + "|" + p.bar[WHITE] + "," + p.bar[BLACK] + "|" + p.off[WHITE] + "," + p.off[BLACK];
}

// The dice that are left, without one of them.
function without(dice, k) {
    return dice.slice(0, k).concat(dice.slice(k + 1));
}

// The most dice the side can still use. A player must use as many as they
// can, so a move is only allowed if this many can still be played after it.
function maxUse(p, side, dice, memo = new Map()) {
    if (dice.length === 0) {
        return 0;
    }
    const k = key(p) + "|" + dice.join(",");
    if (memo.has(k)) {
        return memo.get(k);
    }
    let best = 0;
    const tried = new Set();
    for (let d = 0; d < dice.length && best < dice.length; d++) {
        if (tried.has(dice[d])) {
            continue;
        }
        tried.add(dice[d]);
        for (const move of singleMoves(p, side, dice[d])) {
            const next = apply(p, side, move);
            // Taking off the last checker wins: that counts as using every die.
            const used = next.off[side] === CHECKERS ? dice.length : 1 + maxUse(next, side, without(dice, d), memo);
            best = Math.max(best, used);
            if (best === dice.length) {
                break;
            }
        }
    }
    memo.set(k, best);
    return best;
}

// The moves the side may make now, with these dice left: the ones after
// which it can still use as many dice as possible. If only one of two
// different dice can be used, it must be the bigger one, if that works.
function legalMoves(p, side, dice) {
    const memo = new Map();
    const most = maxUse(p, side, dice, memo);
    if (most === 0) {
        return [];
    }
    let moves = [];
    const tried = new Set();
    dice.forEach(function (die, d) {
        if (tried.has(die)) {
            return;
        }
        tried.add(die);
        singleMoves(p, side, die).forEach(function (move) {
            const next = apply(p, side, move);
            if ((next.off[side] === CHECKERS ? dice.length : 1 + maxUse(next, side, without(dice, d), memo)) === most) {
                moves.push(move);
            }
        });
    });
    if (most === 1 && dice.length === 2 && dice[0] !== dice[1]) {
        const big = Math.max(dice[0], dice[1]);
        if (moves.some(function (m) { return m.die === big; })) {
            moves = moves.filter(function (m) { return m.die === big; });
        }
    }
    return moves;
}

// Every whole turn the side can play: { moves, pos }, each ending in a
// different position.
function turns(p, side, dice) {
    const found = new Map();
    function walk(q, rest, done) {
        const moves = legalMoves(q, side, rest);
        if (moves.length === 0) {
            const k = key(q);
            if (!found.has(k)) {
                found.set(k, { moves: done, pos: q });
            }
            return;
        }
        moves.forEach(function (move) {
            walk(apply(q, side, move), without(rest, rest.indexOf(move.die)), done.concat([move]));
        });
    }
    walk(p, dice, []);
    return Array.from(found.values());
}

// --- The computer --------------------------------------------------------

// How far the side still has to go: every checker's pip, 25 for the bar.
function pipCount(p, side) {
    let total = p.bar[side] * 25;
    for (let pip = 1; pip <= 24; pip++) {
        total += Math.max(0, own(p, side, pip)) * pip;
    }
    return total;
}

// The furthest-back pip of the side's checkers: 25 for the bar, 0 if all off.
function furthest(p, side) {
    if (p.bar[side] > 0) {
        return 25;
    }
    for (let pip = 24; pip >= 1; pip--) {
        if (own(p, side, pip) > 0) {
            return pip;
        }
    }
    return 0;
}

// Can the two sides still hit each other? My pip p is the other side's pip
// 25 - p, so they have passed each other when the two furthest add up to 25
// or less.
function contact(p, side) {
    return furthest(p, side) + furthest(p, -side) > 25;
}

// How far each of the other side's checkers is behind my pip: it can hit a
// blot there with that number.
function hitDistances(p, side, pip) {
    const them = -side;
    const target = 25 - pip;
    const distances = [];
    if (p.bar[them] > 0) {
        distances.push(25 - target);
    }
    for (let q = target + 1; q <= 24; q++) {
        if (own(p, them, q) > 0) {
            distances.push(q - target);
        }
    }
    return distances;
}

// Of the 36 rolls of two dice, how many could hit a blot on my pip, with
// one die, or both added up. Points in the way are not checked.
function shots(p, side, pip) {
    const distances = hitDistances(p, side, pip);
    let count = 0;
    for (let a = 1; a <= 6; a++) {
        for (let b = 1; b <= 6; b++) {
            const reach = a === b ? [a, 2 * a, 3 * a, 4 * a] : [a, b, a + b];
            if (reach.some(function (r) { return distances.includes(r); })) {
                count++;
            }
        }
    }
    return count;
}

// How good a position is for the side: more is better.
function evaluate(p, side, level) {
    if (p.off[side] === CHECKERS) {
        return 100000;
    }
    const them = -side;
    // The race: being ahead in pips is good.
    let value = pipCount(p, them) - pipCount(p, side);
    if (!contact(p, side)) {
        return value + p.off[side];
    }
    let run = 0;
    let longest = 0;
    for (let pip = 1; pip <= 24; pip++) {
        const n = own(p, side, pip);
        if (n >= 2) {
            // A made point: two or more checkers, safe, and a wall for the
            // other side. Best in the home board, and on the 7 point.
            value += pip <= 3 ? 3 : pip <= 6 ? 4 : pip === 7 ? 3 : pip >= 19 ? 2 : 1;
            run++;
            longest = Math.max(longest, run);
        } else {
            run = 0;
            if (n === 1) {
                // A blot: it may be hit, and then has to start again.
                if (level.shots) {
                    value -= shots(p, side, pip) / 36 * (25 - pip + 8);
                } else if (hitDistances(p, side, pip).some(function (d) { return d <= 12; })) {
                    value -= 4;
                }
            }
        }
    }
    // Made points in a row, a prime, are hard to get past.
    value += longest * longest * 0.8;
    // The other side on the bar has to come in past my home board.
    if (p.bar[them] > 0) {
        let closed = 0;
        for (let pip = 1; pip <= 6; pip++) {
            if (own(p, side, pip) >= 2) {
                closed++;
            }
        }
        value += p.bar[them] * (3 + (level.shots ? closed * 1.5 : 0));
    }
    return value;
}

// The computer tries every whole turn, and keeps the one that leaves the
// best position. The easy computer adds a lot of luck to its choice.
function chooseTurn(p, side, dice, levelName) {
    const level = LEVELS[levelName];
    let best = null;
    let bestValue = -Infinity;
    turns(p, side, dice).forEach(function (t) {
        const value = evaluate(t.pos, side, level) + (Math.random() * 2 - 1) * level.noise;
        if (value > bestValue) {
            bestValue = value;
            best = t;
        }
    });
    return best ? best.moves : [];
}

// --- The game ------------------------------------------------------------

function computerPlays(side) {
    return side === BLACK && modeSelect.value !== "pvp";
}

function names() {
    return modeSelect.value === "pvp" ? { [WHITE]: "White", [BLACK]: "Black" } : { [WHITE]: "You", [BLACK]: "The computer" };
}

function rollDie() {
    return 1 + Math.floor(Math.random() * 6);
}

function newGame() {
    game++;
    clearTimeout(endTimer);
    pos = startPosition();
    selected = null;
    history = [];
    arrows = [];
    legal = [];
    showScore();
    // Each player rolls one die: the higher one starts, with both dice.
    let a = rollDie();
    let b = rollDie();
    while (a === b) {
        a = rollDie();
        b = rollDie();
    }
    turn = a > b ? WHITE : BLACK;
    dice = [a, b];
    left = [a, b];
    const n = names();
    statusText.textContent = (n[WHITE] === "You" ? "You rolled " : "White rolled ") + a + ", " +
        n[BLACK].toLowerCase() + " " + b + ": " + (turn === WHITE ? n[WHITE].toLowerCase() : n[BLACK].toLowerCase()) + " " +
        (n[turn] === "You" ? "start." : "starts.");
    rattle();
    startMoving();
}

// The dice are rolled: the player moves, or the computer plays.
function startMoving() {
    history = [];
    selected = null;
    if (computerPlays(turn)) {
        phase = "computer";
        updateButtons();
        draw();
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game) {
                computerTurn();
            }
        }, 900);
        return;
    }
    phase = "moving";
    legal = legalMoves(pos, turn, left);
    if (legal.length === 0) {
        say(names()[turn] + " can't move with " + dice.join(" and ") + ".");
        endTurnSoon(1500);
    } else if (pos.bar[turn] > 0) {
        selected = 25;   // a checker on the bar must come in first
    }
    updateButtons();
    draw();
}

function say(text) {
    statusText.textContent = text;
}

// The next player's turn.
function nextTurn() {
    turn = -turn;
    selected = null;
    legal = [];
    if (computerPlays(turn)) {
        roll();
        return;
    }
    phase = "roll";
    say(modeSelect.value === "pvp" ? names()[turn] + " to roll." : "Your turn: roll the dice.");
    updateButtons();
    draw();
}

function roll() {
    if (phase === "over") {
        return;
    }
    startAudio();
    const a = rollDie();
    const b = rollDie();
    dice = [a, b];
    left = a === b ? [a, a, a, a] : [a, b];
    if (!computerPlays(turn)) {
        arrows = [];
        say(names()[turn] + " rolled " + a + " and " + b + (a === b ? ": a double, played four times." : "."));
    } else {
        say(names()[turn] + " rolled " + a + " and " + b + ".");
    }
    rattle();
    startMoving();
}

// The computer plays its turn one move at a time, so you can follow it.
function computerTurn() {
    const moves = chooseTurn(pos, turn, left, modeSelect.value);
    if (moves.length === 0) {
        say("The computer can't move with " + dice.join(" and ") + ".");
        endTurnSoon(1200);
        return;
    }
    arrows = [];
    const thisGame = game;
    let k = 0;
    function next() {
        if (thisGame !== game) {
            return;
        }
        const move = moves[k];
        arrows.push({ side: turn, from: move.from, to: move.to });
        play(move);
        k++;
        if (phase === "over") {
            return;
        }
        if (k < moves.length) {
            setTimeout(next, MOVE_PAUSE);
        } else {
            endTurnSoon(400);
        }
    }
    next();
}

// Make a move: the dice that is used is gone, and the game may be won.
function play(move) {
    pos = apply(pos, turn, move);
    left = without(left, left.indexOf(move.die));
    clack();
    if (pos.off[turn] === CHECKERS) {
        win(turn);
        return;
    }
    draw();
}

// After your last move, wait a moment before the turn passes, so Undo can
// still take it back.
function endTurnSoon(ms) {
    clearTimeout(endTimer);
    const thisGame = game;
    endTimer = setTimeout(function () {
        if (thisGame === game && phase !== "over") {
            nextTurn();
        }
    }, ms);
}

// A win is worth 1, a gammon 2 (the loser has taken none off) and a
// backgammon 3 (and still has a checker on the bar or in the winner's home).
function points(p, winner) {
    const loser = -winner;
    if (p.off[loser] > 0) {
        return 1;
    }
    let backgammon = p.bar[loser] > 0;
    for (let pip = 19; pip <= 24; pip++) {
        if (own(p, loser, pip) > 0) {
            backgammon = true;
        }
    }
    return backgammon ? 3 : 2;
}

function win(side) {
    clearTimeout(endTimer);
    phase = "over";
    legal = [];
    selected = null;
    const n = points(pos, side);
    score[side] += n;
    showScore();
    const kind = n === 3 ? " a backgammon" : n === 2 ? " a gammon" : "";
    const who = names()[side];
    say((who === "You" ? "You win" : who + " wins") + kind + ": " + n + (n === 1 ? " point." : " points.") +
        (who === "You" ? " 🎉" : "") + " Press New game to play again.");
    updateButtons();
    draw();
}

function showScore() {
    document.getElementById("score-white").textContent = score[WHITE];
    document.getElementById("score-black").textContent = score[BLACK];
    document.getElementById("name-white").textContent = names()[WHITE];
    document.getElementById("name-black").textContent = modeSelect.value === "pvp" ? "Black" : "Computer";
}

function updateButtons() {
    const human = !computerPlays(turn);
    rollButton.disabled = !(phase === "roll" && human);
    undoButton.disabled = !(phase === "moving" && history.length > 0);
}

// --- Your moves ----------------------------------------------------------

function movesFrom(pip) {
    return legal.filter(function (m) { return m.from === pip; });
}

// You click a place on the board: pick a checker, or move the one picked.
function clickAt(spot) {
    if (phase === "roll" && !computerPlays(turn)) {
        roll();
        return;
    }
    if (phase !== "moving" || spot === null) {
        return;
    }
    // The place as the player's own pip: 25 the bar, 0 off the board.
    const pip = spot === "bar" ? 25 : spot === "off" ? 0 : pipOf(turn, spot);
    if (selected !== null) {
        // Bearing off with either die: use the smaller one that works.
        const moves = movesFrom(selected).filter(function (m) { return m.to === pip; })
            .sort(function (a, b) { return a.die - b.die; });
        if (moves.length > 0) {
            makeMove(moves[0]);
            return;
        }
    }
    selected = pip > 0 && movesFrom(pip).length > 0 ? pip : null;
    draw();
}

function makeMove(move) {
    history.push({ pos: pos, left: left });
    play(move);
    if (phase === "over") {
        return;
    }
    legal = legalMoves(pos, turn, left);
    selected = pos.bar[turn] > 0 && legal.length > 0 ? 25 : null;
    if (legal.length === 0) {
        endTurnSoon(END_PAUSE);
    }
    updateButtons();
    draw();
}

function undo() {
    if (phase !== "moving" || history.length === 0) {
        return;
    }
    clearTimeout(endTimer);
    const last = history.pop();
    pos = last.pos;
    left = last.left;
    legal = legalMoves(pos, turn, left);
    selected = pos.bar[turn] > 0 ? 25 : null;
    updateButtons();
    draw();
}

// --- Sound ---------------------------------------------------------------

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

// Dice rattling in a cup: a few quick clicks.
function rattle() {
    for (let k = 0; k < 5; k++) {
        tone("square", 700 + Math.random() * 600, 300, 0.03, 0.05, k * 0.05);
    }
}

// A checker put down on the board.
function clack() {
    tone("triangle", 900, 500, 0.06, 0.2);
}

// --- Drawing -------------------------------------------------------------

// Where a point is: the middle of its x, and if it hangs from the top.
function pointPlace(i) {
    const pip = i + 1;   // white's pip
    if (pip <= 6) {
        return { x: RIGHT + (6 - pip) * PW + PW / 2, top: false };
    }
    if (pip <= 12) {
        return { x: LEFT + (12 - pip) * PW + PW / 2, top: false };
    }
    if (pip <= 18) {
        return { x: LEFT + (pip - 13) * PW + PW / 2, top: true };
    }
    return { x: RIGHT + (pip - 19) * PW + PW / 2, top: true };
}

// Where the k-th checker of a stack of n on a point is. A tall stack is
// squeezed, so it stays on its point.
function checkerPlace(i, k, n) {
    const place = pointPlace(i);
    const step = n > 5 ? (PH - 2 * R) / (n - 1) : 2 * R;
    const y = place.top ? FRAME + R + k * step : HEIGHT - FRAME - R - k * step;
    return { x: place.x, y: y };
}

// Where a side's checkers on the bar are: white above the middle, black below.
function barPlace(side, k) {
    const x = BAR_X + BAR_W / 2;
    return side === WHITE ? { x: x, y: HEIGHT / 2 - 40 - k * 2 * R } : { x: x, y: HEIGHT / 2 + 40 + k * 2 * R };
}

// Where a pip of the side is drawn: its top checker, or where the next one
// would go. Used for the arrows and the highlights.
function spotPlace(side, pip, next) {
    if (pip === 25) {
        return barPlace(side, 0);
    }
    if (pip === 0) {
        return { x: TRAY_X + TRAY_W / 2, y: side === WHITE ? HEIGHT - FRAME - 60 : FRAME + 60 };
    }
    const i = index(side, pip);
    const n = Math.abs(pos.board[i]);
    const k = next ? (pos.board[i] * side < 0 ? 0 : n) : Math.max(0, n - 1);
    return checkerPlace(i, k, Math.max(n, k + 1));
}

function drawBoard() {
    // The wooden frame and the felt.
    ctx.fillStyle = "#5a3a1e";
    ctx.beginPath();
    ctx.roundRect(0, 0, WIDTH, HEIGHT, 14);
    ctx.fill();
    ctx.fillStyle = "#1f4d45";
    ctx.fillRect(LEFT, FRAME, 6 * PW, HEIGHT - 2 * FRAME);
    ctx.fillRect(RIGHT, FRAME, 6 * PW, HEIGHT - 2 * FRAME);
    // The bar and the tray: darker wood.
    ctx.fillStyle = "#4a2f17";
    ctx.fillRect(BAR_X, FRAME, BAR_W, HEIGHT - 2 * FRAME);
    ctx.fillStyle = "#3b2512";
    ctx.beginPath();
    ctx.roundRect(TRAY_X, FRAME, TRAY_W, HEIGHT - 2 * FRAME, 6);
    ctx.fill();

    // The 24 points: long triangles, in two colors in turn.
    for (let i = 0; i < 24; i++) {
        const place = pointPlace(i);
        const base = place.top ? FRAME : HEIGHT - FRAME;
        const tip = place.top ? FRAME + PH : HEIGHT - FRAME - PH;
        ctx.fillStyle = i % 2 === 0 ? "#c0503a" : "#e8d9b5";
        ctx.beginPath();
        ctx.moveTo(place.x - PW / 2 + 1, base);
        ctx.lineTo(place.x + PW / 2 - 1, base);
        ctx.lineTo(place.x, tip);
        ctx.closePath();
        ctx.fill();
        // White's pip numbers, small, in the frame.
        ctx.fillStyle = "rgba(255, 240, 210, 0.7)";
        ctx.font = "10px Arial";
        ctx.textAlign = "center";
        ctx.fillText(i + 1, place.x, place.top ? FRAME - 4 : HEIGHT - 4);
    }
}

function drawChecker(x, y, side, ring) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.3)";
    ctx.beginPath();
    ctx.arc(x + 2, y + 3, R, 0, Math.PI * 2);
    ctx.fill();
    const face = ctx.createRadialGradient(x - 6, y - 7, 3, x, y, R);
    if (side === WHITE) {
        face.addColorStop(0, "#fffaf0");
        face.addColorStop(1, "#d3c19e");
    } else {
        face.addColorStop(0, "#5a5a63");
        face.addColorStop(1, "#141418");
    }
    ctx.fillStyle = face;
    ctx.beginPath();
    ctx.arc(x, y, R, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = side === WHITE ? "rgba(120, 90, 50, 0.5)" : "rgba(255, 255, 255, 0.18)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(x, y, R - 6, 0, Math.PI * 2);
    ctx.stroke();
    if (ring) {
        ctx.strokeStyle = ring;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(x, y, R + 2, 0, Math.PI * 2);
        ctx.stroke();
    }
}

function drawCheckers() {
    const sources = new Set(legal.map(function (m) { return m.from; }));
    for (let i = 0; i < 24; i++) {
        const n = Math.abs(pos.board[i]);
        const side = Math.sign(pos.board[i]);
        for (let k = 0; k < n; k++) {
            const place = checkerPlace(i, k, n);
            let ring = null;
            if (k === n - 1 && side === turn && phase === "moving") {
                const pip = pipOf(turn, i);
                ring = pip === selected ? "#ffd23f" : sources.has(pip) && selected === null ? "rgba(255, 210, 63, 0.55)" : null;
            }
            drawChecker(place.x, place.y, side, ring);
        }
    }
    [WHITE, BLACK].forEach(function (side) {
        for (let k = 0; k < pos.bar[side]; k++) {
            const place = barPlace(side, k);
            drawChecker(place.x, place.y, side, side === turn && selected === 25 && k === pos.bar[side] - 1 ? "#ffd23f" : null);
        }
        // Checkers taken off: thin slabs in the tray.
        for (let k = 0; k < pos.off[side]; k++) {
            const y = side === WHITE ? HEIGHT - FRAME - 8 - k * 12 : FRAME + 4 + k * 12;
            ctx.fillStyle = side === WHITE ? "#efe3c8" : "#26262b";
            ctx.fillRect(TRAY_X + 5, y, TRAY_W - 10, 9);
        }
    });
}

// Where the picked checker can go: a glow on the point, or on the tray.
function drawTargets() {
    if (phase !== "moving" || selected === null) {
        return;
    }
    movesFrom(selected).forEach(function (m) {
        ctx.fillStyle = "rgba(255, 210, 63, 0.35)";
        if (m.to === 0) {
            const y = turn === WHITE ? HEIGHT / 2 : FRAME;
            ctx.fillRect(TRAY_X, y, TRAY_W, HEIGHT / 2 - FRAME);
            return;
        }
        const place = pointPlace(index(turn, m.to));
        const base = place.top ? FRAME : HEIGHT - FRAME;
        const tip = place.top ? FRAME + PH : HEIGHT - FRAME - PH;
        ctx.beginPath();
        ctx.moveTo(place.x - PW / 2 + 1, base);
        ctx.lineTo(place.x + PW / 2 - 1, base);
        ctx.lineTo(place.x, tip);
        ctx.closePath();
        ctx.fill();
        const spot = spotPlace(turn, m.to, true);
        ctx.fillStyle = "#ffd23f";
        ctx.beginPath();
        ctx.arc(spot.x, spot.y, 6, 0, Math.PI * 2);
        ctx.fill();
    });
}

// The other player's last moves, as arrows.
function drawArrows() {
    ctx.strokeStyle = "rgba(255, 210, 63, 0.8)";
    ctx.fillStyle = "rgba(255, 210, 63, 0.8)";
    ctx.lineWidth = 3;
    arrows.forEach(function (a) {
        const from = a.from === 25 ? barPlace(a.side, 0) : checkerPlace(index(a.side, a.from), 0, 1);
        const to = spotPlace(a.side, a.to, false);
        const angle = Math.atan2(to.y - from.y, to.x - from.x);
        ctx.beginPath();
        ctx.moveTo(from.x, from.y);
        ctx.lineTo(to.x, to.y);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(to.x, to.y);
        ctx.lineTo(to.x - 12 * Math.cos(angle - 0.4), to.y - 12 * Math.sin(angle - 0.4));
        ctx.lineTo(to.x - 12 * Math.cos(angle + 0.4), to.y - 12 * Math.sin(angle + 0.4));
        ctx.closePath();
        ctx.fill();
    });
}

function drawDie(x, y, size, value, used) {
    ctx.globalAlpha = used ? 0.3 : 1;
    ctx.fillStyle = turn === WHITE ? "#fffaf0" : "#2b2b30";
    ctx.strokeStyle = "rgba(0, 0, 0, 0.4)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.roundRect(x - size / 2, y - size / 2, size, size, size / 6);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = turn === WHITE ? "#222222" : "#ffffff";
    const d = size / 4;
    const dots = {
        1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]],
        4: [[-1, -1], [1, -1], [-1, 1], [1, 1]], 5: [[-1, -1], [1, -1], [0, 0], [-1, 1], [1, 1]],
        6: [[-1, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [1, 1]]
    };
    dots[value].forEach(function ([dx, dy]) {
        ctx.beginPath();
        ctx.arc(x + dx * d, y + dy * d, size / 11, 0, Math.PI * 2);
        ctx.fill();
    });
    ctx.globalAlpha = 1;
}

// The dice, on the half of the board of the player whose turn it is. Used
// dice are faded.
function drawDice() {
    if (phase === "roll" || dice.length === 0) {
        return;
    }
    const all = dice[0] === dice[1] ? [dice[0], dice[0], dice[0], dice[0]] : dice;
    const size = all.length === 4 ? 34 : 40;
    const cx = turn === WHITE ? RIGHT + 3 * PW : LEFT + 3 * PW;
    const used = all.length - left.length;
    all.forEach(function (value, k) {
        const x = cx + (k - (all.length - 1) / 2) * (size + 10);
        // Two different dice: a die is used when it is not left. A double:
        // the first ones are the used ones.
        drawDie(x, HEIGHT / 2, size, value, all.length === 2 ? !left.includes(value) : k < used);
    });
}

function draw() {
    drawBoard();
    drawTargets();
    drawCheckers();
    drawArrows();
    drawDice();
}

// --- Clicks --------------------------------------------------------------

// What is under a point on the canvas: a place on the board (0 to 23),
// "bar", "off", or null.
function spotAt(x, y) {
    if (x >= TRAY_X && x <= TRAY_X + TRAY_W) {
        return "off";
    }
    if (x >= BAR_X && x < BAR_X + BAR_W) {
        return "bar";
    }
    const top = y < HEIGHT / 2;
    let pip;
    if (x >= LEFT && x < LEFT + 6 * PW) {
        const col = Math.floor((x - LEFT) / PW);
        pip = top ? 13 + col : 12 - col;
    } else if (x >= RIGHT && x < RIGHT + 6 * PW) {
        const col = Math.floor((x - RIGHT) / PW);
        pip = top ? 19 + col : 6 - col;
    } else {
        return null;
    }
    return pip - 1;
}

canvas.addEventListener("click", function (event) {
    startAudio();
    const box = canvas.getBoundingClientRect();
    const x = (event.clientX - box.left) * WIDTH / box.width;
    const y = (event.clientY - box.top) * HEIGHT / box.height;
    clickAt(spotAt(x, y));
});

rollButton.addEventListener("click", roll);
undoButton.addEventListener("click", undo);
restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", function () {
    score = { [WHITE]: 0, [BLACK]: 0 };
    newGame();
});

// --- Start ---------------------------------------------------------------

newGame();
