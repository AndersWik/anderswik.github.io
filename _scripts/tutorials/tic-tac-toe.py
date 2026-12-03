"""The tutorial for tic-tac-toe. Build it with: python3 _scripts/make-tutorial.py tic-tac-toe"""

SPEC = {
    "slug": "tic-tac-toe", "number": "02", "title": "Tic Tac Toe",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "computer player", "lines", "find", "every", "querySelectorAll", "buttons", "classList", "text-stroke", "text-shadow", "color-mix", "pseudo-element", "repeating-linear-gradient"],
    "keep_finished": True,
    "intro": [
        "X and O, in turn, put their mark on a 3 by 3 board. Three in a row, across, down or diagonally, wins. Play against a friend, or against the computer, which plays O. The easy computer selects a random square. The smart computer uses some rules that make it difficult to beat.",
        "This is the smallest board game in the tutorials. For this reason, it is a good location to see the full pattern again. A list holds the board, and the page only shows it. The computer uses the same <code>play</code> as a click.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>tic-tac-toe.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The nine squares are buttons. This time, they are directly in the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Tic Tac Toe&lt;/h1&gt;
            &lt;div class="board"&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
              &lt;button type="button" class="square"&gt;&lt;/button&gt;
            &lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;button type="button" id="reset"&gt;New game&lt;/button&gt;
            &lt;p&gt;
              &lt;label for="mode"&gt;Play against:&lt;/label&gt;
              &lt;select id="mode"&gt;
                &lt;option value="pvp"&gt;A friend&lt;/option&gt;
                &lt;option value="easy"&gt;The computer (easy)&lt;/option&gt;
                &lt;option value="smart" selected&gt;The computer (smart)&lt;/option&gt;
              &lt;/select&gt;
            &lt;/p&gt;</code></pre>
            <p>The board is a dark grid with a small <code>gap</code> between the white squares. The dark color shows through the gaps, and makes the lines. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            /* The board: the dark gaps between the squares are the lines. */
            .board {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 4px;
                max-width: 300px;
                margin: 0 auto;
                padding: 4px;
                background-color: #333333;
                border-radius: 8px;
            }

            .square {
                position: relative;
                aspect-ratio: 1;
                padding: 0;
                background-color: #ffffff;
                color: #222222;
                border: none;
                border-radius: 4px;
                font-family: "Ubuntu", Arial, sans-serif;
                font-size: 64px;
                font-weight: bold;
                line-height: 1;
                cursor: pointer;
            }

            .square:hover {
                background-color: #f0f0f0;
            }

            /* The three in a row. */
            .square.winning {
                background-color: #f6e3a1;
            }

            #status {
                font-size: 20px;
            }</code></pre>
        """),
        ("Step 2: The board and its lines", """
            <p>This is the board and the list of lines:</p>
            <pre><code class="language-javascript">const LINES = [
                [0, 1, 2], [3, 4, 5], [6, 7, 8],
                [0, 3, 6], [1, 4, 7], [2, 5, 8],
                [0, 4, 8], [2, 4, 6]
            ];

            let board = [];        // "", "X" or "O" for each square</code></pre>
            <p>The board is one list of nine squares, with the numbers 0 to 8, one row after the other. This small board has only eight lines of three. For this reason, the code contains all of them, as the mills in <a href="/tutorials/web/kvarn/">Kvarn</a>. This function finds a line that wins:</p>
            <pre><code class="language-javascript">function winningLine(who) {
                return LINES.find(function (line) {
                    return line.every(function (index) {
                        return board[index] === who;
                    });
                });
            }</code></pre>
            <p>The function finds a line where each square has the mark of <code>who</code>. <code>find</code> gives the line. If there is no line, it gives <code>undefined</code>. The line is useful, because it shows the squares to light.</p>
        """),
        ("Step 3: Play", """
            <p>This function plays a move:</p>
            <pre><code class="language-javascript">function play(index) {
                if (gameOver || board[index] !== "") {
                    return;
                }
                board[index] = player;
                squares[index].textContent = player;
                squares[index].classList.add(player.toLowerCase());   // "x" or "o", for the color

                const line = winningLine(player);
                if (line) {
                    line.forEach(function (i) {
                        squares[i].classList.add("winning");
                    });
                    gameOver = true;
                    ...
                } else if (emptySquares().length === 0) {
                    gameOver = true;
                    statusText.textContent = "It's a draw!";
                } else {
                    player = player === "X" ? "O" : "X";
                    ...
                    if (isComputersTurn()) {
                        computerTimer = setTimeout(computerMove, COMPUTER_DELAY);
                    }
                }
            }</code></pre>
            <p>The sequence is the same as in <a href="/tutorials/web/four-in-a-row/">Four in a Row</a>. Change the board, look for a win, and look for a full board. Only then, change the player. As in <a href="/tutorials/web/four-in-a-row-ai/">Four in a Row vs computer</a>, the code ignores clicks during the turn of the computer. <code>newGame</code> cancels a computer move that waits.</p>
            <p>A loop gives the squares their click listeners. <code>forEach</code> gives each button its index, so each button has its own square:</p>
            <pre><code class="language-javascript">squares.forEach(function (square, index) {
                square.addEventListener("click", function () {
                    if (!isComputersTurn()) {
                        play(index);
                    }
                });
            });</code></pre>
        """),
        ("Step 4: X and O in crayon", """
            <p>CSS cannot see the text in a square. For this reason, it cannot give an X and an O different colors. <code>play</code> gives the square a class, and also the text. <code>player.toLowerCase()</code> changes "X" into "x". <code>newGame</code> removes the classes:</p>
            <pre><code class="language-javascript">square.classList.remove("winning", "x", "o");</code></pre>
            <p>Now each mark can have its own color. This is the CSS:</p>
            <pre><code class="language-css">/* X and O look drawn with a crayon: a thick stroke, rough edges from a few
               shadows, and light streaks on top, like wax on paper. */
            .square.x {
                color: #2e9e4f;
            }

            .square.o {
                color: #2f6fd6;
            }</code></pre>
            <p>To make the marks look like crayon, three methods work together:</p>
            <pre><code class="language-css">.square.x,
            .square.o {
                -webkit-text-stroke: 4px currentColor;
                text-shadow:
                    1px 2px 0 color-mix(in srgb, currentColor 45%, transparent),
                    -2px -1px 0 color-mix(in srgb, currentColor 35%, transparent),
                    2px -2px 0 color-mix(in srgb, currentColor 25%, transparent);
            }</code></pre>
            <p><code>-webkit-text-stroke</code> draws a line around each letter, which makes it thicker. <code>currentColor</code> is the text color, so the same rule works for the two marks. Each shadow is a copy of the letter, moved one or two pixels. It has the same color, but it is partly transparent. <code>color-mix(in srgb, currentColor 45%, transparent)</code> is 45% of the color. Together, they give the rough edge of a crayon:</p>
            <pre><code class="language-css">.square.x::after,
            .square.o::after {
                content: "";
                position: absolute;
                inset: 0;
                border-radius: inherit;
                pointer-events: none;
                background-image: repeating-linear-gradient(-60deg,
                    transparent 0 3px,
                    rgba(255, 255, 255, 0.5) 3px 4px,
                    transparent 4px 6px,
                    rgba(255, 255, 255, 0.25) 6px 7px);
            }</code></pre>
            <p>The last method is wax. Thin white lines on top of the mark show where the crayon did not fully cover the paper. <code>::after</code> adds an empty box that covers all the square, because the square has <code>position: relative</code>.</p>
            <p><code>repeating-linear-gradient</code> fills the box with stripes at an angle. The stripes are transparent, white, transparent, a little white, again and again. On the white square, you cannot see the white lines. You see them only on the mark. With <code>pointer-events: none</code>, clicks go through the stripes to the button.</p>
        """),
        ("Step 5: The smart computer", """
            <p>First, a helper finds a line where <code>who</code> has two marks, and the third square is empty:</p>
            <pre><code class="language-javascript">function winningSquare(who) {
                for (const line of LINES) {
                    const marks = line.map(function (index) {
                        return board[index];
                    });
                    const mine = marks.filter(function (mark) {
                        return mark === who;
                    }).length;
                    if (mine === 2 &amp;&amp; marks.includes("")) {
                        return line[marks.indexOf("")];
                    }
                }
                return undefined;
            }</code></pre>
            <p><code>marks</code> is the content of the three squares of the line, for example <code>["O", "", "O"]</code>. If two of them are the marks of <code>who</code>, and one is empty, the empty square wins. <code>marks.indexOf("")</code> is its position in the line. <code>line[...]</code> changes that into the number of the square on the board. This function selects the move of the computer:</p>
            <pre><code class="language-javascript">function smartMove() {
                const win = winningSquare("O");
                if (win !== undefined) {
                    return win;
                }
                const block = winningSquare("X");
                if (block !== undefined) {
                    return block;
                }
                if (board[4] === "") {
                    return 4;
                }
                const corners = [0, 2, 6, 8].filter(function (index) {
                    return board[index] === "";
                });
                if (corners.length &gt; 0) {
                    return randomItem(corners);
                }
                return randomItem(emptySquares());
            }</code></pre>
            <p>Win if possible, and block if necessary. Then take the middle, which is part of four lines, and then a corner, which is part of three lines. These are the same rules as the easy computer in Four in a Row vs computer. With them, it is difficult to win Tic Tac Toe, but not impossible. If you make two threats at the same time (a <strong>fork</strong>), the computer can block only one.</p>
            <p>In the first version, the rules for the middle and the corner used a variable <code>board</code> that did not exist. When the computer had nothing to win or block, it stopped with an error. "Smart" was the default, so the game stopped after some moves.</p>
        """),
    ],
    "test": [
        "Win across, down and diagonally. Make sure that the three squares become yellow.",
        "Make sure that X is green and O is blue, also after New game.",
        "Fill the board without a winner. Make sure that the game shows a draw.",
        "Against the smart computer, start in a corner. Make sure that it takes the middle.",
        "Make two threats at the same time, and win.",
    ],
    "try": [
        "Make an \"impossible\" level with minimax, as in Four in a Row vs computer. A Tic Tac Toe board is sufficiently small to look to the end of the game.",
        "Make the player who lost start the next game.",
        "Make the board 4 by 4, with four in a row to win.",
    ],
}
