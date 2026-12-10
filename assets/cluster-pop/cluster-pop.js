/*
 * Cluster Pop: a puzzle shooter. Pieces hang from the ceiling in a grid of
 * hexagons. Shoot pieces from the launcher at the bottom. Three or more of
 * the same kind that touch pop, and the pieces that no longer hang from the
 * ceiling fall. Each shot that pops nothing fills the danger meter, and when
 * it is full, the ceiling moves down a row.
 *
 * Two themes, Ocean and Space, with the same game: only the pictures and
 * the moving background change. The pieces of the same kind have the same
 * color in both themes, so a switch in the middle of a game is fair.
 */

// --- Sizes -----------------------------------------------------------------
// The code draws on a board of 400 x 600 units. The canvas scales it.

const W = 400;
const H = 600;
const R = 20;                          // the radius of a piece
const COLS = 10;                       // pieces on an even row; odd rows have 9
const ROW_H = R * Math.sqrt(3);        // rows of hexagons overlap
const LAUNCH_X = W / 2;
const LAUNCH_Y = 556;
const DEADLINE = 500;                  // a piece below this line ends the game
const SHOT_SPEED = 900;                // units a second
const MIN_ANGLE = 8 * Math.PI / 180;   // the launcher cannot shoot flat
const MAX_ANGLE = Math.PI - MIN_ANGLE;

// Kinds 0 to 5 are normal pieces. ROCK never pops. WILD becomes the kind
// of piece that it hits.
const ROCK = 6;
const WILD = 7;
const KIND_COLORS = ["#ff5a6e", "#ff9a3c", "#ffd84a", "#5fd38a", "#4aa8ff", "#b479ff"];

const THEMES = {
  ocean: {
    name: "Ocean",
    files: ["piece-shell", "piece-starfish", "piece-pearl", "piece-coral", "piece-seaglass",
      "piece-jellyfish", "blocker-rock-1", "whirlpool"],
    ceiling: ["#2b4a52", "#13262c"],
    edge: "#5c8a8f",
  },
  space: {
    name: "Space",
    files: ["piece-planet", "piece-sun", "piece-moon", "piece-comet", "piece-crystal",
      "piece-asteroid", "blocker-rock-1", "black-hole"],
    ceiling: ["#4a4660", "#1f1c33"],
    edge: "#9a90c8",
  },
};

const SAVE_KEY = "cluster-pop";

// --- Elements --------------------------------------------------------------

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const levelText = document.getElementById("level");
const scoreText = document.getElementById("score");
const bestText = document.getElementById("best");
const dangerFill = document.getElementById("dangerFill");
const themeButton = document.getElementById("themeButton");

// --- State -----------------------------------------------------------------

let grid = [];             // grid[row][col]: a kind, or null for an empty cell
let ceiling = 0;           // how many rows the ceiling has moved down
let level = 1;
let score = 0;
let danger = 0;
let dangerMax = 7;
let current = 0;           // the kind in the launcher
let next = 0;              // the kind that comes after it
let angle = Math.PI / 2;   // the aim: straight up
let shot = null;           // the piece in flight: { x, y, vx, vy, kind }
let popping = [];          // pieces that pop: { x, y, kind, age }
let falling = [];          // pieces that fall: { x, y, vy, kind }
let state = "aim";         // aim, flying, clear or over
let saved = load();
let theme = saved.theme === "space" ? "space" : "ocean";
let sprites = { ocean: [], space: [] };
let scene = null;
let keys = {};

// --- Saved settings --------------------------------------------------------

function load() {
  try {
    return JSON.parse(localStorage.getItem(SAVE_KEY)) || {};
  } catch (e) {
    return {};
  }
}

function save() {
  try {
    localStorage.setItem(SAVE_KEY, JSON.stringify({ theme: theme, best: saved.best || 0 }));
  } catch (e) {
    // A private window can block storage. The game works without it.
  }
}

// --- Pictures --------------------------------------------------------------
// Each SVG is drawn once on a small canvas. Drawing that canvas is faster
// than drawing the SVG again in each frame.

