"""The tutorial for crazy-eights. Build it with: python3 _scripts/make-tutorial.py crazy-eights"""

SPEC = {
    "slug": "crazy-eights", "number": "24", "title": "Crazy Eights",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "cards", "crazy eights", "card game", "turns", "computer players",
                 "strategy", "CSS cards", "setTimeout", "Web Audio", "noise"],
    "intro": [
        "Crazy Eights is an old card game for two to four players, and the ancestor of many shop-bought card games. Play a card of the same suit or rank as the top card of the pile, and get rid of all your cards first. Eights are wild: they go on anything, and the player chooses the suit that must come next.",
        "The cards are the same CSS cards as in <a href=\"/tutorials/web/blackjack/\">Blackjack</a> and <a href=\"/tutorials/web/klondike/\">Klondike</a>. The new parts are taking turns round a table of up to four players, in either direction, and computer players with a simple but sensible plan.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>crazy-eights.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The table has the computer players at the top, the deck and the pile in the middle, and your hand at the bottom. The suit buttons show up after you play an 8:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The cards you can play stand up, with a gold edge:</p>
            <pre><code class="language-css">{{css:.hand .playing-card.can}}</code></pre>
        """),
        ("Step 2: What can be played", """
            <p>The whole rule is one line: an 8, or the suit to play, or the same rank as the top card. The suit to play is kept apart from the top card, as an 8 changes it:</p>
            <pre><code class="language-javascript">{{fn:canPlay}}</code></pre>
            <p>When the deck runs out, the pile is shuffled into a new deck, all but its top card:</p>
            <pre><code class="language-javascript">{{fn:drawCard}}</code></pre>
        """),
        ("Step 3: Turns round the table", """
            <p>The players sit in a ring: you are 0, and the computers 1 to 3. <code>direction</code> is 1, or -1 after an ace. The player some seats along is found with the remainder of a division, so the count goes round from the last player to the first:</p>
            <pre><code class="language-javascript">{{fn:seat}}</code></pre>
            <p>The extra <code>+ n</code> and second remainder are there because JavaScript's <code>%</code> can give a minus number: <code>-1 % 4</code> is -1, not 3.</p>
        """),
        ("Step 4: Playing a card", """
            <p>A card goes from the hand to the pile and sets the suit. After an 8, you choose the suit with the buttons; a computer chooses at once:</p>
            <pre><code class="language-javascript">{{fn:play}}</code></pre>
            <p>Then the card's action, if action cards are on: a 2 makes the next player draw two and miss their turn, a queen skips them, and an ace turns the order round. With only two players, turning round means you play again:</p>
            <pre><code class="language-javascript">{{fn:afterPlay}}</code></pre>
        """),
        ("Step 5: Your turn", """
            <p>You can play any card that fits. If you draw a card, only that card may be played, or you pass:</p>
            <pre><code class="language-javascript">{{fn:yourPlayable}}</code></pre>
        """),
        ("Step 6: The computer players", """
            <p>The computer gives each card it could play a value, and plays the best. It keeps to the suit it has most of, so it can follow on its next turn. It gets rid of expensive cards first, keeps its 8s for when nothing else fits, and plays a 2 or a queen to stop a player who is about to win:</p>
            <pre><code class="language-javascript">{{fn:chooseCard}}

{{fn:chooseSuitFor}}</code></pre>
            <p>In tests where you were played by the same plan, every one of 60 games went to the end, and the 52 cards were always all there: in the deck, the pile or a hand.</p>
        """),
        ("Step 7: Scoring", """
            <p>The winner of a round scores the cards left in the other hands. An 8 left in your hand costs 50, so it pays to play them:</p>
            <pre><code class="language-javascript">{{fn:cardPoints}}

{{fn:endRound}}</code></pre>
        """),
    ],
    "test": [
        "Play an 8, choose a suit, and check that the computer follows it, or plays an 8 itself.",
        "Have nothing to play: draw a card, and play it if it fits, or pass.",
        "Play a 2, a queen and an ace, with action cards on, against two computers.",
        "Play until the deck runs out: the pile should become the new deck.",
        "Play to 100 points.",
    ],
    "try": [
        "Let a 2 be answered with another 2, so the next player draws four.",
        "Add a hint button that shows the card the computer would play in your place.",
        "Show the cards being dealt, flying one by one from the deck to the hands.",
    ],
    "app": "Crazy Eights is played by tapping the cards, so it works well on a phone.",
}
