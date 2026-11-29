"""The tutorial for chinese-checkers. Build it with: python3 _scripts/make-tutorial.py chinese-checkers"""

SPEC = {
    "slug": "chinese-checkers", "number": "14", "title": "Chinese Checkers",
    "chapter": "07", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "chinese checkers", "hexagonal grid", "cube coordinates", "svg", "breadth-first search", "queue", "Map", "Set", "greedy", "computer player", "animation"],
    "intro": [
        "Chinese checkers is played on a star with 121 holes, by 2, 3 or 6 players. Each player has ten pieces in one point of the star, and races them to the point on the other side. A piece steps to an empty hole next to it, or jumps over a piece next to it, and may go on jumping as long as it can. Nothing is taken: the pieces of the others are just something to jump over.",
        "It is a board game like <a href=\"/tutorials/web/checkers/\">Checkers</a>, but the board is very different: the holes are on a <strong>hexagonal grid</strong>, where every hole has six neighbours. The new ideas are a neat way to number such a grid, finding every hole a piece can reach with a <strong>breadth-first search</strong>, and drawing the board with SVG.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>chinese-checkers.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is an empty SVG picture; JavaScript draws the star and the holes:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The <code>viewBox</code> says which part of the drawing to show, in the drawing's own units: from -13 to 13 across and -14 to 14 down. The SVG is then scaled to fit the page, so the board works at any size.</p>
        """),
        ("Step 2: Numbering a hexagonal grid", """
            <p>On a square grid, a square is a row and a column. On a hexagonal grid, the trick is to use <em>three</em> numbers, <code>q</code>, <code>r</code> and <code>s</code>, that always add up to 0. They are called <strong>cube coordinates</strong>: imagine a stack of cubes, seen from a corner, and you see hexagons.</p>
            <pre><code class="language-javascript">{{fn:hole}}

            {{fn:distance}}</code></pre>
            <p>Since <code>s</code> is always <code>-q - r</code>, we only need to store two of them. With cube coordinates, everything is simple sums:</p>
            <ul>
                <li><strong>The six neighbours</strong> are the six ways to add 1 to one of the numbers and take 1 from another. That is the list <code>DIRECTIONS</code>.</li>
                <li><strong>The distance</strong> between two holes, in steps, is half of the three differences added up.</li>
                <li><strong>Where to draw a hole</strong> is two short sums:</li>
              </ul>
            <pre><code class="language-javascript">{{fn:pixel}}</code></pre>
        """),
        ("Step 3: A star from two triangles", """
            <p>The star is two big triangles on top of each other: one pointing up and one pointing down. In cube coordinates, a triangle is just "all three numbers at least -4" (or at most 4):</p>
            <pre><code class="language-javascript">{{fn:inStar}}</code></pre>
            <p>Each triangle has 91 holes, and they share a hexagon of 61 in the middle: 91 + 91 - 61 = 121. The six points of the star are where one of the numbers is more than 4, or less than -4, and each has 10 holes. The point on the other side is where the same number is past -4 instead of 4.</p>
        """),
        ("Step 4: Every hole a piece can reach", """
            <p>A piece can step to an empty neighbour, or jump. After a jump it may jump again, from where it landed, in any direction. To find every hole at the end of every chain of jumps, we use a <strong>breadth-first search</strong>, which spreads like water:</p>
            <pre><code class="language-javascript">{{fn:reachable}}</code></pre>
            <ul>
                <li>The <code>queue</code> holds the paths still to look at. We take one from the front with <code>shift()</code>, look at all six jumps from its end, and put every new path at the back with <code>push()</code>.</li>
                <li><code>seen</code> is a <code>Set</code> of the holes already reached. Without it, two pieces next to each other could be jumped back and forth for ever. A Set answers "have I seen this?" at once, however many holes are in it.</li>
                <li>The piece itself has left its hole, so that hole counts as empty: another chain may pass through it.</li>
                <li>Because the search goes one jump at a time, the first path found to a hole is also the shortest. That is the path the piece is shown moving along.</li>
              </ul>
        """),
        ("Step 5: The computer", """
            <p>A good measure of how well a player is doing is how far its pieces still have to go: every piece's distance to the tip of its goal, added up.</p>
            <pre><code class="language-javascript">{{fn:distanceLeft}}

            {{fn:bestMove}}</code></pre>
            <p>The computer takes the move that brings that sum down the most. That alone is a <strong>greedy</strong> player, and it plays quite well, because the best moves in Chinese checkers are long chains of jumps. Three small extras help:</p>
            <ul>
                <li>Each move also gets half the score of the best move it makes possible next time, so the computer likes moves that build a "ladder" for a long jump.</li>
                <li>A little extra for moving pieces that are far behind, so none are left alone at home.</li>
                <li>A minus for leaving the goal once there.</li>
              </ul>
            <p>In tests, games with only computers always ended, after about 35 moves each. That is about as many as a good player needs.</p>
        """),
        ("Step 6: Moving, hop by hop", """
            <p>A long chain of jumps is hard to follow if the piece just appears at the end. So it moves along its path, one hop every 140 ms:</p>
            <pre><code class="language-javascript">{{fn:play}}</code></pre>
            <p><code>hop</code> calls itself with <code>setTimeout</code> until the piece is at the end of its path. While it moves, <code>busy</code> is true, so a click can't start another move.</p>
        """),
        ("Step 7: Drawing with SVG", """
            <p>SVG elements are made with <code>createElementNS</code>, as in the <a href="/tutorials/web/compass/">Compass</a>. A small helper sets all the attributes at once:</p>
            <pre><code class="language-javascript">{{fn:svgElement}}</code></pre>
            <p>Every hole is a group with a dark circle, maybe a colored piece, and maybe a dot where the picked piece may go. The whole board is drawn again after every change. The points of the star where players start and end get their colors, faintly, with an alpha of <code>55</code> added to the color: <code>#d32f2f55</code> is red that you can see through.</p>
        """),
    ],
    "test": [
        "Count the holes: 121, with 10 in each point.",
        "Put a piece next to yours and an empty hole behind it. A dot should show behind it.",
        "Build a ladder: pieces with one empty hole between each. One click should show a dot far away.",
        "Play with 5 computers and watch: every game should end with a winner.",
    ],
    "try": [
        "Let the game go on after the first winner, until everyone is home, and show the places.",
        "Add an Undo button for the human.",
        "Use the same hexagonal grid for another game, like Hex or a map for a strategy game.",
    ],
    "app": "Chinese checkers is played with clicks or taps, so it works well on a phone.",
}
