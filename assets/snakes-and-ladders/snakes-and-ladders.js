/*
 * Snakes and Ladders: an old race game from India. Roll the die and move
 * along the squares from 1 to 100. Stop at the bottom of a ladder, and you
 * climb up it. Stop on the head of a snake, and you slide down to its tail.
 * You must land exactly on 100: roll too much, and you go back by the rest.
 * The first player on 100 wins.
 *
 * There is nothing to choose in this game, so the computer players just
 * roll when it is their turn.
 *
 * The board is drawn on a canvas, so the snakes can be curvy, and the
 * pieces can hop from square to square.
 */

// --- Settings ------------------------------------------------------------

const COLORS = ["red", "blue", "green", "yellow"];   // in turn order
const NAMES = { red: "Red", blue: "Blue", green: "Green", yellow: "Yellow" };
const PIECE_COLORS = { red: "#d93a3a", blue: "#2f6fd6", green: "#2e9e4f", yellow: "#e8b923" };
const SQUARE = 50;            // pixels for one square; the board is 10 x 10
const START_Y = 525;          // the row under the board where everyone starts
const STEP_TIME = 170;        // ms for one hop from square to square
const LADDER_TIME = 700;      // ms to climb a ladder
const SNAKE_TIME = 900;       // ms to slide down a snake
const COMPUTER_DELAY = 700;   // ms before a computer rolls
const DIE_TIME = 450;         // ms the die tumbles before the piece moves

// Who plays each color, for every choice in the drop-down list, as in Fia.
// A color that isn't listed is not in the game.
const MODES = {
    one: { red: "human", blue: "computer" },
    three: { red: "human", blue: "computer", green: "computer", yellow: "computer" },
    pvp: { red: "human", green: "human" },
    pvp4: { red: "human", blue: "human", green: "human", yellow: "human" }
};

// Where the ladders and snakes are: from the square you stop on, to the
// square you end up on. These are the places on the classic board.
const LADDERS = { 1: 38, 4: 14, 9: 31, 21: 42, 28: 84, 36: 44, 51: 67, 71: 91, 80: 100 };
const SNAKES = { 16: 6, 47: 26, 49: 11, 56: 53, 62: 19, 64: 60, 87: 24, 93: 73, 95: 75, 98: 78 };
const SNAKE_COLORS = ["#3f9e3a", "#8e4fd0", "#e07b1a", "#2f9fb0", "#c8344a"];

// Where each pip goes on a die face, in a 3 x 3 grid numbered 1 to 9, as in Sic Bo.
const PIPS = { 1: [5], 2: [3, 7], 3: [3, 5, 7], 4: [1, 3, 7, 9], 5: [1, 3, 5, 7, 9], 6: [1, 3, 4, 6, 7, 9] };

// --- Elements on the page ------------------------------------------------

const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");
const dieElement = document.getElementById("die");
const rollButton = document.getElementById("roll");
const statusText = document.getElementById("status");
const messageText = document.getElementById("message");
const restartButton = document.getElementById("restart");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let players = [];     // { color, type, square, x, y }: square 0 is the start
let turnIndex = 0;    // players[turnIndex] is the one to play
let winner = null;
let moving = null;    // the piece that is moving, and how: see startMove
let busy = false;     // true from a roll until the piece has stopped
let computerTimer = null;
let moveTimer = null;

// --- The squares ---------------------------------------------------------

// The middle of a square, in canvas pixels. The numbers snake up the board:
// 1 to 10 go right along the bottom row, 11 to 20 go left along the next
// row, and so on.
function squareCenter(n) {
    const row = Math.floor((n - 1) / 10);   // 0 is the bottom row
    let col = (n - 1) % 10;
    if (row % 2 === 1) {
        col = 9 - col;                      // every other row goes left
    }
    return { x: col * SQUARE + SQUARE / 2, y: (9 - row) * SQUARE + SQUARE / 2 };
}

// Where a player waits before the first roll: in a row under the board.
function startSpot(index) {
    return { x: 30 + index * 34, y: START_Y };
}

// Where a piece stands when it is not moving. If several pieces are on the
// same square, they stand side by side.
function restPosition(player) {
    const index = players.indexOf(player);
    if (player.square === 0) {
        return startSpot(index);
    }
    const here = players.filter(function (other) {
        return other.square === player.square;
    });
    const center = squareCenter(player.square);
    if (here.length === 1) {
        return center;
    }
    const offsets = [[-9, -6], [9, -6], [-9, 9], [9, 9]];
    const [dx, dy] = offsets[here.indexOf(player)];
    return { x: center.x + dx, y: center.y + dy };
}

// --- The snakes ----------------------------------------------------------

