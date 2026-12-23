"""The tutorial for hi-lo-counter. Build it with: python3 _scripts/make-tutorial.py hi-lo-counter"""

SPEC = {
    "slug": "hi-lo-counter", "number": "04", "title": "Hi-Lo Counter",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "card counting", "hi-lo", "blackjack", "setTimeout", "form", "submit", "preventDefault", "input number", "splice", "reduce", "em", "hidden"],
    "keep_finished": True,
    "intro": [
        "Practice to count cards, as blackjack players do. The game shows one card at a time, and you keep a count in your head. When the cards stop, you give the count. Each round has 5 to 10 cards. After each guess, you see each card with its value.",
        "For this reason, you can find your error. At the end, you see the number of correct guesses.",
        "The cards are the same as in <a href=\"/tutorials/web/blackjack/\">Blackjack</a>, with the same front, back and animation. The new parts are:",
        "<ul><li>Cards that a timer shows one at a time.</li><li>A number input with large + and - buttons.</li><li>The sum of the results.</li></ul>",
    ],
    "steps": [
        ("The Hi-Lo count", """
            <p>Low cards are good for the dealer, and high cards are good for the player. For this reason, a card counter adds 1 for each low card that the dealer played, and subtracts 1 for each high card:</p>
            <table class="table table-sm w-auto">
                <tr><th>Cards</th><th>Count</th></tr>
                <tr><td>2, 3, 4, 5, 6</td><td>+1</td></tr>
                <tr><td>7, 8, 9</td><td>0</td></tr>
                <tr><td>10, J, Q, K, A</td><td>-1</td></tr>
              </table>
            <p>A full deck has 20 low cards and 20 high cards, so its sum is 0. When the count is high, more high cards are in the deck, and the player has a better chance.</p>
            <p>The game has two modes. In <strong>easy</strong> mode, each round starts at 0, with a new deck. In <strong>hard</strong> mode, the count continues from round to round, as at a real table. Then you give the total until now.</p>
        """),
        ("Step 1: The page", """
            <p>This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Hi-Lo Counter&lt;/h1&gt;

            &lt;form id="setup" class="setup"&gt;
              &lt;label&gt;Mode
                &lt;select id="mode"&gt;
                  &lt;option value="easy" selected&gt;Easy: a new count every round&lt;/option&gt;
                  &lt;option value="hard"&gt;Hard: a running count&lt;/option&gt;
                &lt;/select&gt;
              &lt;/label&gt;
              &lt;label&gt;Rounds
                &lt;select id="rounds"&gt;
                  &lt;option value="5" selected&gt;5&lt;/option&gt;
                  &lt;option value="8"&gt;8&lt;/option&gt;
                  &lt;option value="10"&gt;10&lt;/option&gt;
                &lt;/select&gt;
              &lt;/label&gt;
              &lt;label&gt;Speed
                &lt;select id="speed"&gt;
                  &lt;option value="0.5"&gt;0.5 seconds a card&lt;/option&gt;
                  &lt;option value="1"&gt;1 second a card&lt;/option&gt;
                  &lt;option value="2" selected&gt;2 seconds a card&lt;/option&gt;
                  &lt;option value="5"&gt;5 seconds a card&lt;/option&gt;
                &lt;/select&gt;
              &lt;/label&gt;
              &lt;button type="submit"&gt;Start&lt;/button&gt;
            &lt;/form&gt;

            &lt;div id="play" class="felt" hidden&gt;
              &lt;p id="round" class="label"&gt;&lt;/p&gt;
              &lt;div id="deal" class="deal"&gt;&lt;/div&gt;
              &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;

              &lt;form id="guess-form" class="guess" hidden&gt;
                &lt;p&gt;What is the count?&lt;/p&gt;
                &lt;div class="stepper"&gt;
                  &lt;button type="button" id="minus" aria-label="One less"&gt;−&lt;/button&gt;
                  &lt;input type="number" id="guess" value="0" step="1" aria-label="Your count"&gt;
                  &lt;button type="button" id="plus" aria-label="One more"&gt;+&lt;/button&gt;
                &lt;/div&gt;
                &lt;button type="submit" class="check"&gt;Check&lt;/button&gt;
              &lt;/form&gt;

              &lt;div id="review" class="review" hidden&gt;
                &lt;p id="verdict" class="verdict"&gt;&lt;/p&gt;
                &lt;div id="review-cards" class="review-cards"&gt;&lt;/div&gt;
                &lt;p id="review-count"&gt;&lt;/p&gt;
                &lt;button type="button" id="next"&gt;Next round&lt;/button&gt;
              &lt;/div&gt;
            &lt;/div&gt;

            &lt;div id="end" class="end" hidden&gt;
              &lt;p id="score" class="score"&gt;&lt;/p&gt;
              &lt;ul id="stats" class="stats"&gt;&lt;/ul&gt;
              &lt;table id="rounds-table" class="rounds-table"&gt;&lt;/table&gt;
              &lt;button type="button" id="again"&gt;Play again&lt;/button&gt;
            &lt;/div&gt;</code></pre>
            <p>The page has four parts, and it shows only one or two at a time. The parts are the settings, the table with the cards, the guess and the review on the table, and the end. The other parts have <code>hidden</code>. The settings and the guess are each a <code>&lt;form&gt;</code>. For this reason, Enter works as a click on the button does. This is the CSS:</p>
            <pre><code class="language-css">[hidden] {
                display: none !important;
            }</code></pre>
            <p>A box with <code>display: flex</code> or <code>display: grid</code> in the CSS shows also when it has <code>hidden</code>. The CSS is stronger than the rule of the browser. This one rule makes <code>hidden</code> work at all locations.</p>
        """),
        ("Step 2: The value of a card", """
            <p>These functions give the value of a card, and write a count:</p>
            <pre><code class="language-javascript">// The Hi-Lo value of a card: low cards +1, middle cards 0, high cards -1.
            function hiLo(card) {
                if (["2", "3", "4", "5", "6"].includes(card.value)) {
                    return 1;
                }
                if (["7", "8", "9"].includes(card.value)) {
                    return 0;
                }
                return -1;
            }

            // A count with its sign, like +2, 0 and −1.
            function signed(n) {
                if (n &gt; 0) {
                    return "+" + n;
                }
                return n &lt; 0 ? "−" + Math.abs(n) : "0";
            }</code></pre>
            <p><code>includes</code> asks if the value of the card is in the list. The game shows a count with its sign, for example +2 or −1, because counters say it in this way. <code>Math.abs</code> removes the minus sign. Then the code adds a real minus sign (−), which is a little longer than the hyphen on the keyboard.</p>
        """),
        ("Step 3: A shuffled deck", """
            <p>This function makes a deck:</p>
            <pre><code class="language-javascript">// A shuffled deck, made of "decks" full decks (the Fisher-Yates shuffle).
            function newDeck(decks) {
                const list = [];
                for (let d = 0; d &lt; decks; d++) {
                    for (const suit of SUITS) {
                        for (const value of VALUES) {
                            list.push({ suit: suit, value: value });
                        }
                    }
                }
                for (let i = list.length - 1; i &gt; 0; i--) {
                    const j = Math.floor(Math.random() * (i + 1));
                    [list[i], list[j]] = [list[j], list[i]];
                }
                return list;
            }</code></pre>
            <p>This is the deck and the Fisher-Yates shuffle from Blackjack, with one change. It can make more than one deck. Easy mode uses a new deck of 52 cards in each round. Hard mode uses two decks, 104 cards, from the start of the game, and never shuffles them again. 10 rounds of a maximum of 10 cards use 100 cards. For this reason, there are always cards in the deck.</p>
        """),
        ("Step 4: A round", """
            <p>This function starts a round:</p>
            <pre><code class="language-javascript">function nextRound() {
                round++;
                if (mode === "easy") {
                    deck = newDeck(1);
                    count = 0;
                }
                countBefore = count;
                const amount = MIN_CARDS + Math.floor(Math.random() * (MAX_CARDS - MIN_CARDS + 1));
                cards = deck.splice(0, amount);
                cards.forEach(function (card) {
                    count += hiLo(card);
                });

                roundText.textContent = "Round " + round + " of " + rounds;
                if (mode === "hard" &amp;&amp; round &gt; 1) {
                    statusText.textContent = "Keep counting from where you were.";
                } else {
                    statusText.textContent = "Count the cards.";
                }
                guessForm.hidden = true;
                reviewBox.hidden = true;
                dealBox.hidden = false;
                dealBox.innerHTML = "";
                showCard(0);
            }</code></pre>
            <p>The number of cards is random. <code>Math.random()</code> times 6, rounded down, is 0 to 5, so <code>amount</code> is 5 to 10. <code>splice(0, amount)</code> removes the cards from the top of the deck. For this reason, in hard mode, the next round uses the other cards. The code calculates the correct count immediately, before it shows a card. <code>countBefore</code> keeps the count at the start of the round, for the review.</p>
        """),
        ("Step 5: One card at a time", """
            <p>This function shows the cards:</p>
            <pre><code class="language-javascript">// Show card number "index", and the next one after "speed" seconds. Each
            // card takes the place of the one before, so you can't count them again.
            function showCard(index) {
                if (index === cards.length) {
                    dealBox.innerHTML = "";
                    askForCount();
                    return;
                }
                const slot = cardElement(cards[index], "big");
                // The card comes in and turns over in under half of its time.
                const animation = Math.min(0.45, speed * 0.4);
                slot.style.animationDuration = animation * 0.4 + "s";
                slot.firstChild.style.animationDuration = animation * 0.6 + "s";
                slot.firstChild.style.animationDelay = animation * 0.4 + "s";
                dealBox.innerHTML = "";
                dealBox.appendChild(slot);
                dealTimer = setTimeout(function () {
                    showCard(index + 1);
                }, speed * 1000);
            }</code></pre>
            <p><code>showCard</code> shows one card. Then it asks <code>setTimeout</code> to run it again with the next number after <code>speed</code> seconds. When the number is at the end of the list, there are no more cards, and you must guess. Each new card replaces the card before it. For this reason, you cannot go back and count the cards again.</p>
            <p>The card comes in and turns over, as in Blackjack. At 0.5 seconds for each card, the animation of Blackjack is too slow. For this reason, the code sets the times for each card. The animation is never more than 40% of the time that the card shows.</p>
            <p>The card is large in the deal, and small in the review. All its parts are in <code>em</code>, which is "times the font size". For this reason, the font size sets the size of the full card:</p>
            <pre><code class="language-css">.slot.big {
                font-size: 24px;
            }

            .slot.small {
                font-size: 11px;
            }

            .playing-card {
                position: relative;
                width: 4.6em;
                height: 6.6em;
                transform-style: preserve-3d;
            }</code></pre>
        """),
        ("Step 6: The guess", """
            <p>These functions change the guess:</p>
            <pre><code class="language-javascript">function askForCount() {
                statusText.textContent = "";
                dealBox.hidden = true;
                // In hard mode the answer is the running count, so start from the count
                // before this round. The review of the last round showed it.
                guessInput.value = countBefore;
                guessForm.hidden = false;
                guessInput.focus();
            }

            function changeGuess(step) {
                guessInput.value = (Number(guessInput.value) || 0) + step;
            }</code></pre>
            <p>The number is an <code>&lt;input type="number"&gt;</code>, so you can type it. But on a phone, the large − and + buttons are much faster.</p>
            <p> <code>Number(guessInput.value) || 0</code> changes the text in the box into a number. If the box is empty, it gives 0. In hard mode, the box starts at the count before the round. Then you only change it up or down for the new cards. This function examines the guess:</p>
            <pre><code class="language-javascript">function checkGuess(event) {
                event.preventDefault();
                const guess = Math.round(Number(guessInput.value) || 0);
                const right = guess === count;
                ...</code></pre>
            <p>When you push Enter or click its submit button, the browser sends the form. Usually, the browser then loads a new page. <code>event.preventDefault()</code> stops that, so the code can examine the guess. <code>Math.round</code> makes sure that a guess such as 2.5 is an integer.</p>
            <p>This code connects the forms:</p>
            <pre><code class="language-javascript">setupForm.addEventListener("submit", startGame);
            guessForm.addEventListener("submit", checkGuess);</code></pre>
        """),
        ("Step 7: The review", """
            <p>This function shows the review:</p>
            <pre><code class="language-javascript">    // The round's cards, small, with the value of each under it.
                reviewCards.innerHTML = "";
                cards.forEach(function (card) {
                    const item = document.createElement("div");
                    item.className = "review-card";
                    item.appendChild(cardElement(card, "small"));
                    const value = document.createElement("span");
                    value.className = "value";
                    value.textContent = signed(hiLo(card));
                    item.appendChild(value);
                    reviewCards.appendChild(item);
                });</code></pre>
            <p>After each guess, the game shows all the cards of the round as small cards, with the value below each card. When your guess is incorrect, it is easy to see the card that you missed. In hard mode, the review also shows the count before the round.</p>
        """),
        ("Step 8: Your result", """
            <p>The code saves each guess in <code>history</code>, with the correct count. At the end, the results come from that list. The percent is the number of correct guesses divided by the number of rounds, times 100. This code calculates two more results:</p>
            <pre><code class="language-javascript">    // How far off the guesses were, and the longest run of right answers.
                const totalMiss = history.reduce(function (sum, h) {
                    return sum + Math.abs(h.guess - h.count);
                }, 0);
                let streak = 0;
                let bestStreak = 0;
                history.forEach(function (h) {
                    streak = h.right ? streak + 1 : 0;
                    bestStreak = Math.max(bestStreak, streak);
                });</code></pre>
            <p><code>reduce</code> goes through the list, and adds the error of each guess. <code>Math.abs</code> makes an error of -2 count as 2. For this reason, errors in the two directions add. The streak increases for each correct guess, and starts again at 0 for an incorrect guess. <code>bestStreak</code> keeps the highest streak.</p>
            <p>At the end, there is a table with one row for each round. It shows the number of cards, your guess, the correct count, and ✓ or ✗.</p>
        """),
    ],
    "test": [
        "Count one round correctly and one round incorrectly. Make sure that the review shows the value of each card, and that the sum is the count.",
        "Play hard mode. Make sure that the count continues from round to round. Make sure that the guess box starts at the count before the round.",
        "Type a number and push Enter. Do not click Check.",
        "Use each speed. Make sure that, at 0.5 seconds, the cards turn over before the next card comes.",
        "Play 10 rounds. Calculate the percent, the average error and the best streak, and compare them with the game.",
    ],
    "try": [
        "Show the cards two or three at a time, as in a real deal.",
        "Add a \"true count\", which is the count divided by the number of decks in the shoe. Counters use the true count to select the size of the bet.",
        "Save the best result for each speed in <code>localStorage</code>.",
    ],
    "app": "The Hi-Lo Counter does not use a keyboard, so it works well on a phone.",
}
