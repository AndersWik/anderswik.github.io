"""The tutorial for baccarat. Build it with: python3 _scripts/make-tutorial.py baccarat"""

SPEC = {
    "slug": "baccarat", "number": "07", "title": "Baccarat",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "cards", "baccarat", "modulo", "rules as code", "setTimeout", "animation-delay", "data attributes", "dataset", "querySelector", "localStorage"],
    "intro": [
        "In Baccarat, you do not play a hand. The dealer deals two hands, the <strong>Player</strong> and the <strong>Banker</strong>. You bet on the hand that wins, or on a <strong>tie</strong>. The hand nearest to 9 wins.",
        "After the deal, there are no decisions. Fixed rules give the conditions for a third card. For this reason, it is a good game to learn how to change rules into code. The cards are the same as in <a href=\"/tutorials/web/video-poker/\">Video Poker</a> and <a href=\"/tutorials/web/casino-war/\">Casino War</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>baccarat.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The three boxes for the bets are buttons with a <code>data-bet</code> attribute. Attributes that start with <code>data-</code> are for your own use. The JavaScript reads them as <code>button.dataset.bet</code>, so one click handler works for the three buttons. They are in a grid of three equal columns:</p>
            <pre><code class="language-css">{{css:.spots}}</code></pre>
            <p>The other CSS, for the felt, the chip and the cards, is the same as in the other casino games. It is in the complete page below.</p>
        """),
        ("Step 2: The value of a hand", """
            <p>Aces count 1, the 2 to 9 count their number, and the 10s and picture cards count 0:</p>
            <pre><code class="language-javascript">{{fn:points}}</code></pre>
            <p>Only the last digit of the total counts. For this reason, 7 + 6 = 13 is 3. The <code>%</code> operator gives the remainder of a division. The remainder of a division by 10 is the last digit:</p>
            <pre><code class="language-javascript">{{fn:total}}</code></pre>
        """),
        ("Step 3: The third card", """
            <p>The two hands receive two cards. If one hand has 8 or 9, which is a "natural", no hand receives more cards. If not, the player takes a third card on 0 to 5. The rule for the banker is the difficult rule. It uses the total of the banker, and the third card of the player:</p>
            <table class="table table-sm w-auto">
              <tr><th>Banker has</th><th>Banker takes a card if the third card of the player is</th></tr>
              <tr><td>0, 1, 2</td><td>all cards</td></tr>
              <tr><td>3</td><td>all cards but 8</td></tr>
              <tr><td>4</td><td>2 to 7</td></tr>
              <tr><td>5</td><td>4 to 7</td></tr>
              <tr><td>6</td><td>6 or 7</td></tr>
              <tr><td>7</td><td>never</td></tr>
            </table>
            <p>It is easy to change such a table into code, with one <code>if</code> for each row:</p>
            <pre><code class="language-javascript">{{fn:bankerDraws}}</code></pre>
            <p>If the player did not take a third card, <code>playerThird</code> is <code>null</code>. Then the banker uses the same rule as the player.</p>
        """),
        ("Step 4: Deal a round", """
            <p>This function plays a round:</p>
            <pre><code class="language-javascript">{{fn:playRound}}</code></pre>
            <p>The code plays all the round immediately, before it shows something. <code>order</code> records the hand of each card, in the sequence of the deal. For this reason, the code can show the cards one at a time after this.</p>
        """),
        ("Step 5: One card after the other", """
            <p>This code shows the cards:</p>
            <pre><code class="language-javascript">{{js:const round |}, wait);}}</code></pre>
            <p>The animation of each card starts <code>CARD_TIME</code> seconds after the card before it. <code>setTimeout</code> waits until the last card turns over. Then it shows the hand that won. If the result comes first, the game is less fun.</p>
        """),
        ("Step 6: The winner, and the payment", """
            <p>This function finds the winner and pays:</p>
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
            <p>The banker wins a little more frequently than the player, because of its rule for the third card. For this reason, a banker bet pays only 0.95 times the bet. The casino keeps 5 percent. <code>Math.floor</code> rounds down, so a bet of 10 wins 9. On a tie, the game gives back a bet on Player or Banker.</p>
            <p><code>document.querySelector('.spot[data-bet="banker"]')</code> finds the box with that <code>data-bet</code>, to light it.</p>
        """),
        ("Step 7: The chip", """
            <p>The chip shows on the box that you selected, with your bet on it. It is a <code>span</code>. The code adds it to the selected button, and removes it from the other buttons:</p>
            <pre><code class="language-javascript">{{fn:showChip}}</code></pre>
        """),
    ],
    "test": [
        "Bet on each of the three boxes. Make sure that the chip moves, and shows your bet.",
        "Deal some rounds, and calculate the totals. Count the cards, and keep only the last digit.",
        "Test the rules for the third card with many rounds. In the console, play 200,000 rounds with <code>playRound(newDeck())</code>, and count the winners. The result must be approximately 44.6% player, 45.9% banker and 9.5% tie. These are the real odds of baccarat. With one deck, not eight, a tie is a little more rare. This game gave 44.6%, 46.0% and 9.4%.",
        "Win on Banker with a bet of 10. Make sure that you receive 9, not 10.",
        "Lose all your coins, and load the page again.",
    ],
    "try": [
        "Use eight decks, as a real baccarat table does. Shuffle only when there are few cards.",
        "Add the Player pair and Banker pair side bets. These win if the first two cards of a hand are a pair. They pay 11 times the bet.",
        "Show a row of the last 20 results, as casinos do on a screen next to the table.",
    ],
    "app": "Baccarat does not use a keyboard, so it works well on a phone.",
}