function loadSprites(name) {
  THEMES[name].files.forEach(function (file, kind) {
    const image = new Image();
    image.onload = function () {
      const sprite = document.createElement("canvas");
      sprite.width = 128;
      sprite.height = 128;
      sprite.getContext("2d").drawImage(image, 0, 0, 128, 128);
      sprites[name][kind] = sprite;
    };
    image.src = "/assets/cluster-pop/images/" + name + "/" + file + ".svg";
  });
}

// --- The grid --------------------------------------------------------------

function colsIn(row) {
  return row % 2 === 0 ? COLS : COLS - 1;
}

function cellX(row, col) {
  return R + col * 2 * R + (row % 2 === 1 ? R : 0);
}

function cellY(row) {
  return R + (row + ceiling) * ROW_H;
}

// The six cells next to a cell. Odd rows are moved half a piece to the right.
function neighbours(row, col) {
  const shift = row % 2 === 1 ? 1 : 0;
  const list = [
    [row, col - 1], [row, col + 1],
    [row - 1, col - 1 + shift], [row - 1, col + shift],
    [row + 1, col - 1 + shift], [row + 1, col + shift],
  ];
  return list.filter(function (cell) {
    return cell[0] >= 0 && cell[1] >= 0 && cell[1] < colsIn(cell[0]);
  });
}

function get(row, col) {
  return grid[row] ? grid[row][col] : null;
}

function set(row, col, kind) {
  while (grid.length <= row) grid.push(new Array(colsIn(grid.length)).fill(null));
  grid[row][col] = kind;
}

function eachPiece(callback) {
  grid.forEach(function (cells, row) {
    cells.forEach(function (kind, col) {
      if (kind !== null) callback(row, col, kind);
    });
  });
}

// The normal kinds that are on the board. The launcher only gets these, so
// you never have a piece that cannot match.
function kindsOnBoard() {
  const found = new Set();
  eachPiece(function (row, col, kind) {
    if (kind < ROCK) found.add(kind);
  });
  return Array.from(found);
}

// --- Levels ----------------------------------------------------------------

function kindsForLevel() {
  return Math.min(6, 3 + Math.ceil(level / 2));
}

// A new level: rows of random pieces. A piece often has the same kind as
// the piece to its left or above it, so there are groups to aim at.
function makeLevel() {
  grid = [];
  ceiling = 0;
  danger = 0;
  dangerMax = Math.max(4, 8 - Math.floor(level / 3));
  const rows = Math.min(4 + level, 9);
  const kinds = kindsForLevel();
  const rockChance = level < 3 ? 0 : Math.min(0.12, 0.03 * (level - 2));
  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < colsIn(row); col++) {
      let kind = Math.floor(Math.random() * kinds);
      const left = get(row, col - 1);
      const above = get(row - 1, col);
      if (left !== null && left < ROCK && Math.random() < 0.3) kind = left;
      else if (above !== null && above !== undefined && above < ROCK && Math.random() < 0.3) kind = above;
      if (Math.random() < rockChance) kind = ROCK;
      set(row, col, kind);
    }
  }
  current = randomKind();
  next = randomKind();
  shot = null;
  state = "aim";
  updateHud();
}

function randomKind() {
  const kinds = kindsOnBoard();
  if (level >= 2 && Math.random() < 1 / 15) return WILD;
  if (kinds.length === 0) return 0;
  return kinds[Math.floor(Math.random() * kinds.length)];
}

// --- Shooting --------------------------------------------------------------

function shoot() {
  if (state !== "aim") return;
  shot = {
    x: LAUNCH_X, y: LAUNCH_Y,
    vx: Math.cos(angle) * SHOT_SPEED, vy: -Math.sin(angle) * SHOT_SPEED,
    kind: current,
  };
  current = next;
  next = randomKind();
  state = "flying";
}

// Move a piece by small steps, so it cannot jump through another piece.
// Returns what it hit: "ceiling", a piece { row, col }, or null.
function step(piece, dt) {
  const steps = Math.ceil(Math.hypot(piece.vx, piece.vy) * dt / (R / 3));
  for (let i = 0; i < steps; i++) {
    piece.x += piece.vx * dt / steps;
    piece.y += piece.vy * dt / steps;
    // The side walls bounce the piece back.
    if (piece.x < R) { piece.x = 2 * R - piece.x; piece.vx = -piece.vx; }
    if (piece.x > W - R) { piece.x = 2 * (W - R) - piece.x; piece.vx = -piece.vx; }
    if (piece.y - R <= ceiling * ROW_H) return "ceiling";
    let hit = null;
    eachPiece(function (row, col) {
      // A little less than two radii, so a shot can pass close to a piece.
      if (!hit && Math.hypot(piece.x - cellX(row, col), piece.y - cellY(row)) < R * 1.7) hit = { row: row, col: col };
    });
    if (hit) return hit;
  }
  return null;
}

