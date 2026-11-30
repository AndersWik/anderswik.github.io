/*
 * Texas Hold'em: no-limit poker against computer players.
 *
 * Everyone gets two cards that only they see. Five cards are dealt face up
 * in the middle, for everyone to use: three (the flop), one (the turn) and
 * one (the river). There is a round of betting before the flop and after
 * each new card. The best five cards out of a player's two and the five in
 * the middle win.
 *
 * The computer players find out how good their cards are by playing the
 * rest of the hand many times with random cards, and counting how often
 * they win. Each one has its own style: some are careful, some are bold.
 *
 * The cards look the same as in Blackjack and Video Poker.
 */

// --- Settings ------------------------------------------------------------

const SUITS = ["♠", "♥", "♦", "♣"];
const VALUES = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"];
const SUIT_NAMES = { "♠": "spades", "♥": "hearts", "♦": "diamonds", "♣": "clubs" };
const START_CHIPS = 300;
const BLINDS = [[5, 10], [10, 20], [15, 30], [25, 50], [50, 100], [100, 200]];
const HANDS_PER_LEVEL = 10;     // the blinds go up every 10 hands
const SIMULATIONS = 300;        // hands the computer plays out to judge its cards
const BOT_DELAY = 900;          // ms before a computer player acts
const STREET_DELAY = 900;       // ms between new cards when nobody can bet
const SAVE_KEY = "texas-holdem";

const HAND_NAMES = ["High card", "Pair", "Two pair", "Three of a kind", "Straight", "Flush",
    "Full house", "Four of a kind", "Straight flush"];

// The computer players. "careful" makes them fold more, "bold" makes them
// raise and bluff more.
const BOTS = [
    { name: "Astrid", careful: 0.6, bold: 0.35 },
    { name: "Bo", careful: 0.3, bold: 0.7 },
    { name: "Saga", careful: 0.5, bold: 0.5 },
    { name: "Erik", careful: 0.75, bold: 0.2 },
    { name: "Liv", careful: 0.35, bold: 0.45 }
];

// Where the seats are round the table, in percent, for 2, 4 or 6 players,
// and where each seat's bet goes: [x, y, bet x, bet y]. You are always at
// the bottom, and the turn goes round clockwise.
const SEAT_PLACES = {
    2: [[50, 83, 50, 62], [50, 15, 50, 31]],
    4: [[50, 83, 50, 62], [11, 52, 11, 30], [50, 15, 50, 31], [89, 52, 89, 30]],
    6: [[50, 83, 50, 62], [13, 70, 13, 50], [15, 25, 15, 45], [50, 13, 50, 30], [85, 25, 85, 45], [87, 70, 87, 50]]
};

// --- Elements on the page ------------------------------------------------

function byId(id) {
    return document.getElementById(id);
}

const seatsBox = byId("seats");
const boardBox = byId("board");
const potText = byId("pot");
const statusText = byId("status");
const actionsBox = byId("actions");
const foldButton = byId("fold");
const callButton = byId("call");
const raiseButton = byId("raise");
const raiseMinus = byId("raise-minus");
const raisePlus = byId("raise-plus");
const allInButton = byId("all-in");
const nextButton = byId("next");
const opponentsSelect = byId("opponents");
const restartButton = byId("restart");

// --- State ---------------------------------------------------------------

let players = [];        // see newPlayer()
let dealer = 0;          // the seat with the dealer button
let handNumber = 0;
let deck = [];
let board = [];          // the cards in the middle
let street = "";         // "preflop", "flop", "turn", "river"
let current = 0;         // whose turn it is
let currentBet = 0;      // what everyone must have bet this round to stay in
let minRaise = 0;        // the smallest raise allowed: the last raise, or the big blind
let raiseTo = 0;         // what you have chosen to raise to
let handOver = true;     // between hands
let fresh = [];          // cards that were just dealt, to slide in
let timer = null;

function newPlayer(name, isHuman, style) {
    return {
        name: name, isHuman: isHuman, style: style, chips: START_CHIPS, out: false,
        cards: [], bet: 0, total: 0, folded: false, allIn: false, acted: false,
        raises: 0, said: "", show: false, best: null, won: 0
    };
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
    shuffle(list);
    return list;
}

function shuffle(list) {
    for (let i = list.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [list[i], list[j]] = [list[j], list[i]];
    }
}

// A card as a number: 2 is 2, a jack 11, an ace 14.
function rank(card) {
    return VALUES.indexOf(card.value) + 2;
}

