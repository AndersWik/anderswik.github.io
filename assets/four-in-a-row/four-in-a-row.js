/*
 * Four in a Row against the computer: the same game as Four in a Row for two
 * players, but yellow can be played by the computer.
 *
 *   Easy: win if it can, block you if you are about to win, otherwise play
 *         as near the middle as it can.
 *   Hard: tries every move 5 moves ahead (minimax) and picks the best.
 */

// --- Settings ------------------------------------------------------------

const ROWS = 6;
const COLS = 7;
const NAMES = { 1: "Red", 2: "Yellow" };
const HUMAN = 1;
const COMPUTER = 2;
const DEPTH = 5;                            // moves the hard computer looks ahead
const COMPUTER_DELAY = 500;                 // ms before the computer moves
const MIDDLE_FIRST = [3, 2, 4, 1, 5, 0, 6]; // columns, best first

const DIRECTIONS = [
    [0, 1],   // across
    [1, 0],   // down
    [1, 1],   // diagonal \
    [1, -1]   // diagonal /
];

// --- Elements on the page ------------------------------------------------

const boardElement = document.getElementById("board");
const statusText = document.getElementById("status");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let grid = [];          // grid[row][col]: 0 = empty, 1 = red, 2 = yellow
let cells = [];         // cells[row][col]: the <div> for each place
let player = 1;         // whose turn it is
let moves = 0;
let gameOver = false;
let computerTimer = null;

// --- The board -----------------------------------------------------------

function newGame() {
    // A computer move that is waiting to happen belongs to the old game.
    clearTimeout(computerTimer);

    grid = [];
    cells = [];
    boardElement.innerHTML = "";

    // Row 0 is the top row.
    for (let row = 0; row < ROWS; row++) {
        grid.push([]);
        cells.push([]);
        for (let col = 0; col < COLS; col++) {
            const cell = document.createElement("div");
            cell.className = "cell";
            cell.addEventListener("click", function () {
                if (!isComputersTurn()) {
                    play(col);
                }
            });
            boardElement.appendChild(cell);
            grid[row].push(0);
            cells[row].push(cell);
        }
    }

    player = 1;
    moves = 0;
    gameOver = false;
    showTurn();
}

function isComputersTurn() {
    return modeSelect.value !== "pvp" && player === COMPUTER;
}

function showTurn() {
    if (isComputersTurn()) {
        statusText.textContent = NAMES[player] + " is thinking...";
    } else {
        statusText.textContent = NAMES[player] + "'s turn";
    }
}

// The lowest empty row in a column, or -1 if the column is full.
function freeRow(col) {
    for (let row = ROWS - 1; row >= 0; row--) {
        if (grid[row][col] === 0) {
            return row;
        }
    }
    return -1;
}

// --- Four in a row -------------------------------------------------------

// The pieces of the same color in a line from (row, col), one step at a
// time in the direction (dRow, dCol), not counting the start.
function lineFrom(row, col, dRow, dCol) {
    const who = grid[row][col];
    const line = [];
    let r = row + dRow;
    let c = col + dCol;
    while (r >= 0 && r < ROWS && c >= 0 && c < COLS && grid[r][c] === who) {
        line.push([r, c]);
        r += dRow;
        c += dCol;
    }
    return line;
}

// Does the piece at (row, col) make four in a row? Returns the winning
// places, or null.
function findWin(row, col) {
    for (const [dRow, dCol] of DIRECTIONS) {
        // Look both ways from the new piece.
        const line = [[row, col]]
            .concat(lineFrom(row, col, dRow, dCol))
            .concat(lineFrom(row, col, -dRow, -dCol));
        if (line.length >= 4) {
            return line;
        }
    }
    return null;
}

// --- Playing -------------------------------------------------------------

function play(col) {
    if (gameOver) {
        return;
    }
    const row = freeRow(col);
    if (row === -1) {
        return; // the column is full
    }

    grid[row][col] = player;
    cells[row][col].classList.add("player" + player);
    moves++;

    const win = findWin(row, col);
    if (win) {
        win.forEach(function ([r, c]) {
            cells[r][c].classList.add("winning");
        });
        statusText.textContent = NAMES[player] + " wins!";
        gameOver = true;
    } else if (moves === ROWS * COLS) {
        statusText.textContent = "It's a draw!";
        gameOver = true;
    } else {
        player = player === 1 ? 2 : 1;
        showTurn();
        if (isComputersTurn()) {
            computerTimer = setTimeout(computerMove, COMPUTER_DELAY);
        }
    }
}

