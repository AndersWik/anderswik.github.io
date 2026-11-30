/*
 * Peg Solitaire: a puzzle for one, played in France already in the 1600s.
 * Jump a peg over the peg next to it into an empty hole, and take the
 * jumped peg off the board. Leave as few pegs as you can: one is perfect.
 *
 * A board is a list of holes, each with a row and a column, and the
 * directions a peg may jump in. The rules don't care which board it is:
 *
 *   English cross: 33 holes, jumps left, right, up and down.
 *   Triangle: 15 holes, jumps along the slanted lines too.
 */

// --- Settings ------------------------------------------------------------

const BEST_KEY = "peg-solitaire-best";
const GONE_TIME = 300;   // ms for a jumped peg to fade away
const HINT_TIME = 1500;  // ms the hint may think before it gives up

const SHAPES = {
    english: {
        // A 7 x 7 square without its corners: a cross with arms 3 wide.
        holes: function () {
            const holes = [];
            for (let r = 0; r < 7; r++) {
                for (let c = 0; c < 7; c++) {
                    if ((r >= 2 && r <= 4) || (c >= 2 && c <= 4)) {
                        holes.push({ r: r, c: c });
                    }
                }
            }
            return holes;
        },
        empty: { r: 3, c: 3 },   // the middle hole starts empty
        directions: [[0, 1], [0, -1], [1, 0], [-1, 0]],
        // Where a hole goes in the square board box, in percent.
        place: function (hole) {
            return { x: 10 + hole.c * 80 / 6, y: 10 + hole.r * 80 / 6 };
        }
    },
    triangle: {
        // Row r has r + 1 holes.
        holes: function () {
            const holes = [];
            for (let r = 0; r < 5; r++) {
                for (let c = 0; c <= r; c++) {
                    holes.push({ r: r, c: c });
                }
            }
            return holes;
        },
        empty: { r: 0, c: 0 },   // the top hole starts empty
        // Along the rows, and along both slanted lines.
        directions: [[0, 1], [0, -1], [1, 0], [-1, 0], [1, 1], [-1, -1]],
        // Each row is centered, so the holes make a triangle.
        place: function (hole) {
            return { x: 50 + (hole.c - hole.r / 2) * 18, y: 22 + hole.r * 16.5 };
        }
    }
};

// --- Elements on the page ------------------------------------------------

const boardBox = document.getElementById("board");
const countText = document.getElementById("count");
const statusText = document.getElementById("status");
const bestText = document.getElementById("best");
const undoButton = document.getElementById("undo");
const hintButton = document.getElementById("hint");
const restartButton = document.getElementById("restart");
const shapeSelect = document.getElementById("shape");

// --- State ---------------------------------------------------------------

let shape = SHAPES.english;
let holes = [];          // { r, c } for every hole
let jumps = [];          // every jump this board has room for: [from, over, to]
let pegs = [];           // pegs[i] is the peg in hole i, or null: { id, element }
let selected = null;     // the hole of the peg you picked
let hintTo = null;       // the hole the hint says to jump to
let history = [];        // every move, to undo it: { from, over, to, jumped }
let holeButtons = [];
let best = loadBest();
let nextId = 0;

// --- The rules -----------------------------------------------------------

// The hole at a row and column, or -1 if there is none.
function holeAt(r, c) {
    return holes.findIndex(function (hole) {
        return hole.r === r && hole.c === c;
    });
}

// Every jump the board has room for: a hole, the hole next to it in some
// direction, and the hole just behind that. Worked out once per board.
function findJumps() {
    const list = [];
    holes.forEach(function (hole, from) {
        shape.directions.forEach(function ([dr, dc]) {
            const over = holeAt(hole.r + dr, hole.c + dc);
            const to = holeAt(hole.r + 2 * dr, hole.c + 2 * dc);
            if (over !== -1 && to !== -1) {
                list.push([from, over, to]);
            }
        });
    });
    return list;
}

// The jumps you can make now: a peg to jump with, a peg to jump over, and
// an empty hole to land in.
function legalMoves() {
    return jumps.filter(function ([from, over, to]) {
        return pegs[from] && pegs[over] && !pegs[to];
    }).map(function ([from, over, to]) {
        return { from: from, over: over, to: to };
    });
}

function pegsLeft() {
    return pegs.filter(Boolean).length;
}

