/*
 * Baccarat: bet on the Player's hand, the Banker's hand or a tie. The
 * cards are dealt by fixed rules, so there is nothing to decide but the bet.
 *
 *   - Aces count 1, 2 to 9 what they say, 10s and picture cards 0.
 *   - Only the last digit of the total counts: 7 + 6 = 13 is 3.
 *   - The hand closest to 9 wins.
 *
 * The cards look the same as in Blackjack and Video Poker.
 */

// --- Settings ------------------------------------------------------------

const SUITS = ["♠", "♥", "♦", "♣"];
const VALUES = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];
const SUIT_NAMES = { "♠": "spades", "♥": "hearts", "♦": "diamonds", "♣": "clubs" };
const START_COINS = 100;
const BET_STEP = 10;
const MAX_BET = 100;
const SAVE_KEY = "baccarat";
const CARD_TIME = 0.4;   // seconds between two cards being dealt

// What each bet pays, for every coin you bet.
const PAYS = { player: 1, banker: 0.95, tie: 8 };

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const playerBox = byId("player");
const bankerBox = byId("banker");
const playerTotal = byId("player-total");
const bankerTotal = byId("banker-total");
const spotButtons = document.querySelectorAll(".spot");
const statusText = byId("status");
const betText = byId("bet");
const betMinus = byId("bet-minus");
const betPlus = byId("bet-plus");
const coinsText = byId("coins");
const dealButton = byId("deal");

// --- State ---------------------------------------------------------------

let coins = START_COINS;
let bet = 10;
let choice = null;     // "player", "banker" or "tie"
let dealing = false;   // true while the cards are being dealt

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

// What a card counts in baccarat: A is 1, 10 and picture cards are 0.
function points(card) {
    if (card.value === "A") {
        return 1;
    }
    const n = Number(card.value);
    return n >= 2 && n <= 9 ? n : 0;
}

