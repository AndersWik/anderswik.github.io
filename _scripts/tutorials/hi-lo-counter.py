"""The tutorial for hi-lo-counter. Build it with: python3 _scripts/make-tutorial.py hi-lo-counter"""

SPEC = {
    "slug": "hi-lo-counter", "number": "04", "title": "Hi-Lo Counter",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "card counting", "hi-lo", "blackjack", "setTimeout", "form", "submit", "preventDefault", "input number", "splice", "reduce", "em", "hidden"],
    "keep_finished": True,
    "intro": [
        "Practice counting cards, the way blackjack players do. Cards are shown one at a time, and you keep a count in your head. When the cards stop, you say what the count is. Each round has 5 to 10 cards, and after each guess you see every card with its value, so you can find where you went wrong. At the end you see how often you were right.",
        "The cards are the ones from <a href=\"/tutorials/web/blackjack/\">Blackjack</a>, with the same front, back and turning animation. The new parts are showing cards one by one with a timer, a number input with big + and - buttons, and adding up the results.",
    ],
    "steps": [
        ("The Hi-Lo count", """
            <p>Low cards are good for the dealer and high cards are good for the player. So a card counter adds 1 for every low card that has been played, and takes away 1 for every high card:</p>
            <table class="table table-sm w-auto">
                <tr><th>Cards</th><th>Count</th></tr>
                <tr><td>2, 3, 4, 5, 6</td><td>+1</td></tr>
                <tr><td>7, 8, 9</td><td>0</td></tr>
                <tr><td>10, J, Q, K, A</td><td>-1</td></tr>
              </table>
            <p>A whole deck has 20 low cards and 20 high cards, so it adds up to 0. When the count is high, more high cards are left in the deck, and the player has a better chance.</p>
            <p>The game has two modes. In <strong>easy</strong> mode every round starts at 0, with a new deck. In <strong>hard</strong> mode the count keeps running from round to round, like at a real table, and you say the total so far.</p>
        """),
        ("Step 1: The page", """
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
            <p>The page has four parts, and only one or two are shown at a time: the settings, the table with the cards, the guess and the review on the table, and the end. The others have <code>hidden</code>. The settings and the guess are each a <code>&lt;form&gt;</code>, so pressing Enter works as well as clicking the button.</p>
            <pre><code class="language-css">[hidden] {
                display: none !important;
            }</code></pre>
            <p>A box with <code>display: flex</code> or <code>display: grid</code> in the CSS would still show when it has <code>hidden</code>, because the CSS wins over the browser's own rule. This one rule puts <code>hidden</code> back in charge everywhere.</p>
        """),
        ("Step 2: The value of a card", """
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
            <p><code>includes</code> asks if the card's value is in the list. A count is shown with its sign, like +2 or −1, because that is how counters say it. <code>Math.abs</code> takes away the minus sign, and a real minus sign (−) is put in its place, which is a little longer than the hyphen on the keyboard.</p>
        """),
        ("Step 3: A shuffled deck", """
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
            <p>This is the deck and the Fisher-Yates shuffle from Blackjack, with one change: it can make more than one deck. Easy mode takes a new deck of 52 every round. Hard mode takes two decks, 104 cards, at the start of the game, and never shuffles them again. 10 rounds of at most 10 cards need 100, so the cards never run out.</p>
        """),
        ("Step 4: A round", """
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
            <p>The number of cards is random: <code>Math.random()</code> times 6, rounded down, is 0 to 5, so <code>amount</code> is 5 to 10. <code>splice(0, amount)</code> takes the cards off the top of the deck, so in hard mode the next round goes on with the cards that are left. The right count is worked out at once, before any card is shown. <code>countBefore</code> remembers where the round started, for the review.</p>
        """),
        ("Step 5: One card at a time", """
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
            <p><code>showCard</code> shows one card, and asks <code>setTimeout</code> to call it again with the next number after <code>speed</code> seconds. When the number reaches the end of the list, the cards are done, and it is time to guess. Each new card takes the place of the one before, so you can't go back and count them again.</p>
            <p>The card comes in and turns over just like in Blackjack. At 0.5 seconds a card, Blackjack's animation would be too slow, so the times are set for each card: never more than 40% of the time the card is shown.</p>
            <p>The same card is shown big when it is dealt, and small in the review. Everything on it is measured in <code>em</code>, which means "times the font size", so the font size alone sets the size of the whole card:</p>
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
            <p>The number is an <code>&lt;input type="number"&gt;</code>, so you can type it, but on a phone it is much quicker to press the big − and + buttons. <code>Number(guessInput.value) || 0</code> turns the text in the box into a number, and gives 0 if the box is empty. In hard mode the box starts at the count before the round, so you only have to step it up or down with the new cards.</p>
            <pre><code class="language-javascript">function checkGuess(event) {
                event.preventDefault();
                const guess = Math.round(Number(guessInput.value) || 0);
                const right = guess === count;
                ...</code></pre>
            <p>A form is sent when you press Enter or click its submit button, and normally the browser then loads a new page. <code>event.preventDefault()</code> stops that, so we can check the guess ourselves. <code>Math.round</code> makes sure a guess like 2.5 counts as a whole number.</p>
            <p>The forms are connected like this:</p>
            <pre><code class="language-javascript">setupForm.addEventListener("submit", startGame);
            guessForm.addEventListener("submit", checkGuess);</code></pre>
        """),
        ("Step 7: The review", """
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
            <p>After each guess, all the cards of the round are shown small, with their value under each one. When you were wrong, it is easy to see which card you missed. In hard mode the review also says what the count was before the round.</p>
        """),
        ("Step 8: How did you do?", """
            <p>Every guess is saved in <code>history</code>, with the right count. At the end, the results come from that list. The percent is the number of right guesses divided by the number of rounds, times 100. Two more:</p>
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
            <p><code>reduce</code> goes through the list and adds up how far off each guess was. <code>Math.abs</code> makes a miss of -2 count as 2, so misses in both directions add up. The streak counts up for each right guess and starts again at 0 for a wrong one, and <code>bestStreak</code> remembers the highest it got.</p>
            <p>Last, a table with one row per round: the number of cards, your guess, the right count, and ✓ or ✗.</p>
        """),
    ],
    "test": [
        "Count a round right and a round wrong. The review should show each card's value, and they should add up to the count.",
        "Play hard mode. The count should go on from round to round, and the guess box should start at the count before the round.",
        "Type a number and press Enter, instead of clicking Check.",
        "Try every speed. At 0.5 seconds the cards should still turn over before the next one comes.",
        "Play 10 rounds and check the percent, the average miss and the best streak by hand.",
    ],
    "try": [
        "Show the cards two or three at a time, like a real deal.",
        "Add a \"true count\": the running count divided by the number of decks that are left. That is what counters really use to decide how much to bet.",
        "Save the best result for each speed in <code>localStorage</code>.",
    ],
    "app": "The Hi-Lo Counter needs no keyboard, so it works well on a phone.",
}
