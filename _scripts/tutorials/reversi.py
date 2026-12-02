"""The tutorial for reversi. Build it with: python3 _scripts/make-tutorial.py reversi"""

SPEC = {
    "slug": "reversi", "number": "03", "title": "Reversi",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "othello", "two players", "directions", "2d array", "css grid", "pseudo-element", "pass"],
    "keep_finished": True,
    "intro": [
        "Two players, black and white, take turns placing a piece on an 8 by 8 board. A piece must be placed so that it traps one or more lines of the other player's pieces between itself and one of your own pieces, across, down or diagonally. All the trapped pieces flip to your color. If you can't make a move, you pass. When nobody can move, the player with the most pieces wins.",
        "The board is built like <a href=\"/tutorials/web/four-in-a-row/\">Four in a Row</a>, and looking along lines in eight directions is like checking for four in a row there. The new parts are a single function that holds all the rules, small dots that show where you may play, and passing.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>reversi.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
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
            <p>The pieces are drawn by CSS alone. <code>::after</code> is a <strong>pseudo-element</strong>: an extra box inside the square that only exists in CSS. With <code>content: ""</code> it is shown, <code>position: absolute</code> and <code>inset: 10%</code> place it 10% in from every side of the square, and <code>border-radius: 50%</code> makes it round. A square with the class <code>black</code> gets a black circle, <code>white</code> a white one, and <code>hint</code> a small gray dot (<code>inset: 40%</code>).</p>
            <p>So there is nothing inside the squares in the HTML at all. This also fixes a bug in the first version: there each piece was a <code>&lt;div&gt;</code> inside the square. Clicking on the piece instead of the square around it gave a click on a <code>&lt;div&gt;</code> with no row or column, and the game crashed.</p>
        """),
        ("Step 2: The board", """
            <p><code>newGame</code> builds 64 squares in a grid of rows, like Four in a Row, with a click listener on each that calls <code>play(row, col)</code>. Then it puts the four starting pieces in the middle:</p>
            <pre><code class="language-javascript">board[3][3] = "white";
            board[3][4] = "black";
            board[4][3] = "black";
            board[4][4] = "white";</code></pre>
        """),
        ("Step 3: All the rules in one function", """
            <p>Which pieces would a move flip? If the answer is "none", the move isn't allowed. So one function answers both questions:</p>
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
            <p>From the empty square, walk in each of the eight directions as long as there are pieces of the other color, and remember them in <code>line</code>. If the walk stops at one of your own pieces, and there was at least one piece between, the line is trapped. If it stops at an empty square or the edge, nothing in that direction flips.</p>
            <p>The first version had three loops like this: one to check if a move was allowed, one to count the flips, and one to do the flips. They had to agree with each other exactly. One function can't disagree with itself.</p>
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
            <p><code>validMoves</code> tries every square. We use it to show the hints, to know if a player has to pass, and in the next tutorial to let the computer choose.</p>
        """),
        ("Step 4: Playing a move", """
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
        ("Step 5: Passing, and the end", """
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
            <p>Three cases. Usually the other player can move, and it is their turn. If they can't, they pass, and the same player goes again. If neither can move, the game is over, even if the board isn't full.</p>
        """),
        ("Step 6: Showing the board", """
            <p><code>show()</code> sets the class of every square from <code>board</code>, adds <code>hint</code> to every square in <code>validMoves(player)</code>, and counts the pieces for the status line. When the game is over, it says who won, or that it's a draw.</p>
            <pre><code class="language-javascript">function count(who) {
                return board.flat().filter(function (piece) {
                    return piece === who;
                }).length;
            }</code></pre>
            <p><code>board.flat()</code> turns the list of 8 rows into one list of 64 squares, so one <code>filter</code> can count them.</p>
        """),
    ],
    "test": [
        "At the start there should be four dots, and only those squares should work.",
        "Make a move that traps pieces in two directions at once. Both lines should flip.",
        "Click right on a piece. Nothing should happen, and nothing should break.",
        "Play to the end. The winner should be the one with the most pieces.",
    ],
    "try": [
        "Animate the flipping, with a CSS transition on the piece's color.",
        "Show the number of pieces that would flip when the mouse is over a hint.",
        "Add an Undo button that keeps a copy of the board before every move.",
    ],
}
