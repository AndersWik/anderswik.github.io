/*
 * Echo: the bells play a tune, and you play it back. Every round the tune
 * gets one note longer and a little faster. One wrong note, or too slow,
 * and the game is over.
 *
 * The bells play the notes of a pentatonic scale, the five notes of the
 * black keys on a piano, so any tune they make sounds good.
 */

// --- Settings ------------------------------------------------------------

const BELLS = [
    { color: "#14b8a6", note: 523.25 },   // C
    { color: "#fb7185", note: 587.33 },   // D
    { color: "#a78bfa", note: 659.25 },   // E
    { color: "#fbbf24", note: 783.99 },   // G
    { color: "#a3e635", note: 880.00 },   // A
    { color: "#38bdf8", note: 1046.50 }   // C, an octave up
];
const ANSWER_TIME = 4000;    // ms to play each note back
const GAP = 140;             // ms of silence between the notes of the tune

const padsBox = document.getElementById("pads");
const roundText = document.getElementById("round");
const bestText = document.getElementById("best");
const timerBar = document.getElementById("timer-bar");
const statusText = document.getElementById("status");
const startButton = document.getElementById("start");
const modeSelect = document.getElementById("mode");

// --- State ---------------------------------------------------------------

let tune = [];           // the bells of the tune, in order
let answer = [];         // the bells to play back: the tune, or backwards
let step = 0;            // how many notes you have played back this round
let phase = "idle";      // "idle", "listen", "play", "over"
let timer = null;        // the timeout for the next note
let deadline = 0;        // when the time for the next note runs out
let game = 0;            // goes up with every new game, to stop old timers
let audio = null;

function bellCount() {
    return modeSelect.value === "6" ? 6 : 4;
}

function backwards() {
    return modeSelect.value === "back";
}

// How long a note sounds: shorter as the tune grows, never shorter than 220 ms.
function noteTime() {
    return Math.max(220, 520 - tune.length * 18);
}

// --- The bells -------------------------------------------------------------

function makePads() {
    padsBox.innerHTML = "";
    padsBox.classList.toggle("six", bellCount() === 6);
    for (let k = 0; k < bellCount(); k++) {
        const pad = document.createElement("button");
        pad.type = "button";
        pad.className = "pad";
        pad.style.setProperty("--bell", BELLS[k].color);
        pad.setAttribute("aria-label", "Bell " + (k + 1));
        pad.innerHTML = "<span>" + (k + 1) + "</span>";
        pad.addEventListener("pointerdown", function (event) {
            event.preventDefault();
            press(k);
        });
        padsBox.appendChild(pad);
    }
    enablePads(false);
}

function enablePads(on) {
    Array.from(padsBox.children).forEach(function (pad) {
        pad.disabled = !on;
    });
}

// Light a bell and play its note.
function ring(k, ms) {
    const pad = padsBox.children[k];
    pad.classList.add("lit");
    bell(BELLS[k].note, ms / 1000 + 0.3);
    setTimeout(function () {
        pad.classList.remove("lit");
    }, ms);
}

// --- The game ------------------------------------------------------------

function start() {
    startAudio();
    game++;
    tune = [];
    makePads();
    nextRound();
}

// The tune gets one note longer, and the bells play it.
function nextRound() {
    tune.push(Math.floor(Math.random() * bellCount()));
    answer = backwards() ? tune.slice().reverse() : tune.slice();
    step = 0;
    phase = "listen";
    enablePads(false);
    startButton.disabled = true;
    roundText.textContent = tune.length;
    statusText.textContent = "Listen…";
    stopTimer();
    const thisGame = game;
    const ms = noteTime();
    tune.forEach(function (k, n) {
        setTimeout(function () {
            if (thisGame === game) {
                ring(k, ms);
            }
        }, 600 + n * (ms + GAP));
    });
    setTimeout(function () {
        if (thisGame === game) {
            phase = "play";
            enablePads(true);
            statusText.textContent = backwards() ? "Your turn: play it backwards." : "Your turn: play it back.";
            startTimer();
        }
    }, 600 + tune.length * (ms + GAP));
}