// The total of a hand: only the last digit counts.
function total(cards) {
    let sum = 0;
    cards.forEach(function (card) {
        sum += points(card);
    });
    return sum % 10;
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

// Put a card on the table after "delay" seconds: it slides in and turns over.
function addCard(box, card, delay) {
    const slot = document.createElement("div");
    slot.className = "slot new";
    const element = cardElement(card);
    slot.style.animationDelay = delay + "s";
    element.style.animationDelay = delay + "s";
    slot.appendChild(element);
    box.appendChild(slot);
}

// --- The third card ------------------------------------------------------

// Does the banker take a third card? It depends on the banker's total and
// on the player's third card. These are the fixed rules of the game.
function bankerDraws(bankerTotal, playerThird) {
    if (playerThird === null) {
        return bankerTotal <= 5;   // the player stood: the same rule as the player's
    }
    const third = points(playerThird);
    if (bankerTotal <= 2) {
        return true;
    }
    if (bankerTotal === 3) {
        return third !== 8;
    }
    if (bankerTotal === 4) {
        return third >= 2 && third <= 7;
    }
    if (bankerTotal === 5) {
        return third >= 4 && third <= 7;
    }
    if (bankerTotal === 6) {
        return third === 6 || third === 7;
    }
    return false;   // 7: the banker stands
}

// Deal a whole round. Returns both hands, and the cards in the order they
// were dealt, so they can be shown one after the other.
function playRound(deck) {
    const player = [deck.pop()];
    const banker = [deck.pop()];
    player.push(deck.pop());
    banker.push(deck.pop());
    const order = [["player", player[0]], ["banker", banker[0]], ["player", player[1]], ["banker", banker[1]]];

    // A "natural": 8 or 9 with the first two cards. Nobody takes more.
    if (total(player) >= 8 || total(banker) >= 8) {
        return { player: player, banker: banker, order: order };
    }
    let playerThird = null;
    if (total(player) <= 5) {
        playerThird = deck.pop();
        player.push(playerThird);
        order.push(["player", playerThird]);
    }
    if (bankerDraws(total(banker), playerThird)) {
        const card = deck.pop();
        banker.push(card);
        order.push(["banker", card]);
    }
    return { player: player, banker: banker, order: order };
}

// --- Drawing -------------------------------------------------------------

function showNumbers() {
    betText.textContent = bet;
    coinsText.textContent = coins;
    betMinus.disabled = dealing || bet <= BET_STEP;
    betPlus.disabled = dealing || bet >= Math.min(MAX_BET, Math.max(coins, BET_STEP));
    dealButton.disabled = dealing;
    dealButton.textContent = coins === 0 ? "Start over" : "Deal";
    spotButtons.forEach(function (button) {
        button.disabled = dealing;
    });
    showChip();
}

// The chip, with the bet on it, in the box you chose.
function showChip() {
    spotButtons.forEach(function (button) {
        const chip = button.querySelector(".chip");
        if (button.dataset.bet === choice && !chip) {
            const newChip = document.createElement("span");
            newChip.className = "chip";
            button.appendChild(newChip);
        } else if (button.dataset.bet !== choice && chip) {
            chip.remove();
        }
        if (button.dataset.bet === choice) {
            button.querySelector(".chip").textContent = bet;
        }
    });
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
    if (choice === null) {
        statusText.textContent = "Click Player, Banker or Tie first, to put your chip there.";
        return;
    }
    bet = Math.min(bet, coins);
    coins -= bet;
    dealing = true;
    spotButtons.forEach(function (button) {
        button.classList.remove("winner");
    });
    playerBox.innerHTML = "";
    bankerBox.innerHTML = "";
    playerTotal.textContent = "";
    bankerTotal.textContent = "";
    statusText.textContent = "Dealing...";
    showNumbers();

    const round = playRound(newDeck());
    round.order.forEach(function (step, i) {
        addCard(step[0] === "player" ? playerBox : bankerBox, step[1], i * CARD_TIME);
    });
    // When the last card has turned over, show who won.
    const wait = (round.order.length * CARD_TIME + 0.5) * 1000;
    setTimeout(function () {
        finish(round);
    }, wait);
}

function finish(round) {
    const player = total(round.player);
    const banker = total(round.banker);
    playerTotal.textContent = player;
    bankerTotal.textContent = banker;

    let winner = "tie";
    if (player > banker) {
        winner = "player";
    } else if (banker > player) {
        winner = "banker";
    }
    document.querySelector('.spot[data-bet="' + winner + '"]').classList.add("winner");

    let text = winner === "tie" ? "A tie, " + player + " to " + banker + ". " :
        (winner === "player" ? "Player" : "Banker") + " wins, " + Math.max(player, banker) + " to " + Math.min(player, banker) + ". ";
    if (choice === winner) {
        const win = Math.floor(bet * PAYS[winner]);
        coins += bet + win;   // the bet back, and the win
        text += "You win " + win + " coins!";
    } else if (winner === "tie") {
        coins += bet;         // a tie gives a Player or Banker bet back
        text += "You get your bet back.";
    } else {
        text += "You lose." + (coins === 0 ? " You are out of coins." : "");
    }
    statusText.textContent = text;
    dealing = false;
    save();
    showNumbers();
}

function choose(newChoice) {
    if (dealing) {
        return;
    }
    choice = newChoice;
    showChip();
    statusText.textContent = "Your bet: " + newChoice + ". Press Deal!";
}

function changeBet(change) {
    bet = Math.max(BET_STEP, Math.min(MAX_BET, Math.max(coins, BET_STEP), bet + change));
    save();
    showNumbers();
}

// --- Buttons -------------------------------------------------------------

spotButtons.forEach(function (button) {
    button.addEventListener("click", function () {
        choose(button.dataset.bet);
    });
});
dealButton.addEventListener("click", deal);
betMinus.addEventListener("click", function () { changeBet(-BET_STEP); });
betPlus.addEventListener("click", function () { changeBet(BET_STEP); });

// --- Start ---------------------------------------------------------------

load();
[playerBox, bankerBox].forEach(function (box) {
    box.append(cardBack(), cardBack());
});
showNumbers();
