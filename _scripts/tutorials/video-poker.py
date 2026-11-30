"""The tutorial for video-poker. Build it with: python3 _scripts/make-tutorial.py video-poker"""

SPEC = {
    "slug": "video-poker", "number": "05", "title": "Video Poker",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "poker", "video poker", "jacks or better", "pay table", "hand ranking", "sort", "Object.values", "every", "find", "splice", "shift", "button", "aria-pressed", "localStorage", "Fisher-Yates"],
    "intro": [
        "Video poker is the poker you play alone, against a machine. This version is called <strong>Jacks or Better</strong>, the most common one in casinos. You bet 1 to 5 credits and get five cards. You choose which cards to keep, and the others are swapped for new ones. Then your hand pays as the pay table says.",
        "The cards are the ones from <a href=\"/tutorials/web/blackjack/\">Blackjack</a> and the <a href=\"/tutorials/web/hi-lo-counter/\">Hi-Lo Counter</a>, with the same front, back and turning animation. The new part is the heart of every poker game: working out what a hand is.",
    ],
    "steps": [
        ("The hands", """
            <p>From the best hand to the lowest that pays, with the win for a bet of 1 credit:</p>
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
            <p>A pair of 2s to 10s pays nothing. "Pays 1" means you get your bet back, so a pair of jacks only breaks even.</p>
            <p>The pay table is data, a list of objects, best hand first. The code never needs to know the numbers: it finds the row and multiplies:</p>
            <pre><code class="language-javascript">{{js:const PAYTAB|=];}}</code></pre>
        """),
        ("Step 1: The page", """
            <p>Create <code>video-poker.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The cards and the pay table are made by JavaScript, so the HTML only has empty boxes for them:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is long, mostly because of the cards, which are the same as in the Hi-Lo Counter. It is all in the complete page below. Two parts are new: a held card gets a gold tag and a gold edge, and lifts a little. The cards are sized in <code>em</code>, so one <code>font-size</code> sets how big all five are, and <code>clamp(9px, 3.3vw, 18px)</code> makes them smaller on a narrow phone, so the five always fit:</p>
            <pre><code class="language-css">{{css:.hand}}</code></pre>
            <p>On this site, the felt has the class <code>felt</code>, not <code>table</code>. The site uses Bootstrap, and Bootstrap's <code>.table</code> class puts padding and a white background on elements three levels in, which drew white boxes round the cards.</p>
        """),
        ("Step 2: A deck and a card", """
            <p>The deck and the card element come from the Hi-Lo Counter. A card that is <code>down</code> shows its back: before the first deal, the table shows five cards face down.</p>
            <pre><code class="language-javascript">{{fn:newDeck}}

            {{fn:cardElement}}</code></pre>
        """),
        ("Step 3: Cards as numbers", """
            <p>To find a straight, we need to know that J comes after 10. So each card gets a number, its <em>rank</em>, with the ace as the highest, 14:</p>
            <pre><code class="language-javascript">{{fn:rank}}</code></pre>
            <p><code>faces[card.value]</code> is <code>undefined</code> for 2 to 10, and then <code>||</code> uses <code>Number(card.value)</code> instead.</p>
        """),
        ("Step 4: Which hand is it?", """
            <p>This is the heart of the game. It looks like a lot of hands to check, but almost all of them come from two questions: how many cards of each rank are there, and are they all the same suit?</p>
            <pre><code class="language-javascript">{{fn:evaluate}}

            {{fn:pairRank}}</code></pre>
            <ul>
                <li><strong>Count the ranks.</strong> For K K K 4 4, <code>counts</code> is <code>{ 4: 2, 13: 3 }</code>: two 4s and three kings.</li>
                <li><strong>The groups</strong> are just the numbers in <code>counts</code>, biggest first: <code>[3, 2]</code>. That one list tells most hands apart: <code>[4, 1]</code> is four of a kind, <code>[3, 2]</code> a full house, <code>[3, 1, 1]</code> three of a kind, <code>[2, 2, 1]</code> two pair, <code>[2, 1, 1, 1]</code> one pair, and <code>[1, 1, 1, 1, 1]</code> five different cards.</li>
                <li><strong>A flush:</strong> <code>every</code> card has the same suit as the first one.</li>
                <li><strong>A straight:</strong> five different ranks, and the highest is 4 more than the lowest. The ace is the trouble: it is high in 10 J Q K A, but can also be low, in A 2 3 4 5. Sorted, that is <code>2,3,4,5,14</code>, which we check for by itself. Q K A 2 3 is not a straight: an ace can be high or low, but not in the middle.</li>
                <li><strong>The order matters.</strong> The checks go from the best hand down, and the first one that fits wins. A royal flush is also a flush and a straight, but it must be called a royal flush.</li>
                <li><strong>One pair</strong> only pays if it is jacks or better. <code>pairRank</code> finds which rank there are two of. <code>for ... in</code> goes through the keys of an object, and keys are always text, so <code>Number(r)</code> turns "11" back into 11.</li>
              </ul>
        """),
        ("Step 5: Holding cards", """
            <p>Each card is a <code>&lt;button&gt;</code>, made to look like a card. A button can be clicked, tapped, and reached with the Tab key, and a screen reader says it is a button. <code>aria-pressed</code> tells it whether the button is pressed: here, whether the card is held.</p>
            <pre><code class="language-javascript">{{fn:toggleHold}}</code></pre>
            <p>The keys 1 to 5 hold the cards too, from the left:</p>
            <pre><code class="language-javascript">{{js:document.add|=});}}</code></pre>
        """),
        ("Step 6: Deal and draw", """
            <pre><code class="language-javascript">{{fn:deal}}

            {{fn:draw}}</code></pre>
            <ul>
                <li>Every deal starts with a new, shuffled deck. <code>deck.splice(0, 5)</code> takes the first five cards out of the deck, and <code>deck.shift()</code> takes the next one, so a card can never come twice.</li>
                <li>After the deal, the game already tells you what you have. That helps a new player see a pair or two pair they should keep.</li>
                <li>Only the new cards slide in and turn over. <code>showHand</code> gets a list of their places, and gives each one a delay, so they come one after the other.</li>
              </ul>
        """),
        ("Step 7: Bet and credits", """
            <pre><code class="language-javascript">{{fn:changeBet}}

            {{fn:save}}</code></pre>
            <p><code>Math.max(1, Math.min(MAX_BET, credits, bet + change))</code> keeps the bet between 1 and 5, and never more than the credits you have. The credits are saved with <code>localStorage</code> after every deal and draw, so they are still there tomorrow. When they run out, the Deal button says "Start over" and gives you 100 new ones.</p>
        """),
        ("Step 8: Why didn't that pay?", """
            <p>The most common surprise for a new player is a pair of 7s that wins nothing. So the game says why:</p>
            <pre><code class="language-javascript">{{fn:noWinText}}</code></pre>
            <p><code>VALUES[pair - 1]</code> turns a rank back into a name: rank 7 is <code>VALUES[6]</code>, which is "7".</p>
        """),
    ],
    "test": [
        "Hold two cards, and Draw. The held cards must stay, and the other three change.",
        "Try <code>evaluate()</code> in the browser's console with hands you make yourself. Check the tricky ones: A 2 3 4 5 is a straight, Q K A 2 3 is not, a pair of 10s pays nothing, and a pair of jacks pays 1.",
        "Deal 100,000 random hands with <code>evaluate(newDeck().slice(0, 5))</code> and count the results. About 13% should be jacks or better, 4.75% two pair and 0.14% a full house. Those are the real odds of poker, so if your numbers are far off, something is wrong. This was how this game was checked.",
        "Bet 5 and lose until the credits run out. The bet should get smaller, and Deal should become \"Start over\".",
        "Reload the page. The credits should still be there.",
    ],
    "try": [
        "Real machines pay 800, not 250, for a royal flush with a bet of 5. Add that to the pay table.",
        "Add a \"Hint\" button that holds the cards a good player would keep. Start simple: keep any pair or better.",
        "Make it Deuces Wild: every 2 can be any card. That changes <code>evaluate</code> a lot, and the pay table too.",
    ],
    "app": "Video Poker needs no keyboard, so it works well on a phone.",
}
