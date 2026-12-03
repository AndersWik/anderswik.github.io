"""The tutorial for chinese-checkers. Build it with: python3 _scripts/make-tutorial.py chinese-checkers"""

SPEC = {
    "slug": "chinese-checkers", "number": "14", "title": "Chinese Checkers",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "chinese checkers", "hexagonal grid", "cube coordinates", "svg", "breadth-first search", "queue", "Map", "Set", "greedy", "computer player", "animation"],
    "intro": [
        "Two, three or six players play Chinese checkers on a star with 121 holes. Each player has ten pieces in one point of the star. The player moves them as fast as possible to the point on the other side.",
        "A piece steps to an empty hole next to it, or jumps over a piece next to it. It can continue to jump while jumps are possible. No player takes pieces. The pieces of the other players are only for jumps.",
        "It is a board game such as <a href=\"/tutorials/web/checkers/\">Checkers</a>, but the board is very different. The holes are on a <strong>hexagonal grid</strong>, where each hole has six neighbors. The new subjects are:",
        "<ul><li>A good method to give numbers to such a grid.</li><li>A <strong>breadth-first search</strong>, which finds all the holes that a piece can go to.</li><li>A board drawn with SVG.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>chinese-checkers.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is an empty SVG picture. JavaScript draws the star and the holes. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The <code>viewBox</code> sets the part of the drawing that shows, in the units of the drawing. This is from -13 to 13 across, and from -14 to 14 down. The browser scales the SVG to fit the page, so the board works at any size.</p>
        """),
        ("Step 2: Numbering a hexagonal grid", """
            <p>On a square grid, a square is a row and a column. On a hexagonal grid, the method is to use <em>three</em> numbers, <code>q</code>, <code>r</code> and <code>s</code>. Their sum is always 0. The name of these numbers is <strong>cube coordinates</strong>. If you look at a stack of cubes from a corner, you see hexagons:</p>
            <pre><code class="language-javascript">{{fn:hole}}

            {{fn:distance}}</code></pre>
            <p><code>s</code> is always <code>-q - r</code>. For this reason, the code keeps only two of the numbers. With cube coordinates, all the calculations are simple sums:</p>
            <ul>
                <li><strong>The six neighbors</strong>: add 1 to one of the numbers, and subtract 1 from a different number. There are six ways to do this. That is the list <code>DIRECTIONS</code>.</li>
                <li><strong>The distance</strong> between two holes, in steps, is half of the sum of the three differences.</li>
                <li><strong>The position of a hole</strong> on the drawing is two short sums.</li>
              </ul>
            <p>This function gives the position of a hole:</p>
            <pre><code class="language-javascript">{{fn:pixel}}</code></pre>
        """),
        ("Step 3: A star from two triangles", """
            <p>The star is two large triangles, one on top of the other. One triangle points up, and one points down. In cube coordinates, a triangle is only "all three numbers -4 or more" (or 4 or less):</p>
            <pre><code class="language-javascript">{{fn:inStar}}</code></pre>
            <p>Each triangle has 91 holes, and they share a hexagon of 61 holes in the middle. 91 + 91 - 61 = 121. In the six points of the star, one of the numbers is more than 4, or less than -4. Each point has 10 holes. In the point on the other side, the same number is past -4, not past 4.</p>
        """),
        ("Step 4: Every hole a piece can reach", """
            <p>A piece can step to an empty neighbor, or jump. After a jump, it can jump again from its new hole, in any direction. To find each hole at the end of each chain of jumps, the code uses a <strong>breadth-first search</strong>, which spreads as water does:</p>
            <pre><code class="language-javascript">{{fn:reachable}}</code></pre>
            <ul>
                <li>The <code>queue</code> holds the paths that the search must examine. The code takes one from the front with <code>shift()</code>, and looks at all six jumps from its end. It puts each new path at the back with <code>push()</code>.</li>
                <li><code>seen</code> is a <code>Set</code> of the holes that the search found. Without it, the search can jump back and forth over two pieces next to each other with no end. A Set answers "is this hole in the set?" immediately, for any number of holes.</li>
                <li>The piece is not in its hole, so that hole counts as empty. A different chain can go through it.</li>
                <li>The search goes one jump at a time. For this reason, the first path that it finds to a hole is also the shortest. The piece moves along that path on the screen.</li>
              </ul>
        """),
        ("Step 5: The computer", """
            <p>A good measure for a player is the distance that its pieces must still go. This is the sum of the distances from each piece to the tip of its goal:</p>
            <pre><code class="language-javascript">{{fn:distanceLeft}}

            {{fn:bestMove}}</code></pre>
            <p>The computer takes the move that decreases that sum the most. That is a <strong>greedy</strong> player, and it plays quite well, because the best moves in Chinese checkers are long chains of jumps. Three small additions help:</p>
            <ul>
                <li>Each move also receives half of the score of the best move that it makes possible in the next turn. For this reason, the computer likes moves that make a "ladder" for a long jump.</li>
                <li>A small bonus for moves of pieces that are far behind. For this reason, no piece stays alone at home.</li>
                <li>A minus for a move out of the goal.</li>
              </ul>
            <p>In tests, games with only computers always ended, after approximately 35 moves for each player. That is approximately the same as a good player.</p>
        """),
        ("Step 6: Move one hop at a time", """
            <p>A long chain of jumps is difficult to follow if the piece only appears at the end. For this reason, it moves along its path, one hop each 140 ms:</p>
            <pre><code class="language-javascript">{{fn:play}}</code></pre>
            <p><code>hop</code> uses itself with <code>setTimeout</code> until the piece is at the end of its path. While it moves, <code>busy</code> is true, so a click cannot start a different move.</p>
        """),
        ("Step 7: Draw with SVG", """
            <p>The code makes SVG elements with <code>createElementNS</code>, as in the <a href="/tutorials/web/compass/">Compass</a>. A small helper sets all the attributes at the same time:</p>
            <pre><code class="language-javascript">{{fn:svgElement}}</code></pre>
            <p>Each hole is a group with a dark circle. It can also have a colored piece, and a dot that shows where the selected piece can go. The code draws all the board again after each change. The points of the star where players start and end have their colors, but pale. The code adds an alpha of <code>55</code> to the color. <code>#d32f2f55</code> is a transparent red.</p>
        """),
    ],
    "test": [
        "Count the holes. There must be 121, with 10 in each point.",
        "Put a piece next to your piece, with an empty hole behind it. Make sure that a dot shows behind it.",
        "Make a ladder of pieces with one empty hole between them. Make sure that one click shows a dot far away.",
        "Play with 5 computers. Make sure that each game ends with a winner.",
    ],
    "try": [
        "After the first winner, make the game continue until all the players are home. Show the places.",
        "Add an Undo button for the human.",
        "Use the same hexagonal grid for a different game, for example Hex or a map for a strategy game.",
    ],
    "app": "In Chinese checkers, you click or touch to play, so the game works well on a phone.",
}