// The empty cell nearest to where the shot stopped. A cell must be on the
// top row, or next to a piece, so that it hangs from something.
function nearestCell(x, y) {
  let best = null;
  const rows = grid.length + 1;
  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < colsIn(row); col++) {
      if (get(row, col) !== null && get(row, col) !== undefined) continue;
      const touches = row === 0 || neighbours(row, col).some(function (cell) {
        const kind = get(cell[0], cell[1]);
        return kind !== null && kind !== undefined;
      });
      if (!touches) continue;
      const distance = Math.hypot(x - cellX(row, col), y - cellY(row));
      if (!best || distance < best.distance) best = { row: row, col: col, distance: distance };
    }
  }
  return best;
}

function land(hit) {
  const cell = nearestCell(shot.x, shot.y);
  let kind = shot.kind;
  shot = null;
  // A wildcard becomes the kind that it hit, or the most common kind next to it.
  if (kind === WILD) {
    const hitKind = hit !== "ceiling" ? get(hit.row, hit.col) : null;
    kind = hitKind !== null && hitKind < ROCK ? hitKind : commonNeighbour(cell.row, cell.col);
  }
  set(cell.row, cell.col, kind);

  const group = sameKind(cell.row, cell.col);
  if (group.length >= 3) {
    group.forEach(function (c) {
      popping.push({ x: cellX(c[0], c[1]), y: cellY(c[0]), kind: get(c[0], c[1]), age: 0 });
      grid[c[0]][c[1]] = null;
    });
    const dropped = dropLoose();
    score += group.length * 10 + dropped * 20;
    danger = Math.max(0, danger - 2);
  } else {
    danger++;
    if (danger >= dangerMax) {
      danger = 0;
      ceiling++;
    }
  }
  trimRows();
  if (current >= 0 && current < ROCK && !kindsOnBoard().includes(current)) current = randomKind();
  if (next >= 0 && next < ROCK && !kindsOnBoard().includes(next)) next = randomKind();

  if (kindsOnBoard().length === 0) {
    // All the pieces that can pop are gone: the rocks that are left fall.
    const rocks = dropAll();
    score += rocks * 20 + 500 + level * 100;
    state = "clear";
  } else if (tooLow()) {
    state = "over";
  } else {
    state = "aim";
  }
  if (score > (saved.best || 0)) {
    saved.best = score;
    save();
  }
  updateHud();
}

function commonNeighbour(row, col) {
  const count = {};
  neighbours(row, col).forEach(function (c) {
    const kind = get(c[0], c[1]);
    if (kind !== null && kind !== undefined && kind < ROCK) count[kind] = (count[kind] || 0) + 1;
  });
  const kinds = Object.keys(count);
  if (kinds.length === 0) return kindsOnBoard()[0] || 0;
  kinds.sort(function (a, b) { return count[b] - count[a]; });
  return Number(kinds[0]);
}

// All the pieces of the same kind that touch this one, and the ones that
// touch them, and so on: a flood fill.
function sameKind(row, col) {
  const kind = get(row, col);
  const seen = new Set([row + "," + col]);
  const group = [[row, col]];
  for (let i = 0; i < group.length; i++) {
    neighbours(group[i][0], group[i][1]).forEach(function (c) {
      const key = c[0] + "," + c[1];
      if (!seen.has(key) && get(c[0], c[1]) === kind) {
        seen.add(key);
        group.push(c);
      }
    });
  }
  return group;
}