function jump(move) {
    const peg = pegs[move.from];
    const jumped = pegs[move.over];
    pegs[move.to] = peg;
    pegs[move.from] = null;
    pegs[move.over] = null;
    history.push({ from: move.from, over: move.over, to: move.to, jumped: jumped });
    // The jumped peg fades away, then its element is removed.
    jumped.element.classList.add("gone");
    jumped.timer = setTimeout(function () {
        jumped.element.remove();
    }, GONE_TIME);
    selected = null;
    hintTo = null;
    show();
}

// Undo: the peg jumps back, and the jumped peg comes back.
function undo() {
    const move = history.pop();
    if (!move) {
        return;
    }
    pegs[move.from] = pegs[move.to];
    pegs[move.to] = null;
    pegs[move.over] = move.jumped;
    // If it hasn't faded away yet, it mustn't be removed.
    clearTimeout(move.jumped.timer);
    move.jumped.element.classList.remove("gone");
    boardBox.appendChild(move.jumped.element);
    selected = null;
    hintTo = null;
    show();
}

// --- The hint --------------------------------------------------------------

// Look for a way to end with one peg from here, by trying every jump, then
// every jump after that, and so on (a depth-first search). Positions that
// led nowhere are remembered, so they are never tried twice. "target" is
// the hole the last peg must end in, or -1 for anywhere. Returns the first
// jump of a solution, null if there is none, or "unsure" if it took too long.
//
// To be quick, a position is remembered as one number: hole i adds 2 to
// the power i if it has a peg. A jump just takes two of those away and adds
// one, so the number never has to be worked out from scratch.
function solve(target) {
    const board = pegs.map(Boolean);
    const bit = holes.map(function (hole, i) { return Math.pow(2, i); });
    let key = 0;
    board.forEach(function (peg, i) {
        if (peg) {
            key += bit[i];
        }
    });
    const failed = new Set();
    const deadline = performance.now() + HINT_TIME;
    let looked = 0;
    let first = null;

    function search(left, depth) {
        if (left === 1) {
            return target === -1 || board[target];
        }
        if (failed.has(key)) {
            return false;
        }
        // Check the clock now and then: every 1000 positions.
        if (++looked % 1000 === 0 && performance.now() > deadline) {
            throw "unsure";
        }
        for (const [from, over, to] of jumps) {
            if (!board[from] || !board[over] || board[to]) {
                continue;
            }
            board[from] = false;
            board[over] = false;
            board[to] = true;
            key += bit[to] - bit[from] - bit[over];
            const found = search(left - 1, depth + 1);
            key -= bit[to] - bit[from] - bit[over];
            board[from] = true;
            board[over] = true;
            board[to] = false;
            if (found) {
                if (depth === 0) {
                    first = { from: from, to: to };
                }
                return true;
            }
        }
        failed.add(key);
        return false;
    }

    try {
        return search(pegsLeft(), 0) ? first : null;
    } catch (outOfTime) {
        return "unsure";
    }
}

function hint() {
    // On the cross, try to end in the middle first; if that's not possible
    // any more, anywhere will do.
    const middle = holeAt(shape.empty.r, shape.empty.c);
    let move = shapeSelect.value === "english" ? solve(middle) : null;
    if (move === null) {
        move = solve(-1);
    }
    if (move === "unsure") {
        statusText.textContent = "That's too hard to work out from here. Try undoing a move or two.";
    } else if (move === null) {
        statusText.textContent = "From here you can't get down to one peg. Undo a few moves, and try another way.";
    } else {
        selected = move.from;
        hintTo = move.to;
        show();
        statusText.textContent = "Hint: jump the lifted peg to the glowing hole.";
    }
}

// --- Clicking --------------------------------------------------------------

function clickHole(i) {
    const moves = legalMoves();
    hintTo = null;
    // A peg: pick it, if it can jump; click it again to put it down.
    if (pegs[i]) {
        const canJump = moves.some(function (m) { return m.from === i; });
        selected = canJump && selected !== i ? i : null;
        show();
        return;
    }
    // An empty hole: jump the picked peg there, or, with no peg picked,
    // the only peg that can jump there.
    const into = moves.filter(function (m) {
        return m.to === i && (selected === null || m.from === selected);
    });
    if (into.length === 1) {
        jump(into[0]);
    } else if (into.length > 1) {
        statusText.textContent = "More than one peg can jump there: click the one you want first.";
    }
}

