/*
 * 15 Puzzle: slide the tiles until they are in order, 1 to 15.
 *
 * The board is a list of 16 places, row by row. Each place holds the number
 * of a tile, or 0 for the empty slot. A move swaps the empty slot with a
 * tile next to it.
 *
 * Half of all orders of the tiles cannot be solved. So a new game does not
 * put the tiles in a random order: it starts in order, and makes 100 random
 * moves, as a player would. Each move can be made back, so each puzzle can
 * be solved.
 */

const SIZE = 4;
const SHUFFLE_MOVES = 100;
const BEST_KEY = "fifteen-puzzle-best";

const tilesBox = document.getElementById("tiles");
const statusText = document.getElementById("status");
const movesText = document.getElementById("moves");
const bestText = document.getElementById("best");
const newGameButton = document.getElementById("newGame");

let board = [];           // 16 places: a tile number, or 0 for the empty slot
let buttons = {};         // the button of each tile, by its number
let moves = 0;
let solved = false;

// --- The board -------------------------------------------------------------

function inOrder() {
  const order = [];
  for (let n = 1; n < SIZE * SIZE; n++) order.push(n);
  order.push(0);
  return order;
}

function isSolved() {
  return board.every(function (n, place) { return n === (place + 1) % (SIZE * SIZE); });
}

// The places next to a place: above, below, left and right.
function neighbours(place) {
  const row = Math.floor(place / SIZE);
  const col = place % SIZE;
  const list = [];
  if (row > 0) list.push(place - SIZE);
  if (row < SIZE - 1) list.push(place + SIZE);
  if (col > 0) list.push(place - 1);
  if (col < SIZE - 1) list.push(place + 1);
  return list;
}

function swapWithEmpty(place) {
  const empty = board.indexOf(0);
  board[empty] = board[place];
  board[place] = 0;
}

// Start in order, and make random moves. A move never takes back the move
// before it, or many of the moves would do nothing.
function shuffle() {
  do {
    board = inOrder();
    let previous = -1;
    for (let i = 0; i < SHUFFLE_MOVES; i++) {
      const empty = board.indexOf(0);
      const choices = neighbours(empty).filter(function (place) { return place !== previous; });
      const place = choices[Math.floor(Math.random() * choices.length)];
      swapWithEmpty(place);
      previous = empty;          // the tile is now where the empty slot was
    }
  } while (isSolved());
}

// --- Moves -----------------------------------------------------------------

function move(place) {
  if (solved || !neighbours(board.indexOf(0)).includes(place)) return;
  swapWithEmpty(place);
  moves++;
  render();
  if (isSolved()) win();
}

function moveTile(number) {
  move(board.indexOf(number));
}

// An arrow key slides the tile on the other side of the empty slot in the
// direction of the arrow: ArrowUp moves the tile below the slot up.
function moveByKey(key) {
  const empty = board.indexOf(0);
  const row = Math.floor(empty / SIZE);
  const col = empty % SIZE;
  if (key === "ArrowUp" && row < SIZE - 1) move(empty + SIZE);
  if (key === "ArrowDown" && row > 0) move(empty - SIZE);
  if (key === "ArrowLeft" && col < SIZE - 1) move(empty + 1);
  if (key === "ArrowRight" && col > 0) move(empty - 1);
}

function win() {
  solved = true;
  tilesBox.classList.add("solved");
  const best = loadBest();
  if (best === null || moves < best) {
    saveBest(moves);
    statusText.textContent = "Solved in " + moves + " moves. A new best!";
  } else {
    statusText.textContent = "Solved in " + moves + " moves.";
  }
  render();
}

// --- Best score ------------------------------------------------------------

function loadBest() {
  try {
    const value = parseInt(localStorage.getItem(BEST_KEY), 10);
    return Number.isNaN(value) ? null : value;
  } catch (e) {
    return null;
  }
}

function saveBest(value) {
  try {
    localStorage.setItem(BEST_KEY, String(value));
  } catch (e) {
    // A private window can block storage. The game works without it.
  }
}

// --- Drawing ---------------------------------------------------------------

function makeTiles() {
  tilesBox.innerHTML = "";
  buttons = {};
  for (let n = 1; n < SIZE * SIZE; n++) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "tile " + (n % 2 === 1 ? "odd" : "even");
    button.innerHTML = '<span class="face">' + n + "</span>";
    button.addEventListener("click", function () { moveTile(n); });
    tilesBox.appendChild(button);
    buttons[n] = button;
  }
}

function render() {
  const movable = neighbours(board.indexOf(0));
  board.forEach(function (n, place) {
    if (n === 0) return;
    const button = buttons[n];
    button.style.setProperty("--col", place % SIZE);
    button.style.setProperty("--row", Math.floor(place / SIZE));
    button.disabled = solved;
    button.setAttribute("aria-label", "Tile " + n
      + ", row " + (Math.floor(place / SIZE) + 1) + ", column " + (place % SIZE + 1)
      + (movable.includes(place) && !solved ? ", can move" : ""));
  });
  movesText.textContent = moves;
  const best = loadBest();
  bestText.textContent = best === null ? "–" : best;
}

function newGame() {
  shuffle();
  moves = 0;
  solved = false;
  tilesBox.classList.remove("solved");
  statusText.textContent = "Put the tiles in order, from 1 to 15.";
  render();
}

// --- Events ----------------------------------------------------------------

newGameButton.addEventListener("click", newGame);

document.addEventListener("keydown", function (event) {
  if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(event.key)) {
    event.preventDefault();
    moveByKey(event.key);
  }
});

makeTiles();
newGame();
