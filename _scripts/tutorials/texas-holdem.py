"""The tutorial for texas-holdem. Build it with: python3 _scripts/make-tutorial.py texas-holdem"""

SPEC = {
    "slug": "texas-holdem", "number": "14", "title": "Texas Hold'em",
    "keywords": ["javascript", "game", "cards", "poker", "texas hold'em", "hand ranking", "compare lists",
                 "combinations", "betting rounds", "side pots", "Monte Carlo simulation", "pot odds",
                 "computer players", "percent positions", "localStorage"],
    "intro": [
        "Texas Hold'em is the poker that you see on TV. Each player receives two cards that only that player sees. Five cards come face up in the middle, for all players. First three cards come (the <strong>flop</strong>), then one (the <strong>turn</strong>), and then one more (the <strong>river</strong>).",
        "There is a round of bets before the flop, and after each new card. The best five cards from your two cards and the five cards in the middle win.",
        "You play against 1, 3 or 5 computer players. The cards are the same as in <a href=\"/tutorials/web/video-poker/\">Video Poker</a>. But now the hand ranking must also decide ties. The next card, the <strong>kicker</strong>, decides between two pairs of kings. The large new parts are:",
        "<ul><li>The rules for the bets.</li><li>How to share the pot when a player is all in.</li><li>Computer players that calculate their chances. They play the hand to the end hundreds of times.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>texas-holdem.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the seats and the cards. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The table is an oval. <code>border-radius: 50% / 50%</code> changes a rectangle into an ellipse. <code>aspect-ratio</code> keeps its shape on all screens. The font size changes with the screen. All the items on the table have sizes in <code>em</code>, so they change with the font size:</p>
            <pre><code class="language-css">{{css:.felt}}</code></pre>
            <p>The position of each seat on the table is in percent, with its middle on the point. For this reason, the same numbers work on a phone and on a large screen:</p>
            <pre><code class="language-css">{{css:.seat}}</code></pre>
        """),
        ("Step 2: The players and the seats", """
            <p>This function makes a player:</p>
            <pre><code class="language-javascript">{{fn:newPlayer}}</code></pre>
            <p><code>bet</code> is the bet of a player in this round. <code>total</code> is the quantity that the player put in during the full hand. The pot is the sum of all the totals. <code>allIn</code> is a player with no chips. This player cannot bet more, but is in the hand.</p>
            <p>The positions of the seats change with the number of players. You are always at the bottom, and the turn goes round clockwise:</p>
            <pre><code class="language-javascript">{{js:const SEAT_PLACES = {|};}}</code></pre>
        """),
        ("Step 3: The score of a hand", """
            <p>In Video Poker, the type of hand was sufficient. Here, two players can both have a pair. Then the higher pair wins. If the pairs are the same, the highest other card wins. For this reason, a hand has a score that is a list of numbers. First comes the type of hand, and then the ranks that decide, in sequence:</p>
            <pre><code class="language-javascript">{{fn:score5}}</code></pre>
            <p>A full house of nines over fours is <code>[6, 9, 4]</code>. A pair of queens with A, 9, 7 is <code>[1, 12, 14, 9, 7]</code>. The code sorts the groups by size first, and then by rank. This puts the ranks in the sequence that decides. The code compares two scores one number at a time, as words in a dictionary:</p>
            <pre><code class="language-javascript">{{fn:compare}}</code></pre>
        """),
        ("Step 4: The best five of seven", """
            <p>A player has seven cards, two own cards and five in the middle. There are 21 ways to select five cards, the same as the ways to leave out two. The code examines all of them, and keeps the best:</p>
            <pre><code class="language-javascript">{{fn:bestScore}}</code></pre>
        """),
        ("Step 5: Start a hand", """
            <p>This function starts a hand:</p>
            <pre><code class="language-javascript">{{fn:startHand}}</code></pre>
            <p>The dealer button moves one seat in each hand. The two players after it must bet the <strong>blinds</strong> before they see their cards. For this reason, there is always something to win. With only two players, the dealer is the small blind, as in real poker. The blinds increase each 10 hands, so that a game does not continue without an end.</p>
        """),
        ("Step 6: A round of bets", """
            <p>Each player, in turn, folds, checks, calls or raises. This function does the action:</p>
            <pre><code class="language-javascript">{{fn:act}}</code></pre>
            <p>A raise must be equal to or larger than the last raise in the round. After a raise, all the other players must answer it. For this reason, they all have <code>acted = false</code> again. The round ends when each player who can bet has acted, and has the same bet as the other players:</p>
            <pre><code class="language-javascript">{{fn:nextTurn}}</code></pre>
        """),
        ("Step 7: The next cards", """
            <p>This function ends a round of bets:</p>
            <pre><code class="language-javascript">{{fn:endRound}}</code></pre>
            <p>The bets go into the pot, and the dealer deals the next cards. A real dealer first "burns" a card, and puts it to the side without a look at it. For this reason, no player can cheat with the top card. If all players but one are all in, no player can bet. Then the dealer deals the other cards one at a time, with a pause, and the game shows the hands.</p>
        """),
        ("Step 8: Side pots", """
            <p>A player who is all in can win from each player only the same quantity that this player put in. For example, you are all in with 50, and two other players bet 200 each. Then there is a main pot of 150, with 50 from each player, and all three can win it. There is also a side pot of 300, and only the other two players can win it. The code shares the pot in layers:</p>
            <pre><code class="language-javascript">{{fn:sharePots}}</code></pre>
            <p>In each turn of the loop, the smallest quantity of the players in the hand makes the next layer. The chips of players who folded are also in the layers, but these players cannot win them.</p>
        """),
        ("Step 9: The computer players", """
            <p>How good are two cards? The computer does not use a large table of odds. It plays the hand to the end 300 times, with random cards for the middle and for the other players. It counts the number of wins. The name of this method is <strong>Monte Carlo simulation</strong>, from the casino:</p>
            <pre><code class="language-javascript">{{fn:chanceToWin}}</code></pre>
            <p>Then it compares its chance with the <strong>pot odds</strong>. If it must call 10 to win a pot of 30, the call is a quarter of the pot after the call. For this reason, a call pays over a long time if it wins more than one time in four:</p>
            <pre><code class="language-javascript">{{fn:botChoice}}</code></pre>
            <p>Each computer player has its own style. A careful player must have better cards to call or raise. A bold player raises more frequently, and sometimes bluffs.</p>
        """),
        ("Step 10: Your buttons", """
            <p>The buttons change with the condition. They show Check or Call, Bet or Raise, and the permitted quantity:</p>
            <pre><code class="language-javascript">{{fn:showButtons}}</code></pre>
            <p>You can raise from the smallest permitted raise up to all your chips, in steps of the big blind. If you do not have sufficient chips for a full raise, only All in is available.</p>
        """),
    ],
    "test": [
        "In the console, test the hand ranking with hands that you make. Test the difficult hands. A 2 3 4 5 is the lowest straight. A pair of queens with an ace beats a pair of queens with a king. The same cards in different suits are a tie. This game had a test with ten such pairs of hands.",
        "Deal 20,000 random hands of seven cards, and count each type with <code>bestScore</code>. Approximately 44% must be a pair, 23.5% two pair, 4.6% a straight, 3% a flush and 2.6% a full house. These are the real odds, and this game gave all of them.",
        "Test <code>chanceToWin</code>. Two aces must win approximately 85% against one player, and 7 2 approximately 35%.",
        "Test the side pots with three players that you make, as in step 8. The player who is all in with 50 and the best hand must win 150. The best of the other two players must win the other 300.",
        "Make the computer also play your seat, for many hands. Make sure that the sum of the chips of all the players is always the same, 300 each.",
        "Play a game to the end. Between hands, load the page again. Make sure that the chips are there.",
    ],
    "try": [
        "Show the last actions in a list below the table. Then you can see the actions that occurred while you were away.",
        "Make the computer players record how you play. If you bluff frequently, they call more.",
        "After you win without a showdown, add a \"Show hand\" button. Then you can show your cards, or keep them secret.",
    ],
    "app": "Texas Hold'em does not use a keyboard, so it works well on a phone. But it is best on a larger screen.",
}