// A snake's body is a curve from its head to its tail: a Bezier curve that
// bends one way and then the other, like an S. It is worked out as a list
// of points, used both to draw the snake and to slide a piece down it.
function snakePath(head, tail, bendLeft) {
    const a = squareCenter(head);
    const b = squareCenter(tail);
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const length = Math.sqrt(dx * dx + dy * dy);
    // A line across the snake, of length 1, to bend the curve sideways.
    const nx = -dy / length;
    const ny = dx / length;
    const bend = Math.min(45, length * 0.35) * (bendLeft ? 1 : -1);
    const c1 = { x: a.x + dx / 3 + nx * bend, y: a.y + dy / 3 + ny * bend };
    const c2 = { x: a.x + dx * 2 / 3 - nx * bend, y: a.y + dy * 2 / 3 - ny * bend };

    const points = [];
    for (let i = 0; i <= 40; i++) {
        const t = i / 40;
        const u = 1 - t;
        // The formula for a cubic Bezier curve, the same curve that
        // bezierCurveTo draws.
        points.push({
            x: u * u * u * a.x + 3 * u * u * t * c1.x + 3 * u * t * t * c2.x + t * t * t * b.x,
            y: u * u * u * a.y + 3 * u * u * t * c1.y + 3 * u * t * t * c2.y + t * t * t * b.y
        });
    }
    return points;
}

// The paths are worked out once, at the start.
const SNAKE_PATHS = {};
Object.keys(SNAKES).forEach(function (head, i) {
    SNAKE_PATHS[head] = snakePath(Number(head), SNAKES[head], i % 2 === 0);
});

// --- Drawing -------------------------------------------------------------

// Soft colors for the squares, two shades for each row, in a checkerboard.
const ROW_COLORS = [
    ["#fde9a9", "#fbd98a"],
    ["#d8edbd", "#bfe0a0"],
    ["#cbe8f5", "#a9d7ee"],
    ["#f8d3dc", "#f1b8c6"]
];

function drawSquares() {
    for (let n = 1; n <= 100; n++) {
        const center = squareCenter(n);
        const row = Math.floor((n - 1) / 10);
        const col = Math.floor(center.x / SQUARE);
        const x = center.x - SQUARE / 2;
        const y = center.y - SQUARE / 2;
        ctx.fillStyle = n === 100 ? "#f6d77a" : ROW_COLORS[row % 4][(row + col) % 2];
        ctx.fillRect(x, y, SQUARE, SQUARE);
        ctx.fillStyle = "rgba(60, 40, 20, 0.6)";
        ctx.font = "bold 12px Arial";
        ctx.textAlign = "left";
        ctx.textBaseline = "top";
        ctx.fillText(n, x + 4, y + 4);
    }
    // A star on 100, the goal.
    const goal = squareCenter(100);
    ctx.fillStyle = "#c99a0e";
    ctx.font = "26px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("★", goal.x, goal.y + 4);

    // The row under the board, where everyone starts.
    ctx.fillStyle = "#f3dfa8";
    ctx.fillRect(0, 500, 500, 50);
    ctx.fillStyle = "rgba(60, 40, 20, 0.6)";
    ctx.font = "bold 14px Arial";
    ctx.textAlign = "right";
    ctx.fillText("START →  1", 490, START_Y);
}

// A ladder: two wooden rails, with rungs between them.
function drawLadder(from, to) {
    const a = squareCenter(from);
    const b = squareCenter(to);
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const length = Math.sqrt(dx * dx + dy * dy);
    const nx = -dy / length * 10;   // half the width of the ladder, across it
    const ny = dx / length * 10;

    ctx.lineCap = "round";
    // The shadow, then the rungs, then the rails on top of them.
    ctx.strokeStyle = "rgba(0, 0, 0, 0.2)";
    ctx.lineWidth = 6;
    [-1, 1].forEach(function (side) {
        ctx.beginPath();
        ctx.moveTo(a.x + nx * side + 4, a.y + ny * side + 4);
        ctx.lineTo(b.x + nx * side + 4, b.y + ny * side + 4);
        ctx.stroke();
    });
    ctx.strokeStyle = "#c98a4b";
    ctx.lineWidth = 4;
    for (let d = 12; d < length - 6; d += 16) {
        const x = a.x + dx * d / length;
        const y = a.y + dy * d / length;
        ctx.beginPath();
        ctx.moveTo(x - nx, y - ny);
        ctx.lineTo(x + nx, y + ny);
        ctx.stroke();
    }
    [-1, 1].forEach(function (side) {
        ctx.strokeStyle = "#6b4423";
        ctx.lineWidth = 7;
        ctx.beginPath();
        ctx.moveTo(a.x + nx * side, a.y + ny * side);
        ctx.lineTo(b.x + nx * side, b.y + ny * side);
        ctx.stroke();
        ctx.strokeStyle = "#a0652e";
        ctx.lineWidth = 4;
        ctx.stroke();
    });
}

