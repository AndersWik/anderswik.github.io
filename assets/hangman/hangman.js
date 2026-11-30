/*
 * Hangman: guess the word one letter at a time. Every wrong letter draws a
 * part of the man. Six wrong letters and you lose.
 *
 * Click the letters, or type them on your keyboard.
 */

// --- Settings ------------------------------------------------------------

const TOPICS = {
    "Fruit": ["APPLE", "BANANA", "CHERRY", "COCONUT", "GRAPES", "KIWI", "LEMON", "LIME", "MANGO", "MELON",
        "ORANGE", "PEAR", "PINEAPPLE", "APRICOT", "BLUEBERRY", "PAPAYA", "PEACH", "PLUM", "RASPBERRY", "STRAWBERRY"],
    "Animals": ["ELEPHANT", "GIRAFFE", "PENGUIN", "KANGAROO", "DOLPHIN", "OCTOPUS", "TIGER", "ZEBRA", "SQUIRREL",
        "HEDGEHOG", "CROCODILE", "BUTTERFLY", "CHEETAH", "GORILLA", "FLAMINGO", "HAMSTER", "LOBSTER", "MOOSE", "OWL", "TURTLE"],
    "Countries": ["SWEDEN", "NORWAY", "FINLAND", "DENMARK", "ICELAND", "GERMANY", "FRANCE", "SPAIN", "ITALY", "PORTUGAL",
        "BRAZIL", "CANADA", "MEXICO", "JAPAN", "INDIA", "EGYPT", "KENYA", "AUSTRALIA", "ARGENTINA", "VIETNAM"],
    "Sports": ["FOOTBALL", "TENNIS", "HOCKEY", "BASKETBALL", "VOLLEYBALL", "SWIMMING", "CYCLING", "BADMINTON", "GOLF",
        "SKIING", "BOXING", "ROWING", "CURLING", "BOWLING", "SURFING", "HANDBALL", "BASEBALL", "CRICKET", "RUGBY", "KARATE"],
    "Space": ["PLANET", "COMET", "GALAXY", "ASTEROID", "ROCKET", "SATELLITE", "JUPITER", "SATURN", "MARS", "NEPTUNE",
        "ECLIPSE", "NEBULA", "ORBIT", "TELESCOPE", "ASTRONAUT", "METEOR", "MERCURY", "VENUS", "URANUS", "GRAVITY"],
    "Food": ["PANCAKE", "SPAGHETTI", "PIZZA", "SANDWICH", "BURGER", "OMELETTE", "SOUP", "PRETZEL", "CROISSANT", "WAFFLE",
        "MEATBALLS", "LASAGNA", "TACOS", "SUSHI", "NOODLES", "POPCORN", "CHOCOLATE", "COOKIE", "MUFFIN", "PORRIDGE"]
};
const MAX_WRONG = 6;
const ROWS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"];
const SAVE_KEY = "hangman";

// --- Elements on the page ------------------------------------------------

const wordBox = document.getElementById("word");
const messageText = document.getElementById("message");
const keyboard = document.getElementById("keyboard");
const newWordButton = document.getElementById("newWord");
const topicSelect = document.getElementById("topic");
const categoryText = document.getElementById("category");
const livesText = document.getElementById("lives");
const statsText = document.getElementById("stats");
const man = document.querySelector(".man");
const face = document.getElementById("face");
const dead = document.getElementById("dead");
const parts = document.querySelectorAll(".part");  // head, body, arms, legs

// --- State ---------------------------------------------------------------

let word = "";
let topic = "";
let guessed = [];      // every letter guessed so far, right or wrong
let gameOver = false;
let stats = { played: 0, won: 0, streak: 0 };
const buttons = {};    // the button for each letter, e.g. buttons["A"]
let audio = null;

// --- Helpers -------------------------------------------------------------

function wrongCount() {
    return guessed.filter(function (letter) {
        return !word.includes(letter);
    }).length;
}

function isSolved() {
    return word.split("").every(function (letter) {
        return guessed.includes(letter);
    });
}

// --- Showing the game ----------------------------------------------------