// You press a bell: right, and the tune goes on, or the round is done.
// Wrong, and the game is over.
function press(k) {
    if (phase !== "play") {
        return;
    }
    if (k !== answer[step]) {
        ring(k, 250);
        lose("Wrong bell!", k);
        return;
    }
    ring(k, 250);
    step++;
    if (step === answer.length) {
        phase = "listen";
        enablePads(false);
        stopTimer();
        statusText.textContent = "Yes! " + (tune.length === 1 ? "1 note." : tune.length + " notes.");
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game) {
                nextRound();
            }
        }, 900);
        return;
    }
    startTimer();
}

function lose(why, wrongBell) {
    phase = "over";
    stopTimer();
    enablePads(false);
    game++;
    const score = tune.length - 1;   // the last tune you played back in full
    const best = bestScore();
    if (score > best) {
        saveBest(score);
    }
    showBest();
    buzz();
    if (wrongBell !== undefined) {
        padsBox.children[wrongBell].classList.add("wrong");
    }
    // Show the bell that was right.
    const right = answer[step];
    setTimeout(function () {
        ring(right, 600);
    }, 500);
    statusText.textContent = why + " You played back " + score + (score === 1 ? " note." : " notes.") +
        (score > best && score > 0 ? " A new best! 🎉" : "");
    startButton.disabled = false;
    startButton.textContent = "Play again";
}

// --- The timer ---------------------------------------------------------------

// Every note must come within ANSWER_TIME: the bar shrinks as time runs out.
function startTimer() {
    stopTimer();
    deadline = performance.now() + ANSWER_TIME;
    timer = setTimeout(function () {
        lose("Too slow!");
    }, ANSWER_TIME);
    requestAnimationFrame(drawTimer);
}

function stopTimer() {
    clearTimeout(timer);
    timer = null;
    timerBar.style.width = "0";
}

function drawTimer() {
    if (!timer) {
        return;
    }
    const left = Math.max(0, deadline - performance.now()) / ANSWER_TIME;
    timerBar.style.width = (left * 100) + "%";
    timerBar.style.backgroundColor = left < 0.3 ? "#e74c3c" : "#e8b455";
    requestAnimationFrame(drawTimer);
}

// --- The best score, for each kind of game -------------------------------------

function bestKey() {
    return "echo-best-" + modeSelect.value;
}

function bestScore() {
    try {
        return Number(localStorage.getItem(bestKey())) || 0;
    } catch (e) {
        return 0;
    }
}

function saveBest(score) {
    try {
        localStorage.setItem(bestKey(), String(score));
    } catch (e) {
        // No saving in this browser: the game works without it.
    }
}

function showBest() {
    bestText.textContent = bestScore();
}

// --- Sound -----------------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

// A bell: a pure tone with a quieter one an octave and a fifth up, that
// rings out slowly.
function bell(frequency, seconds) {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    [[frequency, 0.3], [frequency * 3, 0.06]].forEach(function ([f, loudness]) {
        const osc = audio.createOscillator();
        const volume = audio.createGain();
        osc.type = "sine";
        osc.frequency.value = f;
        volume.gain.setValueAtTime(0.0001, now);
        volume.gain.exponentialRampToValueAtTime(loudness, now + 0.01);
        volume.gain.exponentialRampToValueAtTime(0.0001, now + seconds);
        osc.connect(volume).connect(audio.destination);
        osc.start(now);
        osc.stop(now + seconds);
    });
}

function buzz() {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = "sawtooth";
    osc.frequency.setValueAtTime(140, now);
    osc.frequency.exponentialRampToValueAtTime(90, now + 0.5);
    volume.gain.setValueAtTime(0.15, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + 0.5);
    osc.connect(volume).connect(audio.destination);
    osc.start(now);
    osc.stop(now + 0.5);
}

// --- The keyboard ------------------------------------------------------------------

// The number keys ring the bells: 1 is the first.
document.addEventListener("keydown", function (event) {
    const k = Number(event.key) - 1;
    if (k >= 0 && k < bellCount() && !event.repeat) {
        press(k);
    }
});

startButton.addEventListener("click", start);
modeSelect.addEventListener("change", function () {
    game++;
    phase = "idle";
    stopTimer();
    tune = [];
    roundText.textContent = 0;
    startButton.disabled = false;
    startButton.textContent = "Start";
    statusText.textContent = "Press Start, listen, and play the tune back.";
    makePads();
    showBest();
});

// --- Start -------------------------------------------------------------------------

makePads();
showBest();
