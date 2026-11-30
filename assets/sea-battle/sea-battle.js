/*
 * Sea Battle: the old pencil and paper game of hidden ships. You and the
 * computer each hide a fleet on a sea of 10 x 10 squares, and take turns
 * to shoot at each other's sea. Sink the whole enemy fleet to win.
 *
 * Ships may not touch, not even at the corners, so when a ship sinks, the
 * squares around it are known to be empty.
 *
 *   Easy computer: shoots at random, but finishes a ship once it hits it.
 *   Hard computer: counts every way the ships that are left could still
 *   lie, and shoots where most of them would be hit.
 */

// --- Settings ------------------------------------------------------------

const SIZE = 10;
const LETTERS = "ABCDEFGHIJ";
const FLEET = [
    { name: "Carrier", size: 5 },
    { name: "Battleship", size: 4 },
    { name: "Cruiser", size: 3 },
    { name: "Submarine", size: 3 },
    { name: "Destroyer", size: 2 }
];
const COMPUTER_DELAY = 700;   // ms before the computer shoots
const SAVE_KEY = "sea-battle";

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const myGrid = byId("mine");
const enemyGrid = byId("enemy");
const myShipsList = byId("my-ships");
const enemyShipsList = byId("enemy-ships");
const placingBox = byId("placing");
const rotateButton = byId("rotate");
const randomButton = byId("random");
const startButton = byId("start");
const statusText = byId("status");
const scoreText = byId("score");
const restartButton = byId("restart");
const levelSelect = byId("level");

// --- State ---------------------------------------------------------------

let mySea = null;
let enemySea = null;
let phase = "placing";   // "placing", "playing", "over"
let turn = "you";
let toPlace = [];        // the ships you still have to place
let horizontal = true;   // the way the next ship will lie
let hover = null;        // the square the mouse is over, while placing
let lastShot = { mine: null, enemy: null };
let score = { you: 0, computer: 0 };
let computerTimer = null;
const myCells = [];      // the 100 buttons of each sea
const enemyCells = [];

// --- The sea -------------------------------------------------------------

// A sea: its ships, and the shots fired at it. A shot is null (none yet),
// "miss", "hit", or "empty": next to a sunk ship, so nothing can be there.
function newSea() {
    return { ships: [], shots: new Array(SIZE * SIZE).fill(null) };
}

function row(i) {
    return Math.floor(i / SIZE);
}

function col(i) {
    return i % SIZE;
}

// The squares a ship would cover from "start", or null if it doesn't fit
// on the sea.
function shipCells(start, size, across) {
    const cells = [];
    for (let k = 0; k < size; k++) {
        const r = row(start) + (across ? 0 : k);
        const c = col(start) + (across ? k : 0);
        if (r >= SIZE || c >= SIZE) {
            return null;
        }
        cells.push(r * SIZE + c);
    }
    return cells;
}

// The up to 8 squares around a square.
function neighbors(i) {
    const result = [];
    for (let dr = -1; dr <= 1; dr++) {
        for (let dc = -1; dc <= 1; dc++) {
            const r = row(i) + dr;
            const c = col(i) + dc;
            if ((dr || dc) && r >= 0 && r < SIZE && c >= 0 && c < SIZE) {
                result.push(r * SIZE + c);
            }
        }
    }
    return result;
}

function shipAt(sea, i) {
    return sea.ships.find(function (ship) {
        return ship.cells.includes(i);
    });
}

// Can a ship go on these squares? Not on another ship, and not next to one.
function fits(sea, cells) {
    return cells !== null && cells.every(function (i) {
        return !shipAt(sea, i) && neighbors(i).every(function (n) {
            return !shipAt(sea, n);
        });
    });
}

function addShip(sea, kind, cells, across) {
    sea.ships.push({ name: kind.name, size: kind.size, cells: cells, across: across, hits: 0 });
}

function isSunk(ship) {
    return ship.hits === ship.size;
}

