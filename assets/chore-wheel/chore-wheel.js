/*
 * Chore wheel: add chores and people, spin the wheel, and see who does what.
 *
 * The chores are the slices of a wheel like the Money Wheel's, with a
 * wooden rim, lights and pegs. Every person has a gold tab round the wheel:
 * when it stops, each person gets the chore their tab points at.
 */

// --- Settings ------------------------------------------------------------

const COLORS = ["#e8b455", "#3b82f6", "#e0484f", "#22a06b", "#a855f7", "#f97316", "#0ea5e9", "#ec4899", "#84cc16", "#64748b"];
const SPIN_TIME = 4500;      // ms
const TURNS = 5;             // whole turns, at least
const SAVE_KEY = "chore-wheel";

// --- Elements on the page ------------------------------------------------

const canvas = document.getElementById("wheel");
const ctx = canvas.getContext("2d");
const choreForm = document.getElementById("chore-form");
const choreInput = document.getElementById("choreInput");
const personForm = document.getElementById("person-form");
const personInput = document.getElementById("personInput");
const spinButton = document.getElementById("spinButton");
const choreList = document.getElementById("choreList");
const peopleList = document.getElementById("peopleList");
const resultBox = document.getElementById("result");

const CENTER = canvas.width / 2;
const RADIUS = 150;          // the wheel, with its rim
const FACE = 132;            // the slices, inside the rim
const TABS = 176;            // where the people's tabs are

// --- State ---------------------------------------------------------------

let chores = [];
let people = [];
let wheelAngle = 0;    // radians the wheel is turned
let spinning = false;
let lights = 0;
let lastPeg = 0;       // to tick when a peg passes the first tab
let audio = null;

// --- Where things are ---------------------------------------------------------

// Each person's tab: the first at the top, the others spread round.
function tabAngle(i) {
    return -Math.PI / 2 + i * Math.PI * 2 / people.length;
}

// The chore a tab points at: the angle on the unturned wheel, and which
// slice that is.
function choreAt(angle) {
    const slice = Math.PI * 2 / chores.length;
    const onWheel = ((angle - wheelAngle) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2);
    return Math.floor(onWheel / slice);
}

function color(i) {
    return COLORS[i % COLORS.length];
}

// --- Drawing ------------------------------------------------------------------

function circle(x, y, r, fill) {
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fillStyle = fill;
    ctx.fill();
}