// --- How good is a hand? -------------------------------------------------

// A score for five cards: a list of numbers. The first is the kind of hand
// (0 for high card up to 8 for a straight flush), and the rest decide
// between two hands of the same kind: the ranks that matter, in order.
// Two scores are compared number by number, like words in a dictionary.
function score5(cards) {
    const ranks = cards.map(rank).sort(function (a, b) { return b - a; });
    const flush = cards.every(function (card) { return card.suit === cards[0].suit; });

    // Groups of the same rank, biggest group first, then highest rank:
    // [[3, 9], [2, 4]] is a full house, nines over fours.
    const counts = {};
    ranks.forEach(function (r) {
        counts[r] = (counts[r] || 0) + 1;
    });
    const groups = Object.keys(counts).map(function (r) {
        return [counts[r], Number(r)];
    }).sort(function (a, b) {
        return b[0] - a[0] || b[1] - a[1];
    });
    const byGroup = groups.map(function (group) { return group[1]; });

    // A straight: five different ranks in a row. A 2 3 4 5 is the lowest,
    // with the ace counting as 1.
    let straight = 0;
    if (groups.length === 5) {
        if (ranks[0] - ranks[4] === 4) {
            straight = ranks[0];
        } else if (ranks.join() === "14,5,4,3,2") {
            straight = 5;
        }
    }

    if (straight && flush) {
        return [8, straight];
    }
    if (groups[0][0] === 4) {
        return [7].concat(byGroup);
    }
    if (groups[0][0] === 3 && groups[1][0] === 2) {
        return [6].concat(byGroup);
    }
    if (flush) {
        return [5].concat(ranks);
    }
    if (straight) {
        return [4, straight];
    }
    if (groups[0][0] === 3) {
        return [3].concat(byGroup);
    }
    if (groups[0][0] === 2 && groups[1][0] === 2) {
        return [2].concat(byGroup);
    }
    if (groups[0][0] === 2) {
        return [1].concat(byGroup);
    }
    return [0].concat(ranks);
}

// Positive if score a is better, negative if b is, 0 for a tie.
function compare(a, b) {
    for (let i = 0; i < Math.max(a.length, b.length); i++) {
        const diff = (a[i] || 0) - (b[i] || 0);
        if (diff !== 0) {
            return diff;
        }
    }
    return 0;
}

// The best five of seven cards: try every way of leaving two out (21 ways).
function bestScore(cards) {
    let best = null;
    for (let i = 0; i < cards.length; i++) {
        for (let j = i + 1; j < cards.length; j++) {
            const five = cards.filter(function (card, k) { return k !== i && k !== j; });
            const score = score5(five);
            if (best === null || compare(score, best) > 0) {
                best = score;
            }
        }
    }
    return best;
}

function handName(score) {
    if (score[0] === 8 && score[1] === 14) {
        return "Royal flush";
    }
    return HAND_NAMES[score[0]];
}

// --- The computer players ------------------------------------------------

// How often do these two cards win against "opponents" other players?
// Play the hand out many times: deal random cards for the rest of the
// middle and for the others, and count the wins. A tie counts as a part of
// a win.
function chanceToWin(cards, opponents) {
    const known = cards.concat(board);
    const rest = newDeck().filter(function (card) {
        return !known.some(function (k) { return k.suit === card.suit && k.value === card.value; });
    });
    let wins = 0;
    for (let n = 0; n < SIMULATIONS; n++) {
        shuffle(rest);
        let next = 0;
        const middle = board.slice();
        while (middle.length < 5) {
            middle.push(rest[next++]);
        }
        const mine = bestScore(cards.concat(middle));
        let beaten = false;
        let ties = 0;
        for (let o = 0; o < opponents && !beaten; o++) {
            const theirs = bestScore([rest[next++], rest[next++]].concat(middle));
            const result = compare(theirs, mine);
            if (result > 0) {
                beaten = true;
            } else if (result === 0) {
                ties++;
            }
        }
        if (!beaten) {
            wins += 1 / (ties + 1);
        }
    }
    return wins / SIMULATIONS;
}

