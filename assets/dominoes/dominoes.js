/*
 * Dominoes: the draw game, with a double-six set. Add dominoes to the ends
 * of the line, matching the dots. Can't play? Draw from the boneyard. The
 * first to play all their dominoes wins the round.
 */

// --- Settings ------------------------------------------------------------

const NAMES = ["You", "Ada", "Bo", "Cleo"];
const TARGET = 100;
const COMPUTER_PAUSE = 900;

const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");
// The table is wide on a big screen, and narrower but taller on a phone,
// so the dominoes stay big enough to see.
let WIDTH = canvas.width;
let HEIGHT = canvas.height;
const LONG = 52;             // a domino on the table, lying along the line
const SHORT = 26;
const GAP = 3;
const ROW = 62;              // from one row of the line to the next
const MARGIN = 14;

const opponentsBox = document.getElementById("opponents");
const boneyardText = document.getElementById("boneyard");
const youText = document.getElementById("you");
const handBox = document.getElementById("hand");
const statusText = document.getElementById("status");
const restartButton = document.getElementById("restart");
const playersSelect = document.getElementById("players");

// --- State ---------------------------------------------------------------

let line = [];           // the dominoes on the table, from the left end to the right: { a, b }
let first = 0;           // where the first domino is in the line
let hands = [];          // hands[0] is yours: each domino { a, b }
let boneyard = [];
let scores = [];
let current = 0;
let passes = 0;          // turns in a row that nobody could play
let picked = null;       // your domino that fits at both ends: waiting for you to choose one
let phase = "play";      // "play", "between", "over"
let places = [];         // where each domino of the line is drawn, for clicks
let game = 0;            // goes up with every new game, to stop old timers

// --- Dominoes ---------------------------------------------------------------

// The 28 dominoes of a double-six set: every pair of 0 to 6, once.
function newSet() {
    const set = [];
    for (let a = 0; a <= 6; a++) {
        for (let b = a; b <= 6; b++) {
            set.push({ a: a, b: b });
        }
    }
    for (let i = set.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [set[i], set[j]] = [set[j], set[i]];
    }
    return set;
}

function pips(tile) {
    return tile.a + tile.b;
}

function handPips(hand) {
    return hand.reduce(function (sum, t) { return sum + pips(t); }, 0);
}

// The number at each open end of the line.
function ends() {
    return { left: line[0].a, right: line[line.length - 1].b };
}

// The ends a domino can go on: "left", "right", both, or none.
function fitsAt(tile) {
    const e = ends();
    const result = [];
    if (tile.a === e.left || tile.b === e.left) {
        result.push("left");
    }
    if (tile.a === e.right || tile.b === e.right) {
        result.push("right");
    }
    return result;
}

function canPlay(hand) {
    return hand.some(function (t) { return fitsAt(t).length > 0; });
}

// Put a domino at an end, turned so its matching half touches the line.
function place(tile, end) {
    const e = ends();
    if (end === "left") {
        line.unshift(tile.b === e.left ? { a: tile.a, b: tile.b } : { a: tile.b, b: tile.a });
        first++;
    } else {
        line.push(tile.a === e.right ? { a: tile.a, b: tile.b } : { a: tile.b, b: tile.a });
    }
}

// --- Turns ------------------------------------------------------------------

function newGame() {
    game++;
    scores = new Array(Number(playersSelect.value) + 1).fill(0);
    newRound();
}

// Deal: 7 dominoes each for two players, 5 for more. The rest is the
// boneyard. The player with the highest double starts with it.
function newRound() {
    const n = scores.length;
    boneyard = newSet();
    hands = [];
    for (let p = 0; p < n; p++) {
        hands.push(boneyard.splice(0, n === 2 ? 7 : 5));
    }
    let starter = 0;
    let opening = null;
    hands.forEach(function (hand, p) {
        hand.forEach(function (t) {
            const value = (t.a === t.b ? 100 : 0) + pips(t);   // any double beats any other domino
            if (!opening || value > opening.value) {
                opening = { tile: t, player: p, value: value };
            }
        });
    });
    starter = opening.player;
    hands[starter].splice(hands[starter].indexOf(opening.tile), 1);
    line = [opening.tile];
    first = 0;
    passes = 0;
    picked = null;
    phase = "play";
    say((starter === 0 ? "You start" : NAMES[starter] + " starts") + " with " + opening.tile.a + "-" + opening.tile.b + ".");
    current = (starter + 1) % n;
    clack();
    startTurn();
}

