/*
 * Hnefatafl, "Viking chess": the board game the Vikings played, long
 * before chess came to the north. The defenders (white) have a king in the
 * middle, and want to get him to a corner. The attackers (dark) are twice
 * as many, and want to catch him.
 *
 *   - Every piece moves like a rook in chess: any distance in a straight
 *     line, but not over other pieces.
 *   - Only the king may stop on the throne in the middle, and on the
 *     corners. Other pieces may pass over the empty throne.
 *   - Trap an enemy piece between two of your own to capture it. The
 *     corners and the empty throne count as enemies for both sides, and
 *     the king helps capture.
 *   - The king is caught when attackers are on all four sides of him, or
 *     on three sides and the throne. On the edge he can't be caught.
 *
 * These are simple rules, close to the ones called Fetlar Hnefatafl.
 * The computer looks one move ahead (easy) or two (hard), with the same
 * alpha-beta search as in Checkers.
 */

// --- Settings ------------------------------------------------------------

const SIZE = 11;
const THRONE = 60;                   // the square in the middle
const CORNERS = [0, 10, 110, 120];
const DRAW_MOVES = 100;              // 50 moves each without a capture is a draw
const COMPUTER_DELAY = 500;          // ms before the computer moves
const WIN = 100000;
const HARD_DEPTH = 3;                // moves the hard computer looks ahead...
const THINK_TIME = 800;              // ...if it can in this many ms
const NAMES = { attackers: "The attackers", defenders: "The defenders" };

// Who plays each side, for every choice in the drop-down list.
const MODES = {
    "defend-easy": { attackers: "easy", defenders: "human" },
    "defend-hard": { attackers: "hard", defenders: "human" },
    "attack-easy": { attackers: "human", defenders: "easy" },
    "attack-hard": { attackers: "human", defenders: "hard" },
    "pvp": { attackers: "human", defenders: "human" }
};

// The board at the start: a = attacker, d = defender, k = the king.
const START = [
    "...aaaaa...",
    ".....a.....",
    "...........",
    "a....d....a",
    "a...ddd...a",
    "aa.ddkdd.aa",
    "a...ddd...a",
    "a....d....a",
    "...........",
    ".....a.....",
    "...aaaaa..."
];

const DIRECTIONS = [[-1, 0], [1, 0], [0, -1], [0, 1]];   // up, down, left, right

// The squares in front of each corner. Attackers there block the king's
// way in, and can't be captured against the corner.
const GUARDS = [2, 12, 22, 8, 20, 32, 88, 100, 112, 98, 108, 118];

// --- Elements on the page ------------------------------------------------

const boardElement = document.getElementById("board");
const statusText = document.getElementById("status");
const messageText = document.getElementById("message");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let board = [];          // 121 squares: "a", "d", "k", or "" for empty
let side = "attackers";  // whose turn it is
let selected = null;     // the square of the piece the human picked
let lastMove = null;     // { from, to }, to show the last move
let taken = [];          // squares where pieces were just captured
let quietMoves = 0;      // moves since the last capture
let gameOver = false;
let squares = [];        // the 121 elements on the page
let computerTimer = null;
let deadline = Infinity;  // when the computer must stop thinking

// --- The board -----------------------------------------------------------

function row(i) {
    return Math.floor(i / SIZE);
}

function col(i) {
    return i % SIZE;
}

// The square n steps from square i in a direction, or -1 off the board.
function step(i, [dr, dc], n) {
    const r = row(i) + dr * n;
    const c = col(i) + dc * n;
    if (r < 0 || r >= SIZE || c < 0 || c >= SIZE) {
        return -1;
    }
    return r * SIZE + c;
}

function sideOf(piece) {
    if (piece === "a") {
        return "attackers";
    }
    return piece === "d" || piece === "k" ? "defenders" : null;
}

function other(who) {
    return who === "attackers" ? "defenders" : "attackers";
}

// The throne and the corners: only the king may stop there.
function isSpecial(i) {
    return i === THRONE || CORNERS.includes(i);
}

