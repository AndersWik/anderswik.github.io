"""The tutorial for four-in-a-row. Build it with: python3 _scripts/make-tutorial.py four-in-a-row"""

SPEC = {
    "slug": "four-in-a-row", "number": "07", "title": "Four in a Row",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "two players", "grid", "2d array", "css grid", "aspect-ratio", "four in a row", "directions"],
    "keep_finished": True,
    "intro": [
        "Two players, in turn, drop a piece into one of the seven columns. The piece falls to the lowest empty place in that column. The first player with four in a row, across, down or diagonally, wins.",
        "This is a board game, so the game is a grid. The grid is a list of rows, and each row is a list of places. The new parts are:",
        "<ul><li>Such a grid.</li><li>A CSS grid that draws it.</li><li>One small function that looks for four in a row in all directions.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>four-in-a-row.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. At the start, the board is empty, and the code fills it with 42 places. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;h1&gt;Four in a Row&lt;/h1&gt;
            &lt;div id="board"&gt;&lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;</code></pre>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            #board {
                display: grid;
                grid-template-columns: repeat(7, 1fr);
                gap: 6px;
                max-width: 450px;
                margin: 0 auto;
                padding: 10px;
                background-color: #00458a;
                border-radius: 10px;
            }

            .cell {
                aspect-ratio: 1;
                background-color: white;
                border-radius: 50%;
                cursor: pointer;
            }

            .cell.player1 {
                background-color: red;
            }

            .cell.player2 {
                background-color: yellow;
            }

            .cell.winning {
                outline: 4px solid limegreen;
            }

            #status {
                font-size: 20px;
            }</code></pre>
            <ul>
                <li><code>display: grid</code> with <code>grid-template-columns: repeat(7, 1fr)</code> puts the places in 7 columns of the same width. After the 7th place, the next place automatically starts a new row.</li>
                <li><code>aspect-ratio: 1</code> makes the height of each place equal to its width. With <code>1fr</code>, the board becomes smaller on a small phone, and the places stay round.</li>
                <li><code>border-radius: 50%</code> changes a square into a circle. An empty place is white. A place with a piece has the class <code>player1</code> (red) or <code>player2</code> (yellow).</li>
              </ul>
        """),
        ("Step 2: A grid in JavaScript", """
            <p>This is the grid:</p>
            <pre><code class="language-javascript">const ROWS = 6;
            const COLS = 7;
            const NAMES = { 1: "Red", 2: "Yellow" };

            let grid = [];          // grid[row][col]: 0 = empty, 1 = red, 2 = yellow
            let cells = [];         // cells[row][col]: the &lt;div&gt; for each place
            let player = 1;         // whose turn it is
            let moves = 0;
            let gameOver = false;</code></pre>
            <p><code>grid</code> is a list of 6 rows, and each row is a list of 7 numbers. <code>grid[5][3]</code> is row 5 (the bottom row, because row 0 is the top) and column 3 (the middle). Frequently, the name of such a list of lists is a 2D array.</p>
            <p><code>cells</code> has the same shape, but it holds the <code>&lt;div&gt;</code> on the page for each place. With it, the code never searches the page for the place at a row and column. It is only <code>cells[row][col]</code>.</p>
        """),
        ("Step 3: Make the board", """
            <p>This function makes the board:</p>
            <pre><code class="language-javascript">function newGame() {
                grid = [];
                cells = [];
                boardElement.innerHTML = "";

                for (let row = 0; row &lt; ROWS; row++) {
                    grid.push([]);
                    cells.push([]);
                    for (let col = 0; col &lt; COLS; col++) {
                        const cell = document.createElement("div");
                        cell.className = "cell";
                        cell.addEventListener("click", function () {
                            play(col);
                        });
                        boardElement.appendChild(cell);
                        grid[row].push(0);
                        cells[row].push(cell);
                    }
                }

                player = 1;
                moves = 0;
                gameOver = false;
                statusText.textContent = NAMES[player] + "'s turn";
            }</code></pre>
            <p>One loop is in a different loop. For each row, the code makes a new empty list, and then adds 7 places to it. The code adds the places to the page in the same sequence, one row after the other. The CSS grid puts 7 places on each line.</p>
            <p>When you click a place, it uses <code>play(col)</code>. Only the column is important. In Four in a Row, you select a column, not a place. <code>let col</code> in the <code>for</code> loop is a new variable each time. For this reason, each place keeps its own column.</p>
            <p><code>newGame</code> resets <strong>all</strong> the state, also <code>moves</code>. In the first version of this game, the code never reset the move count. After some games, the page showed "It's a draw!" in the middle of a game.</p>
        """),
        ("Step 4: The place where the piece lands", """
            <p>This function finds the place:</p>
            <pre><code class="language-javascript">function freeRow(col) {
                for (let row = ROWS - 1; row &gt;= 0; row--) {
                    if (grid[row][col] === 0) {
                        return row;
                    }
                }
                return -1;
            }</code></pre>
            <p>The function starts at the bottom row and goes up. The piece lands in the first empty place. If there is no empty place, the column is full, and the function gives -1.</p>
        """),
        ("Step 5: Four in a row", """
            <p>A new piece can win only together with the pieces next to it. For this reason, the code looks out from the new piece in a line, one step at a time. It continues while the pieces have the same color:</p>
            <pre><code class="language-javascript">function lineFrom(row, col, dRow, dCol) {
                const who = grid[row][col];
                const line = [];
                let r = row + dRow;
                let c = col + dCol;
                while (r &gt;= 0 &amp;&amp; r &lt; ROWS &amp;&amp; c &gt;= 0 &amp;&amp; c &lt; COLS &amp;&amp; grid[r][c] === who) {
                    line.push([r, c]);
                    r += dRow;
                    c += dCol;
                }
                return line;
            }</code></pre>
            <p><code>dRow</code> and <code>dCol</code> are the step, which is the distance down and right each time. <code>[0, 1]</code> is one step right, <code>[0, -1]</code> is one step left, and <code>[1, 1]</code> is one step down and right. The loop stops at the edge of the board, or at a place that is empty or has the other color.</p>
            <p>A line can have four directions. Each direction goes two ways from the new piece. For this reason, the code looks in the two ways, and adds the results:</p>
            <pre><code class="language-javascript">const DIRECTIONS = [
                [0, 1],   // across
                [1, 0],   // down
                [1, 1],   // diagonal \\
                [1, -1]   // diagonal /
            ];

            function findWin(row, col) {
                for (const [dRow, dCol] of DIRECTIONS) {
                    const line = [[row, col]]
                        .concat(lineFrom(row, col, dRow, dCol))
                        .concat(lineFrom(row, col, -dRow, -dCol));
                    if (line.length &gt;= 4) {
                        return line;
                    }
                }
                return null;
            }</code></pre>
            <p><code>const [dRow, dCol] of DIRECTIONS</code> takes each pair from the list, and puts the two numbers into two variables at the same time. <code>-dRow, -dCol</code> is the opposite way. The line is the new piece, plus the pieces in one way, plus the pieces in the other way. If that is 4 or more, the function gives the places in it, so that the code can mark them. If not, it gives <code>null</code>, which is false in an <code>if</code>.</p>
            <p>It is important to look in the two ways. If you drop the piece in the middle of a line, for example <code>R R _ R</code>, a search in one way finds only 2, not 4.</p>
        """),
        ("Step 6: Play a move", """
            <p>This function plays a move:</p>
            <pre><code class="language-javascript">function play(col) {
                if (gameOver) {
                    return;
                }
                const row = freeRow(col);
                if (row === -1) {
                    return; // the column is full
                }

                grid[row][col] = player;
                cells[row][col].classList.add("player" + player);
                moves++;

                const win = findWin(row, col);
                if (win) {
                    win.forEach(function ([r, c]) {
                        cells[r][c].classList.add("winning");
                    });
                    statusText.textContent = NAMES[player] + " wins!";
                    gameOver = true;
                } else if (moves === ROWS * COLS) {
                    statusText.textContent = "It's a draw!";
                    gameOver = true;
                } else {
                    player = player === 1 ? 2 : 1;
                    statusText.textContent = NAMES[player] + "'s turn";
                }
            }</code></pre>
            <p>The sequence is important. The code changes <code>grid</code> first, and then the page. <code>grid</code> is the real game, and the page only shows it. Then the code looks for a win, and then for a full board. Only if the game continues, the code changes the player. If the code changes the player first, the message shows the incorrect winner.</p>
            <p><code>"player" + player</code> makes the class <code>player1</code> or <code>player2</code>. <code>function ([r, c])</code> divides each pair of the line that won into two values, in the same way as in the <code>for</code> loop above.</p>
        """),
    ],
    "test": [
        "Win across, down, and on the two diagonals. Make sure that the four pieces that won have a green ring.",
        "Win with a piece in the middle of a line, not at the end.",
        "Fill a column, and then click it again. Make sure that nothing occurs, and that the turn stays with the same player.",
        "Play some games, one after the other. Make sure that \"It's a draw!\" comes only when the board is full.",
    ],
    "try": [
        "Count the wins for each color. Make the player who lost start the next game.",
        "When the mouse is over a column, show the piece above the board. Then you can see where it goes.",
        "For a larger board, change <code>ROWS</code> and <code>COLS</code>, and the CSS. Does all the other code continue to work?",
    ],
}
