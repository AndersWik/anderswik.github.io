"""The tutorial for fifteen-puzzle. Build it with: python3 _scripts/make-tutorial.py fifteen-puzzle"""

SPEC = {
    "slug": "fifteen-puzzle", "number": "07", "title": "15 Puzzle",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "puzzle", "sliding puzzle", "15 puzzle", "array", "neighbours", "shuffle",
                 "solvable", "CSS transition", "CSS custom properties", "transform", "arrow keys", "localStorage"],
    "intro": [
        "A board has 15 tiles with numbers and one empty slot. Slide a tile next to the slot into the slot. Do this until the tiles are in order, from 1 to 15. The odd numbers are on red tiles and the even numbers on white tiles, all with gold numbers.",
        "The game is a list of 16 numbers, and a move swaps two of them. These are the new parts:",
        "<ul><li>A puzzle that you can always solve.</li><li>Tiles that slide with a CSS transition, without a canvas.</li><li>Arrow keys that move the tile into the empty slot.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>fifteen-puzzle.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The JavaScript adds the tiles to the empty <code>div</code>. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The board is a black square with a black frame. The tiles go in a square box in it, and <code>aspect-ratio: 1</code> keeps the box square at all widths. This is the CSS for the board and the box:</p>
            <pre><code class="language-css">{{css:.board}}

{{css:.tiles}}</code></pre>
        """),
        ("Step 2: The board is a list", """
            <p>The board is a list of 16 places, row by row. Place 0 is at the top left, and place 15 at the bottom right. Each place holds the number of a tile, or 0 for the empty slot. In order, the list is 1 to 15, and then 0:</p>
            <pre><code class="language-javascript">{{fn:inOrder}}</code></pre>
            <p>The puzzle is complete when each place holds its place plus 1. The last place holds 0. <code>% 16</code> makes 16 into 0. This function finds if the puzzle is complete:</p>
            <pre><code class="language-javascript">{{fn:isSolved}}</code></pre>
        """),
        ("Step 3: The neighbours of a place", """
            <p>A tile can move only when it is next to the empty slot, above, below, left or right. The row is the place divided by 4, and the column is the remainder. A place in the top row has no place above it. This function gives the neighbours of a place:</p>
            <pre><code class="language-javascript">{{fn:neighbours}}</code></pre>
        """),
        ("Step 4: A puzzle that you can always solve", """
            <p>If you put the 15 tiles in a random order, you cannot solve half of the puzzles. For example, you cannot change only the 14 and the 15 of a solved puzzle. For this reason, the game does not use a random order. It starts in order, and makes 100 random moves, as a player does. Each move can go back, so you can solve each puzzle. This function shuffles the board:</p>
            <pre><code class="language-javascript">{{fn:shuffle}}</code></pre>
            <p>A move never goes back to the place of the move before it. If it does, the two moves do nothing, and the puzzle is too easy. If the 100 moves give the solved board, the loop shuffles again.</p>
        """),
        ("Step 5: Move a tile", """
            <p>A move swaps the empty slot and a tile. This function swaps them:</p>
            <pre><code class="language-javascript">{{fn:swapWithEmpty}}</code></pre>
            <p>A click on a tile calls <code>move</code> with its place. If the tile is not next to the empty slot, or the puzzle is complete, nothing occurs. This function moves a tile:</p>
            <pre><code class="language-javascript">{{fn:move}}</code></pre>
        """),
        ("Step 6: The arrow keys", """
            <p>An arrow key moves a tile into the empty slot, in the direction of the arrow. For this reason, ArrowUp moves the tile below the slot, and ArrowLeft the tile at the right of the slot. This function finds the tile for each key:</p>
            <pre><code class="language-javascript">{{fn:moveByKey}}</code></pre>
        """),
        ("Step 7: Tiles that slide", """
            <p>Each tile is a button with a position on the board. The code does not move the button in the HTML. It only changes two CSS custom properties, <code>--col</code> and <code>--row</code>. This function sets them for each tile:</p>
            <pre><code class="language-javascript">{{fn:render}}</code></pre>
            <p>In the CSS, <code>translate</code> uses the two values. A percent in <code>translate</code> is a percent of the tile itself. For this reason, <code>--col</code> times 100% moves the tile by full tiles. When a value changes, the <code>transition</code> makes the tile slide. This is the CSS for a tile:</p>
            <pre><code class="language-css">{{css:.tile}}</code></pre>
        """),
        ("Step 8: Red and white tiles", """
            <p>The odd tiles have the class <code>odd</code>, and the even tiles the class <code>even</code>. The function <code>makeTiles</code> gives each tile its class. Gold on white is difficult to read, so the white tiles have a darker gold. This is the CSS for the two colors:</p>
            <pre><code class="language-css">{{css:.tile.odd .face}}

{{css:.tile.even .face}}</code></pre>
        """),
        ("Step 9: Win, and the best game", """
            <p>When you solve the puzzle, the tiles shine, and the game shows the number of moves. If it is the smallest number until now, the game saves it in <code>localStorage</code>. This function ends the game:</p>
            <pre><code class="language-javascript">{{fn:win}}</code></pre>
        """),
    ],
    "test": [
        "Click a tile that is not next to the empty slot. Make sure that it does not move.",
        "Click a tile next to the empty slot. Make sure that it slides into the slot, and that the number of moves increases.",
        "Push each arrow key. Make sure that each key moves the correct tile.",
        "Click New game many times. Make sure that the board is never in order at the start.",
        "Solve a puzzle, and reload the page. Make sure that your best game stays.",
    ],
    "try": [
        "Add a clock that shows the time from the first move.",
        "Make the board 3 by 3, with 8 tiles. Change <code>SIZE</code>, and make sure that all the code uses it.",
        "Permit a click on a tile further away in the row or column of the empty slot. Then move all the tiles between them.",
        "Show a picture on the tiles instead of numbers. Each tile shows a part of the picture.",
    ],
    "app": "You play the 15 Puzzle with taps, so it works on a phone.",
}