// The pieces that do not hang from the ceiling fall. A flood fill from the
// top row finds all the pieces that hang. The others fall.
function dropLoose() {
  const hanging = new Set();
  const queue = [];
  (grid[0] || []).forEach(function (kind, col) {
    if (kind !== null) {
      hanging.add("0," + col);
      queue.push([0, col]);
    }
  });
  for (let i = 0; i < queue.length; i++) {
    neighbours(queue[i][0], queue[i][1]).forEach(function (c) {
      const key = c[0] + "," + c[1];
      const kind = get(c[0], c[1]);
      if (!hanging.has(key) && kind !== null && kind !== undefined) {
        hanging.add(key);
        queue.push(c);
      }
    });
  }
  let dropped = 0;
  eachPiece(function (row, col, kind) {
    if (!hanging.has(row + "," + col)) {
      falling.push({ x: cellX(row, col), y: cellY(row), vy: -60 - Math.random() * 80, kind: kind });
      grid[row][col] = null;
      dropped++;
    }
  });
  return dropped;
}

function dropAll() {
  let dropped = 0;
  eachPiece(function (row, col, kind) {
    falling.push({ x: cellX(row, col), y: cellY(row), vy: -60 - Math.random() * 80, kind: kind });
    grid[row][col] = null;
    dropped++;
  });
  return dropped;
}

// Remove empty rows at the bottom of the grid.
function trimRows() {
  while (grid.length > 0 && grid[grid.length - 1].every(function (k) { return k === null; })) grid.pop();
}

function tooLow() {
  let low = false;
  eachPiece(function (row) {
    if (cellY(row) + R > DEADLINE) low = true;
  });
  return low;
}

// --- Update ----------------------------------------------------------------

function update(dt) {
  if (keys.ArrowLeft) angle = Math.min(MAX_ANGLE, angle + 1.6 * dt);
  if (keys.ArrowRight) angle = Math.max(MIN_ANGLE, angle - 1.6 * dt);

  if (state === "flying" && shot) {
    const hit = step(shot, dt);
    if (hit) land(hit);
  }
  popping.forEach(function (p) { p.age += dt; });
  popping = popping.filter(function (p) { return p.age < 0.25; });
  falling.forEach(function (p) {
    p.vy += 1400 * dt;
    p.y += p.vy * dt;
  });
  falling = falling.filter(function (p) { return p.y < H + R * 2; });
}

// --- Drawing ---------------------------------------------------------------

function drawPiece(kind, x, y, scale) {
  const r = R * (scale || 1);
  // A soft disc in the color of the kind, so the kinds are easy to see.
  if (kind < ROCK) {
    const glow = ctx.createRadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r);
    glow.addColorStop(0, "rgba(255, 255, 255, 0.55)");
    glow.addColorStop(1, KIND_COLORS[kind] + "99");
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(x, y, r * 0.96, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = KIND_COLORS[kind];
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }
  const sprite = sprites[theme][kind];
  const size = r * (kind < ROCK ? 1.6 : 2);
  if (sprite) ctx.drawImage(sprite, x - size / 2, y - size / 2, size, size);
}

function drawCeiling() {
  const colors = THEMES[theme].ceiling;
  const bottom = ceiling * ROW_H;
  if (bottom <= 0) {
    ctx.fillStyle = THEMES[theme].edge;
    ctx.fillRect(0, 0, W, 3);
    return;
  }
  const g = ctx.createLinearGradient(0, 0, 0, bottom);
  g.addColorStop(0, colors[1]);
  g.addColorStop(1, colors[0]);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, bottom);
  ctx.fillStyle = THEMES[theme].edge;
  ctx.fillRect(0, bottom - 3, W, 3);
  // Bolts along the edge of the ceiling.
  for (let x = 20; x < W; x += 40) {
    ctx.beginPath();
    ctx.arc(x, bottom - 10, 3, 0, Math.PI * 2);
    ctx.fill();
  }
}

