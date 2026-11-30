"""The tutorial for baccarat. Build it with: python3 _scripts/make-tutorial.py baccarat"""

SPEC = {
    "slug": "baccarat", "number": "07", "title": "Baccarat",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "baccarat", "modulo", "rules as code", "setTimeout", "animation-delay", "data attributes", "dataset", "querySelector", "localStorage"],
    "intro": [
        "In Baccarat you don't play a hand yourself. Two hands are dealt, the <strong>Player</strong> and the <strong>Banker</strong>, and you bet on which one will win, or on a <strong>tie</strong>. The hand closest to 9 wins.",
        "There is nothing to decide once the cards are dealt: fixed rules say when a hand gets a third card. That makes it a good game for learning to turn rules into code. The cards are the ones from <a href=\"/tutorials/web/video-poker/\">Video Poker</a> and <a href=\"/tutorials/web/casino-war/\">Casino War</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>baccarat.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The three boxes to bet on are buttons with a <code>data-bet</code> attribute. Attributes that start with <code>data-</code> are for our own use: the JavaScript reads them as <code>button.dataset.bet</code>, so one click handler works for all three. They are in a grid of three equal columns:</p>
            <pre><code class="language-css">{{css:.spots}}</code></pre>
            <p>The rest of the CSS, the felt, the chip and the cards, is the same as in the other casino games, and is in the complete page below.</p>
        """),
        ("Step 2: What a hand is worth", """
            <p>Aces count 1, the 2 to 9 count what they say, and the 10s and picture cards count 0:</p>
            <pre><code class="language-javascript">{{fn:points}}</code></pre>
            <p>Only the last digit of the total counts: 7 + 6 = 13 is 3. The <code>%</code> operator gives what is left after dividing, and what is left after dividing by 10 is the last digit:</p>
            <pre><code class="language-javascript">{{fn:total}}</code></pre>
        """),
        ("Step 3: The third card", """
            <p>Both hands get two cards. If either has 8 or 9, a "natural", nobody gets more. Otherwise the player takes a third card on 0 to 5. The banker's rule is the tricky one: it depends on the banker's total, and on the player's third card:</p>
            <table class="table table-sm w-auto">
              <tr><th>Banker has</th><th>Banker takes a card if the player's third card is</th></tr>
              <tr><td>0, 1, 2</td><td>anything</td></tr>
              <tr><td>3</td><td>anything but 8</td></tr>
              <tr><td>4</td><td>2 to 7</td></tr>
              <tr><td>5</td><td>4 to 7</td></tr>
              <tr><td>6</td><td>6 or 7</td></tr>
              <tr><td>7</td><td>never</td></tr>
            </table>
            <p>A table like that turns straight into code, one <code>if</code> per row:</p>
            <pre><code class="language-javascript">{{fn:bankerDraws}}</code></pre>
            <p>If the player didn't take a third card, <code>playerThird</code> is <code>null</code>, and the banker plays by the same rule as the player.</p>
        """),
        ("Step 4: Dealing a round", """
            <pre><code class="language-javascript">{{fn:playRound}}</code></pre>
            <p>The whole round is played at once, before anything is shown. <code>order</code> remembers which hand got which card, in the order they were dealt, so they can be shown one at a time afterwards.</p>
        """),
        ("Step 5: One card after the other", """
            <pre><code class="language-javascript">{{js:const round |}, wait);}}</code></pre>
            <p>Each card's animation starts <code>CARD_TIME</code> seconds after the one before. <code>setTimeout</code> waits until the last card has turned over before it shows who won: the result would spoil the fun if it came first.</p>
        """),
        ("Step 6: Who wins, and what it pays", """
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
            <p>The banker wins a little more often than the player, because of its third-card rule. So a banker bet pays only 0.95 times the bet: the casino keeps 5 percent. <code>Math.floor</code> rounds down, so a bet of 10 wins 9. On a tie, a bet on Player or Banker is given back.</p>
            <p><code>document.querySelector('.spot[data-bet="banker"]')</code> finds the box with that <code>data-bet</code>, to light it up.</p>
        """),
        ("Step 7: The chip", """
            <p>The chip shows on the box you chose, with your bet on it. It is a <code>span</code> that is added to the chosen button and taken off the others:</p>
            <pre><code class="language-javascript">{{fn:showChip}}</code></pre>
        """),
    ],
    "test": [
        "Bet on each of the three boxes. The chip should move, and show your bet.",
        "Deal a few rounds and check the totals yourself: count the cards, and keep only the last digit.",
        "Check the third-card rules with many rounds: in the console, play 200,000 rounds with <code>playRound(newDeck())</code> and count who wins. It should be about 44.6% player, 45.9% banker and 9.5% tie, the real odds of baccarat. With one deck instead of eight the tie is a little rarer: this game gave 44.6%, 46.0% and 9.4%.",
        "Win on Banker with a bet of 10. You should get 9, not 10.",
        "Lose all your coins, and reload the page.",
    ],
    "try": [
        "Use eight decks, like a real baccarat table, and only shuffle when the cards run low.",
        "Add the Player pair and Banker pair side bets: the first two cards of a hand are a pair. They pay 11 times the bet.",
        "Show a row of the last 20 results, as casinos do on a screen next to the table.",
    ],
    "app": "Baccarat needs no keyboard, so it works well on a phone.",
}
