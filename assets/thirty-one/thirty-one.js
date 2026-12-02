/*
 * 31, also called Scat or Blitz: three cards each, and the best hand is
 * the most points in one suit, up to 31. Take a card, throw a card, and
 * knock when you think you have the most. You against the computer.
 */

// --- Settings ------------------------------------------------------------

const SUITS = ["♠", "♥", "♦", "♣"];
const SUIT_NAMES = { "♠": "spades", "♥": "hearts", "♦": "diamonds", "♣": "clubs" };
const VALUES = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];
const NAMES = ["You", "Ada"];
const LIVES = 3;
const COMPUTER_PAUSE = 1000;  // ms before the computer plays

const opponentBox = document.getElementById("opponent");
const opponentHand = document.getElementById("opponent-hand");
const deckButton = document.getElementById("deck");
const discardButton = document.getElementById("discard");
const handBox = document.getElementById("hand");
const youBox = document.getElementById("you");
const statusText = document.getElementById("status");
const knockButton = document.getElementById("knock");
const nextButton = document.getElementById("next");
const restartButton = document.getElementById("restart");

// --- State ---------------------------------------------------------------

let deck = [];
let pile = [];           // the thrown cards; the last one is on top
let hands = [[], []];    // hands[0] is yours, hands[1] the computer's
let lives = [LIVES, LIVES];
let turns = [0, 0];      // turns played this round, you can't knock on your first
let current = 0;         // whose turn it is
let dealer = 1;          // the other player starts the round
let knocker = null;      // who knocked this round, if anyone
let taken = null;        // the card taken from the pile this turn: it can't go back
let phase = "take";      // "take" (a card), "throw" (a card), "between" (rounds), "over"
let game = 0;            // goes up with every new game, to stop old timers

function isRed(card) {
    return card.suit === "♥" || card.suit === "♦";
}

function topCard() {
    return pile[pile.length - 1];
}

