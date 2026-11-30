/*
 * Crazy Eights: the card game where you play a card of the same suit or
 * rank as the top card of the pile, and eights are wild. The first to get
 * rid of their cards wins the round. Against one to three computer players.
 */

// --- Settings ------------------------------------------------------------

const SUITS = ["♠", "♥", "♦", "♣"];
const SUIT_NAMES = { "♠": "spades", "♥": "hearts", "♦": "diamonds", "♣": "clubs" };
const VALUES = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];
const NAMES = ["You", "Ada", "Bo", "Cleo"];
const TARGET = 100;          // the first to this many points wins
const COMPUTER_PAUSE = 900;  // ms before a computer player plays

const opponentsBox = document.getElementById("opponents");
const deckButton = document.getElementById("deck");
const discardBox = document.getElementById("discard");
const suitBox = document.getElementById("suit");
const handBox = document.getElementById("hand");
const youBox = document.getElementById("you");
const chooser = document.getElementById("chooser");
const statusText = document.getElementById("status");
const passButton = document.getElementById("pass");
const restartButton = document.getElementById("restart");
const playersSelect = document.getElementById("players");
const rulesSelect = document.getElementById("rules");

// --- State ---------------------------------------------------------------

let deck = [];
let pile = [];           // the played cards; the last one is on top
let hands = [];          // hands[0] is yours
let scores = [];
let current = 0;         // whose turn it is
let direction = 1;       // 1 round the table, -1 the other way after an ace
let suit = "";           // the suit to play: the top card's, or the one chosen after an 8
let drawn = null;        // the card you drew this turn, if you did
let phase = "play";      // "play", "choose" (a suit, after your 8), "between", "over"
let round = 0;
let game = 0;            // goes up with every new game, to stop old timers

function actions() {
    return rulesSelect.value === "actions";
}

function isRed(card) {
    return card.suit === "♥" || card.suit === "♦";
}

function topCard() {
    return pile[pile.length - 1];
}

// --- Cards ------------------------------------------------------------------

function newDeck() {
    const cards = [];
    SUITS.forEach(function (s) {
        VALUES.forEach(function (v) {
            cards.push({ suit: s, value: v });
        });
    });
    return shuffle(cards);
}

function shuffle(cards) {
    for (let i = cards.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [cards[i], cards[j]] = [cards[j], cards[i]];
    }
    return cards;
}

// A card can go on the pile if it is an 8, or has the suit to play, or the
// same rank as the top card.
function canPlay(card) {
    return card.value === "8" || card.suit === suit || card.value === topCard().value;
}

// Take the top card of the deck. When the deck is empty, the pile is
// shuffled into a new deck, all but its top card.
function drawCard(player) {
    if (deck.length === 0) {
        const top = pile.pop();
        deck = shuffle(pile);
        pile = [top];
    }
    if (deck.length === 0) {
        return null;   // every card is in a hand
    }
    const card = deck.pop();
    hands[player].push(card);
    return card;
}

// What a card left in a hand costs at the end of a round.
function cardPoints(card) {
    if (card.value === "8") {
        return 50;
    }
    if (card.value === "J" || card.value === "Q" || card.value === "K") {
        return 10;
    }
    return card.value === "A" ? 1 : Number(card.value);
}

// --- Turns --------------------------------------------------------------------

function playerCount() {
    return hands.length;
}

// The player a number of seats along, the way the turns go.
function seat(steps) {
    const n = playerCount();
    return ((current + direction * steps) % n + n) % n;
}

// Play a card. An 8 needs a suit: yours is chosen with the buttons, and a
// computer player's straight away.
function play(player, card, newSuit) {
    hands[player].splice(hands[player].indexOf(card), 1);
    pile.push(card);
    suit = card.suit;
    drawn = null;
    snap();
    if (card.value === "8") {
        if (player === 0 && newSuit === undefined && hands[0].length > 0) {
            phase = "choose";
            show();
            chooser.hidden = false;
            say("Choose the suit for the next player.");
            return;
        }
        suit = newSuit;
    }
    afterPlay(player, card);
}

