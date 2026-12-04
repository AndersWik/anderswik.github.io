/*
 * Magic Cube: a 3 x 3 x 3 cube puzzle, drawn with CSS 3D transforms.
 *
 * The model is 26 small cubes ("cubies"). Each has a position, with x, y
 * and z from -1 to 1, and a rotation, a 3 x 3 matrix. The axes are those of
 * CSS: x to the right, y down, z towards you. A turn rotates the 9 cubies of
 * one layer by 90 degrees round an axis.
 *
 * Each cubie is a div with six sides. The code only sets its transform: a
 * matrix3d from its rotation and position. The browser draws the 3D. The
 * whole cube has one more matrix, the view, which you change when you drag
 * on the background.
 */

// --- Constants -------------------------------------------------------------

// The six sides of a cubie: the direction each one faces, its CSS class,
// and the color of its sticker when it is on the outside of a solved cube.
const SIDES = [
  { normal: [1, 0, 0], name: "right", color: "#c41e3a" },   // red
  { normal: [-1, 0, 0], name: "left", color: "#ff7f1a" },   // orange
  { normal: [0, 1, 0], name: "down", color: "#ffd500" },    // yellow
  { normal: [0, -1, 0], name: "up", color: "#ffffff" },     // white
  { normal: [0, 0, 1], name: "front", color: "#009b48" },   // green
  { normal: [0, 0, -1], name: "back", color: "#0046ad" },   // blue
];

// The face turns on the keyboard: [axis, layer, direction]. A direction of
// 1 turns the face clockwise, as you see it from the outside of the cube.
const KEYS = {
  r: [0, 1, 1], l: [0, -1, -1],
  d: [1, 1, 1], u: [1, -1, -1],
  f: [2, 1, 1], b: [2, -1, -1],
};

const SHUFFLE_TURNS = 25;
const TURN_TIME = 200;                 // milliseconds for one quarter turn
const DRAG_TO_TURN = 12;               // pixels of drag before a layer turns
const SPIN_SPEED = 0.01;               // radians of spin for each pixel of drag
const BEST_KEY = "magic-cube-best";

// --- Elements --------------------------------------------------------------

const scene = document.getElementById("scene");
const cubeElement = document.getElementById("cube");
const statusText = document.getElementById("status");
const movesText = document.getElementById("moves");
const bestText = document.getElementById("best");

// --- State -----------------------------------------------------------------

let cubies = [];          // { pos: [x, y, z], rot: 3 x 3 matrix, element }
let view = startView();   // the rotation of the whole cube, as you see it
let turning = null;       // the turn that moves now: { axis, layer, direction, start }
let queue = [];           // turns that wait
let moves = 0;
let solved = false;
let size = 58;            // pixels of one cubie, the same as --s in the CSS

// --- Matrices --------------------------------------------------------------
// A 3 x 3 matrix is a list of 3 rows. These are the usual rotation
// matrices. In the CSS axes, a positive angle round an axis that points to
// you turns clockwise on the screen, because y points down.

function rotation(axis, angle) {
  const c = Math.cos(angle);
  const s = Math.sin(angle);
  if (axis === 0) return [[1, 0, 0], [0, c, -s], [0, s, c]];
  if (axis === 1) return [[c, 0, s], [0, 1, 0], [-s, 0, c]];
  return [[c, -s, 0], [s, c, 0], [0, 0, 1]];
}

function multiply(a, b) {
  const m = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      m[i][j] = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j];
    }
  }
  return m;
}

function apply(m, v) {
  return [0, 1, 2].map(function (i) { return m[i][0] * v[0] + m[i][1] * v[1] + m[i][2] * v[2]; });
}

function roundMatrix(m) {
  return m.map(function (row) { return row.map(Math.round); });
}

