/*
 * Casino War: the simplest card game there is. You and the dealer get one
 * card each, and the higher card wins.
 *
 *   1. Choose a bet and press Deal.
 *   2. Higher card: you win as much as you bet. Lower: you lose your bet.
 *   3. A tie: go to war (bet the same again, and get one more card each),
 *      or surrender (get half your bet back).
 *
 * The cards look the same as in Blackjack and Video Poker.
 */

// --- Settings ------------------------------------------------------------

const SUITS = ["♠", "♥", "♦", "♣"];
const VALUES = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"];
const SUIT_NAMES = { "♠": "spades", "♥": "hearts", "♦": "diamonds", "♣": "clubs" };
const START_COINS = 100;
const BET_STEP = 5;
const MAX_BET = 50;
const SAVE_KEY = "casino-war";

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const dealerBox = byId("dealer");
const playerBox = byId("player");
const statusText = byId("status");
const betText = byId("bet");
const betMinus = byId("bet-minus");
const betPlus = byId("bet-plus");
const coinsText = byId("coins");
const dealButton = byId("deal");
const warChoice = byId("war-choice");
const warButton = byId("war");
const surrenderButton = byId("surrender");

// --- State ---------------------------------------------------------------

let coins = START_COINS;
let bet = 10;
let deck = [];
let dealerCards = [];
let playerCards = [];
let phase = "bet";   // "bet": waiting for Deal, "tie": war or surrender?

// --- Saving --------------------------------------------------------------

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved) {
            coins = saved.coins;
            bet = saved.bet;
        }
    } catch (error) {
        // Nothing saved: start with 100 coins.
    }
}

function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({ coins: coins, bet: bet }));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

// --- Cards ---------------------------------------------------------------

// A shuffled deck (the Fisher-Yates shuffle), as in Video Poker.
function newDeck() {
    const list = [];
    for (const suit of SUITS) {
        for (const value of VALUES) {
            list.push({ suit: suit, value: value });
        }
    }
    for (let i = list.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [list[i], list[j]] = [list[j], list[i]];
    }
    return list;
}

// How high a card is: its place in VALUES. 2 is 0, the ace is 12.
function rank(card) {
    return VALUES.indexOf(card.value);
}

function cardName(card) {
    return card.value + card.suit;
}

// A card with a front and a back, as in Video Poker.
function cardElement(card) {
    const element = document.createElement("div");
    element.className = "playing-card";
    if (card.suit === "♥" || card.suit === "♦") {
        element.classList.add("red");
    }
    element.setAttribute("role", "img");
    element.setAttribute("aria-label", card.value + " of " + SUIT_NAMES[card.suit]);

    const front = document.createElement("div");
    front.className = "face front";
    front.innerHTML =
        '<span class="corner top">' + card.value + "<br>" + card.suit + "</span>" +
        '<span class="pip">' + card.suit + "</span>" +
        '<span class="corner bottom">' + card.value + "<br>" + card.suit + "</span>";
    const back = document.createElement("div");
    back.className = "face back";
    element.append(front, back);
    return element;
}

// A card lying face down, before the first deal.
function cardBack() {
    const slot = document.createElement("div");
    slot.className = "slot";
    slot.innerHTML = '<div class="playing-card down" role="img" aria-label="A card, face down">' +
        '<div class="face front"></div><div class="face back"></div></div>';
    return slot;
}

// Put a new card on the table: it slides in and turns over. "delay" is
// in seconds, so the dealer's card can come a moment after yours.
function addCard(box, card, delay, winner) {
    const slot = document.createElement("div");
    slot.className = "slot new";
    slot.classList.toggle("winner", winner);
    const element = cardElement(card);
    slot.style.animationDelay = delay + "s";
    element.style.animationDelay = delay + "s";
    slot.appendChild(element);
    box.appendChild(slot);
}

// --- Drawing -------------------------------------------------------------

function showNumbers() {
    betText.textContent = bet;
    coinsText.textContent = coins;
    betMinus.disabled = phase !== "bet" || bet <= BET_STEP;
    betPlus.disabled = phase !== "bet" || bet >= Math.min(MAX_BET, Math.max(coins, BET_STEP));
    dealButton.hidden = phase === "tie";
    warChoice.hidden = phase !== "tie";
    dealButton.textContent = coins === 0 ? "Start over" : "Deal";
    // To go to war, you need as many coins as your bet.
    warButton.disabled = coins < bet;
}

// --- The game ------------------------------------------------------------

function deal() {
    if (coins === 0) {
        coins = START_COINS;
        bet = 10;
        save();
        statusText.textContent = "You have " + START_COINS + " new coins. Good luck!";
        showNumbers();
        return;
    }
    bet = Math.min(bet, coins);
    coins -= bet;
    deck = newDeck();
    playerCards = [deck.pop()];
    dealerCards = [deck.pop()];

    const player = rank(playerCards[0]);
    const dealer = rank(dealerCards[0]);
    playerBox.innerHTML = "";
    dealerBox.innerHTML = "";
    addCard(playerBox, playerCards[0], 0, player > dealer);
    addCard(dealerBox, dealerCards[0], 0.25, dealer > player);

    const versus = "Your " + cardName(playerCards[0]) + " against the dealer's " + cardName(dealerCards[0]) + ". ";
    if (player > dealer) {
        coins += bet * 2;   // your bet back, and as much again
        statusText.textContent = versus + "You win " + bet + " coins!";
    } else if (player < dealer) {
        statusText.textContent = versus + "The dealer wins." + outOfCoins();
    } else {
        phase = "tie";
        statusText.textContent = versus + "A tie! Go to war, or surrender and get " + Math.floor(bet / 2) + " back?";
    }
    save();
    showNumbers();
}

// War: bet the same again, put three cards aside (they are "burned"), and
// one more card each. A tie in the war is a win for you.
function goToWar() {
    coins -= bet;
    deck.splice(0, 3);
    playerCards.push(deck.pop());
    dealerCards.push(deck.pop());
    const player = rank(playerCards[1]);
    const dealer = rank(dealerCards[1]);
    addCard(playerBox, playerCards[1], 0, player >= dealer);
    addCard(dealerBox, dealerCards[1], 0.25, dealer > player);

    const versus = "War: your " + cardName(playerCards[1]) + " against the dealer's " + cardName(dealerCards[1]) + ". ";
    if (player >= dealer) {
        // Both bets back, and as much as the second bet.
        coins += bet * 3;
        statusText.textContent = versus + "You win the war, and " + bet + " coins!";
    } else {
        statusText.textContent = versus + "The dealer wins the war." + outOfCoins();
    }
    phase = "bet";
    save();
    showNumbers();
}

function surrender() {
    const back = Math.floor(bet / 2);
    coins += back;
    statusText.textContent = "You surrender, and get " + back + " coins back." + outOfCoins();
    phase = "bet";
    save();
    showNumbers();
}

function outOfCoins() {
    return coins === 0 ? " You are out of coins." : "";
}

function changeBet(change) {
    bet = Math.max(BET_STEP, Math.min(MAX_BET, Math.max(coins, BET_STEP), bet + change));
    save();
    showNumbers();
}

// --- Buttons -------------------------------------------------------------

dealButton.addEventListener("click", deal);
warButton.addEventListener("click", goToWar);
surrenderButton.addEventListener("click", surrender);
betMinus.addEventListener("click", function () { changeBet(-BET_STEP); });
betPlus.addEventListener("click", function () { changeBet(BET_STEP); });

// --- Start ---------------------------------------------------------------

load();
dealerBox.appendChild(cardBack());
playerBox.appendChild(cardBack());
showNumbers();
