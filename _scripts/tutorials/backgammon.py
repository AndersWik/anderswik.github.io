"""The tutorial for backgammon. Build it with: python3 _scripts/make-tutorial.py backgammon"""

SPEC = {
    "slug": "backgammon", "number": "21", "title": "Backgammon",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "canvas", "backgammon", "board game", "dice", "rules", "recursion",
                 "memo", "Map", "Set", "computer player", "evaluation", "probability", "web audio"],
    "intro": [
        "Backgammon is one of the oldest board games there is. Each player has 15 checkers, and races them round the board and off it, moving by the roll of two dice. On the way you can hit the other player's lone checkers and send them back to the start, and build walls they can't get past.",
        "The moves are simple, but the rules about which moves you may make are not: you must use both dice if you can, the bigger die if you can only use one, and a checker on the bar must come in first. This tutorial writes each rule as a small function, and then uses them twice: to show you where you may move, and to let the computer try every turn it could play.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>backgammon.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is one canvas, with the score above it and the buttons below:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The canvas is 660 by 520 pixels, and shrinks to fit a phone. A click is turned back into canvas pixels in Step 6.</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: Points and pips", """
            <p>The board is a list of 24 numbers, one for each point: plus for white checkers, minus for black ones. But each player counts the points from their own side, and moves from their 24 point to their 1 point, so the rules are much simpler in a player's own numbers, their <em>pips</em>. Two small functions turn one into the other:</p>
            <pre><code class="language-javascript">{{fn:index}}

{{fn:pipOf}}

{{fn:own}}</code></pre>
            <p><code>own</code> multiplies by the side, 1 or -1, so it is always plus for the player's own checkers. Now every rule can be written once, for "the side", and works for both players. The start, for example:</p>
            <pre><code class="language-javascript">{{fn:startPosition}}</code></pre>
        """),
        ("Step 3: What one die allows", """
            <p>All the rules for one die are in one function. A checker on the bar must come in first. Others move down by the die, onto a point that isn't blocked by two or more of the other side's. And when all are home, they can be taken off:</p>
            <pre><code class="language-javascript">{{fn:singleMoves}}</code></pre>
            <p>Bearing off has one twist: a die bigger than you need, like a 6 for a checker on the 4 point, may only take off your furthest checker. That's what <code>furtherBack</code> checks:</p>
            <pre><code class="language-javascript">{{fn:furtherBack}}</code></pre>
        """),
        ("Step 4: A move, and a hit", """
            <p>A move gives a new position, and leaves the old one as it was. That matters later: Undo keeps the old positions, and the computer tries thousands of moves without changing the real board:</p>
            <pre><code class="language-javascript">{{fn:apply}}</code></pre>
            <p>A point with just one checker of the other side, <code>-side</code>, is a blot: landing there hits it, and it goes to the bar.</p>
        """),
        ("Step 5: Use as many dice as you can", """
            <p>Now the hard rule. You must use both dice if there is any way to, even if the move you'd like makes the second die impossible. So before a move is allowed, the game checks how many dice could be used at most, and only allows the moves after which that many can still be played:</p>
            <pre><code class="language-javascript">{{fn:maxUse}}</code></pre>
            <p><code>maxUse</code> calls itself: the most dice after a move is one more than the most for the dice that are left. With a double there are four dice, and many ways to the same position, so it remembers each answer in a <code>Map</code>, under a <code>key</code> made of the position and the dice. Taking off the last checker wins the game, so that counts as using every die.</p>
            <pre><code class="language-javascript">{{fn:legalMoves}}</code></pre>
            <p>The last part is the rule for when only one die can be used: it must be the bigger one, if that is possible.</p>
        """),
        ("Step 6: Drawing the board, and clicks", """
            <p>Each point is drawn as a long triangle. Its place comes from white's pip: 1 to 6 at the bottom right, 7 to 12 at the bottom left, and round the top from left to right:</p>
            <pre><code class="language-javascript">{{fn:pointPlace}}

{{fn:checkerPlace}}</code></pre>
            <p>A stack of more than five is squeezed, so it stays on its point. A click goes the other way: from a place on the canvas to a point, the bar or the tray:</p>
            <pre><code class="language-javascript">{{fn:spotAt}}</code></pre>
            <p>The first click picks a checker, the second moves it, if <code>legal</code> has that move. Each move first saves the position, for Undo:</p>
            <pre><code class="language-javascript">{{fn:clickAt}}

{{fn:makeMove}}</code></pre>
            <p>When no move is left, the turn passes after a short wait, so Undo can still take the last move back.</p>
        """),
        ("Step 7: The computer tries every turn", """
            <p>With the rules as functions, the computer can list every whole turn it could play, by trying each legal move and going on from there. Many orders of the same moves end in the same position, so only one of each is kept:</p>
            <pre><code class="language-javascript">{{fn:turns}}</code></pre>
            <p>Then it gives every resulting position a value, and picks the best:</p>
            <pre><code class="language-javascript">{{fn:evaluate}}</code></pre>
            <p>The value starts with the race: how many pips ahead it is. While the checkers can still hit each other, it adds points it has made, more for the ones in its home board, and more for a <em>prime</em>, made points in a row. A blot costs: on hard, by the chance it is hit, times what it would lose. The chance counts the rolls of two dice that could reach it:</p>
            <pre><code class="language-javascript">{{fn:shots}}</code></pre>
            <p>A blot 6 pips in front of a checker is hit by 17 of the 36 rolls: every roll with a 6, plus 5-1, 4-2 and 3-3, 2-2. The easy computer adds a lot of luck to each value, and so often picks a worse turn. When the computers played each other, hard beat easy in 18 of 20 games, and medium beat easy in 19.</p>
            <pre><code class="language-javascript">{{fn:chooseTurn}}</code></pre>
        """),
        ("Step 8: Winning", """
            <p>The first to take off all 15 wins. If the loser hasn't taken off any, it's a gammon, worth 2, and a backgammon, worth 3, if they also still have a checker on the bar or in the winner's home:</p>
            <pre><code class="language-javascript">{{fn:points}}</code></pre>
        """),
    ],
    "test": [
        "Start a game and roll: the glowing rings show which checkers can move. Pick one, and the glowing points show where it can go.",
        "Get hit: your checker should go to the bar, and be picked by itself, since it must come in first.",
        "In the console, set up a position where using one die first blocks the other, and check that <code>legalMoves</code> only allows the order that uses both.",
        "Bear off with a bigger die than you need: it should only work for your furthest checker.",
        "Let the computers play each other in the console, with <code>chooseTurn</code> for both sides: every game should end, and hard should beat easy.",
    ],
    "try": [
        "Add the doubling cube: before rolling, a player may offer to double the stakes, and the other must accept or give up the game.",
        "Play a match to 5 or 7 points, and save the score in <code>localStorage</code>.",
        "Make the hard computer look ahead: for each of its turns, try all 21 rolls you could answer with, and count your best reply.",
        "Slide the checkers from point to point, instead of jumping, with <code>requestAnimationFrame</code>.",
    ],
    "app": "Backgammon is played by clicking, so it works on a phone too, though the board is easier to play on a bigger screen.",
}