// After a card: a win, or the card's action, and the next player's turn.
function afterPlay(player, card) {
    const who = NAMES[player];
    if (hands[player].length === 0) {
        endRound(player);
        return;
    }
    let text = (player === 0 ? "You play " : who + " plays ") + card.value + card.suit +
        (card.value === "8" ? ": " + SUIT_NAMES[suit] + " next." : ".");
    let skip = 0;
    if (actions()) {
        if (card.value === "2") {
            // The next player draws two and misses their turn.
            const victim = seat(1);
            drawCard(victim);
            drawCard(victim);
            skip = 1;
            text += " " + (victim === 0 ? "You draw" : NAMES[victim] + " draws") + " two and " + (victim === 0 ? "miss" : "misses") + " a turn.";
        } else if (card.value === "Q") {
            const victim = seat(1);
            skip = 1;
            text += " " + (victim === 0 ? "You are" : NAMES[victim] + " is") + " skipped.";
        } else if (card.value === "A") {
            direction = -direction;
            // With two players, turning round means playing again.
            if (playerCount() === 2) {
                skip = 1;
            }
            text += " The turns go the other way.";
        }
    }
    say(text);
    current = seat(1 + skip);
    startTurn();
}

function startTurn() {
    drawn = null;
    phase = "play";
    show();
    if (current !== 0) {
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game) {
                computerTurn();
            }
        }, COMPUTER_PAUSE);
        return;
    }
    const playable = hands[0].filter(canPlay);
    if (playable.length === 0) {
        sayMore("Your turn: you have nothing to play, so draw a card.");
    } else {
        sayMore("Your turn.");
    }
}

function say(text) {
    statusText.textContent = text;
}

function sayMore(text) {
    statusText.textContent = (statusText.textContent ? statusText.textContent + " " : "") + text;
}

// --- Your moves ----------------------------------------------------------------

// The cards you may play now: any card that fits, or after drawing, only
// the card you drew.
function yourPlayable() {
    if (current !== 0 || phase !== "play") {
        return [];
    }
    if (drawn) {
        return canPlay(drawn) ? [drawn] : [];
    }
    return hands[0].filter(canPlay);
}

function clickCard(card) {
    if (yourPlayable().includes(card)) {
        play(0, card);
    }
}

function drawForYou() {
    if (current !== 0 || phase !== "play" || drawn) {
        return;
    }
    const card = drawCard(0);
    if (!card) {
        say("There are no cards left to draw. Press Pass.");
        drawn = { value: "", suit: "" };
        show();
        return;
    }
    drawn = card;
    flick();
    say(canPlay(card) ? "You drew " + card.value + card.suit + ": play it, or press Pass." :
        "You drew " + card.value + card.suit + ". It doesn't fit: press Pass.");
    show();
}

function pass() {
    if (current !== 0 || phase !== "play" || !drawn) {
        return;
    }
    say("You pass.");
    current = seat(1);
    startTurn();
}

function chooseSuit(s) {
    if (phase !== "choose") {
        return;
    }
    chooser.hidden = true;
    suit = s;
    phase = "play";
    afterPlay(0, topCard());
}

// --- The computer players --------------------------------------------------------

// Which card a computer plays: never an 8 while another card fits. It
// keeps to the suit it has most of, and plays its action cards when the
// next player is close to winning.
function chooseCard(hand, playable) {
    const next = hands[seat(1)].length;
    let best = null;
    let bestValue = -Infinity;
    playable.forEach(function (card) {
        let value = hand.filter(function (c) { return c !== card && c.suit === card.suit; }).length;
        value += cardPoints(card) * 0.05;          // get rid of the expensive cards first
        if (card.value === "8") {
            value -= 100;                          // keep the 8 for when it's needed
        }
        if (actions() && next <= 2 && (card.value === "2" || card.value === "Q")) {
            value += 20;                           // stop the next player from winning
        }
        if (value > bestValue) {
            bestValue = value;
            best = card;
        }
    });
    return best;
}