function say(text) {
    statusText.textContent = text;
}

function sayMore(text) {
    statusText.textContent += " " + text;
}

function startTurn() {
    picked = null;
    show();
    const thisGame = game;
    if (current !== 0) {
        setTimeout(function () {
            if (thisGame === game) {
                computerTurn();
            }
        }, COMPUTER_PAUSE);
        return;
    }
    // Nothing fits: draw until something does, or the boneyard is empty.
    const drawn = drawUntilPlayable(0);
    if (!canPlay(hands[0])) {
        sayMore((drawn ? "You drew " + drawn + " and still" : "You") + " can't play: you pass.");
        show();
        setTimeout(function () {
            if (thisGame === game) {
                passTurn();
            }
        }, 1400);
        return;
    }
    sayMore(drawn ? "You drew " + drawn + (drawn === 1 ? " domino." : " dominoes.") + " Your turn." : "Your turn.");
    show();
}

function drawUntilPlayable(player) {
    let count = 0;
    while (!canPlay(hands[player]) && boneyard.length > 0) {
        hands[player].push(boneyard.pop());
        count++;
    }
    return count;
}

function passTurn() {
    passes++;
    if (passes >= hands.length) {
        blocked();
        return;
    }
    nextPlayer();
}

function nextPlayer() {
    current = (current + 1) % hands.length;
    startTurn();
}

// A domino is played: the hand may be empty, and the round won.
function play(player, tile, end) {
    hands[player].splice(hands[player].indexOf(tile), 1);
    place(tile, end);
    passes = 0;
    clack();
    say((player === 0 ? "You play " : NAMES[player] + " plays ") + tile.a + "-" + tile.b + ".");
    if (hands[player].length === 0) {
        endRound(player, "plays the last domino");
        return;
    }
    nextPlayer();
}

// Nobody can play: the player with the fewest dots wins.
function blocked() {
    let winner = 0;
    hands.forEach(function (hand, p) {
        if (handPips(hand) < handPips(hands[winner])) {
            winner = p;
        }
    });
    endRound(winner, "has the fewest dots, as nobody can play");
}

function endRound(winner, why) {
    let points = 0;
    hands.forEach(function (hand, p) {
        if (p !== winner) {
            points += handPips(hand);
        }
    });
    scores[winner] += points;
    const who = winner === 0 ? "You win the round: you " + why.replace("has", "have").replace("plays", "play") : NAMES[winner] + " wins the round: " + NAMES[winner] + " " + why;
    if (scores[winner] >= TARGET) {
        phase = "over";
        say(who + ". " + (winner === 0 ? "You win the game with " : NAMES[winner] + " wins the game with ") + scores[winner] + " points!" + (winner === 0 ? " 🎉" : ""));
        show();
        return;
    }
    phase = "between";
    say(who + ", and scores " + points + ". Next round soon…");
    show();
    const thisGame = game;
    setTimeout(function () {
        if (thisGame === game) {
            newRound();
        }
    }, 3500);
}

// --- Your moves ------------------------------------------------------------------

function clickTile(tile) {
    if (current !== 0 || phase !== "play") {
        return;
    }
    const where = fitsAt(tile);
    if (where.length === 0) {
        return;
    }
    // Both ends, with different numbers: you choose. Otherwise it goes at once.
    const e = ends();
    if (where.length === 2 && e.left !== e.right) {
        picked = tile;
        say("Tap the end where it should go.");
        show();
        return;
    }
    play(0, tile, where[where.length - 1]);
}

function clickBoard(x, y) {
    if (!picked) {
        return;
    }
    // The end you tapped: the first or last domino of the line, or near it.
    let best = null;
    let bestDistance = Infinity;
    [["left", places[0]], ["right", places[places.length - 1]]].forEach(function ([end, p]) {
        const d = Math.hypot(x - (p.x + p.w / 2), y - (p.y + p.h / 2));
        if (d < bestDistance) {
            bestDistance = d;
            best = end;
        }
    });
    if (bestDistance < 70) {
        play(0, picked, best);
    }
}

// --- The computer players ----------------------------------------------------------

