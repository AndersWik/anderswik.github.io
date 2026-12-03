"""The tutorial for crazy-eights. Build it with: python3 _scripts/make-tutorial.py crazy-eights"""

SPEC = {
    "slug": "crazy-eights", "number": "01", "title": "Crazy Eights",
    "chapter": "07", "chapter_title": "Card games",
    "keywords": ["javascript", "game", "cards", "crazy eights", "card game", "turns", "computer players",
                 "strategy", "CSS cards", "setTimeout", "Web Audio", "noise"],
    "intro": [
        "Crazy Eights is an old card game for two to four players. Many card games from shops come from it. Play a card of the same suit or rank as the top card of the pile. The first player with no cards wins. Eights are wild. You can play them on all cards, and then you select the suit for the next player.",
        "The cards are the same CSS cards as in <a href=\"/tutorials/web/blackjack/\">Blackjack</a> and <a href=\"/tutorials/web/klondike/\">Klondike</a>. The new parts are turns round a table of up to four players, in the two directions. There are also computer players with a simple but good plan.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>crazy-eights.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The table has the computer players at the top, the deck and the pile in the middle, and your hand at the bottom. The suit buttons show after you play an 8. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The cards that you can play move up, and have a gold edge:</p>
            <pre><code class="language-css">{{css:.hand .playing-card.can}}</code></pre>
        """),
        ("Step 2: What can be played", """
            <p>All the rule is one line. You can play an 8, a card of the suit to play, or the same rank as the top card. The code keeps the suit to play separately from the top card, because an 8 changes it:</p>
            <pre><code class="language-javascript">{{fn:canPlay}}</code></pre>
            <p>When the deck is empty, the code shuffles the pile into a new deck. The top card of the pile stays on the pile:</p>
            <pre><code class="language-javascript">{{fn:drawCard}}</code></pre>
        """),
        ("Step 3: Turns round the table", """
            <p>The players sit in a ring. You are 0, and the computers are 1 to 3. <code>direction</code> is 1, or -1 after an ace. The code finds the player some seats farther with the remainder of a division. For this reason, the count goes round from the last player to the first:</p>
            <pre><code class="language-javascript">{{fn:seat}}</code></pre>
            <p>The code adds <code>+ n</code> and a second remainder, because <code>%</code> in JavaScript can give a negative number. <code>-1 % 4</code> is -1, not 3.</p>
        """),
        ("Step 4: Playing a card", """
            <p>A card goes from the hand to the pile, and sets the suit. After an 8, you select the suit with the buttons. A computer selects immediately:</p>
            <pre><code class="language-javascript">{{fn:play}}</code></pre>
            <p>Then the card does its action, if action cards are on. A 2 makes the next player draw two cards and lose a turn. A queen skips the next player. An ace changes the direction of the turns. With only two players, a change of direction gives you one more turn:</p>
            <pre><code class="language-javascript">{{fn:afterPlay}}</code></pre>
        """),
        ("Step 5: Your turn", """
            <p>You can play all the cards that agree with the pile. If you draw a card, you can play only that card, or pass:</p>
            <pre><code class="language-javascript">{{fn:yourPlayable}}</code></pre>
        """),
        ("Step 6: The computer players", """
            <p>The computer gives a value to each card that it can play, and plays the best card. It plays the suit that it has the most cards of. Then it can follow on its next turn. It plays expensive cards first. It keeps its 8s for when no other card agrees. It plays a 2 or a queen to stop a player who almost won:</p>
            <pre><code class="language-javascript">{{fn:chooseCard}}

{{fn:chooseSuitFor}}</code></pre>
            <p>In tests, the same plan also played your seat. All of 60 games went to the end, and all 52 cards were always in the deck, the pile or a hand.</p>
        """),
        ("Step 7: Scoring", """
            <p>The winner of a round receives the points of the cards in the other hands. An 8 in your hand at the end costs 50, so it is good to play your 8s. These functions count the points:</p>
            <pre><code class="language-javascript">{{fn:cardPoints}}

{{fn:endRound}}</code></pre>
        """),
    ],
    "test": [
        "Play an 8, and select a suit. Make sure that the computer plays that suit, or an 8.",
        "When you cannot play a card, draw a card. If it agrees with the pile, play it. If not, pass.",
        "With action cards on, play a 2, a queen and an ace against two computers.",
        "Play until the deck is empty. Make sure that the pile becomes the new deck.",
        "Play to 100 points.",
    ],
    "try": [
        "Permit a player to answer a 2 with a 2. Then the next player draws four cards.",
        "Add a hint button that shows the card that the computer plays in your position.",
        "Show the deal. The cards fly one at a time from the deck to the hands.",
    ],
    "app": "In Crazy Eights, you touch the cards to play, so the game works well on a phone.",
}