// --- The rules -----------------------------------------------------------

// Every move a side can make: each of its pieces, in each direction, as
// far as the way is free.
function legalMoves(board, who) {
    const moves = [];
    board.forEach(function (piece, from) {
        if (sideOf(piece) !== who) {
            return;
        }
        DIRECTIONS.forEach(function (direction) {
            for (let n = 1; ; n++) {
                const to = step(from, direction, n);
                if (to === -1 || board[to] !== "") {
                    break;      // the edge, or another piece: stop here
                }
                if (isSpecial(to) && piece !== "k") {
                    continue;   // may pass over the empty throne, but not stop
                }
                moves.push({ from: from, to: to });
            }
        });
    });
    return moves;
}

// Is square i an enemy of "who"? An enemy piece is, and so are the corners
// and the throne when they are empty.
function hostileTo(board, i, who) {
    if (board[i] === "") {
        return isSpecial(i);
    }
    return sideOf(board[i]) !== who;
}

// Make a move on a copy of the board. Returns the new board, and the
// squares where pieces were captured.
function applyMove(board, move) {
    const next = board.slice();
    const piece = next[move.from];
    next[move.to] = piece;
    next[move.from] = "";
    const mover = sideOf(piece);
    const captured = [];

    // Look at the four neighbors of the square the piece moved to. An enemy
    // there is captured if the square behind it is hostile to it too. The
    // king is not captured this way.
    DIRECTIONS.forEach(function (direction) {
        const victim = step(move.to, direction, 1);
        const beyond = step(move.to, direction, 2);
        if (victim === -1 || beyond === -1) {
            return;
        }
        const enemy = next[victim];
        if (enemy === "" || enemy === "k" || sideOf(enemy) === mover) {
            return;
        }
        if (hostileTo(next, beyond, sideOf(enemy))) {
            next[victim] = "";
            captured.push(victim);
        }
    });
    return { board: next, captured: captured };
}

// The king is caught when every side of him is an attacker or the throne.
// On the edge, one side is off the board, so he can't be caught there.
function kingCaught(board) {
    const king = board.indexOf("k");
    return DIRECTIONS.every(function (direction) {
        const next = step(king, direction, 1);
        return next !== -1 && (board[next] === "a" || next === THRONE);
    });
}

// Who has won after a move: "defenders", "attackers", or null.
function winnerOf(board) {
    if (CORNERS.includes(board.indexOf("k"))) {
        return "defenders";
    }
    if (kingCaught(board)) {
        return "attackers";
    }
    return null;
}

// --- The computer --------------------------------------------------------

// How many corners the king can reach in one move, along a free line.
function cornersInReach(board, king) {
    let count = 0;
    DIRECTIONS.forEach(function (direction) {
        for (let n = 1; ; n++) {
            const to = step(king, direction, n);
            if (to === -1 || board[to] !== "") {
                break;
            }
            if (CORNERS.includes(to)) {
                count++;
            }
        }
    });
    return count;
}

// How good the board is for the defenders: high is good for them, low is
// good for the attackers.
function scoreBoard(board) {
    let attackers = 0;
    let defenders = 0;
    board.forEach(function (piece) {
        if (piece === "a") {
            attackers++;
        } else if (piece === "d") {
            defenders++;
        }
    });
    // There are twice as many attackers, so each one counts for less.
    let score = 10 * defenders - 6 * attackers;

    const king = board.indexOf("k");
    // The closer the king is to a corner, the better for the defenders.
    const r = row(king);
    const c = col(king);
    score -= 3 * (Math.min(r, SIZE - 1 - r) + Math.min(c, SIZE - 1 - c));
    // A king with room to move is more dangerous: count the squares he can
    // reach in one move.
    DIRECTIONS.forEach(function (direction) {
        for (let n = 1; ; n++) {
            const to = step(king, direction, n);
            if (to === -1 || board[to] !== "") {
                break;
            }
            score += 2;
        }
    });
    // Attackers next to the king are good for the attackers.
    DIRECTIONS.forEach(function (direction) {
        const next = step(king, direction, 1);
        if (next !== -1 && board[next] === "a") {
            score -= 15;
        }
    });
    // Attackers guarding the corners are good for the attackers.
    GUARDS.forEach(function (i) {
        if (board[i] === "a") {
            score -= 8;
        }
    });
    // A free road to a corner is very good. Two roads can't both be blocked
    // in one move, so that is almost a win.
    const roads = cornersInReach(board, king);
    score += roads >= 2 ? 500 : roads * 60;
    return score;
}