// The computer plays the domino with the most dots first, doubles a little
// before others, and likes to leave an end it has more dominoes for.
function computerTurn() {
    const player = current;
    const drawn = drawUntilPlayable(player);
    const hand = hands[player];
    let best = null;
    hand.forEach(function (tile) {
        fitsAt(tile).forEach(function (end) {
            const e = ends();
            const touching = end === "left" ? e.left : e.right;
            const open = tile.a === touching ? tile.b : tile.a;
            const rest = hand.filter(function (t) { return t !== tile; });
            const value = pips(tile) + (tile.a === tile.b ? 3 : 0) +
                rest.filter(function (t) { return t.a === open || t.b === open; }).length * 2;
            if (!best || value > best.value) {
                best = { tile: tile, end: end, value: value };
            }
        });
    });
    if (!best) {
        say(NAMES[player] + (drawn ? " draws " + drawn + " and" : "") + " can't play, and passes.");
        passTurn();
        return;
    }
    play(player, best.tile, best.end);
    if (drawn) {
        sayMore("(" + NAMES[player] + " drew " + drawn + " first.)");
    }
}

// --- Sound -----------------------------------------------------------------------------

let audio = null;

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// A domino put down on the table: a short wooden click.
function clack() {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = "square";
    osc.frequency.setValueAtTime(1300, now);
    osc.frequency.exponentialRampToValueAtTime(500, now + 0.04);
    volume.gain.setValueAtTime(0.12, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + 0.06);
    osc.connect(volume).connect(audio.destination);
    osc.start(now);
    osc.stop(now + 0.06);
}

// --- Drawing ---------------------------------------------------------------------------