// --- The computer --------------------------------------------------------

function computerMove() {
    const col = modeSelect.value === "easy" ? easyMove() : hardMove();
    play(col);
}

// Would dropping a piece for "who" in this column win? The piece is put in,
// tested and taken out again.
function winsIn(col, who) {
    const row = freeRow(col);
    if (row === -1) {
        return false;
    }
    grid[row][col] = who;
    const wins = findWin(row, col) !== null;
    grid[row][col] = 0;
    return wins;
}

function easyMove() {
    const open = MIDDLE_FIRST.filter(function (col) {
        return freeRow(col) !== -1;
    });
    // 1. Win if we can.
    const win = open.find(function (col) {
        return winsIn(col, COMPUTER);
    });
    if (win !== undefined) {
        return win;
    }
    // 2. Stop the human from winning.
    const block = open.find(function (col) {
        return winsIn(col, HUMAN);
    });
    if (block !== undefined) {
        return block;
    }
    // 3. As near the middle as possible.
    return open[0];
}

function hardMove() {
    let bestCol = -1;
    let bestScore = -Infinity;
    for (const col of MIDDLE_FIRST) {
        const row = freeRow(col);
        if (row === -1) {
            continue;
        }
        grid[row][col] = COMPUTER;
        const score = minimax(row, col, DEPTH - 1);
        grid[row][col] = 0;
        if (score > bestScore) {
            bestScore = score;
            bestCol = col;
        }
    }
    return bestCol;
}

// How good is the board for the computer, right after a piece was dropped at
// (row, col)? Big is good for the computer, small is good for the human.
// depth is how many more moves to look ahead.
function minimax(row, col, depth) {
    const who = grid[row][col];
    if (findWin(row, col)) {
        // + depth: a win in fewer moves is better, a loss in more moves is
        // less bad.
        return who === COMPUTER ? 1000 + depth : -1000 - depth;
    }
    if (depth === 0) {
        return scoreBoard();
    }

    // Now it is the other player's turn. The computer picks the biggest
    // score, and expects the human to pick the smallest.
    const next = who === COMPUTER ? HUMAN : COMPUTER;
    let best = next === COMPUTER ? -Infinity : Infinity;
    let anyMove = false;
    for (let c = 0; c < COLS; c++) {
        const r = freeRow(c);
        if (r === -1) {
            continue;
        }
        anyMove = true;
        grid[r][c] = next;
        const score = minimax(r, c, depth - 1);
        grid[r][c] = 0;
        best = next === COMPUTER ? Math.max(best, score) : Math.min(best, score);
    }
    return anyMove ? best : 0; // the board is full: a draw
}

// A guess at how good the board is, when nobody has won yet. Look at every
// line of four places on the board.
function scoreBoard() {
    let score = 0;
    for (let row = 0; row < ROWS; row++) {
        for (let col = 0; col < COLS; col++) {
            for (const [dRow, dCol] of DIRECTIONS) {
                const endRow = row + 3 * dRow;
                const endCol = col + 3 * dCol;
                if (endRow < 0 || endRow >= ROWS || endCol < 0 || endCol >= COLS) {
                    continue; // the line would go off the board
                }
                let mine = 0;
                let theirs = 0;
                for (let i = 0; i < 4; i++) {
                    const piece = grid[row + i * dRow][col + i * dCol];
                    if (piece === COMPUTER) {
                        mine++;
                    } else if (piece === HUMAN) {
                        theirs++;
                    }
                }
                score += scoreLine(mine, theirs);
            }
        }
    }
    return score;
}

function scoreLine(mine, theirs) {
    if (mine > 0 && theirs > 0) {
        return 0; // both colors in it: nobody can win with this line
    }
    if (mine === 3) {
        return 5;
    }
    if (mine === 2) {
        return 2;
    }
    if (theirs === 3) {
        return -5;
    }
    if (theirs === 2) {
        return -2;
    }
    return 0;
}

// --- Connect the page ----------------------------------------------------

restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

newGame();