// Alpha-beta search cuts more when good moves come first. A quick guess:
// king moves, and moves next to an enemy piece, which might capture.
function promise(board, move) {
    if (board[move.from] === "k") {
        return 2;
    }
    const mover = sideOf(board[move.from]);
    return DIRECTIONS.some(function (direction) {
        const next = step(move.to, direction, 1);
        return next !== -1 && board[next] !== "" && sideOf(board[next]) !== mover;
    }) ? 1 : 0;
}

function orderedMoves(board, who) {
    return legalMoves(board, who).sort(function (a, b) {
        return promise(board, b) - promise(board, a);
    });
}

// The alpha-beta search from Checkers, "negamax" style: the score is
// always for the side to move, so the other side's score is the opposite.
function search(board, who, depth, alpha, beta) {
    if (performance.now() > deadline) {
        throw "out of time";
    }
    if (depth === 0) {
        return who === "defenders" ? scoreBoard(board) : -scoreBoard(board);
    }
    const moves = orderedMoves(board, who);
    if (moves.length === 0) {
        return -WIN;   // a side that can't move loses
    }
    let best = -Infinity;
    for (const move of moves) {
        const next = applyMove(board, move).board;
        const winner = winnerOf(next);
        let value;
        if (winner) {
            // Winning sooner is better: more depth left is a quicker win.
            value = winner === who ? WIN + depth : -WIN - depth;
        } else {
            value = -search(next, other(who), depth - 1, -beta, -alpha);
        }
        best = Math.max(best, value);
        alpha = Math.max(alpha, value);
        if (alpha >= beta) {
            break;   // the other side would never allow this: stop looking
        }
    }
    return best;
}

// The best move, looking "depth" moves ahead.
function bestMove(depth, noise) {
    let best = null;
    let bestValue = -Infinity;
    legalMoves(board, side).forEach(function (move) {
        const next = applyMove(board, move).board;
        const winner = winnerOf(next);
        let value;
        if (winner) {
            value = winner === side ? WIN : -WIN;
        } else {
            value = -search(next, other(side), depth - 1, -Infinity, Infinity);
        }
        value += Math.random() * noise;
        if (value > bestValue) {
            bestValue = value;
            best = move;
        }
    });
    return best;
}

function computerMove() {
    const level = MODES[modeSelect.value][side];
    // The easy computer adds a lot of chance to its choice, the hard one a
    // little, so it doesn't always play the same game.
    if (level === "easy") {
        play(bestMove(1, 25));
        return;
    }
    // The hard computer finds a move looking two moves ahead first. Then it
    // tries three, but gives up if that takes too long, and plays the first.
    deadline = Infinity;
    let move = bestMove(2, 2);
    deadline = performance.now() + THINK_TIME;
    try {
        move = bestMove(HARD_DEPTH, 2);
    } catch (outOfTime) {
        // Not finished in time: keep the move from two moves ahead.
    }
    deadline = Infinity;
    play(move);
}

// --- Playing -------------------------------------------------------------

function isComputersTurn() {
    return !gameOver && MODES[modeSelect.value][side] !== "human";
}

