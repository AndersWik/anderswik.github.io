"""The tutorial for five-in-a-row. Build it with: python3 _scripts/make-tutorial.py five-in-a-row"""

SPEC = {
    "slug": "five-in-a-row", "number": "12", "title": "Five in a Row",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "gomoku", "luffarschack", "computer player", "ai", "score", "open ends", "pseudo-element", "nth-child", "radial-gradient", "css grid"],
    "keep_finished": True,
    "intro": [
        "Two players, black and white, take turns placing a stone where the lines cross on a 15 by 15 board. The first to get five or more in a row, across, down or diagonally, wins. The game is also called Gomoku, and in Sweden luffarschack, where it is played with X and O on squared paper. 15 by 15 is the standard board.",
        "It is <a href=\"/tutorials/web/tic-tac-toe/\">Tic Tac Toe</a> on a big board, and the check for a row is the same as in <a href=\"/tutorials/web/four-in-a-row/\">Four in a Row</a>, just with five. The new parts are drawing a board where the stones go on the lines, not in the squares, and a computer for a board too big to look ahead on.",
    ],
    "steps": [
        ("Step 1: The page", """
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
            <p><code>&lt;details&gt;</code> is a box the browser opens and closes by itself when you click its <code>&lt;summary&gt;</code>. It needs no JavaScript at all, so it is a good place for the rules.</p>
        """),
        ("Step 2: Stones on the lines", """
            <p>In Four in a Row every piece sat in a square. Here the stones go where the lines cross. The trick: make a grid of 15 by 15 points as usual, and let every point draw a short line across and a short line down through its middle. Side by side, the short lines join up into the board's lines, and they cross exactly in the middle of each point, where the stone goes.</p>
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
            <p><code>::before</code> and <code>::after</code> are two extra boxes CSS can add to any element, without any HTML. With <code>content: ""</code> they are empty, and <code>position: absolute</code> places them inside the point.</p>
            <p>At the edge of the board, the lines must stop in the middle of the point, not go on to its edge. <code>nth-child</code> finds the points at the edges by their place among the 225:</p>
            <pre><code class="language-css">.point:nth-child(15n + 1)::before { left: 50%; }
            .point:nth-child(15n)::before { right: 50%; }
            .point:nth-child(-n + 15)::after { top: 50%; }
            .point:nth-last-child(-n + 15)::after { bottom: 50%; }</code></pre>
            <p><code>15n + 1</code> is 1, 16, 31...: the first point of every row, the left edge. <code>15n</code> is 15, 30, 45...: the right edge. <code>-n + 15</code> is 15, 14, 13... down to 1: the top row. <code>nth-last-child</code> counts from the end instead, so <code>nth-last-child(-n + 15)</code> is the bottom row.</p>
            <p>The five small dots, like on a Go board, are a <code>radial-gradient</code> that is dark in the very middle of the point:</p>
            <pre><code class="language-css">.point.star {
                background-image: radial-gradient(circle, #5a4320 0 14%, transparent 16%);
            }</code></pre>
        """),
        ("Step 3: The stones", """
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
            <p><code>z-index: 1</code> puts the stone on top of the lines. A gradient that is light up to the left and dark further out, and a small shadow, make it look round.</p>
            <p>On a big board it can be hard to see where the other player just played, so the last stone gets a small red dot. <code>play</code> takes the class <code>last</code> off the stone before, and puts it on the new one:</p>
            <pre><code class="language-javascript">if (lastMove) {
                points[lastMove[0]][lastMove[1]].firstChild.classList.remove("last");
            }
            const stone = document.createElement("div");
            stone.className = "stone " + (player === 1 ? "black" : "white") + " last";
            points[row][col].appendChild(stone);
            lastMove = [row, col];</code></pre>
        """),
        ("Step 4: Five in a row", """
            <p>This is the check from Four in a Row. <code>lineFrom</code> walks from a point in one direction as long as the stones are the same color. <code>findWin</code> looks both ways in each of the four directions:</p>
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
            <p>One change: <code>lineFrom</code> and <code>findWin</code> now get <code>who</code>, the color to look for, instead of reading it from the board. Then the computer can ask "would a black stone here make five?" for a point that is still empty.</p>
        """),
        ("Step 5: Where to look", """
            <p>The board has 225 points. A stone far away from all the others does nothing, so the computer only looks at free points near a stone:</p>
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
            <p>The same three rules as the easy computer in <a href="/tutorials/web/four-in-a-row-ai/">Four in a Row vs computer</a>: win if you can, block if the human is about to win, otherwise play somewhere next to a stone. It only sees a five when it is one move away, so it is easy to beat with a row of three that is open at both ends.</p>
        """),
        ("Step 7: Open ends", """
            <p>In Four in a Row the hard computer looked five moves ahead with minimax. Here there are often 50 or more points to choose from, so five moves ahead would be hundreds of millions of boards. Instead the hard computer gives every point a score, and the secret is in the ends of a line.</p>
            <p>Four in a row with both ends free can't be stopped: block one end, and the other player plays the other. Four with one end blocked is only a threat that you must answer. And a line blocked at both ends can never become five, so it is worth nothing:</p>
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
            <p>An open three scores the same as a closed four: both force the other player to answer.</p>
        """),
        ("Step 8: Scoring a point", """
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
            <p>For each direction: imagine a stone on the point, count the line it would be part of, and look at the point just past each end. <code>isOpen</code> gives 1 or 0, so adding them up gives 0, 1 or 2 open ends. A point that makes two open threes at once gets 2000, more than one open three. That is a "fork", and it usually wins.</p>
            <p>A good point is good for two reasons: the lines it makes for the computer, and the lines it takes away from the human. So the hard computer scores each point both ways:</p>
            <pre><code class="language-javascript">// Making your own lines is a little better than stopping theirs,
            // so a win always comes before a block.
            const score = scorePoint(row, col, COMPUTER) + 0.9 * scorePoint(row, col, HUMAN);</code></pre>
            <p>If several points get the same score, it picks one of them at random, so it doesn't play the same game every time. Every move takes about a millisecond. In tests, the hard computer beat the easy one in every game.</p>
        """),
    ],
    "test": [
        "Make an open three against the easy computer, and win.",
        "Try the same against the hard computer: it blocks it.",
        "Make four with one end blocked, and see the computer block the other end.",
        "Get five in a row at the edge of the board and in a corner.",
        "Get six in a row by filling the gap between a two and a three. It should count.",
        "Press New game while the computer is thinking.",
    ],
    "try": [
        "Lines with a gap, like two stones, a free point and two more, are just as dangerous as four. Teach <code>scorePoint</code> to see them.",
        "Black has an advantage from playing first. In the game Renju, black may not make two open threes at once. Add that rule.",
        "Play with X and O on squared paper instead, like luffarschack: the stones in the squares, as in Tic Tac Toe.",
        "Let the hard computer look two moves ahead: for its best few points, what is the human's best answer?",
    ],
    "app": "Five in a Row needs no keyboard, so it works well on a phone.",
}