// Where the dots of 0 to 6 go on a half, in a square from -1 to 1.
const PIPS = {
    0: [],
    1: [[0, 0]],
    2: [[-1, -1], [1, 1]],
    3: [[-1, -1], [0, 0], [1, 1]],
    4: [[-1, -1], [1, -1], [-1, 1], [1, 1]],
    5: [[-1, -1], [1, -1], [0, 0], [-1, 1], [1, 1]],
    6: [[-1, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [1, 1]]
};

// A domino: ivory, with a line across the middle and the dots of each half.
// first is the number on the left (or top), second on the right (or bottom).
function drawDomino(g, x, y, w, h, first, second, glow) {
    const across = w > h;
    g.fillStyle = "rgba(0, 0, 0, 0.3)";
    g.beginPath();
    g.roundRect(x + 1.5, y + 2.5, w, h, 4);
    g.fill();
    const ivory = g.createLinearGradient(x, y, x + w, y + h);
    ivory.addColorStop(0, "#fffdf5");
    ivory.addColorStop(1, "#e9e1c8");
    g.fillStyle = ivory;
    g.beginPath();
    g.roundRect(x, y, w, h, 4);
    g.fill();
    g.strokeStyle = glow || "rgba(0, 0, 0, 0.25)";
    g.lineWidth = glow ? 3 : 1;
    g.stroke();
    g.strokeStyle = "rgba(0, 0, 0, 0.35)";
    g.lineWidth = 1;
    g.beginPath();
    if (across) {
        g.moveTo(x + w / 2, y + 3);
        g.lineTo(x + w / 2, y + h - 3);
    } else {
        g.moveTo(x + 3, y + h / 2);
        g.lineTo(x + w - 3, y + h / 2);
    }
    g.stroke();
    const half = across ? h : w;
    [[first, 0], [second, 1]].forEach(function ([n, k]) {
        const cx = across ? x + half / 2 + k * half : x + w / 2;
        const cy = across ? y + h / 2 : y + half / 2 + k * half;
        g.fillStyle = "#1c1c1c";
        PIPS[n].forEach(function ([px, py]) {
            // The six goes in rows along the domino's length.
            const dx = across ? py : px;
            const dy = across ? px : py;
            g.beginPath();
            g.arc(cx + dx * half * 0.26, cy + dy * half * 0.26, half * 0.09, 0, Math.PI * 2);
            g.fill();
        });
    });
}

// Where every domino of the line goes. The first domino is in the middle.
// The line grows right from it, then turns onto the row below and comes
// back; and left from it, turning onto the row above.
function layOut() {
    places = new Array(line.length);
    const middle = line[first];
    const mw = middle.a === middle.b ? SHORT : LONG;
    const mh = middle.a === middle.b ? LONG : SHORT;
    places[first] = { x: WIDTH / 2 - mw / 2, y: HEIGHT / 2 - mh / 2, w: mw, h: mh, flip: false };
    [1, -1].forEach(function (side) {
        // side 1: the right arm, going east on its first row; -1: the left arm.
        let row = 0;
        let east = side === 1;
        let cursor = side === 1 ? WIDTH / 2 + mw / 2 + GAP : WIDTH / 2 - mw / 2 - GAP;
        for (let i = first + side; i >= 0 && i < line.length; i += side) {
            const t = line[i];
            const double = t.a === t.b;
            const w = double ? SHORT : LONG;
            const h = double ? LONG : SHORT;
            if (east ? cursor + w > WIDTH - MARGIN : cursor - w < MARGIN) {
                row += side;
                east = !east;
                cursor = east ? MARGIN : WIDTH - MARGIN;
            }
            const x = east ? cursor : cursor - w;
            const y = HEIGHT / 2 + row * ROW - h / 2;
            // Draw the half that touches the line nearest to it.
            places[i] = { x: x, y: y, w: w, h: h, flip: side === 1 ? !east : east };
            cursor = east ? cursor + w + GAP : cursor - w - GAP;
        }
    });
}

function drawBoard() {
    const felt = ctx.createRadialGradient(WIDTH / 2, HEIGHT / 2, 40, WIDTH / 2, HEIGHT / 2, WIDTH / 1.4);
    felt.addColorStop(0, "#2f7a52");
    felt.addColorStop(1, "#1b4c33");
    ctx.fillStyle = felt;
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    layOut();
    line.forEach(function (t, i) {
        const p = places[i];
        const isEnd = picked && (i === 0 || i === line.length - 1);
        drawDomino(ctx, p.x, p.y, p.w, p.h, p.flip ? t.b : t.a, p.flip ? t.a : t.b, isEnd ? "#ffd23f" : null);
    });
}

// Your hand: a button with a small standing domino for each.
function showHand() {
    handBox.innerHTML = "";
    const yours = current === 0 && phase === "play";
    hands[0].forEach(function (tile) {
        const button = document.createElement("button");
        button.type = "button";
        button.setAttribute("aria-label", tile.a + " and " + tile.b);
        if (yours && fitsAt(tile).length > 0) {
            button.classList.add("can");
        }
        if (tile === picked) {
            button.classList.add("picked");
        }
        const small = document.createElement("canvas");
        small.width = 68;
        small.height = 136;
        const g = small.getContext("2d");
        g.scale(2, 2);
        drawDomino(g, 1, 1, 32, 64, tile.a, tile.b, null);
        button.appendChild(small);
        button.addEventListener("click", function () {
            startAudio();
            clickTile(tile);
        });
        handBox.appendChild(button);
    });
}

function show() {
    drawBoard();
    showHand();
    opponentsBox.innerHTML = "";
    for (let p = 1; p < hands.length; p++) {
        const box = document.createElement("div");
        box.className = "opponent" + (p === current && phase === "play" ? " now" : "");
        box.textContent = NAMES[p] + ": " + hands[p].length + (hands[p].length === 1 ? " domino" : " dominoes") + " · " + scores[p] + " pts";
        opponentsBox.appendChild(box);
    }
    boneyardText.textContent = "Boneyard: " + boneyard.length;
    youText.textContent = "You: " + scores[0] + " pts";
    youText.className = current === 0 && phase === "play" ? "now" : "";
}

function fitTable() {
    const narrow = canvas.parentElement.clientWidth < 520;
    const w = narrow ? 400 : 640;
    const h = narrow ? 420 : 360;
    if (canvas.width !== w) {
        canvas.width = WIDTH = w;
        canvas.height = HEIGHT = h;
        if (line.length > 0) {
            show();
        }
    }
}

window.addEventListener("resize", fitTable);

canvas.addEventListener("click", function (event) {
    const box = canvas.getBoundingClientRect();
    clickBoard((event.clientX - box.left) * WIDTH / box.width, (event.clientY - box.top) * HEIGHT / box.height);
});
restartButton.addEventListener("click", newGame);
playersSelect.addEventListener("change", newGame);

// --- Start --------------------------------------------------------------------------------

fitTable();
newGame();