function play(move) {
    const result = applyMove(board, move);
    board = result.board;
    lastMove = move;
    taken = result.captured;
    selected = null;
    quietMoves = taken.length > 0 ? 0 : quietMoves + 1;
    messageText.textContent = taken.length === 0 ? "" :
        NAMES[side] + " captured " + (taken.length === 1 ? "a piece." : taken.length + " pieces.");

    const winner = winnerOf(board);
    if (winner) {
        gameOver = true;
        messageText.textContent = winner === "defenders" ? "The king escaped to a corner!" : "The king is caught!";
        statusText.textContent = winText(winner);
    } else {
        side = other(side);
        if (legalMoves(board, side).length === 0) {
            gameOver = true;
            statusText.textContent = winText(other(side));
            messageText.textContent = NAMES[side] + " can't move.";
        } else if (quietMoves >= DRAW_MOVES) {
            gameOver = true;
            statusText.textContent = "A draw: 50 moves each without a capture.";
        }
    }
    show();
}

function winText(winner) {
    const mode = MODES[modeSelect.value];
    if (mode.attackers === "human" && mode.defenders === "human") {
        return NAMES[winner] + " win!";
    }
    return mode[winner] === "human" ? "You win! 🎉" : "The computer wins.";
}

function clickSquare(i) {
    if (gameOver || isComputersTurn()) {
        return;
    }
    // Click one of your own pieces to pick it, or another one to change.
    if (sideOf(board[i]) === side) {
        selected = selected === i ? null : i;
        show();
        return;
    }
    if (selected !== null) {
        const move = legalMoves(board, side).find(function (m) {
            return m.from === selected && m.to === i;
        });
        selected = null;
        if (move) {
            play(move);
            return;
        }
        show();
    }
}

// --- Drawing -------------------------------------------------------------

function show() {
    const moves = gameOver ? [] : legalMoves(board, side);
    const human = !gameOver && !isComputersTurn();
    squares.forEach(function (square, i) {
        square.className = "square";
        square.classList.toggle("special", isSpecial(i));
        square.classList.toggle("last", lastMove !== null && (lastMove.from === i || lastMove.to === i));
        square.classList.toggle("taken", taken.includes(i));
        square.classList.toggle("target", selected !== null && moves.some(function (m) {
            return m.from === selected && m.to === i;
        }));
        square.innerHTML = "";
        const piece = board[i];
        if (piece) {
            const element = document.createElement("div");
            element.className = "piece " + (piece === "a" ? "attacker" : piece === "d" ? "defender" : "king");
            element.classList.toggle("movable", human && sideOf(piece) === side && moves.some(function (m) {
                return m.from === i;
            }));
            element.classList.toggle("selected", i === selected);
            square.appendChild(element);
        }
    });
    // Captured squares only flash once.
    taken = [];

    if (!gameOver) {
        const mode = MODES[modeSelect.value];
        if (isComputersTurn()) {
            statusText.textContent = "The computer is thinking...";
            clearTimeout(computerTimer);
            computerTimer = setTimeout(computerMove, COMPUTER_DELAY);
        } else if (mode.attackers === "human" && mode.defenders === "human") {
            statusText.textContent = (side === "attackers" ? "Dark" : "White") + " to move: " +
                (side === "attackers" ? "catch the king." : "get the king to a corner.");
        } else {
            statusText.textContent = side === "attackers" ? "Your move: catch the king." : "Your move: get the king to a corner.";
        }
    }
}

function buildBoard() {
    for (let i = 0; i < SIZE * SIZE; i++) {
        const square = document.createElement("div");
        square.addEventListener("click", function () {
            clickSquare(i);
        });
        squares.push(square);
        boardElement.appendChild(square);
    }
}

function newGame() {
    clearTimeout(computerTimer);
    // The start board, as one list: "..." becomes empty squares.
    board = START.join("").split("").map(function (c) {
        return c === "." ? "" : c;
    });
    side = "attackers";
    selected = null;
    lastMove = null;
    taken = [];
    quietMoves = 0;
    gameOver = false;
    messageText.textContent = "";
    show();
}

// --- Buttons -------------------------------------------------------------

restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// --- Start ---------------------------------------------------------------

buildBoard();
newGame();
