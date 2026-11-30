"""The tutorial for casino-war. Build it with: python3 _scripts/make-tutorial.py casino-war"""

SPEC = {
    "slug": "casino-war", "number": "06", "title": "Casino War",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "casino war", "indexOf", "Fisher-Yates", "splice", "pop", "hidden", "animation-delay", "localStorage"],
    "intro": [
        "Casino War is the simplest card game there is. You and the dealer get one card each, and the higher card wins. If the cards are the same, you choose: <strong>go to war</strong>, betting the same again for one more card each, or <strong>surrender</strong> and get half your bet back.",
        "The cards are the ones from <a href=\"/tutorials/web/blackjack/\">Blackjack</a> and <a href=\"/tutorials/web/video-poker/\">Video Poker</a>. The whole game is comparing two numbers, so it is a good first card game. The new part is a round with a choice in the middle of it.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>casino-war.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The cards are made by JavaScript, so the HTML only has an empty box for the dealer's cards and one for yours:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The two buttons for a tie are in a box with <code>hidden</code>: the JavaScript shows them when there is a tie, and hides the Deal button.</p>
            <p>The CSS is mostly the same as in Video Poker: the white card, the felt, the round + and - buttons, and the cards with their turning animation. It is all in the complete page below. One rule is new:</p>
            <pre><code class="language-css">{{css:[hidden]}}</code></pre>
            <p>The browser gives an element with <code>hidden</code> <code>display: none</code>. But the box for the two buttons has <code>display: flex</code> in our CSS, and that would win, so the buttons would always show. <code>!important</code> makes hidden things stay hidden.</p>
        """),
        ("Step 2: Which card is higher?", """
            <p>The deck is shuffled with the Fisher-Yates shuffle, as in Video Poker:</p>
            <pre><code class="language-javascript">{{fn:newDeck}}</code></pre>
            <p>To compare two cards, we need them as numbers. <code>VALUES</code> is in order, from 2 to the ace, so a card's place in the list is how high it is:</p>
            <pre><code class="language-javascript">{{js:const VALUES|}}

            {{fn:rank}}</code></pre>
            <p><code>indexOf</code> gives the place of an item in a list: 0 for a 2, 12 for an ace. Now a higher card simply has a higher number.</p>
        """),
        ("Step 3: A card on the table", """
            <p>A new card slides in and turns over, with the same animation as in Video Poker. <code>delay</code> starts it a little later, so the dealer's card comes just after yours, and <code>winner</code> makes the winning card glow:</p>
            <pre><code class="language-javascript">{{fn:addCard}}</code></pre>
            <p><code>classList.toggle("winner", winner)</code> adds the class if <code>winner</code> is true, and leaves it off if it is false.</p>
        """),
        ("Step 4: Dealing", """
            <pre><code class="language-javascript">{{fn:deal}}</code></pre>
            <p>Your bet is taken first. If you win, you get it back and as much again: <code>bet * 2</code>. If the cards are the same, <code>phase</code> becomes <code>"tie"</code>, and the round waits for your choice.</p>
        """),
        ("Step 5: War or surrender", """
            <pre><code class="language-javascript">{{fn:goToWar}}

            {{fn:surrender}}</code></pre>
            <p>Before the war cards, a dealer puts three cards aside, face down: they "burn" them. <code>deck.splice(0, 3)</code> does the same: it takes three cards out of the deck. In a war, a tie counts as a win for you. You get both bets back, and as much as the second one: <code>bet * 3</code>.</p>
        """),
        ("Step 6: The right buttons at the right time", """
            <p><code>phase</code> decides which buttons you can use. All of that is in one function, called after every change:</p>
            <pre><code class="language-javascript">{{fn:showNumbers}}</code></pre>
            <p>You can only go to war if you have as many coins as your bet. If you don't, the button is greyed out, and you can only surrender.</p>
        """),
        ("Step 7: Saving the coins", """
            <p>The coins and the bet are saved in <code>localStorage</code>, so they are still there when you come back:</p>
            <pre><code class="language-javascript">{{fn:load}}

            {{fn:save}}</code></pre>
            <p><code>try</code> and <code>catch</code> keep the game working if the browser doesn't allow saving, as in a private window.</p>
        """),
    ],
    "test": [
        "Deal a few times. The higher card should win, and the coins change by the bet.",
        "Deal until you get a tie, and go to war. Then get another tie and surrender: you should get half the bet back.",
        "Test a tie without waiting. In the console, make every deck all nines: <code>newDeck = function () { return Array(20).fill({ suit: \"♣\", value: \"9\" }); }</code>. Every deal is now a tie, and every war a win. Reload the page to get the real deck back.",
        "Bet more than half your coins and get a tie. Go to war should be greyed out.",
        "Lose all your coins. Deal should become Start over. Reload the page: the coins should still be there.",
    ],
    "try": [
        "Add a tie bet: a side bet that the cards will be the same, which pays 10 times the bet.",
        "Use six decks instead of one, as casinos do: put six decks in one list before shuffling.",
        "Keep score of how many rounds you and the dealer have won.",
    ],
    "app": "Casino War needs no keyboard, so it works well on a phone.",
}
