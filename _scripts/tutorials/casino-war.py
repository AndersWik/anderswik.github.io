"""The tutorial for casino-war. Build it with: python3 _scripts/make-tutorial.py casino-war"""

SPEC = {
    "slug": "casino-war", "number": "06", "title": "Casino War",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "casino war", "indexOf", "Fisher-Yates", "splice", "pop", "hidden", "animation-delay", "localStorage"],
    "intro": [
        "Casino War is the simplest card game. You and the dealer receive one card each, and the higher card wins. If the cards are the same, you select one of two actions. You can <strong>go to war</strong>, and bet the same again for one more card each. Or you can <strong>surrender</strong>, and receive half of your bet back.",
        "The cards are the same as in <a href=\"/tutorials/web/blackjack/\">Blackjack</a> and <a href=\"/tutorials/web/video-poker/\">Video Poker</a>. All the game is a comparison of two numbers, so it is a good first card game. The new part is a round with a decision in the middle.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>casino-war.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the cards. For this reason, the HTML has only an empty box for the cards of the dealer, and one for your cards. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The two buttons for a tie are in a box with <code>hidden</code>. When there is a tie, the JavaScript shows them, and hides the Deal button.</p>
            <p>The CSS is mostly the same as in Video Poker. It has the white card, the felt, the round + and - buttons, and the cards with their animation. All the CSS is in the complete page below. One rule is new:</p>
            <pre><code class="language-css">{{css:[hidden]}}</code></pre>
            <p>The browser gives <code>display: none</code> to an element with <code>hidden</code>. But the box for the two buttons has <code>display: flex</code> in the CSS, which is stronger. Then the buttons always show. With <code>!important</code>, hidden elements stay hidden.</p>
        """),
        ("Step 2: Which card is higher?", """
            <p>The code shuffles the deck with the Fisher-Yates shuffle, as in Video Poker:</p>
            <pre><code class="language-javascript">{{fn:newDeck}}</code></pre>
            <p>To compare two cards, the code must have them as numbers. <code>VALUES</code> is in sequence, from 2 to the ace. For this reason, the position of a card in the list shows how high it is:</p>
            <pre><code class="language-javascript">{{js:const VALUES|}}

            {{fn:rank}}</code></pre>
            <p><code>indexOf</code> gives the position of an item in a list, 0 for a 2 and 12 for an ace. Now a higher card has a higher number.</p>
        """),
        ("Step 3: A card on the table", """
            <p>A new card slides in and turns over, with the same animation as in Video Poker. <code>delay</code> starts it a little later. For this reason, the card of the dealer comes immediately after your card. <code>winner</code> makes the card that wins glow:</p>
            <pre><code class="language-javascript">{{fn:addCard}}</code></pre>
            <p><code>classList.toggle("winner", winner)</code> adds the class if <code>winner</code> is true. If it is false, the card does not have the class.</p>
        """),
        ("Step 4: The deal", """
            <p>This function deals the cards:</p>
            <pre><code class="language-javascript">{{fn:deal}}</code></pre>
            <p>First, the game takes your bet. If you win, you receive it back, and the same quantity again, <code>bet * 2</code>. If the cards are the same, <code>phase</code> becomes <code>"tie"</code>, and the round waits for your decision.</p>
        """),
        ("Step 5: War or surrender", """
            <p>These functions are for war and surrender:</p>
            <pre><code class="language-javascript">{{fn:goToWar}}

            {{fn:surrender}}</code></pre>
            <p>Before the war cards, a dealer puts three cards to the side, face down. The dealer "burns" them. <code>deck.splice(0, 3)</code> does the same, and removes three cards from the deck. In a war, a tie counts as a win for you. You receive the two bets back, and the same quantity as the second bet, <code>bet * 3</code>.</p>
        """),
        ("Step 6: The correct buttons at the correct time", """
            <p><code>phase</code> sets the buttons that you can use. All of this is in one function, which the code uses after each change:</p>
            <pre><code class="language-javascript">{{fn:showNumbers}}</code></pre>
            <p>You can go to war only if you have as many coins as your bet. If not, the button is gray, and you can only surrender.</p>
        """),
        ("Step 7: Saving the coins", """
            <p>The code saves the coins and the bet in <code>localStorage</code>. For this reason, they are there when you open the game again:</p>
            <pre><code class="language-javascript">{{fn:load}}

            {{fn:save}}</code></pre>
            <p>With <code>try</code> and <code>catch</code>, the game continues to work if the browser does not permit the code to save, as in a private window.</p>
        """),
    ],
    "test": [
        "Deal some times. Make sure that the higher card wins, and that the coins change by the bet.",
        "Deal until there is a tie, and go to war. When there is a different tie, surrender. Make sure that you receive half of the bet back.",
        "Test a tie immediately. In the console, make each deck only nines with <code>newDeck = function () { return Array(20).fill({ suit: \"♣\", value: \"9\" }); }</code>. Now each deal is a tie, and each war is a win. To use the real deck again, load the page again.",
        "Bet more than half of your coins, until there is a tie. Make sure that Go to war is gray.",
        "Lose all your coins. Make sure that Deal becomes Start over. Load the page again. Make sure that the coins are there.",
    ],
    "try": [
        "Add a tie bet. This is a side bet that the cards are the same. It pays 10 times the bet.",
        "Use six decks, not one, as casinos do. Put six decks in one list before the shuffle.",
        "Count the rounds that you and the dealer win.",
    ],
    "app": "Casino War does not use a keyboard, so it works well on a phone.",
}