function identity() {
  return [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
}

// CSS matrix3d takes 16 numbers, column by column.
function matrix3d(m, t) {
  return "matrix3d(" + [
    m[0][0], m[1][0], m[2][0], 0,
    m[0][1], m[1][1], m[2][1], 0,
    m[0][2], m[1][2], m[2][2], 0,
    t[0], t[1], t[2], 1,
  ].join(",") + ")";
}

// The view at the start: turned a little to the left, and tipped towards
// you, so you see the front, the right side and the top.
function startView() {
  return multiply(rotation(0, -0.45), rotation(1, -0.6));
}

// Many small rotations make a matrix a little crooked. This makes the rows
// square to each other and of length 1 again.
function straighten(m) {
  const length = function (v) { return Math.hypot(v[0], v[1], v[2]); };
  const scale = function (v, k) { return v.map(function (x) { return x * k; }); };
  const dot = function (a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; };
  let a = scale(m[0], 1 / length(m[0]));
  let b = m[1].map(function (x, i) { return x - dot(m[1], a) * a[i]; });
  b = scale(b, 1 / length(b));
  const c = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  return [a, b, c];
}

// --- The cube --------------------------------------------------------------

function makeCube() {
  cubeElement.innerHTML = "";
  cubies = [];
  for (let x = -1; x <= 1; x++) {
    for (let y = -1; y <= 1; y++) {
      for (let z = -1; z <= 1; z++) {
        if (x === 0 && y === 0 && z === 0) continue;   // nobody sees the middle
        const element = document.createElement("div");
        element.className = "cubie";
        const cubie = { pos: [x, y, z], rot: identity(), element: element };
        SIDES.forEach(function (side, index) {
          const face = document.createElement("div");
          face.className = "face " + side.name;
          // A side has a sticker only on the outside of the cube.
          if (side.normal[0] * x + side.normal[1] * y + side.normal[2] * z === 1) {
            const sticker = document.createElement("div");
            sticker.className = "sticker";
            sticker.style.backgroundColor = side.color;
            face.appendChild(sticker);
            face.dataset.cubie = cubies.length;
            face.dataset.side = index;
          }
          element.appendChild(face);
        });
        cubeElement.appendChild(element);
        cubies.push(cubie);
      }
    }
  }
}

// One quarter turn of a layer, in the model: the cubies of the layer move to
// new positions, and turn with it. Rounding keeps the numbers exact.
function applyTurn(axis, layer, direction) {
  const turn = roundMatrix(rotation(axis, direction * Math.PI / 2));
  for (const cubie of cubies) {
    if (cubie.pos[axis] !== layer) continue;
    cubie.pos = apply(turn, cubie.pos).map(Math.round);
    cubie.rot = roundMatrix(multiply(turn, cubie.rot));
  }
}

// The cube is solved when all the stickers that face the same way have the
// same color.
function isSolved() {
  const colors = {};
  for (const cubie of cubies) {
    SIDES.forEach(function (side, index) {
      if (!hasSticker(cubie, index)) return;
      const facing = apply(cubie.rot, side.normal).join(",");
      if (colors[facing] === undefined) colors[facing] = index;
      else if (colors[facing] !== index) colors.bad = true;
    });
  }
  return !colors.bad;
}

function hasSticker(cubie, index) {
  return cubie.element.children[index].firstChild !== null;
}

// Start solved, and make random turns of the outer layers. A turn is never
// round the same axis as the turn before it, or the two can cancel.
function shuffle() {
  makeCube();
  let previous = -1;
  for (let i = 0; i < SHUFFLE_TURNS; i++) {
    let axis;
    do {
      axis = Math.floor(Math.random() * 3);
    } while (axis === previous);
    applyTurn(axis, Math.random() < 0.5 ? -1 : 1, Math.random() < 0.5 ? -1 : 1);
    previous = axis;
  }
  if (isSolved()) shuffle();
}

// --- Turns that move -------------------------------------------------------

function queueTurn(axis, layer, direction) {
  if (solved) return;
  queue.push({ axis: axis, layer: layer, direction: direction });
  if (!turning) nextTurn();
}

function nextTurn() {
  turning = queue.shift() || null;
  if (turning) {
    turning.start = performance.now();
    requestAnimationFrame(animate);
  }
}

function animate(now) {
  if (!turning) return;
  const progress = Math.min(1, (now - turning.start) / TURN_TIME);
  if (progress < 1) {
    render(progress);
    requestAnimationFrame(animate);
    return;
  }
  applyTurn(turning.axis, turning.layer, turning.direction);
  turning = null;
  moves++;
  render(0);
  if (isSolved()) win();
  else nextTurn();
}

function win() {
  solved = true;
  queue = [];
  cubeElement.classList.add("solved");
  const best = loadBest();
  if (best === null || moves < best) {
    saveBest(moves);
    statusText.textContent = "Solved in " + moves + " moves. A new best!";
  } else {
    statusText.textContent = "Solved in " + moves + " moves.";
  }
  showStats();
}

// --- Drawing ---------------------------------------------------------------

// progress is how far the turn that moves now has come, from 0 to 1.
function render(progress) {
  cubeElement.style.transform = matrix3d(view, [0, 0, 0]);
  let extra = null;
  if (turning) {
    const eased = 1 - Math.pow(1 - progress, 3);
    extra = rotation(turning.axis, turning.direction * eased * Math.PI / 2);
  }
  for (const cubie of cubies) {
    let rot = cubie.rot;
    let pos = cubie.pos.map(function (v) { return v * size; });
    if (extra && cubie.pos[turning.axis] === turning.layer) {
      rot = multiply(extra, rot);
      pos = apply(extra, pos);
    }
    cubie.element.style.transform = matrix3d(rot, pos);
  }
  showStats();
}

function showStats() {
  movesText.textContent = moves;
  const best = loadBest();
  bestText.textContent = best === null ? "–" : best;
}

// --- Dragging --------------------------------------------------------------
// A drag on the background spins the whole cube. A drag on a sticker turns
// a layer: the code finds the edge of the sticker that points most along
// the drag, and turns the layer that moves the sticker that way.

let drag = null;

function onPointerDown(event) {
  const face = event.target.closest(".face[data-cubie]");
  drag = {
    x: event.clientX, y: event.clientY,
    startX: event.clientX, startY: event.clientY,
    cubie: face ? cubies[Number(face.dataset.cubie)] : null,
    side: face ? Number(face.dataset.side) : null,
    done: false,
  };
  try {
    scene.setPointerCapture(event.pointerId);   // keep the drag when it leaves the scene
  } catch (e) {
    // Not a real pointer: the drag still works inside the scene.
  }
}

function onPointerMove(event) {
  if (!drag) return;
  if (drag.cubie) {
    const dx = event.clientX - drag.startX;
    const dy = event.clientY - drag.startY;
    if (!drag.done && Math.hypot(dx, dy) > DRAG_TO_TURN) {
      drag.done = true;
      turnByDrag(drag.cubie, drag.side, dx, dy);
    }
    return;
  }
  const dx = event.clientX - drag.x;
  const dy = event.clientY - drag.y;
  drag.x = event.clientX;
  drag.y = event.clientY;
  // Right turns the cube round the screen's y axis, down round its x axis.
  view = straighten(multiply(rotation(1, dx * SPIN_SPEED), multiply(rotation(0, -dy * SPIN_SPEED), view)));
  render(0);
}

function onPointerUp() {
  drag = null;
}

function turnByDrag(cubie, side, dx, dy) {
  if (turning || queue.length > 0 || solved) return;
  // The direction that the sticker faces now, in the cube.
  const normal = apply(cubie.rot, SIDES[side].normal).map(Math.round);
  // The two axes along the sticker, and the one that is most like the drag
  // on the screen. The view matrix gives where an axis points on the screen.
  let best = null;
  for (let axis = 0; axis < 3; axis++) {
    if (normal[axis] !== 0) continue;
    const along = [0, 0, 0];
    along[axis] = 1;
    const screen = apply(view, along);
    const length = Math.hypot(screen[0], screen[1]) || 1;
    const match = (screen[0] * dx + screen[1] * dy) / length / Math.hypot(dx, dy);
    if (!best || Math.abs(match) > Math.abs(best.match)) best = { axis: axis, match: match };
  }
  const tangent = [0, 0, 0];
  tangent[best.axis] = Math.sign(best.match);
  // To move a sticker along the tangent, turn round normal x tangent.
  const turnAxis = [
    normal[1] * tangent[2] - normal[2] * tangent[1],
    normal[2] * tangent[0] - normal[0] * tangent[2],
    normal[0] * tangent[1] - normal[1] * tangent[0],
  ];
  const axis = turnAxis.findIndex(function (v) { return v !== 0; });
  queueTurn(axis, cubie.pos[axis], turnAxis[axis]);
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

// --- Game ------------------------------------------------------------------

function readSize() {
  size = parseFloat(getComputedStyle(scene).getPropertyValue("--s")) || 58;
}

function newGame() {
  queue = [];
  turning = null;
  shuffle();
  moves = 0;
  solved = false;
  cubeElement.classList.remove("solved");
  statusText.textContent = "Turn the layers until each face has one color.";
  render(0);
}

scene.addEventListener("pointerdown", onPointerDown);
scene.addEventListener("pointermove", onPointerMove);
scene.addEventListener("pointerup", onPointerUp);
scene.addEventListener("pointercancel", onPointerUp);

document.getElementById("newGame").addEventListener("click", newGame);
document.getElementById("resetView").addEventListener("click", function () {
  view = startView();
  render(0);
});

document.addEventListener("keydown", function (event) {
  const turn = KEYS[event.key.toLowerCase()];
  if (!turn || event.ctrlKey || event.metaKey || event.altKey) return;
  if (["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName)) return;
  event.preventDefault();
  queueTurn(turn[0], turn[1], event.shiftKey ? -turn[2] : turn[2]);
});

window.addEventListener("resize", function () {
  readSize();
  render(0);
});

readSize();
newGame();
