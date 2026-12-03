"""The tutorial for five-in-a-row. Build it with: python3 _scripts/make-tutorial.py five-in-a-row"""

SPEC = {
    "slug": "five-in-a-row", "number": "12", "title": "Five in a Row",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "gomoku", "luffarschack", "computer player", "ai", "score", "open ends", "pseudo-element", "nth-child", "radial-gradient", "css grid"],
    "keep_finished": True,
    "intro": [
        "Two players, black and white, in turn put a stone where the lines cross on a 15 by 15 board. The first player with five or more in a row, across, down or diagonally, wins. Other names of the game are Gomoku, and in Sweden luffarschack. In Sweden, players use X and O on squared paper. 15 by 15 is the standard board.",
        "It is <a href=\"/tutorials/web/tic-tac-toe/\">Tic Tac Toe</a> on a large board. The test for a row is the same as in <a href=\"/tutorials/web/four-in-a-row/\">Four in a Row</a>, but with five. The new parts are:",
        "<ul><li>A board where the stones are on the lines, not in the squares.</li><li>A computer for a board that is too large to look ahead.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Five in a Row&lt;/h1&gt;
            &lt;div id="board"&gt;&lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;
            &lt;p&gt;
              &lt;label for="mode"&gt;Play against:&lt;/label&gt;
              &lt;select id="mode"&gt;
                &lt;option value="pvp"&gt;A friend&lt;/option&gt;
                &lt;option value="easy" selected&gt;The computer (easy)&lt;/option&gt;
                &lt;option value="hard"&gt;The computer (hard)&lt;/option&gt;
              &lt;/select&gt;
            &lt;/p&gt;
            &lt;details class="rules"&gt;
              &lt;summary&gt;How to play&lt;/summary&gt;
              &lt;ul&gt;
                &lt;li&gt;...&lt;/li&gt;
              &lt;/ul&gt;
            &lt;/details&gt;</code></pre>
            <p><code>&lt;details&gt;</code> is a box that the browser opens and closes automatically when you click its <code>&lt;summary&gt;</code>. It does not use JavaScript, so it is a good location for the rules.</p>
        """),
        ("Step 2: Stones on the lines", """
            <p>In Four in a Row, each piece was in a square. Here, the stones go where the lines cross. The method is to make a grid of 15 by 15 points as usual. Each point draws a short line across, and a short line down, through its middle. Next to each other, the short lines join and make the lines of the board. They cross exactly in the middle of each point, where the stone goes:</p>
            <pre><code class="language-css">.point {
                position: relative;
                aspect-ratio: 1;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
            }

            .point::before,
            .point::after {
                content: "";
                position: absolute;
                background-color: #5a4320;
            }

            /* The line across... */
            .point::before {
                top: 50%;
                left: 0;
                right: 0;
                height: 1px;
            }

            /* ...and the line down. */
            .point::after {
                left: 50%;
                top: 0;
                bottom: 0;
                width: 1px;
            }</code></pre>
            <p><code>::before</code> and <code>::after</code> are two more boxes that CSS can add to any element, without HTML. With <code>content: ""</code>, they are empty. <code>position: absolute</code> puts them in the point.</p>
            <p>At the edge of the board, the lines must stop in the middle of the point, and not continue to its edge. <code>nth-child</code> finds the points at the edges by their position in the 225 points:</p>
            <pre><code class="language-css">.point:nth-child(15n + 1)::before { left: 50%; }
            .point:nth-child(15n)::before { right: 50%; }
            .point:nth-child(-n + 15)::after { top: 50%; }
            .point:nth-last-child(-n + 15)::after { bottom: 50%; }</code></pre>
            <p><code>15n + 1</code> is 1, 16, 31..., the first point of each row, which is the left edge. <code>15n</code> is 15, 30, 45..., the right edge. <code>-n + 15</code> is 15, 14, 13... down to 1, the top row. <code>nth-last-child</code> counts from the end. For this reason, <code>nth-last-child(-n + 15)</code> is the bottom row.</p>
            <p>The five small dots, as on a Go board, are a <code>radial-gradient</code> that is dark in the exact middle of the point:</p>
            <pre><code class="language-css">.point.star {
                background-image: radial-gradient(circle, #5a4320 0 14%, transparent 16%);
            }</code></pre>
        """),
        ("Step 3: The stones", """
            <p>This is the CSS for the stones:</p>
            <pre><code class="language-css">.stone {
                position: relative;
                z-index: 1;
                width: 88%;
                aspect-ratio: 1;
                border-radius: 50%;
                box-shadow: 1px 2px 2px rgba(0, 0, 0, 0.45);
            }

            .stone.black {
                background-image: radial-gradient(circle at 35% 30%, #666666, #111111 55%);
            }

            .stone.white {
                background-image: radial-gradient(circle at 35% 30%, #ffffff, #d6d6d6 70%);
            }</code></pre>
            <p><code>z-index: 1</code> puts the stone on top of the lines. A gradient that is light at the top left and dark farther out, and a small shadow, make it look round.</p>
            <p>On a large board, it can be difficult to see the last move of the other player. For this reason, the last stone has a small red dot. <code>play</code> removes the class <code>last</code> from the stone before, and puts it on the new stone:</p>
            <pre><code class="language-javascript">if (lastMove) {
                points[lastMove[0]][lastMove[1]].firstChild.classList.remove("last");
            }
            const stone = document.createElement("div");
            stone.className = "stone " + (player === 1 ? "black" : "white") + " last";
            points[row][col].appendChild(stone);
            lastMove = [row, col];</code></pre>
        """),
        ("Step 4: Five in a row", """
            <p>This is the test from Four in a Row. <code>lineFrom</code> goes from a point in one direction while the stones have the same color. <code>findWin</code> looks in the two ways of each of the four directions:</p>
            <pre><code class="language-javascript">function findWin(row, col, who) {
                for (const [dRow, dCol] of DIRECTIONS) {
                    // Look both ways from the new stone.
                    const line = [[row, col]]
                        .concat(lineFrom(row, col, dRow, dCol, who))
                        .concat(lineFrom(row, col, -dRow, -dCol, who));
                    if (line.length &gt;= WIN) {
                        return line;
                    }
                }
                return null;
            }</code></pre>
            <p>There is one change. <code>lineFrom</code> and <code>findWin</code> now receive <code>who</code>, the color to look for. They do not read it from the board. Then the computer can ask "does a black stone here make five?" for a point that is empty.</p>
        """),
        ("Step 5: Where to look", """
            <p>The board has 225 points. A stone far from all the other stones does nothing. For this reason, the computer looks only at empty points near a stone:</p>
            <pre><code class="language-javascript">function candidates(distance) {
                const list = [];
                for (let row = 0; row &lt; SIZE; row++) {
                    for (let col = 0; col &lt; SIZE; col++) {
                        if (grid[row][col] === 0 &amp;&amp; hasNeighbor(row, col, distance)) {
                            list.push([row, col]);
                        }
                    }
                }
                // The first stone goes in the middle.
                return list.length &gt; 0 ? list : [[7, 7]];
            }</code></pre>
        """),
        ("Step 6: The easy computer", """
            <p>This function selects the move of the easy computer:</p>
            <pre><code class="language-javascript">function easyMove() {
                const choices = candidates(1);
                const win = choices.find(function ([r, c]) { return findWin(r, c, COMPUTER); });
                if (win) {
                    return win;
                }
                const block = choices.find(function ([r, c]) { return findWin(r, c, HUMAN); });
                if (block) {
                    return block;
                }
                return randomItem(choices);
            }</code></pre>
            <p>It has the same three rules as the easy computer in <a href="/tutorials/web/four-in-a-row-ai/">Four in a Row vs computer</a>. Win if possible, and block if the human can win with the next move. If not, play next to a stone. It sees a five only one move ahead. For this reason, it is easy to beat with a row of three that is open at the two ends.</p>
        """),
        ("Step 7: Open ends", """
            <p>In Four in a Row, the hard computer looked five moves ahead with minimax. Here, there are frequently 50 or more possible points. Five moves ahead are then hundreds of millions of boards. For this reason, the hard computer gives each point a score. The secret is in the ends of a line.</p>
            <p>You cannot stop four in a row with the two ends empty. If you block one end, the other player plays the other end. Four with one end blocked is only a threat that you must answer. A line blocked at the two ends can never become five, so it has no value:</p>
            <pre><code class="language-javascript">function lineScore(length, openEnds) {
                if (length &gt;= WIN) {
                    return 100000;
                }
                if (openEnds === 0) {
                    return 0;                // blocked at both ends, it can never be five
                }
                const scores = {
                    4: [1000, 10000],        // four: one open end, two open ends
                    3: [100, 1000],
                    2: [10, 100],
                    1: [1, 10]
                };
                return scores[length][openEnds - 1];
            }</code></pre>
            <p>An open three has the same score as a closed four. The two make the other player answer.</p>
        """),
        ("Step 8: The score of a point", """
            <p>This function gives a point its score:</p>
            <pre><code class="language-javascript">function scorePoint(row, col, who) {
                let score = 0;
                for (const [dRow, dCol] of DIRECTIONS) {
                    const forward = lineFrom(row, col, dRow, dCol, who);
                    const back = lineFrom(row, col, -dRow, -dCol, who);
                    const length = 1 + forward.length + back.length;
                    // An end is open if the point after the line is free.
                    const openEnds = isOpen(row + (forward.length + 1) * dRow, col + (forward.length + 1) * dCol)
                        + isOpen(row - (back.length + 1) * dRow, col - (back.length + 1) * dCol);
                    score += lineScore(length, openEnds);
                }
                return score;
            }</code></pre>
            <p>For each direction, the code puts a stone on the point. It counts the line of that stone, and looks at the point immediately past each end. <code>isOpen</code> gives 1 or 0, so the sum is 0, 1 or 2 open ends. A point that makes two open threes at the same time receives 2000, more than one open three. That is a "fork", and it usually wins.</p>
            <p>A good point is good for two reasons. These are the lines that it makes for the computer, and the lines that it takes from the human. For this reason, the hard computer gives each point a score in the two ways:</p>
            <pre><code class="language-javascript">// Making your own lines is a little better than stopping theirs,
            // so a win always comes before a block.
            const score = scorePoint(row, col, COMPUTER) + 0.9 * scorePoint(row, col, HUMAN);</code></pre>
            <p>If many points have the same score, it selects one of them at random. For this reason, it does not play the same game each time. Each move takes approximately one millisecond. In tests, the hard computer beat the easy computer in each game.</p>
        """),
    ],
    "test": [
        "Make an open three against the easy computer, and win.",
        "Do the same against the hard computer. Make sure that it blocks the three.",
        "Make four with one end blocked. Make sure that the computer blocks the other end.",
        "Make five in a row at the edge of the board, and in a corner.",
        "Make six in a row. Fill the gap between a two and a three. Make sure that it counts.",
        "While the computer calculates, push New game.",
    ],
    "try": [
        "Lines with a gap are as dangerous as four. An example is two stones, an empty point and two more stones. Make <code>scorePoint</code> see them.",
        "Black has an advantage because it plays first. In the game Renju, black cannot make two open threes at the same time. Add that rule.",
        "Play with X and O on squared paper, as in luffarschack. Put the marks in the squares, as in Tic Tac Toe.",
        "Make the hard computer look two moves ahead. For its best points, find the best answer of the human.",
    ],
    "app": "Five in a Row does not use a keyboard, so it works well on a phone.",
}
