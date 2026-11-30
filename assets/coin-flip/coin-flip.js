/*
 * Coin flip: a gold coin on a casino table. Call heads or tails, and the
 * coin is tossed: it flies up, turns over and over, and lands on one side.
 *
 * The coin is two faces in CSS 3D: heads in front, tails turned round at
 * the back. Turning the coin a whole number of half turns shows one face
 * or the other.
 */

// --- Settings ------------------------------------------------------------

const FLIP_TIME = 1600;      // ms, the same as the animations in the CSS
const TURNS = 5;             // whole turns in the air
const HISTORY = 12;          // how many of the last flips are shown

// --- Elements on the page ------------------------------------------------

const coin = document.getElementById("coin");
const toss = document.getElementById("toss");
const shadow = document.getElementById("shadow");
const statusText = document.getElementById("status");
const historyBox = document.getElementById("history");
const flipButton = document.getElementById("flip");
const callButtons = document.querySelectorAll(".call");

// --- State ---------------------------------------------------------------

let turned = 0;          // degrees the coin is turned, growing with every flip
let flipping = false;
let counts = { heads: 0, tails: 0 };
let calls = 0;
let right = 0;
let streak = 0;
let history = [];
let audio = null;

// --- Flipping --------------------------------------------------------------

// Flip the coin. call is "heads", "tails", or null for no call.
function flip(call) {
    if (flipping) {
        return;
    }
    startAudio();
    flipping = true;
    setButtons(false);
    statusText.textContent = call ? "You call " + call + "…" : "Up it goes…";

    // Decide the side first, then turn the coin so it lands on it: whole
    // turns, plus half a turn more for tails.
    const side = Math.random() < 0.5 ? "heads" : "tails";
    const now = ((turned % 360) + 360) % 360;
    turned += TURNS * 360 + (side === "tails" ? 180 : 0) - now;
    coin.style.transform = "rotateX(" + turned + "deg)";

    // The toss: the coin goes up and comes down, and its shadow shrinks.
    toss.classList.remove("up");
    shadow.classList.remove("up");
    void toss.offsetWidth;   // let the animations start again
    toss.classList.add("up");
    shadow.classList.add("up");
    whoosh();

    setTimeout(function () {
        land(side, call);
    }, FLIP_TIME);
}

function land(side, call) {
    flipping = false;
    setButtons(true);
    ring();
    counts[side]++;
    history.unshift(side);
    history = history.slice(0, HISTORY);
    let text = side === "heads" ? "Heads!" : "Tails!";
    if (call) {
        calls++;
        if (call === side) {
            right++;
            streak++;
            text += streak >= 3 ? " You called it, " + streak + " in a row! 🎉" : " You called it right.";
        } else {
            streak = 0;
            text += " Not this time.";
        }
    }
    statusText.textContent = text;
    show();
}

function setButtons(on) {
    flipButton.disabled = !on;
    callButtons.forEach(function (button) {
        button.disabled = !on;
    });
}

function show() {
    document.getElementById("heads").textContent = counts.heads;
    document.getElementById("tails").textContent = counts.tails;
    document.getElementById("right").textContent = right;
    document.getElementById("calls").textContent = calls;
    document.getElementById("streak").textContent = streak;
    historyBox.innerHTML = "";
    history.forEach(function (side) {
        const small = document.createElement("span");
        small.className = side === "heads" ? "h" : "t";
        small.textContent = side === "heads" ? "H" : "T";
        small.title = side;
        historyBox.appendChild(small);
    });
}

// --- Sound -------------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// The coin landing: a bright metal ring, a few notes that fade slowly.
function ring() {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    [2637, 3520, 4186].forEach(function (f, k) {
        const osc = audio.createOscillator();
        const volume = audio.createGain();
        osc.type = "sine";
        osc.frequency.value = f;
        volume.gain.setValueAtTime(0.08 / (k + 1), now);
        volume.gain.exponentialRampToValueAtTime(0.0005, now + 0.9);
        osc.connect(volume).connect(audio.destination);
        osc.start(now);
        osc.stop(now + 0.9);
    });
}

// The flick of the thumb: a short swish of noise.
function whoosh() {
    if (!audio) {
        return;
    }
    const buffer = audio.createBuffer(1, audio.sampleRate * 0.25, audio.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) {
        data[i] = (Math.random() * 2 - 1) * Math.sin(Math.PI * i / data.length);
    }
    const source = audio.createBufferSource();
    source.buffer = buffer;
    const filter = audio.createBiquadFilter();
    filter.type = "highpass";
    filter.frequency.value = 2500;
    const volume = audio.createGain();
    volume.gain.value = 0.15;
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
}

// --- Connect the page ----------------------------------------------------

callButtons.forEach(function (button) {
    button.addEventListener("click", function () {
        flip(button.dataset.call);
    });
});
flipButton.addEventListener("click", function () {
    flip(null);
});

show();