// The path of the shot, with bounces, as a row of dots.
function drawGuide() {
  const ghost = { x: LAUNCH_X, y: LAUNCH_Y, vx: Math.cos(angle) * SHOT_SPEED, vy: -Math.sin(angle) * SHOT_SPEED };
  ctx.fillStyle = "rgba(255, 255, 255, 0.75)";
  for (let i = 0; i < 26; i++) {
    if (step(ghost, 18 / SHOT_SPEED)) break;
    if (i > 1) {
      ctx.beginPath();
      ctx.arc(ghost.x, ghost.y, 2.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }
}

function drawLauncher() {
  // The barrel points where you aim.
  ctx.save();
  ctx.translate(LAUNCH_X, LAUNCH_Y);
  ctx.rotate(-angle);
  ctx.fillStyle = "rgba(255, 255, 255, 0.85)";
  ctx.fillRect(0, -6, R * 2.2, 12);
  ctx.restore();
  ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
  ctx.beginPath();
  ctx.arc(LAUNCH_X, LAUNCH_Y, R + 6, 0, Math.PI * 2);
  ctx.fill();
  if (state === "aim") drawPiece(current, LAUNCH_X, LAUNCH_Y);
  // The next piece, smaller, at the left.
  ctx.fillStyle = "rgba(255, 255, 255, 0.85)";
  ctx.font = "bold 12px Arial, sans-serif";
  ctx.textAlign = "center";
  ctx.fillText("Next", 50, LAUNCH_Y - 26);
  drawPiece(next, 50, LAUNCH_Y, 0.75);
}

function drawMessage(title, text) {
  ctx.fillStyle = "rgba(0, 0, 0, 0.55)";
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = "#ffffff";
  ctx.textAlign = "center";
  ctx.font = "bold 32px Ubuntu, Arial, sans-serif";
  ctx.fillText(title, W / 2, H / 2 - 10);
  ctx.font = "16px Arial, sans-serif";
  ctx.fillText(text, W / 2, H / 2 + 24);
}

function draw(time, dt) {
  scene.frame(ctx, W, H, time, dt);
  drawCeiling();

  // The deadline: a piece below it ends the game.
  ctx.strokeStyle = "rgba(255, 255, 255, 0.35)";
  ctx.setLineDash([8, 8]);
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(0, DEADLINE);
  ctx.lineTo(W, DEADLINE);
  ctx.stroke();
  ctx.setLineDash([]);

  eachPiece(function (row, col, kind) { drawPiece(kind, cellX(row, col), cellY(row)); });
  popping.forEach(function (p) {
    ctx.globalAlpha = 1 - p.age / 0.25;
    drawPiece(p.kind, p.x, p.y, 1 + p.age * 2);
  });
  ctx.globalAlpha = 1;
  falling.forEach(function (p) { drawPiece(p.kind, p.x, p.y); });

  if (state === "aim") drawGuide();
  if (shot) drawPiece(shot.kind, shot.x, shot.y);
  drawLauncher();

  if (state === "clear") drawMessage("Level " + level + " clear!", "Click or tap for the next level");
  if (state === "over") drawMessage("Game over", "Click or tap to play again");
}

// --- The loop --------------------------------------------------------------

let lastTime = null;

function frame(now) {
  if (lastTime === null) lastTime = now;
  const dt = Math.min((now - lastTime) / 1000, 0.05);
  lastTime = now;
  update(dt);
  draw(now / 1000, dt);
  requestAnimationFrame(frame);
}

// --- Size ------------------------------------------------------------------

function resize() {
  const ratio = window.devicePixelRatio || 1;
  const width = canvas.clientWidth || W;
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(width * 1.5 * ratio);
  const scale = canvas.width / W;
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
}

// --- Input -----------------------------------------------------------------

function aimAt(event) {
  const rect = canvas.getBoundingClientRect();
  const x = (event.clientX - rect.left) * W / rect.width;
  const y = (event.clientY - rect.top) * H / rect.height;
  const a = Math.atan2(LAUNCH_Y - y, x - LAUNCH_X);
  angle = Math.max(MIN_ANGLE, Math.min(MAX_ANGLE, a < 0 ? (x < LAUNCH_X ? MAX_ANGLE : MIN_ANGLE) : a));
}

let pressed = false;

canvas.addEventListener("pointerdown", function (event) {
  if (state === "clear") { level++; makeLevel(); return; }
  if (state === "over") { newGame(); return; }
  pressed = true;
  aimAt(event);
});

canvas.addEventListener("pointermove", function (event) {
  // A mouse aims when it moves. A finger aims while it is on the screen.
  if (event.pointerType === "mouse" || pressed) aimAt(event);
});

canvas.addEventListener("pointerup", function (event) {
  if (!pressed) return;
  pressed = false;
  aimAt(event);
  shoot();
});

canvas.addEventListener("pointercancel", function () { pressed = false; });

document.addEventListener("keydown", function (event) {
  if (["ArrowLeft", "ArrowRight", " ", "ArrowUp"].includes(event.key)) event.preventDefault();
  keys[event.key] = true;
  if (event.key === " " || event.key === "ArrowUp") {
    if (state === "clear") { level++; makeLevel(); }
    else if (state === "over") newGame();
    else shoot();
  }
});

document.addEventListener("keyup", function (event) { keys[event.key] = false; });

themeButton.addEventListener("click", function () {
  setTheme(theme === "ocean" ? "space" : "ocean");
  save();
});

document.getElementById("newGame").addEventListener("click", newGame);

window.addEventListener("resize", resize);

// --- Themes ----------------------------------------------------------------

function setTheme(name) {
  theme = name;
  scene = name === "ocean" ? oceanScene() : spaceScene();
  scene.resize(W, H);
  themeButton.textContent = "Theme: " + THEMES[name].name;
  canvas.style.backgroundColor = name === "ocean" ? "#0b74a0" : "#24216f";
}

function updateHud() {
  levelText.textContent = level;
  scoreText.textContent = score;
  bestText.textContent = saved.best || 0;
  dangerFill.style.width = (danger / dangerMax * 100) + "%";
}

function newGame() {
  level = 1;
  score = 0;
  popping = [];
  falling = [];
  makeLevel();
}

// --- The ocean background --------------------------------------------------
// From the Ocean Reef theme: an underwater gradient with light rays from the
// surface, and bubbles that rise and drift left and right. Bigger bubbles
// rise faster, and their shape wobbles a little.

function oceanScene() {
  let bubbles = [];
  let w = 0;
  let h = 0;

  function make(y, x, maxR) {
    const r = 2 + Math.pow(Math.random(), 2.4) * (maxR || 22);
    return {
      x: x === undefined ? Math.random() * w : x,
      y: y,
      r: r,
      speed: 22 + r * 2.6 + Math.random() * 14,
      amp: 4 + Math.random() * 12 + r * 0.4,
      freq: 0.6 + Math.random() * 1.3,
      phase: Math.random() * Math.PI * 2,
      aspect: 0.82 + Math.random() * 0.36,
    };
  }

  // A bubble that leaves at the top starts again at the bottom, sometimes
  // as a small group.
  function respawn() {
    const y = h + 30 + Math.random() * 60;
    if (Math.random() < 0.15) {
      const x = Math.random() * w;
      const group = [];
      const count = 3 + Math.floor(Math.random() * 3);
      for (let i = 0; i < count; i++) group.push(make(y + i * 14, x + (Math.random() - 0.5) * 30, 7));
      return group;
    }
    return [make(y)];
  }

  function drawBubble(c, b, t) {
    const x = b.x + Math.sin(t * b.freq + b.phase) * b.amp;
    const wobble = Math.sin(t * 4.2 + b.phase) * 0.07;
    const rx = b.r * b.aspect * (1 + wobble);
    const ry = (b.r / b.aspect) * (1 - wobble);
    const fill = c.createRadialGradient(x - rx * 0.3, b.y - ry * 0.3, 0, x, b.y, Math.max(rx, ry));
    fill.addColorStop(0, "rgba(255,255,255,0.04)");
    fill.addColorStop(0.75, "rgba(170,235,255,0.10)");
    fill.addColorStop(1, "rgba(230,250,255,0.38)");
    c.beginPath();
    c.ellipse(x, b.y, rx, ry, 0, 0, Math.PI * 2);
    c.fillStyle = fill;
    c.fill();
    c.lineWidth = Math.max(0.8, b.r * 0.07);
    c.strokeStyle = "rgba(235,252,255,0.55)";
    c.stroke();
    // A bright spot where the light hits it.
    c.beginPath();
    c.ellipse(x - rx * 0.38, b.y - ry * 0.42, rx * 0.26, ry * 0.15, -0.6, 0, Math.PI * 2);
    c.fillStyle = "rgba(255,255,255,0.75)";
    c.fill();
  }

  return {
    resize: function (width, height) {
      w = width;
      h = height;
      const n = Math.max(30, Math.min(150, Math.round((w * h) / 8000)));
      bubbles = [];
      for (let i = 0; i < n; i++) bubbles.push(make(Math.random() * h));
    },

    frame: function (c, width, height, t, dt) {
      const sea = c.createLinearGradient(0, 0, 0, height);
      sea.addColorStop(0, "#1fb0d6");
      sea.addColorStop(0.4, "#0b74a0");
      sea.addColorStop(1, "#03253d");
      c.fillStyle = sea;
      c.fillRect(0, 0, width, height);

      // Soft light rays from the surface, which sway slowly.
      for (let i = 0; i < 6; i++) {
        const top = width * (0.05 + i * 0.18) + Math.sin(t * 0.25 + i * 1.7) * width * 0.04;
        const spread = width * (0.05 + (i % 3) * 0.025);
        const ray = c.createLinearGradient(0, 0, 0, height * 0.85);
        ray.addColorStop(0, "rgba(255,255,255,0.13)");
        ray.addColorStop(1, "rgba(255,255,255,0)");
        c.fillStyle = ray;
        c.beginPath();
        c.moveTo(top - spread * 0.3, 0);
        c.lineTo(top + spread * 0.3, 0);
        c.lineTo(top + spread * 1.6 + width * 0.08, height * 0.85);
        c.lineTo(top - spread * 0.4 + width * 0.08, height * 0.85);
        c.closePath();
        c.fill();
      }

      let moved = [];
      for (const b of bubbles) {
        b.y -= b.speed * dt;
        if (b.y < -b.r * 3) moved = moved.concat(respawn());
        else moved.push(b);
        drawBubble(c, b, t);
      }
      // Keep the number of bubbles steady, also when groups start.
      bubbles = moved.slice(0, Math.max(30, Math.min(170, Math.round((w * h) / 7000))));
    },
  };
}

// --- The space background --------------------------------------------------
// From the Space theme: a purple to blue sky with soft nebulae and stars
// that twinkle, while four-pointed stars fall slowly at an angle. Nearer
// stars are bigger and faster. Now and then a shooting star goes across.

function spaceScene() {
  const ANGLE = 30 * Math.PI / 180;          // down and to the left
  const DIR_X = -Math.sin(ANGLE);
  const DIR_Y = Math.cos(ANGLE);
  const COLORS = ["#ffffff", "#fff4c2", "#c9f6ff", "#ffd1f4"];
  let w = 0;
  let h = 0;
  let sky = null;
  let dots = [];
  let fallers = [];
  let shooter = null;
  let nextShooter = 2;

  function sparkle(c, x, y, s, rot) {
    c.save();
    c.translate(x, y);
    c.rotate(rot);
    c.beginPath();
    c.moveTo(0, -s);
    c.quadraticCurveTo(s * 0.12, -s * 0.12, s, 0);
    c.quadraticCurveTo(s * 0.12, s * 0.12, 0, s);
    c.quadraticCurveTo(-s * 0.12, s * 0.12, -s, 0);
    c.quadraticCurveTo(-s * 0.12, -s * 0.12, 0, -s);
    c.fill();
    c.restore();
  }

  function makeFaller(x, y) {
    const depth = Math.random();
    return {
      x: x,
      y: y,
      size: 3 + depth * depth * 11,
      speed: 18 + depth * 70,
      rot: Math.random() * Math.PI,
      spin: (Math.random() - 0.5) * 0.8,
      color: COLORS[Math.floor(Math.random() * COLORS.length)],
      phase: Math.random() * Math.PI * 2,
    };
  }

  // A star that leaves starts again at the top or the right edge.
  function reenter() {
    return Math.random() < w / (w + h)
      ? makeFaller(Math.random() * (w + h * 0.6), -20)
      : makeFaller(w + 20, Math.random() * h);
  }

  // The gradient and the nebulae do not move, so they are drawn once.
  function paintSky() {
    sky = document.createElement("canvas");
    sky.width = Math.max(1, Math.round(w * 2));
    sky.height = Math.max(1, Math.round(h * 2));
    const c = sky.getContext("2d");
    c.scale(2, 2);
    const g = c.createLinearGradient(0, 0, w * 0.3, h);
    g.addColorStop(0, "#3b1470");
    g.addColorStop(0.5, "#24216f");
    g.addColorStop(1, "#0a1b52");
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);
    const m = Math.max(w, h);
    [[w * 0.2, h * 0.25, m * 0.45, "rgba(255,90,217,0.18)"],
      [w * 0.85, h * 0.6, m * 0.5, "rgba(63,160,255,0.16)"],
      [w * 0.45, h * 0.95, m * 0.4, "rgba(150,80,255,0.16)"]].forEach(function (n) {
      const nebula = c.createRadialGradient(n[0], n[1], 0, n[0], n[1], n[2]);
      nebula.addColorStop(0, n[3]);
      nebula.addColorStop(1, "rgba(0,0,0,0)");
      c.fillStyle = nebula;
      c.fillRect(0, 0, w, h);
    });
  }

  return {
    resize: function (width, height) {
      w = width;
      h = height;
      paintSky();
      const area = w * h;
      dots = [];
      for (let i = 0; i < Math.min(260, Math.round(area / 5000)); i++) {
        dots.push({ x: Math.random() * w, y: Math.random() * h, r: 0.4 + Math.random() * 1.1, phase: Math.random() * Math.PI * 2 });
      }
      fallers = [];
      for (let i = 0; i < Math.max(25, Math.min(110, Math.round(area / 12000))); i++) {
        fallers.push(makeFaller(Math.random() * w, Math.random() * h));
      }
    },

    frame: function (c, width, height, t, dt) {
      c.drawImage(sky, 0, 0, width, height);

      for (const d of dots) {
        c.globalAlpha = 0.35 + 0.65 * Math.abs(Math.sin(t * 0.8 + d.phase));
        c.fillStyle = "#ffffff";
        c.beginPath();
        c.arc(d.x, d.y, d.r, 0, Math.PI * 2);
        c.fill();
      }

      for (let i = 0; i < fallers.length; i++) {
        let f = fallers[i];
        f.x += DIR_X * f.speed * dt;
        f.y += DIR_Y * f.speed * dt;
        f.rot += f.spin * dt;
        if (f.y > h + 20 || f.x < -20) f = fallers[i] = reenter();
        // A soft glow, then the sharp four-pointed star.
        const glow = c.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.size * 1.8);
        glow.addColorStop(0, "rgba(255,255,255,0.35)");
        glow.addColorStop(1, "rgba(255,255,255,0)");
        c.globalAlpha = 0.7 + 0.3 * Math.sin(t * 3 + f.phase);
        c.fillStyle = glow;
        c.fillRect(f.x - f.size * 2, f.y - f.size * 2, f.size * 4, f.size * 4);
        c.fillStyle = f.color;
        sparkle(c, f.x, f.y, f.size, f.rot);
      }

      // A shooting star every few seconds, at the same angle.
      nextShooter -= dt;
      if (!shooter && nextShooter <= 0) {
        shooter = { x: w * (0.3 + Math.random() * 0.8), y: -10 + Math.random() * h * 0.3, age: 0 };
        nextShooter = 3 + Math.random() * 5;
      }
      if (shooter) {
        shooter.age += dt;
        const speed = Math.max(w, h) * 1.1;
        shooter.x += DIR_X * speed * dt;
        shooter.y += DIR_Y * speed * dt;
        const length = 160;
        const tail = c.createLinearGradient(shooter.x, shooter.y, shooter.x - DIR_X * length, shooter.y - DIR_Y * length);
        tail.addColorStop(0, "rgba(255,255,255,0.95)");
        tail.addColorStop(1, "rgba(255,255,255,0)");
        c.globalAlpha = Math.max(0, 1 - shooter.age / 0.9);
        c.strokeStyle = tail;
        c.lineWidth = 2;
        c.lineCap = "round";
        c.beginPath();
        c.moveTo(shooter.x, shooter.y);
        c.lineTo(shooter.x - DIR_X * length, shooter.y - DIR_Y * length);
        c.stroke();
        c.lineCap = "butt";
        if (shooter.age > 0.9) shooter = null;
      }
      c.globalAlpha = 1;
    },
  };
}

// --- Start -----------------------------------------------------------------

loadSprites("ocean");
loadSprites("space");
setTheme(theme);
resize();
newGame();
requestAnimationFrame(frame);
