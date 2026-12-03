"""The tutorial for blackjack. Build it with: python3 _scripts/make-tutorial.py blackjack"""

SPEC = {
    "slug": "blackjack", "number": "01", "title": "Blackjack",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "deck", "shuffle", "fisher-yates", "state", "render", "disabled buttons", "3d transform", "rotateY", "backface-visibility", "perspective", "animation-delay", "css variables"],
    "keep_finished": True,
    "intro": [
        "This tutorial makes Blackjack against the dealer. Bet with chips. Then hit or stand, double down, split pairs and take insurance.",
        "This game has no canvas. It uses page elements, with the same pattern as the <a href=\"/tutorials/web/checklist/\">Checklist</a>. There is one state, and one <code>render()</code> that draws the page from the state.",
    ],
    "steps": [
        ("The rules", """
            <ul>
                <li>Make a hand that is closer to 21 than the hand of the dealer, but not more than 21. More than 21 is <strong>bust</strong>, and you lose.</li>
                <li>2-10 count their number. J, Q and K count 10. An ace counts 11 or 1, the better of the two.</li>
                <li>You receive two cards. The dealer receives two cards, but one card is face down.</li>
                <li><strong>Hit</strong> gives you one more card. <strong>Stand</strong> ends your turn. Then the dealer turns the hidden card, and must draw until 17 or more.</li>
                <li><strong>Blackjack</strong> is 21 with the first two cards. It pays 3 to 2. A $10 bet wins $15.</li>
                <li><strong>Double down</strong>: double your bet, and receive exactly one more card.</li>
                <li><strong>Split</strong>: two cards of the same value become two hands, each with its own bet.</li>
                <li><strong>Insurance</strong>: when the dealer shows an ace, you can bet half of your bet that the dealer has blackjack. It pays 2 to 1.</li>
              </ul>
        """),
        ("Step 1: The page", """
            <p>Make <code>blackjack.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Blackjack&lt;/h1&gt;
            &lt;div class="felt"&gt;
              &lt;div class="hand"&gt;
                &lt;p class="label"&gt;Dealer &lt;span id="dealer-score"&gt;&lt;/span&gt;&lt;/p&gt;
                &lt;div id="dealer-cards" class="cards"&gt;&lt;/div&gt;
              &lt;/div&gt;
              &lt;div id="result" aria-live="polite"&gt;&lt;/div&gt;
              &lt;div class="hand"&gt;
                &lt;p class="label"&gt;You&lt;/p&gt;
                &lt;div id="player-hands"&gt;&lt;/div&gt;
              &lt;/div&gt;
            &lt;/div&gt;
            &lt;div id="bank"&gt;
              Balance: $&lt;span id="balance"&gt;1000&lt;/span&gt; &amp;middot; Bet: $&lt;span id="current-bet"&gt;0&lt;/span&gt;
            &lt;/div&gt;
            &lt;div id="chip-buttons"&gt;
              &lt;button type="button" id="placeBet10" class="chip chip-10"&gt;$10&lt;/button&gt;
              &lt;button type="button" id="placeBet50" class="chip chip-50"&gt;$50&lt;/button&gt;
              &lt;button type="button" id="placeBet100" class="chip chip-100"&gt;$100&lt;/button&gt;
              &lt;button type="button" id="clearBet" class="clear"&gt;Clear&lt;/button&gt;
            &lt;/div&gt;
            &lt;div id="controls"&gt;
              &lt;button type="button" id="startGame"&gt;Deal&lt;/button&gt;
              &lt;button type="button" id="hit"&gt;Hit&lt;/button&gt;
              &lt;button type="button" id="stand"&gt;Stand&lt;/button&gt;
            &lt;/div&gt;
            &lt;div id="extra-controls"&gt;
              &lt;button type="button" id="doubleDown"&gt;Double Down&lt;/button&gt;
              &lt;button type="button" id="split"&gt;Split&lt;/button&gt;
              &lt;button type="button" id="takeInsurance"&gt;Insurance&lt;/button&gt;
            &lt;/div&gt;</code></pre>
            <p>At the start, the card areas are empty. JavaScript fills them. All the items on the card table go in <code>&lt;div class="felt"&gt;</code>. The cards of the dealer are at the top, your cards are at the bottom, and the result is in the middle.</p>
            <p>The name is felt, which is the green cloth on a card table. The name is not table, because many sites use Bootstrap. The <code>.table</code> class of Bootstrap puts white boxes round the cards. Each chip has a class for its color.</p>
        """),
        ("Step 2: The CSS", """
            <p>This is the CSS for the table and the money:</p>
            <pre><code class="language-css">.felt {
                margin-top: 16px;
                padding: 12px 10px;
                color: #ffffff;
                background: radial-gradient(ellipse at 50% 40%, #2f8a5b, #1b5a3a 75%);
                border: 8px solid #6b4423;
                border-radius: 24px;
                box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.45), 0 3px 8px rgba(0, 0, 0, 0.3);
            }

            .label {
                margin: 0 0 8px;
                font-size: 14px;
                letter-spacing: 0.08em;
                text-transform: uppercase;
                color: rgba(255, 255, 255, 0.85);
            }

            #result {
                min-height: 3em;
                margin: 6px 0;
                font-size: 20px;
                font-weight: bold;
                color: #f6d77a;
                white-space: pre-line;
                text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
            }

            #bank {
                margin: 16px 0 6px;
                font-size: 18px;
            }

            button {
                padding: 12px 24px;
                margin: 5px;
                font-size: 17px;
                background-color: #000000;
                color: #ffffff;
                border: 5px solid #3d3b3b;
                border-radius: 5px;
                cursor: pointer;
            }

            button:disabled {
                opacity: 0.35;
                cursor: default;
            }

            .chip {
                width: 62px;
                height: 62px;
                padding: 0;
                border: 5px dashed rgba(255, 255, 255, 0.9);
                border-radius: 50%;
                font-size: 15px;
                font-weight: bold;
                box-shadow: 0 0 0 3px var(--chip), 0 3px 6px rgba(0, 0, 0, 0.35);
                background-color: var(--chip);
            }

            .chip-10 { --chip: #2f6fd6; }
            .chip-50 { --chip: #c8102e; }
            .chip-100 { --chip: #222222; }</code></pre>
            <p>The next steps are for the cards.</p>
            <ul>
                <li>The felt is a <code>radial-gradient</code>. It is lighter green in the middle and darker near the edges, as with a lamp above the table. The wooden rail is only a thick brown <code>border</code> with round corners. <code>box-shadow: inset</code> makes the felt darker along the inner side of the rail.</li>
                <li>A chip is a round button with a <strong>dashed</strong> white border. The border gives the stripes along the edge of a casino chip. Its color is a <strong>CSS variable</strong>. <code>.chip-10</code>, <code>.chip-50</code> and <code>.chip-100</code> set <code>--chip</code>. <code>var(--chip)</code> uses it for the background, and for the ring outside the stripes. One rule gives three colors.</li>
                <li>When you cannot use a button, it is <code>:disabled</code>, and it is pale.</li>
              </ul>
            <p>With <code>white-space: pre-line</code> on the result, a <code>\\n</code> in the text starts a new line. For this reason, the result can show one line for each hand.</p>
        """),
        ("Step 3: A playing card", """
            <p>A real card has its value and suit in two corners, and one corner is upside down. A large suit is in the middle. The card also has a back. This function makes the two sides, and puts them back to back in one element:</p>
            <pre><code class="language-javascript">function cardElement(card, faceDown) {
                const slot = document.createElement("div");
                slot.className = "slot";
                const element = document.createElement("div");
                element.className = "playing-card";
                if (card.suit === "♥" || card.suit === "♦") {
                    element.classList.add("red");
                }
                element.setAttribute("role", "img");

                const front = document.createElement("div");
                front.className = "face front";
                front.innerHTML =
                    '&lt;span class="corner top"&gt;' + card.value + "&lt;br&gt;" + card.suit + "&lt;/span&gt;" +
                    '&lt;span class="pip"&gt;' + card.suit + "&lt;/span&gt;" +
                    '&lt;span class="corner bottom"&gt;' + card.value + "&lt;br&gt;" + card.suit + "&lt;/span&gt;";
                const back = document.createElement("div");
                back.className = "face back";
                element.append(front, back);
                ...</code></pre>
            <p>The front is three <code>&lt;span&gt;</code> elements. They are the corner at the top, the large suit, and the corner at the bottom. <code>&lt;br&gt;</code> puts the suit below the value, as on a real card. This is the CSS for the card:</p>
            <pre><code class="language-css">.face {
                position: absolute;
                inset: 0;
                border-radius: 6px;
                backface-visibility: hidden;
                box-shadow: -1px 1px 4px rgba(0, 0, 0, 0.45);
            }

            .front {
                background-color: #ffffff;
                border: 1px solid #c9c9c9;
                color: #1a1a1a;
                font-family: Georgia, "DejaVu Serif", "Times New Roman", serif;
            }

            .playing-card.red .front {
                color: #c8102e;
            }

            .corner {
                position: absolute;
                font-size: 15px;
                font-weight: bold;
                line-height: 1;
                text-align: center;
            }

            .corner.top {
                top: 4px;
                left: 4px;
            }

            .corner.bottom {
                bottom: 4px;
                right: 4px;
                transform: rotate(180deg);
            }

            .pip {
                position: absolute;
                inset: 0;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 34px;
            }

            .back {
                transform: rotateY(180deg);
                background-color: #b3202a;
                background-image:
                  repeating-linear-gradient(45deg, rgba(255, 255, 255, 0.22) 0 1px, transparent 1px 6px),
                  repeating-linear-gradient(-45deg, rgba(255, 255, 255, 0.22) 0 1px, transparent 1px 6px);
                border: 4px solid #ffffff;
                outline: 1px solid #c9c9c9;
                box-sizing: border-box;
            }</code></pre>
            <ul>
                <li>The two faces have <code>position: absolute; inset: 0</code>, so one face is exactly on top of the other.</li>
                <li>The bottom corner is the same as the top corner, turned with <code>rotate(180deg)</code>. Then you can read it when the card is upside down.</li>
                <li>The back is red with a white edge. The diamond pattern is two <code>repeating-linear-gradient</code> elements of thin white lines, one on top of the other. One is at 45 degrees, and one is at -45 degrees. A picture is not necessary.</li>
                <li>The card has <code>role="img"</code> and an <code>aria-label</code>, for example "Q of hearts" or "face down card". For this reason, a screen reader reads the card, not the three spans.</li>
              </ul>
            <p>The cards in a hand overlap, as cards that you hold in a fan. The value is in the top left corner, so you can always see it:</p>
            <pre><code class="language-css">.slot + .slot {
                margin-left: -30px;
            }</code></pre>
            <p><code>+</code> selects a slot that comes immediately after a different slot. For this reason, each card but the first card moves 30 pixels to the left, on top of the card before it. The next step explains the slot.</p>
        """),
        ("Step 4: Turn a card", """
            <p>A face down card is a card with a half turn around its vertical line. For this reason, you see its back. To turn it over, turn it back. CSS can turn elements in 3D:</p>
            <pre><code class="language-css">.slot {
                flex: none;
                perspective: 600px;
            }

            .playing-card {
                position: relative;
                width: 64px;
                height: 92px;
                transform-style: preserve-3d;
            }

            .playing-card.down {
                transform: rotateY(180deg);
            }</code></pre>
            <ul>
                <li><code>rotateY(180deg)</code> turns the card a half turn around the Y axis, which is the line from top to bottom.</li>
                <li><code>transform-style: preserve-3d</code> keeps the two faces as two real sides in 3D, not as a flat picture.</li>
                <li><code>perspective: 600px</code> is the distance from your eye to the card. Without it, a card only becomes narrower when it turns. With it, the near edge becomes larger, as in real life.</li>
                <li><code>backface-visibility: hidden</code> on the two faces (in Step 3) hides a face when it points away from you. At the start, the back has a half turn. For this reason, you see the front when the card is face up, and the back when the card turns.</li>
              </ul>
            <p>This is the CSS for the animations:</p>
            <pre><code class="language-css">.slot.deal {
                animation: slide 0.3s ease-out both;
            }

            @keyframes slide {
                from { opacity: 0; transform: translateY(-40px); }
            }

            .playing-card.turn {
                animation: turn 0.45s ease-out both;
            }

            @keyframes turn {
                from { transform: rotateY(180deg); }
                to { transform: rotateY(0deg); }
            }</code></pre>
            <p>Why is the card in a <code>slot</code>? The first version put all the animations on the card. These were slide in, fade in, and turn. Then, in Firefox, the hidden card showed its front as a mirror image, not its back. <code>opacity</code> makes an element transparent, and also flat. A flat card has no back to hide.</p>
            <p>For this reason, the slot moves the card in and makes it visible, and the card in the slot only turns. Each element does one task. <code>both</code> at the end of the animations shows the first frame while the animation waits. For this reason, you cannot see a card before the deal, and a card shows its back before it turns.</p>
            <p><code>render()</code> draws all the page again after each change. For this reason, the code must find the new cards. Each card object records how it showed the last time, in <code>card.state</code>:</p>
            <pre><code class="language-javascript">    // How the card moves: a new card slides in (and turns over if it is face
                // up), and the dealer's hidden card turns over when it is shown. Cards
                // that were already on the table stay still.
                const isNew = card.state === undefined;
                if (isNew) {
                    slot.classList.add("deal");
                }
                if (!faceDown &amp;&amp; card.state !== "up") {
                    element.classList.add("turn");
                }
                // The hidden card turns over before the dealer draws more.
                slot.dataset.number = card.state === "down" &amp;&amp; !faceDown ? 0 : card.number;
                card.state = faceDown ? "down" : "up";
                return slot;
            }</code></pre>
            <p>A new card slides in. A card that is now face up, but was not face up before, turns over. This is a new card that you receive, or the hidden card of the dealer at the end of the round. Cards that were on the table before do not move. For this reason, they do not jump each time that you hit.</p>
        """),
        ("Step 5: One card at a time", """
            <p>If all four cards of a deal turn over at the same time, it looks like magic, not like a dealer. For this reason, the cards come in one at a time, in the sequence of the deal. To record that sequence, each card receives a number when the code takes it from the deck:</p>
            <pre><code class="language-javascript">// The next card from the deck. Every card gets a number in the order it is
            // dealt, so the cards can come in on the table in the same order.
            function draw() {
                const card = deck.pop();
                drawn++;
                card.number = drawn;
                return card;
            }</code></pre>
            <p>At all locations where the game takes a card, it uses <code>draw()</code>, not <code>deck.pop()</code>. A deal goes round the table as in a casino. The sequence is you, the dealer, you, the dealer:</p>
            <pre><code class="language-javascript">deck = newDeck();
            drawn = 0;
            // One card at a time, as at a real table: you, the dealer, you, the dealer.
            const first = draw();
            const hidden = draw();
            const second = draw();
            const up = draw();
            hands = [{ cards: [first, second], bet: bet }];
            dealer = [hidden, up];</code></pre>
            <p>After <code>render()</code> makes the cards, <code>staggerCards()</code> finds the cards that move, and sorts them by their numbers. It gives each card a delay, 0.35 seconds after the card before it. A card that slides in and turns over starts to turn at the end of the slide:</p>
            <pre><code class="language-javascript">// Give the cards that move a delay each, in the order they were dealt, so
            // they come in one at a time. Returns when the last one is done, in seconds.
            function staggerCards() {
                const moving = Array.from(document.querySelectorAll(".slot")).filter(function (slot) {
                    return slot.classList.contains("deal") || slot.querySelector(".turn");
                });
                moving.sort(function (a, b) {
                    return Number(a.dataset.number) - Number(b.dataset.number);
                });
                let done = 0;
                moving.forEach(function (slot, index) {
                    const start = index * DEAL_GAP;
                    const slides = slot.classList.contains("deal");
                    const turn = slot.querySelector(".turn");
                    slot.style.animationDelay = start + "s";
                    let end = start + (slides ? SLIDE_TIME : 0);
                    if (turn) {
                        turn.style.animationDelay = end + "s";
                        end += TURN_TIME;
                    }
                    done = Math.max(done, end);
                });
                return done;
            }</code></pre>
            <p>When the hidden card of the dealer turns over at the end, it receives number 0. For this reason, it turns first, before the cards that the dealer draws. This is the same as at a real table.</p>
            <p>The function returns when the last card stops. The result waits for it. For this reason, you do not read "Dealer has blackjack" before you see the card:</p>
            <pre><code class="language-javascript">// The cards come in one at a time, and the result waits for them.
            const done = staggerCards();
            if (message !== shownMessage) {
                resultText.textContent = message;
                shownMessage = message;
                reveal(resultText, done);
            }
            if (!playing &amp;&amp; dealer.length &gt; 0 &amp;&amp; done &gt; 0) {
                reveal(dealerScoreText, done);
            }

            // Restart the fade-in on an element, after "delay" seconds.
            function reveal(element, delay) {
                element.classList.remove("reveal");
                void element.offsetWidth;   // let the browser see the class is gone
                element.style.animationDelay = delay + "s";
                element.classList.add("reveal");
            }</code></pre>
            <p>When the code removes the class and adds it again, the fade-in starts again. Between these two steps, the code reads <code>offsetWidth</code>. This makes the browser see that the class is not there. <a href="/tutorials/web/pop-and-bump/">Pop and Bump</a> uses the same method for the bubble.</p>
        """),
        ("Step 6: The state", """
            <p>This is the state:</p>
            <pre><code class="language-javascript">let balance = START_BALANCE;
            let bet = 0;              // the bet being placed before Deal
            let playing = false;      // true while the player is playing a hand
            let deck = [];
            let dealer = [];          // the dealer's cards; dealer[0] is face down
            let hands = [];           // the player's hands: { cards, bet }
            let active = 0;           // which hand the player is playing
            let insurance = 0;
            let peeked = false;       // has the dealer looked for blackjack?
            let drawn = 0;            // cards dealt this round, to number them
            let shownMessage = "";    // the message on the page now
            let message = "Click the chips to place a bet.";</code></pre>
            <p>The cards of the player are a <strong>list of hands</strong>, but usually there is only one hand. For this reason, a split is easy. One hand becomes two hands, and the other code does not change. A card is an object, for example <code>{ suit: "♥", value: "Q" }</code>.</p>
        """),
        ("Step 7: Make and shuffle a deck", """
            <p>Two loops, one in the other, make all 52 cards. Then the code shuffles them with the <strong>Fisher-Yates shuffle</strong>. It goes from the last card to the first card. It swaps each card with a random card at the same position or before it:</p>
            <pre><code class="language-javascript">function newDeck() {
                const cards = [];
                for (const suit of SUITS) {
                    for (const value of VALUES) {
                        cards.push({ suit: suit, value: value });
                    }
                }
                for (let i = cards.length - 1; i &gt; 0; i--) {
                    const j = Math.floor(Math.random() * (i + 1));
                    [cards[i], cards[j]] = [cards[j], cards[i]];
                }
                return cards;
            }</code></pre>
            <p><code>[a, b] = [b, a]</code> swaps two values in one line. The shuffle is short, but it is easy to make an error. A usual error is to swap each card with a random card in the full deck. That looks random, but some sequences occur more frequently than others. With Fisher-Yates, all sequences have the same probability.</p>
            <p>The code deals cards with <code>draw()</code> from Step 5, which removes the last card from the list with <code>deck.pop()</code>.</p>
        """),
        ("Step 8: Count a hand", """
            <p>The ace is the difficult card. First, the code counts each ace as 11. Then, while the total is more than 21 and an ace counts as 11, the code subtracts 10. For this reason, that ace counts as 1:</p>
            <pre><code class="language-javascript">function score(cards) {
                let total = 0;
                let aces = 0;
                for (const card of cards) {
                    total += cardValue(card);
                    if (card.value === "A") {
                        aces++;
                    }
                }
                while (total &gt; 21 &amp;&amp; aces &gt; 0) {
                    total -= 10;
                    aces--;
                }
                return total;
            }</code></pre>
            <p>A, A, 9 gives 31, and then 21. A, K gives 21 immediately.</p>
        """),
        ("Step 9: Betting", """
            <p>Chips move money from the balance to the bet, and Clear moves it back. The money goes from the balance when you bet. For this reason, a win pays back the bet and the win. A push (a tie) pays back only the bet. These functions are for the bet:</p>
            <pre><code class="language-javascript">function addChip(chip) {
                if (playing || balance &lt; chip) {
                    return;
                }
                balance -= chip;
                bet += chip;
                message = "";
                render();
            }</code></pre>
        """),
        ("Step 10: The deal, and the peek of the dealer", """
            <p>This function deals the cards:</p>
            <pre><code class="language-javascript">deck = newDeck();
            // ...the four cards, as in Step 5...

            const upCard = dealer[1];
            if (isBlackjack(hand().cards)) {
                finishRound();
            } else if (cardValue(upCard) === 10) {
                peek();
            } else if (upCard.value === "A") {
                message = "The dealer shows an ace. Insurance?";
            }</code></pre>
            <p>In a casino, the dealer <strong>peeks</strong> at the hidden card when the visible card is a 10 or an ace. If the dealer has blackjack, the round ends immediately. Then the player does not bet more money with a double or a split. When the dealer shows an ace, the dealer waits until the player decides about insurance. For this reason, each action first uses <code>peek()</code>:</p>
            <pre><code class="language-javascript">function peek() {
                if (peeked) {
                    return false;
                }
                peeked = true;
                if (dealerHasBlackjack()) {
                    finishRound();
                    return true;
                }
                return false;
            }

            function hit() {
                if (peek()) {
                    render();
                    return;
                }
                hand().cards.push(draw());
                if (score(hand().cards) &gt;= 21) {
                    nextHand();
                }
                render();
            }</code></pre>
            <p><code>peeked</code> makes sure that the peek occurs only one time in each round.</p>
        """),
        ("Step 11: Double down and split", """
            <p>Double down must have one more bet, not two. Then you receive exactly one card, and the hand is complete:</p>
            <pre><code class="language-javascript">balance -= hand().bet;
            hand().bet *= 2;
            hand().cards.push(draw());
            nextHand();</code></pre>
            <p>Split changes one hand into two hands. Each hand has one of the cards and a new card:</p>
            <pre><code class="language-javascript">const [first, second] = hand().cards;
            balance -= hand().bet;
            hands = [
                { cards: [first, draw()], bet: hand().bet },
                { cards: [second, draw()], bet: hand().bet }
            ];</code></pre>
            <p>After each hand, <code>nextHand()</code> goes to the next hand. After the last hand, the dealer plays. If all the hands are bust, the dealer does not draw, because there is no hand to beat.</p>
        """),
        ("Step 12: Paying out", """
            <p><code>finishRound()</code> compares each hand with the dealer, and pays. The sequence of the tests is important. Bust loses also if the dealer is also bust. Blackjack against blackjack is a tie:</p>
            <pre><code class="language-javascript">if (playerScore &gt; 21) {
                result = "Bust";
            } else if (isBlackjack(h.cards) &amp;&amp; dealerHasBlackjack()) {
                result = "Push";
                payout = h.bet;
            } else if (isBlackjack(h.cards)) {
                result = "Blackjack!";
                payout = h.bet * 2.5;     // the bet back, plus 3 to 2
            } else if (dealerHasBlackjack()) {
                result = "Dealer has blackjack";
            } else if (dealerScore &gt; 21 || playerScore &gt; dealerScore) {
                result = "Win";
                payout = h.bet * 2;
            } else if (playerScore &lt; dealerScore) {
                result = "Lose";
            } else {
                result = "Push";
                payout = h.bet;
            }</code></pre>
            <p>21 after a split is not blackjack. <code>isBlackjack()</code> makes sure that there is only one hand.</p>
        """),
        ("Step 13: Buttons that are available only when you can use them", """
            <p>The code does not show "you can't do that" after a click. It turns off the buttons that you cannot use. <code>render()</code> calculates each button from the state:</p>
            <pre><code class="language-javascript">doubleButton.disabled = !twoCards || balance &lt; current.bet;
            splitButton.disabled = !twoCards || hands.length &gt; 1 ||
                cardValue(current.cards[0]) !== cardValue(current.cards[1]) ||
                balance &lt; current.bet;</code></pre>
            <p>This code runs after each change. For this reason, the buttons are never incorrect for a long time. The same method makes the hidden card simple. It is face down while <code>playing</code> is true. When the round ends, <code>render()</code> draws it face up, and it turns over, as in Step 4.</p>
        """),
    ],
    "test": [
        "Split: you have 8, 8. Play one hand to a win, and make the other hand bust.",
        "Insurance: the dealer shows an ace, with a hidden K. Take insurance. Make sure that it pays 2 to 1.",
        "No money: lose all your money. Make sure that the Deal button starts again with $1000.",
    ],
    "test_intro": """
            <p>With random cards, tests are slow. For this reason, in the console, you can replace <code>newDeck</code> with a deck that you select. <code>pop()</code> takes cards from the end. For this reason, the code deals the last card in the list first. This is the sequence:</p>
            <ol><li>Your first card.</li><li>The hidden card of the dealer.</li><li>Your second card.</li><li>The visible card of the dealer.</li><li>The other cards.</li></ol>
            <pre><code class="language-javascript">function c(value) { return { value: value, suit: "♠" }; }

            // You: A, K (blackjack). Dealer: 7 hidden, 9 showing.
            newDeck = function () { return [c("9"), c("K"), c("7"), c("A")]; };</code></pre>
            <p>Bet $10, and push Deal. Make sure that you win $15. Do tests with other decks:</p>
        """,
    "try": [
        "Shuffle 6 decks together, as many casinos do. Make a new deck only when there are few cards.",
        "Show a short hint, for example \"Basic strategy says: hit\", from a simple table.",
        "Keep the balance in <code>localStorage</code>, as the disc golf score card does.",
    ],
}