// Decide what a computer player does: "fold", "check", "call", or a number
// to raise to.
function botChoice(player) {
    const opponents = players.filter(function (p) { return p !== player && inHand(p); }).length;
    const chance = chanceToWin(player.cards, opponents);
    const toCall = currentBet - player.bet;
    const pot = potTotal();
    // Pot odds: the part of the pot after calling that is the call. If the
    // chance to win is bigger than that, calling pays off in the long run.
    const odds = toCall / (pot + toCall);
    // 1 is an average hand against this many players, 2 is twice as good.
    const strength = chance * (opponents + 1);
    const style = player.style;

    const strong = strength > 1.4 + style.careful * 0.6;
    const bluff = Math.random() < style.bold * 0.1;
    if ((strong || bluff) && player.raises < 2) {
        const raise = Math.max(minRaise, roundToBlind(pot * (0.5 + style.bold * 0.6)));
        const to = Math.min(currentBet + raise, player.bet + player.chips);
        if (to > currentBet) {
            return to;
        }
    }
    if (toCall === 0) {
        return "check";
    }
    if (chance >= odds + style.careful * 0.08 || toCall <= bigBlind() / 2) {
        return "call";
    }
    return "fold";
}

function roundToBlind(amount) {
    return Math.max(bigBlind(), Math.round(amount / bigBlind()) * bigBlind());
}

// --- The table -----------------------------------------------------------

function inHand(player) {
    return !player.out && !player.folded;
}

function canAct(player) {
    return inHand(player) && !player.allIn;
}

function potTotal() {
    return players.reduce(function (sum, p) { return sum + p.total; }, 0);
}

function level() {
    // Hands 1 to 10 are level 0, 11 to 20 level 1, and so on. (Before the
    // first hand, handNumber is 0, which is level 0 too.)
    return Math.min(BLINDS.length - 1, Math.floor(Math.max(0, handNumber - 1) / HANDS_PER_LEVEL));
}

function bigBlind() {
    return BLINDS[level()][1];
}

// The next seat after "from" that is still in the game.
function nextSeat(from, test) {
    for (let step = 1; step <= players.length; step++) {
        const seat = (from + step) % players.length;
        if (test(players[seat])) {
            return seat;
        }
    }
    return from;
}

function alive(player) {
    return !player.out;
}

// Move chips from a player's stack to the bet in front of them.
function putIn(player, amount) {
    amount = Math.min(amount, player.chips);
    player.chips -= amount;
    player.bet += amount;
    player.total += amount;
    if (player.chips === 0) {
        player.allIn = true;
    }
}

// --- A hand --------------------------------------------------------------

function startHand() {
    clearTimeout(timer);
    players.forEach(function (p) {
        if (p.chips === 0) {
            p.out = true;
        }
    });
    if (gameIsOver()) {
        show();
        return;
    }
    handNumber++;
    deck = newDeck();
    board = [];
    fresh = [];
    players.forEach(function (p) {
        Object.assign(p, { cards: [], bet: 0, total: 0, folded: false, allIn: false, acted: false,
            raises: 0, said: "", show: false, best: null, won: 0 });
    });
    dealer = nextSeat(dealer, alive);

    // The blinds: the two players after the dealer. With only two players,
    // the dealer is the small blind.
    const [small, big] = BLINDS[level()];
    const headsUp = players.filter(alive).length === 2;
    const smallSeat = headsUp ? dealer : nextSeat(dealer, alive);
    const bigSeat = nextSeat(smallSeat, alive);
    putIn(players[smallSeat], small);
    putIn(players[bigSeat], big);
    players[smallSeat].said = "Small blind";
    players[bigSeat].said = "Big blind";

    players.forEach(function (p) {
        if (alive(p)) {
            p.cards = [deck.pop(), deck.pop()];
            fresh = fresh.concat(p.cards);
        }
    });
    street = "preflop";
    currentBet = big;
    minRaise = big;
    handOver = false;
    current = bigSeat;
    nextTurn();
}

// Go on to the next player who can act, or to the next card, or to the end.
function nextTurn() {
    const left = players.filter(inHand);
    if (left.length === 1) {
        winWithoutShowdown(left[0]);
        return;
    }
    const roundDone = players.every(function (p) {
        return !canAct(p) || (p.acted && p.bet === currentBet);
    });
    if (roundDone) {
        endRound();
        return;
    }
    current = nextSeat(current, function (p) {
        return canAct(p) && !(p.acted && p.bet === currentBet);
    });
    prompt();
}