// A whole fleet in random places. Ships are placed biggest first, as the
// big ones are hardest to fit. If one doesn't fit after many tries, start
// again.
function randomFleet() {
    for (;;) {
        const sea = newSea();
        const placed = FLEET.every(function (kind) {
            for (let tries = 0; tries < 200; tries++) {
                const across = Math.random() < 0.5;
                const cells = shipCells(Math.floor(Math.random() * SIZE * SIZE), kind.size, across);
                if (fits(sea, cells)) {
                    addShip(sea, kind, cells, across);
                    return true;
                }
            }
            return false;
        });
        if (placed) {
            return sea;
        }
    }
}

// Shoot at a square. Returns "miss", "hit" or "sunk", and the ship.
function fire(sea, i) {
    const ship = shipAt(sea, i);
    if (!ship) {
        sea.shots[i] = "miss";
        return { result: "miss" };
    }
    sea.shots[i] = "hit";
    ship.hits++;
    if (!isSunk(ship)) {
        return { result: "hit", ship: ship };
    }
    // Sunk: no ship can be next to it, so mark the squares around it.
    ship.cells.forEach(function (cell) {
        neighbors(cell).forEach(function (n) {
            if (sea.shots[n] === null) {
                sea.shots[n] = "empty";
            }
        });
    });
    return { result: "sunk", ship: ship };
}

function fleetSunk(sea) {
    return sea.ships.every(isSunk);
}

// --- The computer --------------------------------------------------------

// Hits on ships that haven't sunk yet. When a ship sinks, everyone is
// told, so the computer may know which hits are sunk ships.
function openHits(sea) {
    const hits = [];
    sea.shots.forEach(function (shot, i) {
        if (shot === "hit" && !isSunk(shipAt(sea, i))) {
            hits.push(i);
        }
    });
    return hits;
}

function randomItem(list) {
    return list[Math.floor(Math.random() * list.length)];
}

function unshot(sea) {
    const free = [];
    sea.shots.forEach(function (shot, i) {
        if (shot === null) {
            free.push(i);
        }
    });
    return free;
}

// Easy: shoot at random, but after a hit, shoot next to it, along the line
// of the hits, until the ship sinks.
function easyShot(sea) {
    const hits = openHits(sea);
    if (hits.length > 0) {
        let tries = [];
        const sameRow = hits.every(function (h) { return row(h) === row(hits[0]); });
        const sameCol = hits.every(function (h) { return col(h) === col(hits[0]); });
        hits.forEach(function (h) {
            [[0, 1], [0, -1], [1, 0], [-1, 0]].forEach(function ([dr, dc]) {
                // Two hits or more in a line: only go on along the line.
                if (hits.length > 1 && ((sameRow && dr !== 0) || (sameCol && dc !== 0))) {
                    return;
                }
                const r = row(h) + dr;
                const c = col(h) + dc;
                if (r >= 0 && r < SIZE && c >= 0 && c < SIZE && sea.shots[r * SIZE + c] === null) {
                    tries.push(r * SIZE + c);
                }
            });
        });
        if (tries.length > 0) {
            return randomItem(tries);
        }
    }
    return randomItem(unshot(sea));
}

// Hard: for every ship that is left, try it in every place it could still
// be: on squares not shot yet, or on hits of ships not sunk yet. Count, for
// every square, how many of those places cover it, and shoot where the
// count is highest. With hits on the sea, only places that cover a hit
// count, and more hits count much more: the ship must be there.
function hardShot(sea) {
    const hits = openHits(sea);
    const counts = new Array(SIZE * SIZE).fill(0);
    sea.ships.filter(function (ship) { return !isSunk(ship); }).forEach(function (ship) {
        for (let start = 0; start < SIZE * SIZE; start++) {
            [true, false].forEach(function (across) {
                const cells = shipCells(start, ship.size, across);
                if (cells === null) {
                    return;
                }
                const possible = cells.every(function (i) {
                    return sea.shots[i] === null || hits.includes(i);
                });
                if (!possible) {
                    return;
                }
                const covered = cells.filter(function (i) { return hits.includes(i); }).length;
                if (hits.length > 0 && covered === 0) {
                    return;
                }
                const weight = Math.pow(20, covered);
                cells.forEach(function (i) {
                    if (sea.shots[i] === null) {
                        counts[i] += weight;
                    }
                });
            });
        }
    });
    let best = [];
    let bestCount = -1;
    unshot(sea).forEach(function (i) {
        if (counts[i] > bestCount) {
            bestCount = counts[i];
            best = [i];
        } else if (counts[i] === bestCount) {
            best.push(i);
        }
    });
    return randomItem(best);
}

