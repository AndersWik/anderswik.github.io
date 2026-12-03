"""The tutorial for backgammon. Build it with: python3 _scripts/make-tutorial.py backgammon"""

SPEC = {
    "slug": "backgammon", "number": "21", "title": "Backgammon",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "canvas", "backgammon", "board game", "dice", "rules", "recursion",
                 "memo", "Map", "Set", "computer player", "evaluation", "probability", "web audio"],
    "intro": [
        "Backgammon is one of the oldest board games. Each player has 15 checkers. The player moves them round the board and off it, as fast as possible, by the roll of two dice. On the way, you can hit the single checkers of the other player, and send them back to the start. You can also make walls that the other player cannot go past.",
        "The moves are simple, but the rules for the permitted moves are not. You must use the two dice if you can. If you can use only one die, you must use the larger die. A checker on the bar must come in first.",
        "This tutorial writes each rule as a small function. Then it uses them two times. They show you where you can move, and the computer uses them to examine each possible turn.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>backgammon.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is one canvas, with the score above it and the buttons below it. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The canvas is 660 by 520 pixels, and becomes smaller to fit a phone. Step 6 changes a click back into canvas pixels:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: Points and pips", """
            <p>The board is a list of 24 numbers, one for each point. White checkers are plus, and black checkers are minus. But each player counts the points from the side of that player, and moves from the 24 point to the 1 point. For this reason, the rules are much simpler in the numbers of the player, the <em>pips</em>. Two small functions change one into the other:</p>
            <pre><code class="language-javascript">{{fn:index}}

{{fn:pipOf}}

{{fn:own}}</code></pre>
            <p><code>own</code> multiplies by the side, 1 or -1. For this reason, it is always plus for the checkers of the player. Now you can write each rule one time, for "the side", and it works for the two players. For example, this is the start:</p>
            <pre><code class="language-javascript">{{fn:startPosition}}</code></pre>
        """),
        ("Step 3: What one die allows", """
            <p>All the rules for one die are in one function. A checker on the bar must come in first. Other checkers move down by the die, onto a point without two or more checkers of the other side. When all the checkers are home, the player can take them off:</p>
            <pre><code class="language-javascript">{{fn:singleMoves}}</code></pre>
            <p>To bear off, there is one special rule. A die that is larger than necessary, for example a 6 for a checker on the 4 point, can take off only your farthest checker. <code>furtherBack</code> examines this:</p>
            <pre><code class="language-javascript">{{fn:furtherBack}}</code></pre>
        """),
        ("Step 4: A move, and a hit", """
            <p>A move gives a new position, and does not change the old position. This is important later. Undo keeps the old positions, and the computer does thousands of moves without a change to the real board:</p>
            <pre><code class="language-javascript">{{fn:apply}}</code></pre>
            <p>A point with only one checker of the other side, <code>-side</code>, is a blot. When a checker lands there, it hits the blot, and the blot goes to the bar.</p>
        """),
        ("Step 5: Use as many dice as you can", """
            <p>Now comes the difficult rule. You must use the two dice if possible, also if the move that you like makes the second die impossible. For this reason, before the game permits a move, it finds the maximum number of dice that the player can use. It permits only the moves after which the player can use that number of dice:</p>
            <pre><code class="language-javascript">{{fn:maxUse}}</code></pre>
            <p><code>maxUse</code> uses itself. The maximum number of dice after a move is one more than the maximum for the other dice. With a double, there are four dice, and many ways to the same position. For this reason, it keeps each answer in a <code>Map</code>, with a <code>key</code> from the position and the dice. When you take off the last checker, you win the game. For this reason, that counts as the use of all the dice:</p>
            <pre><code class="language-javascript">{{fn:legalMoves}}</code></pre>
            <p>The last part is the rule for when the player can use only one die. It must be the larger die, if that is possible.</p>
        """),
        ("Step 6: Draw the board, and clicks", """
            <p>Each point is a long triangle. Its position comes from the pip of white. 1 to 6 are at the bottom right, 7 to 12 at the bottom left, and the others round the top from left to right:</p>
            <pre><code class="language-javascript">{{fn:pointPlace}}

{{fn:checkerPlace}}</code></pre>
            <p>A stack of more than five checkers becomes tighter, so that it stays on its point. A click goes in the opposite direction, from a position on the canvas to a point, the bar or the tray:</p>
            <pre><code class="language-javascript">{{fn:spotAt}}</code></pre>
            <p>The first click selects a checker. The second click moves it, if <code>legal</code> has that move. Each move first saves the position, for Undo:</p>
            <pre><code class="language-javascript">{{fn:clickAt}}

{{fn:makeMove}}</code></pre>
            <p>When there are no more moves, the turn goes to the other player after a short time. During this time, Undo can take back the last move.</p>
        """),
        ("Step 7: The computer tries every turn", """
            <p>With the rules as functions, the computer can list each full turn that it can play. It does each legal move, and continues from there. Many sequences of the same moves end in the same position. For this reason, the code keeps only one of each:</p>
            <pre><code class="language-javascript">{{fn:turns}}</code></pre>
            <p>Then it gives each new position a value, and selects the best:</p>
            <pre><code class="language-javascript">{{fn:evaluate}}</code></pre>
            <p>The value starts with the race, which is the number of pips ahead. While the checkers can hit each other, it adds the points that it holds. It adds more for points in its home board, and more for a <em>prime</em>, which is points that it holds in a row. A blot costs points. On hard, the cost is the chance of a hit, times the loss. The chance counts the rolls of two dice that can go to the blot:</p>
            <pre><code class="language-javascript">{{fn:shots}}</code></pre>
            <p>17 of the 36 rolls hit a blot 6 pips in front of a checker. These are all the rolls with a 6, plus 5-1, 4-2 and 3-3, 2-2. The easy computer adds much luck to each value. For this reason, it frequently selects a worse turn. When the computers played against each other, hard beat easy in 18 of 20 games, and medium beat easy in 19:</p>
            <pre><code class="language-javascript">{{fn:chooseTurn}}</code></pre>
        """),
        ("Step 8: Winning", """
            <p>The first player who takes off all 15 checkers wins. If the player who lost took off no checkers, it is a gammon, with the value 2. If that player also has a checker on the bar or in the home of the winner, it is a backgammon, with the value 3:</p>
            <pre><code class="language-javascript">{{fn:points}}</code></pre>
        """),
    ],
    "test": [
        "Start a game and roll. Make sure that the rings show the checkers that can move. Select one. Make sure that the points show where it can go.",
        "Give the computer a chance to hit your checker. Make sure that your checker goes to the bar. It must come in first, so the game must select it automatically.",
        "In the console, prepare a position where one die, if you use it first, blocks the other die. Make sure that <code>legalMoves</code> permits only the sequence that uses the two dice.",
        "Bear off with a die that is larger than necessary. Make sure that it works only for your farthest checker.",
        "In the console, make the computers play against each other, with <code>chooseTurn</code> for the two sides. Make sure that each game ends, and that hard beats easy.",
    ],
    "try": [
        "Add the doubling cube. Before a roll, a player can offer to double the stakes. The other player must accept, or lose the game.",
        "Play a match to 5 or 7 points, and save the score in <code>localStorage</code>.",
        "Make the hard computer look ahead. For each of its turns, examine all 21 rolls of your answer, and count your best answer.",
        "Slide the checkers from point to point, not jump, with <code>requestAnimationFrame</code>.",
    ],
    "app": "In Backgammon, you click to play, so the game also works on a phone. But the board is easier to use on a larger screen.",
}