// After an 8: the suit the computer has most of.
function chooseSuitFor(hand) {
    const counts = {};
    hand.forEach(function (c) {
        if (c.value !== "8") {
            counts[c.suit] = (counts[c.suit] || 0) + 1;
        }
    });
    return SUITS.reduce(function (a, b) { return (counts[b] || 0) > (counts[a] || 0) ? b : a; });
}

function computerTurn() {
    if (phase !== "play" || current === 0) {
        return;
    }
    const player = current;
    const hand = hands[player];
    let playable = hand.filter(canPlay);
    if (playable.length === 0) {
        // Draw one card, and play it if it fits.
        const card = drawCard(player);
        flick();
        if (!card || !canPlay(card)) {
            say(NAMES[player] + " draws a card and passes.");
            current = seat(1);
            startTurn();
            return;
        }
        playable = [card];
    }
    const card = chooseCard(hand, playable);
    const rest = hand.filter(function (c) { return c !== card; });
    play(player, card, card.value === "8" ? chooseSuitFor(rest) : undefined);
}

// --- Rounds and the game -----------------------------------------------------------

function newGame() {
    game++;
    const n = Number(playersSelect.value) + 1;
    scores = new Array(n).fill(0);
    round = 0;
    newRound();
}

// Deal: 7 cards each for two players, 5 for more. Then turn up the first
// card of the pile, but never an 8.
function newRound() {
    const n = scores.length;
    deck = newDeck();
    hands = [];
    for (let p = 0; p < n; p++) {
        hands.push(deck.splice(0, n === 2 ? 7 : 5));
    }
    let first = deck.pop();
    while (first.value === "8") {
        deck.unshift(first);
        first = deck.pop();
    }
    pile = [first];
    suit = first.suit;
    direction = 1;
    current = round % n;   // the first player moves round the table every round
    round++;
    chooser.hidden = true;
    say("Round " + round + ". ");
    startTurn();
}

function endRound(winner) {
    let points = 0;
    hands.forEach(function (hand, p) {
        if (p !== winner) {
            hand.forEach(function (c) { points += cardPoints(c); });
        }
    });
    scores[winner] += points;
    const who = winner === 0 ? "You win" : NAMES[winner] + " wins";
    if (scores[winner] >= TARGET) {
        phase = "over";
        say(who + " the round, and the game with " + scores[winner] + " points!" + (winner === 0 ? " 🎉" : ""));
        if (winner === 0) {
            cheer();
        }
        show();
        return;
    }
    phase = "between";
    say(who + " the round: " + points + " points from the cards left. Next round soon…");
    show();
    const thisGame = game;
    setTimeout(function () {
        if (thisGame === game) {
            newRound();
        }
    }, 3500);
}

// --- Sound -----------------------------------------------------------------------------

let audio = null;

function startAudio() {
    if (audio === null && window.AudioContext) {
        audio = new AudioContext();
    }
}

function noise(seconds, loudness, frequency) {
    if (!audio) {
        return;
    }
    const buffer = audio.createBuffer(1, Math.floor(audio.sampleRate * seconds), audio.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) {
        data[i] = (Math.random() * 2 - 1) * (1 - i / data.length);
    }
    const source = audio.createBufferSource();
    source.buffer = buffer;
    const filter = audio.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = frequency;
    const volume = audio.createGain();
    volume.gain.value = loudness;
    source.connect(filter).connect(volume).connect(audio.destination);
    source.start();
}

// A card put down on the pile, and one slid off the deck.
function snap() {
    noise(0.06, 0.5, 2500);
}

function flick() {
    noise(0.12, 0.3, 4000);
}

function cheer() {
    if (!audio) {
        return;
    }
    [523, 659, 784].forEach(function (f, k) {
        const osc = audio.createOscillator();
        const volume = audio.createGain();
        const start = audio.currentTime + k * 0.1;
        osc.type = "triangle";
        osc.frequency.value = f;
        volume.gain.setValueAtTime(0.12, start);
        volume.gain.exponentialRampToValueAtTime(0.001, start + 0.25);
        osc.connect(volume).connect(audio.destination);
        osc.start(start);
        osc.stop(start + 0.25);
    });
}

