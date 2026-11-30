"""The tutorial for texas-holdem. Build it with: python3 _scripts/make-tutorial.py texas-holdem"""

SPEC = {
    "slug": "texas-holdem", "number": "14", "title": "Texas Hold'em",
    "keywords": ["javascript", "game", "cards", "poker", "texas hold'em", "hand ranking", "compare lists",
                 "combinations", "betting rounds", "side pots", "Monte Carlo simulation", "pot odds",
                 "computer players", "percent positions", "localStorage"],
    "intro": [
        "Texas Hold'em is the poker you see on TV. Everyone gets two cards that only they see, and five cards come face up in the middle, for everyone to use: three (the <strong>flop</strong>), then one (the <strong>turn</strong>), then one more (the <strong>river</strong>). There is a round of betting before the flop and after each new card, and the best five cards out of your two and the five in the middle win.",
        "You play against 1, 3 or 5 computer players. The cards are the ones from <a href=\"/tutorials/web/video-poker/\">Video Poker</a>, but the hand ranking must now break ties: two pairs of kings are told apart by the next card, the <strong>kicker</strong>. The big new parts are the rules for betting, sharing the pot when someone is all in, and computer players that work out their chances by playing the rest of the hand hundreds of times.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>texas-holdem.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The seats and cards are made by JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The table is an oval: <code>border-radius: 50% / 50%</code> rounds a rectangle into an ellipse. <code>aspect-ratio</code> keeps its shape on any screen, and the font size grows and shrinks with the screen, so everything on the table, sized in <code>em</code>, grows and shrinks with it:</p>
            <pre><code class="language-css">{{css:.felt}}</code></pre>
            <p>Each seat is placed on the table in percent, with its middle on the point, so the same numbers work on a phone and on a big screen:</p>
            <pre><code class="language-css">{{css:.seat}}</code></pre>
        """),
        ("Step 2: The players and the seats", """
            <pre><code class="language-javascript">{{fn:newPlayer}}</code></pre>
            <p><code>bet</code> is what a player has bet in this round, and <code>total</code> what they have put in during the whole hand: the pot is all the totals. <code>allIn</code> is a player with no chips left, who can't bet any more but is still in the hand.</p>
            <p>Where the seats go depends on how many players there are. You are always at the bottom, and the turn goes round clockwise:</p>
            <pre><code class="language-javascript">{{js:const SEAT_PLACES = {|};}}</code></pre>
        """),
        ("Step 3: Scoring a hand", """
            <p>In Video Poker it was enough to know what kind of hand you had. Here two players can both have a pair, and then the higher pair wins, and if the pairs are the same, the highest other card. So a hand gets a score that is a list of numbers: first the kind of hand, then the ranks that decide, in order:</p>
            <pre><code class="language-javascript">{{fn:score5}}</code></pre>
            <p>A full house of nines over fours is <code>[6, 9, 4]</code>. A pair of queens with A, 9, 7 is <code>[1, 12, 14, 9, 7]</code>. Sorting the groups by size first, then by rank, puts the ranks in the order that decides. Two scores are compared number by number, like words in a dictionary:</p>
            <pre><code class="language-javascript">{{fn:compare}}</code></pre>
        """),
        ("Step 4: The best five of seven", """
            <p>A player has seven cards to choose from: two of their own and five in the middle. There are 21 ways to pick five, the same as the ways to leave two out. We try them all and keep the best:</p>
            <pre><code class="language-javascript">{{fn:bestScore}}</code></pre>
        """),
        ("Step 5: Starting a hand", """
            <pre><code class="language-javascript">{{fn:startHand}}</code></pre>
            <p>The dealer button moves one seat each hand. The two players after it must bet the <strong>blinds</strong> before seeing their cards, so there is always something to win. With only two players left, the dealer is the small blind, as in real poker. The blinds go up every 10 hands, so a game doesn't go on forever.</p>
        """),
        ("Step 6: A round of betting", """
            <p>Each player in turn folds, checks, calls or raises:</p>
            <pre><code class="language-javascript">{{fn:act}}</code></pre>
            <p>A raise must be at least as big as the last raise in the round. And after a raise, everyone must answer it, so all the others get <code>acted = false</code> again. The round is over when everyone who can still bet has acted and has bet as much as the rest:</p>
            <pre><code class="language-javascript">{{fn:nextTurn}}</code></pre>
        """),
        ("Step 7: The next cards", """
            <pre><code class="language-javascript">{{fn:endRound}}</code></pre>
            <p>The bets go into the pot, and the next cards are dealt. A real dealer "burns" a card first, putting it aside unseen, so nobody can cheat by seeing the top card. If everyone but one is all in, there is nobody to bet against, so the rest of the cards are dealt one at a time, with a pause, and the hands are shown.</p>
        """),
        ("Step 8: Side pots", """
            <p>A player who is all in can only win as much from each player as they put in themselves. Say you are all in with 50, and two others bet 200 each. Then there is a main pot of 150, 50 from each, that all three can win, and a side pot of 300 that only the other two can win. The pot is shared out in layers:</p>
            <pre><code class="language-javascript">{{fn:sharePots}}</code></pre>
            <p>Each time round the loop, the smallest amount any player still in the hand has left makes the next layer. Folded players' chips are in the layers too, but they can't win them.</p>
        """),
        ("Step 9: The computer players", """
            <p>How good are two cards? Instead of a big table of odds, the computer plays the rest of the hand 300 times, with random cards for the middle and for the other players, and counts how often it wins. This is called a <strong>Monte Carlo simulation</strong>, after the casino:</p>
            <pre><code class="language-javascript">{{fn:chanceToWin}}</code></pre>
            <p>Then it compares its chance to the <strong>pot odds</strong>. If it must call 10 to win a pot of 30, the call is a quarter of the pot after calling, so calling pays off in the long run if it wins more than one time in four:</p>
            <pre><code class="language-javascript">{{fn:botChoice}}</code></pre>
            <p>Each computer player has its own style: a careful one needs better cards to call or raise, and a bold one raises more often, and sometimes bluffs.</p>
        """),
        ("Step 10: Your buttons", """
            <p>The buttons change with the situation: Check or Call, Bet or Raise, and how much is allowed:</p>
            <pre><code class="language-javascript">{{fn:showButtons}}</code></pre>
            <p>You can raise from the smallest raise allowed up to all your chips, in steps of the big blind. If you don't have enough for a full raise, only All in is left.</p>
        """),
    ],
    "test": [
        "Check the hand ranking with hands you make yourself, in the console. The tricky ones: A 2 3 4 5 is the lowest straight, a pair of queens with an ace beats a pair of queens with a king, and the same cards in different suits are a tie. This game was checked with ten such pairs of hands.",
        "Deal 20,000 random seven-card hands, and count each kind with <code>bestScore</code>. About 44% should be a pair, 23.5% two pair, 4.6% a straight, 3% a flush and 2.6% a full house. Those are the real odds; this game got all of them.",
        "Check <code>chanceToWin</code>: two aces should win about 85% against one player, and 7 2 about 35%.",
        "Test the side pots with three made-up players, as in step 8: all in with 50 and the best hand should win 150, and the best of the other two the other 300.",
        "Let the computer play your seat too, for many hands. The chips of all the players should always add up to the same: 300 each.",
        "Play a game to the end, and reload the page between hands: the chips should still be there.",
    ],
    "try": [
        "Show the last few actions in a list under the table, so you can see what happened while you were away.",
        "Make the computer players remember how you play: if you bluff a lot, they call more.",
        "Add a \"Show hand\" button after you win without a showdown, to show your cards anyway, or keep them secret.",
    ],
    "app": "Texas Hold'em needs no keyboard, so it works well on a phone, but it is best on a bigger screen.",
}