function other(player) {
    return 1 - player;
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

// Ace 11, picture cards 10, the rest their number.
function cardPoints(card) {
    if (card.value === "A") {
        return 11;
    }
    if (card.value === "J" || card.value === "Q" || card.value === "K") {
        return 10;
    }
    return Number(card.value);
}

// The points of a hand: the best suit, or 30½ for three of a kind.
function handValue(hand) {
    if (hand.length === 3 && hand.every(function (c) { return c.value === hand[0].value; })) {
        return 30.5;
    }
    return Math.max.apply(null, SUITS.map(function (s) { return suitPoints(hand, s); }));
}

function suitPoints(hand, s) {
    return hand.reduce(function (sum, c) { return c.suit === s ? sum + cardPoints(c) : sum; }, 0);
}

function valueText(value) {
    return value === 30.5 ? "30½" : String(value);
}

// The suit that counts in a hand, to show which cards make the points.
function bestSuit(hand) {
    return SUITS.reduce(function (a, b) { return suitPoints(hand, b) > suitPoints(hand, a) ? b : a; });
}

// Take the top card of the deck. When the deck is empty, the pile is
// shuffled into a new deck, all but its top card.
function drawCard() {
    if (deck.length === 0) {
        const top = pile.pop();
        deck = shuffle(pile);
        pile = [top];
    }
    return deck.pop();
}

function cardName(card) {
    return card.value + card.suit;
}

// --- Rounds -------------------------------------------------------------------

function newGame() {
    game++;
    lives = [LIVES, LIVES];
    dealer = 0;              // newRound passes the deal on: Ada deals first, so you start
    newRound();
}

function newRound() {
    deck = newDeck();
    hands = [deck.splice(0, 3), deck.splice(0, 3)];
    pile = [deck.pop()];
    turns = [0, 0];
    knocker = null;
    taken = null;
    dealer = other(dealer);
    current = other(dealer);
    nextButton.hidden = true;
    // A hand of 31 from the deal wins straight away.
    const blitz = [0, 1].filter(function (p) { return handValue(hands[p]) === 31; });
    if (blitz.length > 0) {
        endRound(blitz.length === 2 ? null : blitz[0], "deal");
        return;
    }
    say(current === 0 ? "New round. You start." : "New round. Ada starts.");
    startTurn();
}

function startTurn() {
    taken = null;
    // Back to the one who knocked: everyone has had their last turn.
    if (knocker === current) {
        showdown();
        return;
    }
    phase = "take";
    show();
    if (current === 1) {
        const thisGame = game;
        setTimeout(function () {
            if (thisGame === game) {
                computerTurn();
            }
        }, COMPUTER_PAUSE);
        return;
    }
    if (knocker !== null) {
        sayMore("Your last turn.");
    } else {
        sayMore(turns[0] === 0 ? "Your turn: take a card from the deck or the pile." :
            "Your turn: take a card, or knock.");
    }
}

// After a card is thrown: 31 wins at once, else it's the other player's turn.
function endTurn(player) {
    turns[player]++;
    if (handValue(hands[player]) === 31) {
        endRound(player, "31");
        return;
    }
    current = other(player);
    startTurn();
}

function knock(player) {
    knocker = player;
    turns[player]++;
    knockSound();
    say(player === 0 ? "You knock!" : "Ada knocks!");
    current = other(player);
    startTurn();
}

// Both hands are shown. The lower one loses a life, or two if it's the
// knocker's. On a tie the knocker is safe.
function showdown() {
    const k = knocker;
    const o = other(k);
    const kv = handValue(hands[k]);
    const ov = handValue(hands[o]);
    let loser;
    let lost = 1;
    if (kv < ov) {
        loser = k;
        lost = 2;
    } else {
        loser = o;
    }
    lives[loser] = Math.max(0, lives[loser] - lost);
    const text = "You have " + valueText(handValue(hands[0])) + ", Ada has " + valueText(handValue(hands[1])) + ". " +
        (kv === ov ? "A tie, and the knocker is safe. " : "") +
        (loser === 0 ? "You lose " : "Ada loses ") + (lost === 2 ? "two lives" : "a life") +
        (lost === 2 ? " for knocking with the lower hand." : ".");
    finish(loser, text);
}

// A round won with 31: from the deal, or after a turn. Winner null when
// both got 31 from the deal, and nobody loses.
function endRound(winner, how) {
    let text;
    let loser = null;
    if (winner === null) {
        text = "You both got 31 from the deal! Nobody loses a life.";
    } else {
        loser = other(winner);
        lives[loser] = Math.max(0, lives[loser] - 1);
        text = (winner === 0 ? "31! You win the round" : "Ada has 31 and wins the round") +
            (how === "deal" ? " straight from the deal" : "") + ". " +
            (loser === 0 ? "You lose a life." : "Ada loses a life.");
    }
    finish(loser, text);
}

function finish(loser, text) {
    if (lives[0] === 0 || lives[1] === 0) {
        phase = "over";
        if (lives[1] === 0) {
            say(text + " Ada is out of lives: you win the game! 🎉");
            cheer();
        } else {
            say(text + " You are out of lives: Ada wins the game.");
            loseSound();
        }
    } else {
        phase = "between";
        say(text);
        if (loser === 1) {
            cheer();
        } else if (loser === 0) {
            loseSound();
        }
    }
    show();
}

function say(text) {
    statusText.textContent = text;
}

function sayMore(text) {
    statusText.textContent = (statusText.textContent ? statusText.textContent + " " : "") + text;
}

// --- Your moves ----------------------------------------------------------------

function yourTurn(wanted) {
    return current === 0 && phase === wanted;
}

function takeFromDeck() {
    if (!yourTurn("take")) {
        return;
    }
    const card = drawCard();
    hands[0].push(card);
    taken = null;
    phase = "throw";
    flick();
    say("You draw " + cardName(card) + ". Now throw a card on the pile.");
    show(card);
}

function takeFromPile() {
    if (!yourTurn("take")) {
        return;
    }
    const card = pile.pop();
    hands[0].push(card);
    taken = card;
    phase = "throw";
    flick();
    say("You take " + cardName(card) + ". Now throw another card on the pile.");
    show(card);
}

function throwCard(card) {
    if (!yourTurn("throw")) {
        return;
    }
    if (card === taken) {
        say("You can't throw back the card you took from the pile. Throw another one.");
        return;
    }
    hands[0].splice(hands[0].indexOf(card), 1);
    pile.push(card);
    snap();
    say("You throw " + cardName(card) + ".");
    endTurn(0);
}

function canKnock() {
    return yourTurn("take") && knocker === null && turns[0] > 0;
}

// --- The computer ----------------------------------------------------------------

// The best three of four cards: which card to throw, and the points left.
// The points decide; on a tie it keeps more cards of one suit, which can
// grow into a better hand, and throws the cheaper card.
function bestThrow(hand, keep) {
    let best = null;
    let bestScore = -Infinity;
    hand.forEach(function (card) {
        if (card === keep) {
            return;
        }
        const rest = hand.filter(function (c) { return c !== card; });
        const most = Math.max.apply(null, SUITS.map(function (s) {
            return rest.filter(function (c) { return c.suit === s; }).length;
        }));
        const score = handValue(rest) + most * 0.3 - cardPoints(card) * 0.01;
        if (score > bestScore) {
            bestScore = score;
            best = card;
        }
    });
    const rest = hand.filter(function (c) { return c !== best; });
    return { card: best, value: handValue(rest) };
}

// Knock when the hand is good enough. Early in a round that takes more
// points than later, when the other hand has had time to grow.
function wantsToKnock(value) {
    if (knocker !== null || turns[1] === 0) {
        return false;
    }
    const need = Math.max(22, 28 - turns[1]) + (Math.random() < 0.5 ? 0 : 1);
    return value >= need;
}

function computerTurn() {
    if (current !== 1 || phase !== "take") {
        return;
    }
    const hand = hands[1];
    const value = handValue(hand);
    if (wantsToKnock(value)) {
        knock(1);
        return;
    }
    // Take the top of the pile if it makes the hand better, else draw.
    const top = topCard();
    const withTop = bestThrow(hand.concat([top]), top);
    let text;
    if (withTop.value > value) {
        pile.pop();
        hand.push(top);
        taken = top;
        text = "Ada takes " + cardName(top) + " from the pile";
    } else {
        hand.push(drawCard());
        taken = null;
        text = "Ada draws from the deck";
    }
    flick();
    const thrown = bestThrow(hand, taken).card;
    hand.splice(hand.indexOf(thrown), 1);
    pile.push(thrown);
    setTimeout(snap, 150);
    say(text + " and throws " + cardName(thrown) + ".");
    endTurn(1);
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

// A card put down on the pile, one slid off the deck, and a knock on the table.
function snap() {
    noise(0.06, 0.5, 2500);
}

function flick() {
    noise(0.12, 0.3, 4000);
}

function knockSound() {
    noise(0.08, 1.2, 180);
    setTimeout(function () { noise(0.08, 1.2, 180); }, 140);
}

function tones(frequencies, step) {
    if (!audio) {
        return;
    }
    frequencies.forEach(function (f, k) {
        const osc = audio.createOscillator();
        const volume = audio.createGain();
        const start = audio.currentTime + k * step;
        osc.type = "triangle";
        osc.frequency.value = f;
        volume.gain.setValueAtTime(0.12, start);
        volume.gain.exponentialRampToValueAtTime(0.001, start + 0.25);
        osc.connect(volume).connect(audio.destination);
        osc.start(start);
        osc.stop(start + 0.25);
    });
}

function cheer() {
    tones([523, 659, 784], 0.1);
}

function loseSound() {
    tones([392, 330, 262], 0.14);
}

// --- Showing it --------------------------------------------------------------------------

// A card, as in Blackjack and Crazy Eights.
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

// Three lives as hearts, the lost ones empty.
function livesText(n) {
    return "♥".repeat(n) + "♡".repeat(LIVES - n);
}

// The cards that make the points stand out; the others are dimmed.
function markCounting(elements, hand) {
    if (handValue(hand) === 30.5) {
        return;
    }
    const s = bestSuit(hand);
    hand.forEach(function (card, i) {
        if (card.suit !== s) {
            elements[i].classList.add("dim");
        }
    });
}

function nameLine(box, player, shown) {
    box.innerHTML = "";
    const name = document.createElement("span");
    name.className = "name";
    name.textContent = NAMES[player] + (shown ? " · " + valueText(handValue(hands[player])) : "") +
        (knocker === player ? " · knocked" : "");
    const hearts = document.createElement("span");
    hearts.className = "lives";
    hearts.textContent = livesText(lives[player]);
    hearts.setAttribute("aria-label", lives[player] + (lives[player] === 1 ? " life" : " lives"));
    box.append(name, hearts);
    box.classList.toggle("now", current === player && (phase === "take" || phase === "throw"));
}

// fresh: the card you just took, so it slides in.
function show(fresh) {
    const reveal = phase === "between" || phase === "over";

    // The computer's cards, face down until the round is over.
    nameLine(opponentBox, 1, reveal);
    opponentHand.innerHTML = "";
    const theirs = hands[1].map(function (card) { return cardElement(card, reveal); });
    if (reveal) {
        markCounting(theirs, hands[1]);
    }
    theirs.forEach(function (e) { opponentHand.appendChild(e); });

    // The deck, face down, and the pile, face up.
    const taking = yourTurn("take");
    deckButton.innerHTML = "";
    deckButton.appendChild(cardElement(null, false));
    deckButton.disabled = !taking;
    deckButton.classList.toggle("can", taking);
    discardButton.innerHTML = "";
    if (pile.length > 0) {
        const top = cardElement(topCard(), true);
        if (!taking) {
            top.classList.add("fly");
        }
        discardButton.appendChild(top);
        discardButton.setAttribute("aria-label", "Take the " + topCard().value + " of " + SUIT_NAMES[topCard().suit] + " from the pile");
    }
    discardButton.disabled = !taking || pile.length === 0;
    discardButton.classList.toggle("can", taking);

    // Your hand, sorted by suit and rank. While throwing, every card you may
    // throw stands up.
    handBox.innerHTML = "";
    const throwing = yourTurn("throw");
    const sorted = hands[0].slice().sort(function (a, b) {
        return SUITS.indexOf(a.suit) - SUITS.indexOf(b.suit) || VALUES.indexOf(a.value) - VALUES.indexOf(b.value);
    });
    const mine = sorted.map(function (card) {
        const element = cardElement(card, true);
        if (card === fresh) {
            element.classList.add("new");
        }
        if (throwing && card !== taken) {
            element.classList.add("can");
            element.setAttribute("aria-label", "Throw the " + card.value + " of " + SUIT_NAMES[card.suit]);
            element.setAttribute("role", "button");
            element.tabIndex = 0;
        }
        element.addEventListener("click", function () {
            startAudio();
            throwCard(card);
        });
        element.addEventListener("keydown", function (event) {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                throwCard(card);
            }
        });
        return element;
    });
    if (!throwing) {
        markCounting(mine, sorted);
    }
    mine.forEach(function (e) { handBox.appendChild(e); });
    nameLine(youBox, 0, !throwing);

    knockButton.disabled = !canKnock();
    nextButton.hidden = phase !== "between";
    restartButton.textContent = phase === "over" ? "Play again" : "New game";
}

deckButton.addEventListener("click", function () {
    startAudio();
    takeFromDeck();
});
discardButton.addEventListener("click", function () {
    startAudio();
    takeFromPile();
});
knockButton.addEventListener("click", function () {
    startAudio();
    if (canKnock()) {
        knock(0);
    }
});
nextButton.addEventListener("click", function () {
    startAudio();
    if (phase === "between") {
        newRound();
    }
});
restartButton.addEventListener("click", function () {
    startAudio();
    newGame();
});

// --- Start --------------------------------------------------------------------------------

newGame();