// A round of betting is done: gather the bets, and deal the next cards.
function endRound() {
    players.forEach(function (p) {
        p.bet = 0;
        p.acted = false;
        p.raises = 0;
        if (!p.allIn && !p.folded) {
            p.said = "";
        }
    });
    currentBet = 0;
    minRaise = bigBlind();

    if (street === "river") {
        showdown();
        return;
    }
    const count = street === "preflop" ? 3 : 1;
    street = { preflop: "flop", flop: "turn", turn: "river" }[street];
    deck.pop();   // a card is "burned", put aside, before each new card, as in a casino
    for (let i = 0; i < count; i++) {
        const card = deck.pop();
        board.push(card);
        fresh.push(card);
    }

    // If at most one player can still bet, nobody can bet against anyone:
    // deal the rest of the cards, one at a time, and show the hands.
    if (players.filter(canAct).length <= 1) {
        show();
        timer = setTimeout(endRound, STREET_DELAY);
        return;
    }
    // After the flop, the first player after the dealer starts.
    current = dealer;
    nextTurn();
}

function prompt() {
    const player = players[current];
    if (!player.isHuman) {
        show();
        timer = setTimeout(function () {
            act(player, botChoice(player));
        }, BOT_DELAY);
        return;
    }
    // Start your raise at the smallest one allowed.
    raiseTo = Math.min(currentBet + minRaise, player.bet + player.chips);
    show();
}

// A player acts: "fold", "check", "call", or a number to raise to.
function act(player, choice) {
    const toCall = currentBet - player.bet;
    if (choice === "fold") {
        player.folded = true;
        player.said = "Fold";
    } else if (choice === "check" || (choice === "call" && toCall === 0)) {
        player.said = "Check";
    } else if (choice === "call") {
        putIn(player, toCall);
        player.said = player.allIn ? "All in" : "Call " + player.bet;
    } else {
        // A raise: put in enough to have bet "choice" in total this round.
        // The first bet of a round is called a bet, the next ones raises.
        const word = currentBet === 0 ? "Bet " : "Raise to ";
        const raise = choice - currentBet;
        putIn(player, choice - player.bet);
        // A full raise sets the smallest raise for the rest of the round.
        // (A short all-in raise doesn't.)
        if (raise >= minRaise) {
            minRaise = raise;
        }
        currentBet = Math.max(currentBet, player.bet);
        player.raises++;
        player.said = player.allIn ? "All in" : word + player.bet;
        // Everyone else must answer the raise.
        players.forEach(function (p) {
            if (p !== player) {
                p.acted = false;
            }
        });
    }
    player.acted = true;
    nextTurn();
}

function winWithoutShowdown(winner) {
    const pot = potTotal();
    winner.chips += pot;
    winner.won = pot;
    endHand((winner.isHuman ? "Everyone else folded. You win " : "Everyone else folded. " + winner.name + " wins ") + pot + ".");
}

// --- The showdown and the pots -------------------------------------------

// Share out the pot. A player who is all in can only win as much from each
// player as they put in themselves, so the pot is split in layers: the
// smallest amount anyone still in put in, from everyone, is the first pot,
// for everyone still in. What is left goes in the next layer, for the
// players who put in more, and so on. Each layer goes to the best hand
// among the players who are in it.
function sharePots(players) {
    const left = players.map(function (p) { return p.total; });
    const pots = [];
    for (;;) {
        const contenders = players.filter(function (p, i) { return inHand(p) && left[players.indexOf(p)] > 0; });
        if (contenders.length === 0) {
            break;
        }
        const layer = Math.min.apply(null, contenders.map(function (p) { return left[players.indexOf(p)]; }));
        let amount = 0;
        players.forEach(function (p, i) {
            const take = Math.min(left[i], layer);
            amount += take;
            left[i] -= take;
        });
        // The best hand in this layer wins it; a tie splits it.
        let best = null;
        let winners = [];
        contenders.forEach(function (p) {
            const result = best === null ? 1 : compare(p.best, best);
            if (result > 0) {
                best = p.best;
                winners = [p];
            } else if (result === 0) {
                winners.push(p);
            }
        });
        const share = Math.floor(amount / winners.length);
        winners.forEach(function (p) {
            p.chips += share;
            p.won += share;
        });
        // Chips that can't be split evenly go to the first winner.
        winners[0].chips += amount - share * winners.length;
        winners[0].won += amount - share * winners.length;
        pots.push({ amount: amount, winners: winners });
    }
    return pots;
}

