"""The tutorial for video-poker. Build it with: python3 _scripts/make-tutorial.py video-poker"""

SPEC = {
    "slug": "video-poker", "number": "05", "title": "Video Poker",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "poker", "video poker", "jacks or better", "pay table", "hand ranking", "sort", "Object.values", "every", "find", "splice", "shift", "button", "aria-pressed", "localStorage", "Fisher-Yates"],
    "intro": [
        "Video poker is poker that you play alone, against a machine. The name of this version is <strong>Jacks or Better</strong>, which is the most usual version in casinos. You bet 1 to 5 credits and receive five cards. You select the cards to keep, and the game replaces the other cards with new cards. Then your hand pays as the pay table shows.",
        "The cards are the same as in <a href=\"/tutorials/web/blackjack/\">Blackjack</a> and the <a href=\"/tutorials/web/hi-lo-counter/\">Hi-Lo Counter</a>, with the same front, back and animation. The new part is the most important part of all poker games, which is to identify a hand.",
    ],
    "steps": [
        ("The hands", """
            <p>This table goes from the best hand to the lowest hand that pays. It shows the win for a bet of 1 credit:</p>
            <table class="table table-sm w-auto">
                <tr><th>Hand</th><th>Example</th><th>Pays</th></tr>
                <tr><td>Royal flush</td><td>10 J Q K A, all the same suit</td><td>250</td></tr>
                <tr><td>Straight flush</td><td>Five in a row, all the same suit</td><td>50</td></tr>
                <tr><td>Four of a kind</td><td>7 7 7 7 2</td><td>25</td></tr>
                <tr><td>Full house</td><td>K K K 4 4: three of a kind and a pair</td><td>9</td></tr>
                <tr><td>Flush</td><td>Any five of the same suit</td><td>6</td></tr>
                <tr><td>Straight</td><td>Five in a row, like 5 6 7 8 9</td><td>4</td></tr>
                <tr><td>Three of a kind</td><td>9 9 9 K 2</td><td>3</td></tr>
                <tr><td>Two pair</td><td>4 4 J J 2</td><td>2</td></tr>
                <tr><td>Jacks or better</td><td>A pair of jacks, queens, kings or aces</td><td>1</td></tr>
              </table>
            <p>A pair of 2s to 10s pays nothing. "Pays 1" gives back your bet. For this reason, with a pair of jacks, you do not win or lose.</p>
            <p>The pay table is data, which is a list of objects, with the best hand first. The code does not contain the numbers. It finds the row and multiplies:</p>
            <pre><code class="language-javascript">{{js:const PAYTAB|=];}}</code></pre>
        """),
        ("Step 1: The page", """
            <p>Make <code>video-poker.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the cards and the pay table, so the HTML has only empty boxes for them. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is long, mostly because of the cards, which are the same as in the Hi-Lo Counter. All the CSS is in the complete page below.</p>
            <p>Two parts are new. A card that you hold has a gold tag and a gold edge, and moves up a little. The size of the cards is in <code>em</code>. For this reason, one <code>font-size</code> sets the size of all five cards. <code>clamp(9px, 3.3vw, 18px)</code> makes them smaller on a narrow phone, so that the five cards always fit:</p>
            <pre><code class="language-css">{{css:.hand}}</code></pre>
            <p>On this site, the felt has the class <code>felt</code>, not <code>table</code>. The site uses Bootstrap. The <code>.table</code> class of Bootstrap puts padding and a white background on elements three levels down. This drew white boxes round the cards.</p>
        """),
        ("Step 2: A deck and a card", """
            <p>The deck and the card element come from the Hi-Lo Counter. A card that is <code>down</code> shows its back. Before the first deal, the table shows five cards face down. These functions make the deck and the cards:</p>
            <pre><code class="language-javascript">{{fn:newDeck}}

            {{fn:cardElement}}</code></pre>
        """),
        ("Step 3: Cards as numbers", """
            <p>To find a straight, the code must have the information that J comes after 10. For this reason, each card has a number, its <em>rank</em>. The ace is the highest, 14:</p>
            <pre><code class="language-javascript">{{fn:rank}}</code></pre>
            <p><code>faces[card.value]</code> is <code>undefined</code> for 2 to 10. Then <code>||</code> uses <code>Number(card.value)</code>.</p>
        """),
        ("Step 4: Identify the hand", """
            <p>This is the most important part of the game. There seem to be many hands to identify. But almost all of them come from two questions. How many cards of each rank are there? Are all the cards of the same suit? This function identifies the hand:</p>
            <pre><code class="language-javascript">{{fn:evaluate}}

            {{fn:pairRank}}</code></pre>
            <ul>
                <li><strong>Count the ranks.</strong> For K K K 4 4, <code>counts</code> is <code>{ 4: 2, 13: 3 }</code>, which is two 4s and three kings.</li>
                <li><strong>The groups</strong> are only the numbers in <code>counts</code>, the largest first, <code>[3, 2]</code>. That one list identifies most hands. <code>[4, 1]</code> is four of a kind, <code>[3, 2]</code> is a full house, and <code>[3, 1, 1]</code> is three of a kind. <code>[2, 2, 1]</code> is two pair, <code>[2, 1, 1, 1]</code> is one pair, and <code>[1, 1, 1, 1, 1]</code> is five different cards.</li>
                <li><strong>A flush</strong>: <code>every</code> card has the same suit as the first card.</li>
                <li><strong>A straight</strong>: five different ranks, and the highest is 4 more than the lowest. The ace is the problem. It is high in 10 J Q K A. It can also be low, in A 2 3 4 5. Sorted, that is <code>2,3,4,5,14</code>, which the code examines separately. Q K A 2 3 is not a straight. An ace can be high or low, but not in the middle.</li>
                <li><strong>The sequence is important.</strong> The tests go from the best hand down, and the first test that agrees wins. A royal flush is also a flush and a straight, but its name must be royal flush.</li>
                <li><strong>One pair</strong> pays only if it is jacks or better. <code>pairRank</code> finds the rank of the pair. <code>for ... in</code> goes through the keys of an object. Keys are always text, so <code>Number(r)</code> changes "11" back into 11.</li>
              </ul>
        """),
        ("Step 5: Holding cards", """
            <p>Each card is a <code>&lt;button&gt;</code> that looks like a card. You can click a button, touch it, and go to it with the Tab key. A screen reader says that it is a button. <code>aria-pressed</code> shows if the button is in the pushed state. Here, it shows if you hold the card. This function holds a card:</p>
            <pre><code class="language-javascript">{{fn:toggleHold}}</code></pre>
            <p>The keys 1 to 5 also hold the cards, from the left:</p>
            <pre><code class="language-javascript">{{js:document.add|=});}}</code></pre>
        """),
        ("Step 6: Deal and draw", """
            <p>These functions deal and draw:</p>
            <pre><code class="language-javascript">{{fn:deal}}

            {{fn:draw}}</code></pre>
            <ul>
                <li>Each deal starts with a new, shuffled deck. <code>deck.splice(0, 5)</code> removes the first five cards from the deck, and <code>deck.shift()</code> removes the next card. For this reason, a card can never come two times.</li>
                <li>After the deal, the game immediately shows your hand. This helps a new player to see a pair or two pair to keep.</li>
                <li>Only the new cards slide in and turn over. <code>showHand</code> receives a list of their positions, and gives each card a delay. For this reason, they come one after the other.</li>
              </ul>
        """),
        ("Step 7: Bet and credits", """
            <p>These functions change the bet and save the credits:</p>
            <pre><code class="language-javascript">{{fn:changeBet}}

            {{fn:save}}</code></pre>
            <p><code>Math.max(1, Math.min(MAX_BET, credits, bet + change))</code> keeps the bet between 1 and 5, and never more than your credits. The code saves the credits with <code>localStorage</code> after each deal and draw. For this reason, they are also there tomorrow. When you have no credits, the Deal button shows "Start over", and gives you 100 new credits.</p>
        """),
        ("Step 8: Why did that hand not pay?", """
            <p>The most usual surprise for a new player is a pair of 7s that wins nothing. For this reason, the game gives the reason:</p>
            <pre><code class="language-javascript">{{fn:noWinText}}</code></pre>
            <p><code>VALUES[pair - 1]</code> changes a rank back into a name. Rank 7 is <code>VALUES[6]</code>, which is "7".</p>
        """),
    ],
    "test": [
        "Hold two cards, and push Draw. Make sure that the two cards stay, and that the other three cards change.",
        "In the console of the browser, use <code>evaluate()</code> with hands that you make. Test the difficult hands. A 2 3 4 5 is a straight, and Q K A 2 3 is not. A pair of 10s pays nothing, and a pair of jacks pays 1.",
        "Deal 100,000 random hands with <code>evaluate(newDeck().slice(0, 5))</code>, and count the results. Approximately 13% must be jacks or better, 4.75% two pair and 0.14% a full house. These are the real odds of poker. If your numbers are very different, there is an error. This game had this test.",
        "Bet 5, and lose until you have no credits. Make sure that the bet becomes smaller, and that Deal becomes \"Start over\".",
        "Load the page again. Make sure that the credits are there.",
    ],
    "try": [
        "Real machines pay 800, not 250, for a royal flush with a bet of 5. Add that to the pay table.",
        "Add a \"Hint\" button that holds the cards that a good player keeps. Start with a simple rule, which keeps all pairs or better hands.",
        "Make it Deuces Wild. Each 2 can be any card. This changes <code>evaluate</code> very much, and also the pay table.",
    ],
    "app": "Video Poker does not use a keyboard, so it works well on a phone.",
}
