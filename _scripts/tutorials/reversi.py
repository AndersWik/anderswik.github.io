"""The tutorial for reversi. Build it with: python3 _scripts/make-tutorial.py reversi"""

SPEC = {
    "slug": "reversi", "number": "03", "title": "Reversi",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "othello", "two players", "directions", "2d array", "css grid", "pseudo-element", "pass"],
    "keep_finished": True,
    "intro": [
        "Two players, black and white, in turn put a piece on an 8 by 8 board. A new piece must trap one or more lines of pieces of the other player. The line must be between the new piece and one of your pieces, across, down or diagonally. All the trapped pieces turn over to your color. If you cannot make a move, you pass. When no player can move, the player with the most pieces wins.",
        "The board is the same as in <a href=\"/tutorials/web/four-in-a-row/\">Four in a Row</a>. The code looks along lines in eight directions, as Four in a Row does. The new parts are one function with all the rules, small dots that show the squares where you can play, and the pass.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>reversi.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;h1&gt;Reversi&lt;/h1&gt;
            &lt;div id="board"&gt;&lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;p id="message"&gt;&lt;/p&gt;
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
                grid-template-columns: repeat(8, 1fr);
                gap: 2px;
                max-width: 420px;
                margin: 0 auto;
                padding: 2px;
                background-color: #1b4d1b;
            }

            .cell {
                position: relative;
                aspect-ratio: 1;
                background-color: #2e8b57;
                cursor: pointer;
            }

            .cell.black::after,
            .cell.white::after,
            .cell.hint::after {
                content: "";
                position: absolute;
                inset: 10%;
                border-radius: 50%;
            }

            .cell.black::after {
                background-color: black;
            }

            .cell.white::after {
                background-color: white;
            }

            .cell.hint::after {
                inset: 40%;
                background-color: rgba(0, 0, 0, 0.3);
            }

            #status {
                font-size: 18px;
            }

            #message {
                color: #c25e00;
                min-height: 1.5em;
            }</code></pre>
            <p>Only CSS draws the pieces. <code>::after</code> is a <strong>pseudo-element</strong>, which is one more box in the square that exists only in CSS. With <code>content: ""</code>, it shows. <code>position: absolute</code> and <code>inset: 10%</code> put it 10% in from each side of the square. <code>border-radius: 50%</code> makes it round. A square with the class <code>black</code> has a black circle, <code>white</code> has a white circle, and <code>hint</code> has a small gray dot (<code>inset: 40%</code>).</p>
            <p>For this reason, the squares in the HTML are empty. This also corrects a bug in the first version. There, each piece was a <code>&lt;div&gt;</code> in the square. A click on the piece, not on the square around it, was a click on a <code>&lt;div&gt;</code> with no row or column. Then the game stopped with an error.</p>
        """),
        ("Step 2: The board", """
            <p><code>newGame</code> makes 64 squares in a grid of rows, as in Four in a Row. Each square has a click listener that uses <code>play(row, col)</code>. Then the function puts the four first pieces in the middle:</p>
            <pre><code class="language-javascript">board[3][3] = "white";
            board[3][4] = "black";
            board[4][3] = "black";
            board[4][4] = "white";</code></pre>
        """),
        ("Step 3: All the rules in one function", """
            <p>Which pieces does a move turn over? If the answer is "none", the move is not permitted. For this reason, one function answers the two questions:</p>
            <pre><code class="language-javascript">function flipsFor(row, col, who) {
                if (board[row][col] !== null) {
                    return [];
                }
                let flips = [];
                for (const [dRow, dCol] of DIRECTIONS) {
                    const line = [];
                    let r = row + dRow;
                    let c = col + dCol;
                    while (isInside(r, c) &amp;&amp; board[r][c] === other(who)) {
                        line.push([r, c]);
                        r += dRow;
                        c += dCol;
                    }
                    if (line.length &gt; 0 &amp;&amp; isInside(r, c) &amp;&amp; board[r][c] === who) {
                        flips = flips.concat(line);
                    }
                }
                return flips;
            }</code></pre>
            <p>From the empty square, the code goes in each of the eight directions while there are pieces of the other color. It records these pieces in <code>line</code>. If it stops at one of your pieces, and there was one or more pieces between, the move traps the line. If it stops at an empty square or the edge, nothing in that direction turns over.</p>
            <p>The first version had three such loops. One examined if the rules permitted a move, one counted the pieces to turn over, and one turned them over. The three loops had to agree exactly. One function cannot disagree with itself. This function finds all the permitted moves:</p>
            <pre><code class="language-javascript">function validMoves(who) {
                const moves = [];
                for (let row = 0; row &lt; SIZE; row++) {
                    for (let col = 0; col &lt; SIZE; col++) {
                        const flips = flipsFor(row, col, who);
                        if (flips.length &gt; 0) {
                            moves.push({ row: row, col: col, flips: flips });
                        }
                    }
                }
                return moves;
            }</code></pre>
            <p><code>validMoves</code> examines each square. The code uses it to show the hints, and to find if a player must pass. In the next tutorial, the computer uses it to select a move.</p>
        """),
        ("Step 4: Play a move", """
            <p>This function plays a move:</p>
            <pre><code class="language-javascript">function play(row, col) {
                if (gameOver) {
                    return;
                }
                const flips = flipsFor(row, col, player);
                if (flips.length === 0) {
                    return;
                }
                board[row][col] = player;
                flips.forEach(function ([r, c]) {
                    board[r][c] = player;
                });
                nextTurn();
            }</code></pre>
        """),
        ("Step 5: The pass, and the end", """
            <p>This function goes to the next turn:</p>
            <pre><code class="language-javascript">function nextTurn() {
                const next = other(player);
                messageText.textContent = "";
                if (validMoves(next).length &gt; 0) {
                    player = next;
                } else if (validMoves(player).length &gt; 0) {
                    messageText.textContent = NAMES[next] + " can't move and has to pass.";
                } else {
                    gameOver = true;
                }
                show();
            }</code></pre>
            <p>There are three possible conditions. Usually, the other player can move, and it is the turn of that player. If that player cannot move, that player passes, and the same player plays again. If no player can move, the game ends, also if the board is not full.</p>
        """),
        ("Step 6: Show the board", """
            <p><code>show()</code> sets the class of each square from <code>board</code>. It adds <code>hint</code> to each square in <code>validMoves(player)</code>, and counts the pieces for the status line. When the game ends, it shows the winner, or a draw:</p>
            <pre><code class="language-javascript">function count(who) {
                return board.flat().filter(function (piece) {
                    return piece === who;
                }).length;
            }</code></pre>
            <p><code>board.flat()</code> changes the list of 8 rows into one list of 64 squares. For this reason, one <code>filter</code> can count them.</p>
        """),
    ],
    "test": [
        "Make sure that there are four dots at the start, and that only those squares work.",
        "Make a move that traps pieces in two directions at the same time. Make sure that the two lines turn over.",
        "Click directly on a piece. Make sure that nothing occurs, and that the game continues to work.",
        "Play to the end. Make sure that the player with the most pieces wins.",
    ],
    "try": [
        "Add an animation when a piece turns over, with a CSS transition on the color of the piece.",
        "When the mouse is over a hint, show the number of pieces that turn over.",
        "Add an Undo button that keeps a copy of the board before each move.",
    ],
}