// --- Showing it --------------------------------------------------------------------------

// A card, as in Blackjack and Klondike.
function cardElement(card, faceUp) {
    const element = document.createElement("div");
    element.className = "playing-card";
    if (!faceUp) {
        element.classList.add("down");
    } else if (isRed(card)) {
        element.classList.add("red");
    }
    element.setAttribute("role", "img");
    element.setAttribute("aria-label", faceUp ? card.value + " of " + SUIT_NAMES[card.suit] : "A card, face down");
    const front = document.createElement("div");
    front.className = "face front";
    if (faceUp) {
        front.innerHTML =
            '<span class="corner top">' + card.value + "<br>" + card.suit + "</span>" +
            '<span class="pip">' + card.suit + "</span>" +
            '<span class="corner bottom">' + card.value + "<br>" + card.suit + "</span>";
    }
    const back = document.createElement("div");
    back.className = "face back";
    element.append(front, back);
    return element;
}

function show() {
    // The computer players, with their cards face down and their points.
    opponentsBox.innerHTML = "";
    for (let p = 1; p < hands.length; p++) {
        const box = document.createElement("div");
        box.className = "opponent" + (p === current && phase === "play" ? " now" : "");
        box.textContent = NAMES[p] + " · " + hands[p].length + (hands[p].length === 1 ? " card" : " cards") + " · " + scores[p] + " pts";
        const fan = document.createElement("div");
        fan.className = "fan";
        hands[p].slice(0, 12).forEach(function () {
            fan.appendChild(cardElement(null, false));
        });
        box.appendChild(fan);
        opponentsBox.appendChild(box);
    }
    // The deck, face down, and the pile, face up.
    deckButton.innerHTML = "";
    if (deck.length > 0) {
        deckButton.appendChild(cardElement(null, false));
    }
    deckButton.disabled = !(current === 0 && phase === "play" && !drawn);
    discardBox.innerHTML = "";
    const top = cardElement(topCard(), true);
    top.classList.add("fly");
    discardBox.appendChild(top);
    suitBox.innerHTML = "<b></b><span></span>";
    suitBox.firstChild.textContent = suit;
    suitBox.firstChild.className = suit === "♥" || suit === "♦" ? "red" : "";
    suitBox.lastChild.textContent = direction === 1 ? "↻" : "↺";
    // Your hand, sorted by suit and rank, with the cards you can play raised.
    const playable = yourPlayable();
    handBox.innerHTML = "";
    hands[0].slice().sort(function (a, b) {
        return SUITS.indexOf(a.suit) - SUITS.indexOf(b.suit) || VALUES.indexOf(a.value) - VALUES.indexOf(b.value);
    }).forEach(function (card) {
        const element = cardElement(card, true);
        if (playable.includes(card)) {
            element.classList.add("can");
        }
        element.addEventListener("click", function () {
            startAudio();
            clickCard(card);
        });
        handBox.appendChild(element);
    });
    passButton.disabled = !(current === 0 && phase === "play" && drawn);
    restartButton.textContent = phase === "over" ? "Play again" : "New game";
    // Your points, under your hand.
    youBox.textContent = "You · " + scores[0] + " pts";
    youBox.className = "you" + (current === 0 && phase === "play" ? " now" : "");
}

deckButton.addEventListener("click", function () {
    startAudio();
    drawForYou();
});
passButton.addEventListener("click", pass);
restartButton.addEventListener("click", newGame);
playersSelect.addEventListener("change", newGame);
rulesSelect.addEventListener("change", newGame);
chooser.querySelectorAll("button").forEach(function (button) {
    button.addEventListener("click", function () {
        chooseSuit(button.dataset.suit);
    });
});

// --- Start --------------------------------------------------------------------------------

newGame();