function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // The wooden rim, with a shadow under the wheel.
    ctx.save();
    ctx.shadowColor = "rgba(0, 0, 0, 0.45)";
    ctx.shadowBlur = 16;
    ctx.shadowOffsetY = 6;
    const wood = ctx.createRadialGradient(CENTER, CENTER, RADIUS * 0.85, CENTER, CENTER, RADIUS);
    wood.addColorStop(0, "#4a2a12");
    wood.addColorStop(0.5, "#9a6434");
    wood.addColorStop(1, "#4a2a12");
    circle(CENTER, CENTER, RADIUS, wood);
    ctx.restore();

    // The slices, with the chores on them.
    const list = chores;
    const slice = Math.PI * 2 / Math.max(1, list.length);
    if (list.length < 2) {
        // No chores, or one: the whole wheel is one color, with no lines.
        circle(CENTER, CENTER, FACE, list.length ? color(0) : "#9aa3ad");
    }
    list.forEach(function (chore, i) {
        const start = wheelAngle + i * slice;
        if (list.length > 1) {
            ctx.beginPath();
            ctx.moveTo(CENTER, CENTER);
            ctx.arc(CENTER, CENTER, FACE, start, start + slice);
            ctx.closePath();
            ctx.fillStyle = color(i);
            ctx.fill();
            ctx.strokeStyle = "rgba(255, 255, 255, 0.85)";
            ctx.lineWidth = 2;
            ctx.stroke();
        }
        // The chore's name, along the slice, ending near the rim. On the
        // left half of the wheel, it is turned round, so it isn't upside down.
        const middle = start + slice / 2;
        const turned = Math.cos(middle) < 0;
        ctx.save();
        ctx.translate(CENTER, CENTER);
        ctx.rotate(middle + (turned ? Math.PI : 0));
        ctx.fillStyle = "#ffffff";
        ctx.shadowColor = "rgba(0, 0, 0, 0.45)";
        ctx.shadowBlur = 3;
        ctx.textAlign = turned ? "left" : "right";
        ctx.textBaseline = "middle";
        const size = list.length > 8 ? 12 : 15;
        ctx.font = "bold " + size + "px Arial";
        let text = chore;
        while (ctx.measureText(text).width > FACE - 52 && text.length > 3) {
            text = text.slice(0, -2) + "…";
        }
        ctx.fillText(text, turned ? -(FACE - 12) : FACE - 12, 0);
        ctx.restore();
    });
    if (list.length === 0) {
        ctx.fillStyle = "#ffffff";
        ctx.font = "bold 15px Arial";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("Add chores below", CENTER, CENTER - 60);
    }

    // A shine over the top, as if a lamp shines on the wheel.
    const shine = ctx.createLinearGradient(0, CENTER - FACE, 0, CENTER + FACE);
    shine.addColorStop(0, "rgba(255, 255, 255, 0.25)");
    shine.addColorStop(0.5, "rgba(255, 255, 255, 0)");
    shine.addColorStop(1, "rgba(0, 0, 0, 0.15)");
    circle(CENTER, CENTER, FACE, shine);

    // Gold pegs between the slices, and lights round the rim that chase
    // while the wheel spins.
    if (list.length > 1) {
        list.forEach(function (chore, i) {
            const a = wheelAngle + i * slice;
            circle(CENTER + Math.cos(a) * (FACE - 4), CENTER + Math.sin(a) * (FACE - 4), 3.5, "#f6d77a");
        });
    }
    for (let i = 0; i < 28; i++) {
        const a = i * Math.PI * 2 / 28;
        const on = !spinning || (i + lights) % 3 === 0;
        circle(CENTER + Math.cos(a) * (RADIUS - 8), CENTER + Math.sin(a) * (RADIUS - 8), 3.5, on ? "#fff3c0" : "#7a5a2a");
    }

    // The gold hub, with a little house on it.
    const hub = ctx.createRadialGradient(CENTER - 10, CENTER - 10, 3, CENTER, CENTER, 34);
    hub.addColorStop(0, "#fff3c0");
    hub.addColorStop(0.6, "#e8b455");
    hub.addColorStop(1, "#9a6a1c");
    circle(CENTER, CENTER, 34, hub);
    ctx.fillStyle = "#6b4423";
    ctx.beginPath();
    ctx.moveTo(CENTER - 15, CENTER - 1);
    ctx.lineTo(CENTER, CENTER - 15);
    ctx.lineTo(CENTER + 15, CENTER - 1);
    ctx.closePath();
    ctx.fill();
    ctx.fillRect(CENTER - 10, CENTER - 2, 20, 15);
    ctx.fillStyle = "#e8b455";
    ctx.fillRect(CENTER - 3, CENTER + 4, 6, 9);

    drawTabs();
}

// Every person's tab: a gold label outside the wheel, with a point at the
// wheel. Without people, one red pointer at the top.
function drawTabs() {
    if (people.length === 0) {
        drawPoint(-Math.PI / 2, "#b3202a");
        return;
    }
    people.forEach(function (person, i) {
        const a = tabAngle(i);
        drawPoint(a, "#e8b455");
        const x = CENTER + Math.cos(a) * TABS;
        const y = CENTER + Math.sin(a) * TABS;
        ctx.font = "bold 13px Arial";
        const w = Math.min(84, ctx.measureText(person).width + 14);
        const left = Math.max(2, Math.min(canvas.width - w - 2, x - w / 2));
        const top = Math.max(2, Math.min(canvas.height - 24, y - 11));
        ctx.fillStyle = "#e8b455";
        ctx.strokeStyle = "#7a5214";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.roundRect(left, top, w, 22, 11);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = "#2b1d0e";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(person, left + w / 2, top + 11, w - 10);
    });
}

// A pointer at the edge of the wheel, at an angle. The first one flicks
// aside when a peg goes past, like the leather flap on a real wheel.
function drawPoint(angle, fill) {
    const slice = Math.PI * 2 / Math.max(1, chores.length);
    let push = 0;
    if (spinning && Math.abs(angle + Math.PI / 2) < 0.001) {
        const between = (((angle - wheelAngle) % slice) + slice) % slice / slice;
        push = Math.max(0, 1 - between / 0.3) * 0.35;
    }
    ctx.save();
    ctx.translate(CENTER + Math.cos(angle) * (RADIUS + 4), CENTER + Math.sin(angle) * (RADIUS + 4));
    ctx.rotate(angle + Math.PI / 2 + push);
    ctx.beginPath();
    ctx.moveTo(-9, -6);
    ctx.lineTo(9, -6);
    ctx.lineTo(0, 16);
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.strokeStyle = "#4a2e15";
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.restore();
}