// A snake: a body that gets thinner towards the tail, with stripes, and a
// head with eyes and a forked tongue.
function drawSnake(points, color) {
    ctx.lineCap = "round";
    const last = points.length - 1;
    // Three times along the body: a dark outline, the color, and stripes.
    for (let pass = 0; pass < 3; pass++) {
        for (let i = 0; i < last; i++) {
            const width = 15 - 10 * i / last;
            if (pass === 2 && Math.floor(i / 2) % 3 !== 0) {
                continue;   // the stripes are only on some pieces
            }
            ctx.strokeStyle = pass === 0 ? "rgba(30, 20, 10, 0.7)" : pass === 1 ? color : "rgba(0, 0, 0, 0.25)";
            ctx.lineWidth = pass === 0 ? width + 4 : width;
            ctx.beginPath();
            ctx.moveTo(points[i].x, points[i].y);
            ctx.lineTo(points[i + 1].x, points[i + 1].y);
            ctx.stroke();
        }
    }

    // The head points away from the body.
    const head = points[0];
    const angle = Math.atan2(head.y - points[2].y, head.x - points[2].x);
    ctx.save();
    ctx.translate(head.x, head.y);
    ctx.rotate(angle);
    ctx.strokeStyle = "#d42020";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(10, 0);
    ctx.lineTo(19, 0);
    ctx.lineTo(23, -4);
    ctx.moveTo(19, 0);
    ctx.lineTo(23, 4);
    ctx.stroke();
    ctx.beginPath();
    ctx.ellipse(2, 0, 12, 10, 0, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.strokeStyle = "rgba(30, 20, 10, 0.7)";
    ctx.stroke();
    [-1, 1].forEach(function (side) {
        ctx.fillStyle = "white";
        ctx.beginPath();
        ctx.arc(5, side * 5, 3.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#111111";
        ctx.beginPath();
        ctx.arc(6, side * 5, 1.8, 0, Math.PI * 2);
        ctx.fill();
    });
    ctx.restore();
}

// A piece: a pawn with a round head, in the player's color.
function drawPiece(x, y, color) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.25)";
    ctx.beginPath();
    ctx.ellipse(x, y + 13, 11, 4, 0, 0, Math.PI * 2);
    ctx.fill();

    const shine = ctx.createLinearGradient(x - 11, 0, x + 11, 0);
    shine.addColorStop(0, "rgba(255, 255, 255, 0.55)");
    shine.addColorStop(0.4, "rgba(255, 255, 255, 0)");
    shine.addColorStop(1, "rgba(0, 0, 0, 0.25)");
    ctx.beginPath();
    ctx.moveTo(x - 11, y + 12);
    ctx.quadraticCurveTo(x - 9, y + 2, x - 4, y - 3);
    ctx.lineTo(x + 4, y - 3);
    ctx.quadraticCurveTo(x + 9, y + 2, x + 11, y + 12);
    ctx.closePath();
    ctx.arc(x, y - 9, 7, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.fillStyle = shine;
    ctx.fill();
    ctx.strokeStyle = "rgba(0, 0, 0, 0.6)";
    ctx.lineWidth = 1.5;
    ctx.stroke();
}

function draw() {
    drawSquares();
    Object.keys(LADDERS).forEach(function (from) {
        drawLadder(Number(from), LADDERS[from]);
    });
    Object.keys(SNAKES).forEach(function (head, i) {
        drawSnake(SNAKE_PATHS[head], SNAKE_COLORS[i % SNAKE_COLORS.length]);
    });
    // The pieces, the moving one last, so it is on top.
    players.forEach(function (player) {
        if (!moving || moving.player !== player) {
            const spot = restPosition(player);
            drawPiece(spot.x, spot.y, PIECE_COLORS[player.color]);
        }
    });
    if (moving) {
        drawPiece(moving.player.x, moving.player.y, PIECE_COLORS[moving.player.color]);
    }
}

// --- Moving a piece ------------------------------------------------------

// A move is a list of "legs": straight lines to a point, each with a time.
// A hop jumps up a little on the way. The legs are walked one after the
// other, and "done" is called at the end.
function startMove(player, legs, done) {
    const from = restPosition(player);
    player.x = from.x;
    player.y = from.y;
    moving = { player: player, legs: legs, index: 0, from: from, legStart: performance.now(), done: done };
}

function stepMove(now) {
    const leg = moving.legs[moving.index];
    const t = Math.min(1, (now - moving.legStart) / leg.time);
    const player = moving.player;
    player.x = moving.from.x + (leg.to.x - moving.from.x) * t;
    player.y = moving.from.y + (leg.to.y - moving.from.y) * t;
    if (leg.hop) {
        player.y -= Math.sin(Math.PI * t) * 14;
    }
    if (t === 1) {
        moving.from = leg.to;
        moving.index++;
        moving.legStart = now;
        if (moving.index === moving.legs.length) {
            const done = moving.done;
            moving = null;
            done();
        }
    }
}

// The loop: move the moving piece a little, and draw everything, before
// every screen refresh.
function frame(now) {
    if (moving) {
        stepMove(now);
    }
    draw();
    requestAnimationFrame(frame);
}

// --- Playing -------------------------------------------------------------

function current() {
    return players[turnIndex];
}

// Show a number on the die, in the color of the player who rolled it.
function showDie(number, color) {
    dieElement.innerHTML = "";
    dieElement.className = "die " + color;
    PIPS[number].forEach(function (place) {
        const pip = document.createElement("span");
        pip.className = "pip";
        pip.style.gridRow = Math.ceil(place / 3);
        pip.style.gridColumn = (place - 1) % 3 + 1;
        dieElement.appendChild(pip);
    });
}

function roll() {
    if (winner || busy) {
        return;
    }
    busy = true;
    const player = current();
    const number = Math.floor(Math.random() * 6) + 1;
    showDie(number, player.color);
    // Start the tumble again: take the class off, let the browser notice,
    // and put it back, as in Craps.
    dieElement.classList.remove("rolling");
    void dieElement.offsetWidth;
    dieElement.classList.add("rolling");
    messageText.textContent = "";

    // One hop per square. At 100 the piece turns round, for the rest of
    // the roll.
    const legs = [];
    let square = player.square;
    let direction = 1;
    for (let i = 0; i < number; i++) {
        if (square === 100) {
            direction = -1;
        }
        square += direction;
        legs.push({ to: squareCenter(square), time: STEP_TIME, hop: true });
    }
    let text = NAMES[player.color] + " rolled " + number + ".";
    if (direction === -1) {
        text += " Too much! Back to " + square + ".";
    }

    if (LADDERS[square]) {
        text += " A ladder, up to " + LADDERS[square] + "!";
        square = LADDERS[square];
        legs.push({ to: squareCenter(square), time: LADDER_TIME, hop: false });
    } else if (SNAKES[square]) {
        text += " A snake, down to " + SNAKES[square] + "!";
        // Slide along the snake's body, from its head to its tail.
        const path = SNAKE_PATHS[square];
        path.forEach(function (point) {
            legs.push({ to: point, time: SNAKE_TIME / path.length, hop: false });
        });
        square = SNAKES[square];
    }

    // Wait for the die to land, then move.
    update();
    moveTimer = setTimeout(function () {
        startMove(player, legs, function () {
            busy = false;
            player.square = square;
            messageText.textContent = text;
            if (square === 100) {
                winner = player;
            } else {
                turnIndex = (turnIndex + 1) % players.length;
            }
            update();
        });
    }, DIE_TIME);
}

// The name to show: "You" when one person plays against computers.
function playerName(player) {
    const humans = players.filter(function (p) { return p.type === "human"; });
    if (humans.length === 1 && player.type === "human") {
        return "You";
    }
    return NAMES[player.color];
}

// Show whose turn it is, and let a computer roll after a moment.
function update() {
    clearTimeout(computerTimer);
    const player = current();
    rollButton.className = player.color;
    if (winner) {
        const name = playerName(winner);
        statusText.textContent = name === "You" ? "You win! 🎉" : name + " wins!";
        rollButton.disabled = true;
        return;
    }
    rollButton.disabled = busy || player.type === "computer";
    if (busy) {
        return;
    }
    if (player.type === "computer") {
        statusText.textContent = NAMES[player.color] + " is rolling...";
        computerTimer = setTimeout(roll, COMPUTER_DELAY);
    } else {
        const name = playerName(player);
        statusText.textContent = name === "You" ? "Your turn: press Roll." : name + "'s turn: press Roll.";
    }
}

function newGame() {
    clearTimeout(computerTimer);
    clearTimeout(moveTimer);
    busy = false;
    const mode = MODES[modeSelect.value];
    players = COLORS.filter(function (color) {
        return mode[color];
    }).map(function (color) {
        return { color: color, type: mode[color], square: 0, x: 0, y: 0 };
    });
    turnIndex = 0;
    winner = null;
    moving = null;
    messageText.textContent = "";
    showDie(6, players[0].color);
    update();
}

// --- Buttons -------------------------------------------------------------

rollButton.addEventListener("click", roll);
restartButton.addEventListener("click", newGame);
modeSelect.addEventListener("change", newGame);

// --- Start ---------------------------------------------------------------

newGame();
draw();
requestAnimationFrame(frame);