// --- Drawing -------------------------------------------------------------

function buildBoard() {
    boardBox.innerHTML = '<div class="wood"></div>';
    boardBox.className = "board " + shapeSelect.value;
    holeButtons = holes.map(function (hole, i) {
        const spot = shape.place(hole);
        const button = document.createElement("button");
        button.type = "button";
        button.className = "hole";
        button.style.left = spot.x + "%";
        button.style.top = spot.y + "%";
        button.addEventListener("click", function () {
            clickHole(i);
        });
        boardBox.appendChild(button);
        return button;
    });
}

function newPeg() {
    const element = document.createElement("span");
    element.className = "peg";
    boardBox.appendChild(element);
    return { id: nextId++, element: element };
}

function show() {
    const moves = legalMoves();
    holes.forEach(function (hole, i) {
        const spot = shape.place(hole);
        const peg = pegs[i];
        const button = holeButtons[i];
        // With a hint, only the hinted hole gets a dot.
        button.classList.toggle("target", selected !== null && (hintTo === null || hintTo === i) && moves.some(function (m) {
            return m.from === selected && m.to === i;
        }));
        button.setAttribute("aria-label", "Row " + (hole.r + 1) + ", hole " + (hole.c + 1) + (peg ? ", peg" : ", empty"));
        if (peg) {
            // Moving the peg's left and top makes it slide, with the CSS transition.
            peg.element.style.left = spot.x + "%";
            peg.element.style.top = spot.y + "%";
            peg.element.classList.toggle("movable", selected === null && moves.some(function (m) { return m.from === i; }));
            peg.element.classList.toggle("selected", i === selected);
            peg.element.classList.toggle("winner", moves.length === 0 && pegsLeft() === 1);
        }
    });

    const left = pegsLeft();
    countText.textContent = left + (left === 1 ? " peg" : " pegs") + " left, " +
        history.length + (history.length === 1 ? " move" : " moves");
    undoButton.disabled = history.length === 0;
    hintButton.disabled = moves.length === 0;
    if (moves.length === 0) {
        gameOver(left);
    } else if (selected !== null) {
        statusText.textContent = "Click where it should jump to.";
    } else {
        statusText.textContent = history.length === 0 ? "Click a peg to jump with." : "";
    }
    showBest();
}

// No more jumps: how did it go?
function gameOver(left) {
    const middle = holeAt(shape.empty.r, shape.empty.c);
    let text;
    if (left === 1 && pegs[middle] && shapeSelect.value === "english") {
        text = "One peg, right in the middle. Perfect! 🎉";
    } else if (left === 1) {
        text = "One peg left. Brilliant! 🎉";
    } else if (left <= 3) {
        text = "No more jumps. " + left + " pegs left: very good!";
    } else if (left <= 5) {
        text = "No more jumps. " + left + " pegs left: not bad. Can you do better?";
    } else {
        text = "No more jumps. " + left + " pegs left. Try again, or undo a few moves.";
    }
    statusText.textContent = text;
    const key = shapeSelect.value;
    if (!best[key] || left < best[key]) {
        best[key] = left;
        try {
            localStorage.setItem(BEST_KEY, JSON.stringify(best));
        } catch (error) {
            // Not saved, but the game still works.
        }
    }
}

function showBest() {
    const b = best[shapeSelect.value];
    bestText.textContent = b ? "Your best on this board: " + b + (b === 1 ? " peg." : " pegs.") : "";
}

function loadBest() {
    try {
        return JSON.parse(localStorage.getItem(BEST_KEY)) || {};
    } catch (error) {
        return {};
    }
}

// --- Buttons -------------------------------------------------------------

function newGame() {
    shape = SHAPES[shapeSelect.value];
    holes = shape.holes();
    jumps = findJumps();
    selected = null;
    hintTo = null;
    history = [];
    buildBoard();
    // A peg in every hole but one.
    const empty = holeAt(shape.empty.r, shape.empty.c);
    pegs = holes.map(function (hole, i) {
        return i === empty ? null : newPeg();
    });
    show();
}

undoButton.addEventListener("click", undo);
hintButton.addEventListener("click", hint);
restartButton.addEventListener("click", newGame);
shapeSelect.addEventListener("change", newGame);

// --- Start ---------------------------------------------------------------

newGame();