function show(justGuessed) {
    // A tile for every letter: the guessed ones open, and after a loss the
    // missed ones in red.
    wordBox.innerHTML = "";
    word.split("").forEach(function (letter) {
        const tile = document.createElement("span");
        tile.className = "letter";
        if (guessed.includes(letter)) {
            tile.textContent = letter;
            tile.classList.add("open");
            if (letter !== justGuessed) {
                tile.style.animation = "none";   // only the new letters flip
            }
        } else if (gameOver) {
            tile.textContent = letter;
            tile.classList.add("missed");
        }
        wordBox.appendChild(tile);
    });
    wordBox.setAttribute("aria-label", word.split("").map(function (l) { return guessed.includes(l) ? l : "blank"; }).join(" "));

    // One more part of the man for each wrong guess, and the face with the head.
    const wrong = wrongCount();
    parts.forEach(function (part, index) {
        part.classList.toggle("shown", index < wrong);
    });
    const lost = wrong >= MAX_WRONG;
    face.classList.toggle("shown", wrong > 0 && !lost);
    dead.classList.toggle("shown", lost);
    man.classList.toggle("lost", lost);

    // The lives: a heart for each wrong guess you have left.
    livesText.innerHTML = "";
    for (let k = 0; k < MAX_WRONG; k++) {
        const heart = document.createElement("span");
        heart.textContent = "♥";
        if (k >= MAX_WRONG - wrong) {
            heart.className = "lost";
        }
        livesText.appendChild(heart);
    }
    livesText.setAttribute("aria-label", (MAX_WRONG - wrong) + " lives left");
    categoryText.textContent = topic;
    statsText.textContent = "Won " + stats.won + " of " + stats.played + (stats.streak > 1 ? " · " + stats.streak + " in a row" : "");
}

// --- Actions -------------------------------------------------------------

function guess(letter) {
    if (gameOver || guessed.includes(letter)) {
        return;
    }
    startAudio();
    guessed.push(letter);

    const right = word.includes(letter);
    const button = buttons[letter];
    button.disabled = true;
    button.classList.add(right ? "correct" : "wrong");
    tone(right ? 880 : 180, right ? 1320 : 120, 0.12, right ? 0.12 : 0.15);

    if (isSolved()) {
        endGame(true);
    } else if (wrongCount() >= MAX_WRONG) {
        endGame(false);
    }
    show(letter);
}

function endGame(won) {
    gameOver = true;
    stats.played++;
    if (won) {
        stats.won++;
        stats.streak++;
        messageText.textContent = "You got it! 🎉";
        [523, 659, 784].forEach(function (f, k) {
            setTimeout(function () { tone(f, f, 0.2, 0.1); }, k * 110);
        });
    } else {
        stats.streak = 0;
        messageText.textContent = "Out of guesses. The word was " + word + ".";
    }
    messageText.className = "message " + (won ? "won" : "lost");
    save();
    Object.keys(buttons).forEach(function (letter) {
        buttons[letter].disabled = true;
    });
}

function newGame() {
    // A random topic, or the one chosen, and a word that isn't the last one.
    const names = Object.keys(TOPICS);
    topic = topicSelect.value === "Any" ? names[Math.floor(Math.random() * names.length)] : topicSelect.value;
    const list = TOPICS[topic];
    let next = word;
    while (next === word) {
        next = list[Math.floor(Math.random() * list.length)];
    }
    word = next;
    guessed = [];
    gameOver = false;
    messageText.textContent = "";
    messageText.className = "message";
    Object.keys(buttons).forEach(function (letter) {
        buttons[letter].disabled = false;
        buttons[letter].classList.remove("correct", "wrong");
    });
    show(null);
}

// --- Saving the score ------------------------------------------------------

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved && typeof saved.played === "number") {
            stats = saved;
        }
    } catch (e) {
        // Nothing saved yet.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify(stats));
    } catch (e) {
        // Not saved, but the game still works.
    }
}

// --- Sound -------------------------------------------------------------------

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

function tone(from, to, seconds, loudness) {
    if (!audio) {
        return;
    }
    const now = audio.currentTime;
    const osc = audio.createOscillator();
    const volume = audio.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(from, now);
    osc.frequency.exponentialRampToValueAtTime(to, now + seconds);
    volume.gain.setValueAtTime(loudness, now);
    volume.gain.exponentialRampToValueAtTime(0.001, now + seconds);
    osc.connect(volume).connect(audio.destination);
    osc.start(now);
    osc.stop(now + seconds);
}

// --- Connect the page ----------------------------------------------------

// The keyboard, in three rows like a real one.
ROWS.forEach(function (row) {
    const line = document.createElement("div");
    line.className = "keys";
    row.split("").forEach(function (letter) {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = letter;
        button.addEventListener("click", function () {
            guess(letter);
        });
        line.appendChild(button);
        buttons[letter] = button;
    });
    keyboard.appendChild(line);
});

// The topics to choose from.
["Any"].concat(Object.keys(TOPICS)).forEach(function (name) {
    const option = document.createElement("option");
    option.value = name;
    option.textContent = name === "Any" ? "Any topic" : name;
    topicSelect.appendChild(option);
});

// Typing a letter works too, but not Ctrl+R and the like.
document.addEventListener("keydown", function (event) {
    if (event.ctrlKey || event.metaKey || event.altKey || event.target.tagName === "SELECT") {
        return;
    }
    const letter = event.key.toUpperCase();
    if (letter.length === 1 && buttons[letter]) {
        guess(letter);
    }
});

newWordButton.addEventListener("click", newGame);
topicSelect.addEventListener("change", newGame);

load();
newGame();