function showdown() {
    players.forEach(function (p) {
        if (inHand(p)) {
            p.show = true;
            p.best = bestScore(p.cards.concat(board));
        }
    });
    const pots = sharePots(players);
    const texts = pots.map(function (pot, i) {
        const names = pot.winners.map(function (p) { return p.isHuman ? "You" : p.name; });
        const what = (pots.length > 1 ? (i === 0 ? "the main pot" : "a side pot") + " of " : "") + pot.amount;
        return names.join(" and ") + (names.length > 1 ? " split " : (names[0] === "You" ? " win " : " wins ")) +
            what + " with " + handName(pot.winners[0].best).toLowerCase();
    });
    endHand(texts.join(". ") + ".");
}

function endHand(text) {
    handOver = true;
    statusText.textContent = text;
    players.forEach(function (p) {
        p.bet = 0;
    });
    save();
    show(text);
}

function gameIsOver() {
    const you = players[0];
    return you.out || players.filter(alive).length === 1;
}

// --- Drawing -------------------------------------------------------------

// A card with a front and a back, as in Video Poker.
function cardElement(card, down) {
    const element = document.createElement("div");
    element.className = "playing-card";
    element.setAttribute("role", "img");
    if (down) {
        element.classList.add("down");
        element.setAttribute("aria-label", "A card, face down");
    } else {
        if (card.suit === "♥" || card.suit === "♦") {
            element.classList.add("red");
        }
        element.setAttribute("aria-label", card.value + " of " + SUIT_NAMES[card.suit]);
    }
    const front = document.createElement("div");
    front.className = "face front";
    if (!down) {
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

// A card in a slot. A card that was just dealt slides in, and turns over
// if it is face up.
function cardSlot(card, down) {
    const slot = document.createElement("div");
    slot.className = "slot";
    const element = cardElement(card, down);
    if (fresh.includes(card)) {
        slot.classList.add("new");
        const delay = fresh.indexOf(card) * 0.08 + "s";
        slot.style.animationDelay = delay;
        element.style.animationDelay = down ? "0s" : delay;
        if (down) {
            element.style.animationName = "none";
        }
    }
    slot.appendChild(element);
    return slot;
}

function showSeats() {
    seatsBox.innerHTML = "";
    const places = SEAT_PLACES[players.length];
    players.forEach(function (p, i) {
        const [x, y, betX, betY] = places[i];
        const seat = document.createElement("div");
        seat.className = "seat";
        seat.style.left = x + "%";
        seat.style.top = y + "%";
        seat.classList.toggle("you", p.isHuman);
        seat.classList.toggle("folded", p.folded || p.out);
        seat.classList.toggle("turn", !handOver && i === current);
        seat.classList.toggle("winner", handOver && p.won > 0);

        const hand = document.createElement("div");
        hand.className = "hand";
        if (!p.folded && !p.out) {
            p.cards.forEach(function (card) {
                hand.appendChild(cardSlot(card, !p.isHuman && !p.show));
            });
        }
        const plate = document.createElement("div");
        plate.className = "plate";
        plate.innerHTML = '<div class="name"></div><div class="chips"></div><div class="said"></div>';
        plate.querySelector(".said").textContent = p.out ? "" : p.said;
        plate.querySelector(".name").textContent = p.isHuman ? "You" : p.name;
        plate.querySelector(".chips").textContent = p.out ? "out" : p.chips;
        if (p.show && p.best) {
            const name = document.createElement("div");
            name.className = "hand-name";
            name.textContent = handName(p.best);
            plate.appendChild(name);
        }
        if (i === dealer && !p.out) {
            const button = document.createElement("div");
            button.className = "dealer";
            button.textContent = "D";
            plate.appendChild(button);
        }
        seat.append(hand, plate);
        seatsBox.appendChild(seat);

        // The chips bet this round, between the seat and the middle.
        const bet = document.createElement("div");
        bet.className = "bet";
        bet.textContent = p.bet > 0 ? p.bet : "";
        bet.style.left = betX + "%";
        bet.style.top = betY + "%";
        seatsBox.appendChild(bet);
    });
}

function showBoard() {
    boardBox.innerHTML = "";
    for (let i = 0; i < 5; i++) {
        if (board[i]) {
            boardBox.appendChild(cardSlot(board[i], false));
        } else {
            const place = document.createElement("div");
            place.className = "place";
            boardBox.appendChild(place);
        }
    }
    const [small, big] = BLINDS[level()];
    potText.textContent = potTotal() + (handNumber > 0 ? "  ·  hand " + handNumber + ", blinds " + small + "/" + big : "");
}

function showButtons() {
    const you = players[0];
    const yourTurn = !handOver && current === 0 && canAct(you);
    actionsBox.hidden = !yourTurn;
    nextButton.hidden = !handOver;
    if (handOver) {
        nextButton.textContent = gameIsOver() && handNumber > 0 ? "Start over" : "Deal";
    }
    if (!yourTurn) {
        return;
    }
    const toCall = currentBet - you.bet;
    const most = you.bet + you.chips;           // the most you can raise to: all in
    const least = currentBet + minRaise;        // the least you may raise to
    foldButton.disabled = toCall === 0;         // no need to fold when you can check
    callButton.textContent = toCall === 0 ? "Check" : toCall >= you.chips ? "Call all in" : "Call " + toCall;
    raiseButton.textContent = (currentBet === 0 ? "Bet " : "Raise to ") + raiseTo;
    raiseButton.disabled = most < least;        // not enough for a full raise: only all in
    raiseMinus.disabled = raiseButton.disabled || raiseTo <= least;
    raisePlus.disabled = raiseButton.disabled || raiseTo >= most;
    allInButton.textContent = "All in (" + you.chips + ")";
    allInButton.disabled = most <= currentBet && toCall >= you.chips;
}

function show(text) {
    showSeats();
    showBoard();
    showButtons();
    fresh = [];
    if (text) {
        statusText.textContent = text;
    } else if (handOver) {
        statusText.textContent = gameIsOver() && handNumber > 0 ?
            (players[0].out ? "You are out of chips. Game over!" : "You have all the chips. You win the game! 🎉") :
            "Press Deal to start a hand.";
    } else if (current === 0 && canAct(players[0])) {
        const toCall = currentBet - players[0].bet;
        statusText.textContent = "Your turn" + (toCall > 0 ? ": " + toCall + " to call." : ".");
    } else if (canAct(players[current])) {
        statusText.textContent = players[current].name + " is thinking...";
    }
}

// --- Saving --------------------------------------------------------------

// The chips are saved between hands.
function save() {
    try {
        localStorage.setItem(SAVE_KEY, JSON.stringify({
            chips: players.map(function (p) { return p.chips; }), dealer: dealer, hand: handNumber
        }));
    } catch (error) {
        // Not saved, but the game still works.
    }
}

function load() {
    try {
        const saved = JSON.parse(localStorage.getItem(SAVE_KEY));
        if (saved && saved.chips.length === players.length) {
            players.forEach(function (p, i) {
                p.chips = saved.chips[i];
                p.out = p.chips === 0;
            });
            dealer = saved.dealer;
            handNumber = saved.hand;
            if (gameIsOver()) {
                newGame(false);
            }
        }
    } catch (error) {
        // Nothing saved: a new game.
    }
}

// --- Buttons -------------------------------------------------------------

function newGame(clear) {
    clearTimeout(timer);
    const opponents = Number(opponentsSelect.value);
    players = [newPlayer("You", true, null)];
    for (let i = 0; i < opponents; i++) {
        players.push(newPlayer(BOTS[i].name, false, BOTS[i]));
    }
    dealer = Math.floor(Math.random() * players.length);
    handNumber = 0;
    board = [];
    handOver = true;
    if (clear) {
        try {
            localStorage.removeItem(SAVE_KEY);
        } catch (error) {
            // Nothing to clear.
        }
    }
    show();
}

function changeRaise(change) {
    const you = players[0];
    raiseTo = Math.max(currentBet + minRaise, Math.min(you.bet + you.chips, raiseTo + change));
    showButtons();
}

foldButton.addEventListener("click", function () { act(players[0], "fold"); });
callButton.addEventListener("click", function () { act(players[0], "call"); });
raiseButton.addEventListener("click", function () { act(players[0], raiseTo); });
allInButton.addEventListener("click", function () {
    const you = players[0];
    const most = you.bet + you.chips;
    act(you, most > currentBet ? most : "call");
});
raiseMinus.addEventListener("click", function () { changeRaise(-bigBlind()); });
raisePlus.addEventListener("click", function () { changeRaise(bigBlind()); });
nextButton.addEventListener("click", function () {
    if (gameIsOver() && handNumber > 0) {
        newGame(true);
    }
    startHand();
});
restartButton.addEventListener("click", function () { newGame(true); });
opponentsSelect.addEventListener("change", function () { newGame(true); });

// --- Start ---------------------------------------------------------------

newGame(false);
load();
show();