// --- The lists ---------------------------------------------------------------------

function showList(list, items, remove, colored) {
    list.innerHTML = "";
    items.forEach(function (item, index) {
        const li = document.createElement("li");
        if (colored) {
            const dot = document.createElement("i");
            dot.style.setProperty("--color", color(index));
            li.appendChild(dot);
        }
        li.append(item);   // append() with text adds it as text, not HTML
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = "✕";
        button.setAttribute("aria-label", "Remove " + item);
        button.addEventListener("click", function () {
            remove(index);
        });
        li.appendChild(button);
        list.appendChild(li);
    });
}

function render() {
    showList(choreList, chores, function (i) { removeFrom(chores, i); }, true);
    showList(peopleList, people, function (i) { removeFrom(people, i); }, false);
    spinButton.disabled = spinning || chores.length === 0 || people.length === 0;
    draw();
}

function addItem(event, input, items) {
    event.preventDefault();   // don't let the form reload the page
    const text = input.value.trim();
    if (spinning || text === "") {
        return;
    }
    items.push(text);
    input.value = "";
    resultBox.innerHTML = "";
    save();
    render();
}

function removeFrom(items, index) {
    if (!spinning) {
        items.splice(index, 1);
        resultBox.innerHTML = "";
        save();
        render();
    }
}

// --- Spinning ------------------------------------------------------------------

// Fast at first, then slower and slower, to a stop.
function easeOut(t) {
    return 1 - Math.pow(1 - t, 4);
}

function spin() {
    if (spinning || chores.length === 0 || people.length === 0) {
        return;
    }
    startAudio();
    spinning = true;
    resultBox.innerHTML = "";
    render();
    const start = wheelAngle;
    const target = start + TURNS * Math.PI * 2 + Math.random() * Math.PI * 2;
    const slice = Math.PI * 2 / chores.length;
    lastPeg = Math.floor((start + Math.PI / 2) / slice);
    let startTime = null;
    function animate(now) {
        if (startTime === null) {
            startTime = now;
        }
        const t = Math.min(1, (now - startTime) / SPIN_TIME);
        wheelAngle = start + (target - start) * easeOut(t);
        lights = Math.floor(now / 120);
        // A tick each time a peg passes the first tab.
        const peg = Math.floor((wheelAngle + Math.PI / 2) / slice);
        if (peg !== lastPeg) {
            lastPeg = peg;
            tick();
        }
        draw();
        if (t < 1) {
            requestAnimationFrame(animate);
        } else {
            wheelAngle %= Math.PI * 2;
            finish();
        }
    }
    requestAnimationFrame(animate);
}

function finish() {
    spinning = false;
    render();
    ding();
    resultBox.innerHTML = "";
    people.forEach(function (person, i) {
        const chore = choreAt(tabAngle(i));
        const card = document.createElement("div");
        card.className = "card";
        card.style.animationDelay = (i * 0.08) + "s";
        const dot = document.createElement("i");
        dot.style.setProperty("--color", color(chore));
        const text = document.createElement("span");
        text.innerHTML = "<strong></strong> → ";
        text.firstChild.textContent = person;
        text.append(chores[chore]);
        card.append(dot, text);
        resultBox.appendChild(card);
    });
}

// --- Saving ----------------------------------------------------------------------

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved && Array.isArray(saved.chores) && Array.isArray(saved.people)) {
            chores = saved.chores.map(String);
            people = saved.people.map(String);
        }
    } catch (e) {
        // Nothing saved: start empty.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ chores: chores, people: people }));
    } catch (e) {
        // Not saved, but the wheel still works.
    }
}

// --- Sound -----------------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

function tone(type, from, to, seconds, loudness) {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(from, now);
    osc.frequency.exponentialRampToValueAtTime(to, now + seconds);
    volume.gain.setValueAtTime(loudness, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(now);
    osc.stop(now + seconds);
}

// The flap ticking over a peg, and a bell when the wheel stops.
function tick() {
    tone("square", 1800, 900, 0.025, 0.05);
}

function ding() {
    tone("sine", 1320, 1320, 0.6, 0.15);
}

// --- Connect the page ----------------------------------------------------

choreForm.addEventListener("submit", function (event) {
    addItem(event, choreInput, chores);
});
personForm.addEventListener("submit", function (event) {
    addItem(event, personInput, people);
});
spinButton.addEventListener("click", spin);

load();
render();