// --- Playing -------------------------------------------------------------

function squareName(i) {
    return LETTERS[col(i)] + (row(i) + 1);
}

function shootEnemy(i) {
    if (phase !== "playing" || turn !== "you" || enemySea.shots[i] !== null) {
        return;
    }
    const shot = fire(enemySea, i);
    lastShot.enemy = i;
    if (shot.result === "miss") {
        statusText.textContent = squareName(i) + ": a miss.";
    } else if (shot.result === "hit") {
        statusText.textContent = squareName(i) + ": a hit!";
    } else {
        statusText.textContent = squareName(i) + ": you sank the " + shot.ship.name.toLowerCase() + "!";
    }
    if (fleetSunk(enemySea)) {
        gameOver("you");
        return;
    }
    turn = "computer";
    show();
    computerTimer = setTimeout(computerShoots, COMPUTER_DELAY);
}

function computerShoots() {
    const i = levelSelect.value === "hard" ? hardShot(mySea) : easyShot(mySea);
    const shot = fire(mySea, i);
    lastShot.mine = i;
    let text = statusText.textContent + " The computer shoots at " + squareName(i);
    if (shot.result === "miss") {
        text += ": a miss.";
    } else if (shot.result === "hit") {
        text += " and hits your " + shot.ship.name.toLowerCase() + "!";
    } else {
        text += " and sinks your " + shot.ship.name.toLowerCase() + "!";
    }
    statusText.textContent = text;
    if (fleetSunk(mySea)) {
        gameOver("computer");
        return;
    }
    turn = "you";
    show();
}

function gameOver(winner) {
    phase = "over";
    score[winner]++;
    save();
    const shots = enemySea.shots.filter(function (s) { return s === "miss" || s === "hit"; }).length;
    statusText.textContent = winner === "you" ?
        "You sank the whole enemy fleet in " + shots + " shots. You win! 🎉" :
        "The computer sank your whole fleet. Its ships are shown now.";
    show();
}

// --- Placing your ships --------------------------------------------------

function placeAt(i) {
    // Click a ship you have placed to pick it up again.
    const ship = shipAt(mySea, i);
    if (ship) {
        mySea.ships = mySea.ships.filter(function (s) { return s !== ship; });
        toPlace.unshift(FLEET.find(function (kind) { return kind.name === ship.name; }));
        horizontal = ship.across;
        show();
        return;
    }
    if (toPlace.length === 0) {
        return;
    }
    const kind = toPlace[0];
    const cells = shipCells(i, kind.size, horizontal);
    if (fits(mySea, cells)) {
        addShip(mySea, kind, cells, horizontal);
        toPlace.shift();
        show();
    }
}

function rotate() {
    horizontal = !horizontal;
    show();
}

function start() {
    if (toPlace.length > 0) {
        return;
    }
    phase = "playing";
    turn = "you";
    statusText.textContent = "Fire! Click a square in the enemy's waters.";
    show();
}

// --- Drawing -------------------------------------------------------------

// A sea: the letters across the top, the numbers down the side, and the
// 100 squares, as buttons.
function buildGrid(grid, cells, onClick, onHover) {
    grid.appendChild(document.createElement("span"));
    for (let c = 0; c < SIZE; c++) {
        const label = document.createElement("span");
        label.className = "label";
        label.textContent = LETTERS[c];
        grid.appendChild(label);
    }
    for (let r = 0; r < SIZE; r++) {
        const label = document.createElement("span");
        label.className = "label";
        label.textContent = r + 1;
        grid.appendChild(label);
        for (let c = 0; c < SIZE; c++) {
            const i = r * SIZE + c;
            const cell = document.createElement("button");
            cell.type = "button";
            cell.className = "cell";
            cell.setAttribute("aria-label", squareName(i));
            cell.addEventListener("click", function () { onClick(i); });
            if (onHover) {
                cell.addEventListener("mouseenter", function () { onHover(i); });
            }
            cells.push(cell);
            grid.appendChild(cell);
        }
    }
}

// Draw one sea. "showShips" says if its ships can be seen: always your
// own, and the enemy's only when they sink, or at the end.
function showSea(sea, cells, showShips, last) {
    cells.forEach(function (cell, i) {
        const ship = shipAt(sea, i);
        const shot = sea.shots[i];
        cell.className = "cell";
        if (ship && (showShips || isSunk(ship))) {
            const place = ship.cells.indexOf(i);
            // "first" and "last" give the ship its round ends.
            cell.classList.add("ship", ship.across ? "h" : "v");
            cell.classList.toggle("first", place === 0);
            cell.classList.toggle("last", place === ship.size - 1);
            cell.classList.toggle("sunk", isSunk(ship));
        }
        if (shot) {
            cell.classList.add(shot);
        }
        let label = squareName(i);
        if (shot === "hit") {
            label += ", hit";
        } else if (shot === "miss") {
            label += ", miss";
        } else if (shot === "empty") {
            label += ", empty";
        }
        cell.setAttribute("aria-label", label);
    });
    // The latest shot on this sea gets a splash.
    if (last !== null) {
        cells[last].classList.add("shot");
    }
}

function showPreview() {
    if (phase !== "placing" || toPlace.length === 0 || hover === null) {
        return;
    }
    const cells = shipCells(hover, toPlace[0].size, horizontal);
    const good = fits(mySea, cells);
    (cells || [hover]).forEach(function (i) {
        myCells[i].classList.add("preview");
        myCells[i].classList.toggle("bad", !good);
    });
}

function showList(list, sea, placing) {
    list.innerHTML = "";
    FLEET.forEach(function (kind) {
        const item = document.createElement("li");
        const ship = sea.ships.find(function (s) { return s.name === kind.name; });
        item.textContent = kind.name + " " + "■".repeat(kind.size);
        item.classList.toggle("sunk", ship !== undefined && isSunk(ship));
        item.classList.toggle("now", placing && toPlace[0] === kind);
        list.appendChild(item);
    });
}

function show() {
    showSea(mySea, myCells, true, lastShot.mine);
    showSea(enemySea, enemyCells, phase === "over", lastShot.enemy);
    showPreview();
    enemyCells.forEach(function (cell, i) {
        const open = phase === "playing" && turn === "you" && enemySea.shots[i] === null;
        cell.classList.toggle("open", open);
        cell.disabled = !open;
    });
    myCells.forEach(function (cell) {
        cell.disabled = phase !== "placing";
    });
    showList(myShipsList, mySea, phase === "placing");
    showList(enemyShipsList, enemySea, false);
    placingBox.hidden = phase !== "placing";
    startButton.disabled = toPlace.length > 0;
    if (phase === "placing") {
        statusText.textContent = toPlace.length > 0 ?
            "Place your " + toPlace[0].name.toLowerCase() + " (" + toPlace[0].size + " squares): click on your sea." :
            "Your fleet is ready. Press Start!";
    }
    scoreText.textContent = score.you + score.computer > 0 ?
        "Games won: you " + score.you + ", the computer " + score.computer + "." : "";
}

// --- Saving --------------------------------------------------------------

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify(score));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved) {
            score = saved;
        }
    } catch (error) {
        // Nothing saved yet.
    }
}

// --- Buttons and keys ----------------------------------------------------

function newGame() {
    clearTimeout(computerTimer);
    mySea = newSea();
    enemySea = randomFleet();
    phase = "placing";
    turn = "you";
    toPlace = FLEET.slice();
    horizontal = true;
    hover = null;
    lastShot = { mine: null, enemy: null };
    show();
}

rotateButton.addEventListener("click", rotate);
randomButton.addEventListener("click", function () {
    mySea = randomFleet();
    toPlace = [];
    show();
});
startButton.addEventListener("click", start);
restartButton.addEventListener("click", newGame);
myGrid.addEventListener("mouseleave", function () {
    hover = null;
    show();
});
document.addEventListener("keydown", function (event) {
    if ((event.key === "r" || event.key === "R") && phase === "placing") {
        rotate();
    }
});

// --- Start ---------------------------------------------------------------

load();
buildGrid(myGrid, myCells, placeAt, function (i) {
    hover = i;
    show();
});
buildGrid(enemyGrid, enemyCells, shootEnemy, null);
newGame();
