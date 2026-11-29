"""The tutorial for tic-tac-toe. Build it with: python3 _scripts/make-tutorial.py tic-tac-toe"""

SPEC = {
    "slug": "tic-tac-toe", "number": "02", "title": "Tic Tac Toe",
    "chapter": "07", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "computer player", "lines", "find", "every", "querySelectorAll", "buttons", "classList", "text-stroke", "text-shadow", "color-mix", "pseudo-element", "repeating-linear-gradient"],
    "keep_finished": True,
    "intro": [
        "X and O take turns placing their mark on a 3 by 3 board. Three in a row, across, down or diagonally, wins. Play against a friend, or against the computer, which plays O. The easy computer picks a random square. The smart one follows a few rules that make it hard to beat.",
        "This is the smallest board game in the tutorials, so it is a good place to see the whole pattern once more: a list holds the board, the page only shows it, and the computer uses the same <code>play</code> as a click.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>tic-tac-toe.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The nine squares are buttons, written right in the HTML this time:</p>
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
            <p>The board is a dark grid with a small <code>gap</code> between the white squares: the dark color that shows through the gaps draws the lines.</p>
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
            <pre><code class="language-javascript">const LINES = [
                [0, 1, 2], [3, 4, 5], [6, 7, 8],
                [0, 3, 6], [1, 4, 7], [2, 5, 8],
                [0, 4, 8], [2, 4, 6]
            ];

            let board = [];        // "", "X" or "O" for each square</code></pre>
            <p>The board is one list of nine squares, numbered 0 to 8 row by row. A board this small has only eight lines of three, so we just write them all down, like the mills in <a href="/tutorials/web/kvarn/">Kvarn</a>.</p>
            <pre><code class="language-javascript">function winningLine(who) {
                return LINES.find(function (line) {
                    return line.every(function (index) {
                        return board[index] === who;
                    });
                });
            }</code></pre>
            <p>Find a line where every square has <code>who</code>'s mark. <code>find</code> gives the line, or <code>undefined</code> if there is none. The line is useful: it tells us which squares to light up.</p>
        """),
        ("Step 3: Playing", """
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
            <p>Same order as in <a href="/tutorials/web/four-in-a-row/">Four in a Row</a>: change the board, check for a win, check for a full board, and only then switch player. And as in <a href="/tutorials/web/four-in-a-row-ai/">Four in a Row vs computer</a>, clicks are ignored on the computer's turn, and <code>newGame</code> cancels a computer move that is still waiting.</p>
            <p>The squares get their click listeners in a loop. <code>forEach</code> gives each button its index, so each one knows its own square:</p>
            <pre><code class="language-javascript">squares.forEach(function (square, index) {
                square.addEventListener("click", function () {
                    if (!isComputersTurn()) {
                        play(index);
                    }
                });
            });</code></pre>
        """),
        ("Step 4: X and O in crayon", """
            <p>CSS can't see what is written in a square, so it can't color an X differently from an O by itself. <code>play</code> gives the square a class as well as the text: <code>player.toLowerCase()</code> turns "X" into "x". <code>newGame</code> takes the classes away again:</p>
            <pre><code class="language-javascript">square.classList.remove("winning", "x", "o");</code></pre>
            <p>Now each mark can have its own color:</p>
            <pre><code class="language-css">/* X and O look drawn with a crayon: a thick stroke, rough edges from a few
               shadows, and light streaks on top, like wax on paper. */
            .square.x {
                color: #2e9e4f;
            }

            .square.o {
                color: #2f6fd6;
            }</code></pre>
            <p>To make them look drawn with a crayon, three tricks work together:</p>
            <pre><code class="language-css">.square.x,
            .square.o {
                -webkit-text-stroke: 4px currentColor;
                text-shadow:
                    1px 2px 0 color-mix(in srgb, currentColor 45%, transparent),
                    -2px -1px 0 color-mix(in srgb, currentColor 35%, transparent),
                    2px -2px 0 color-mix(in srgb, currentColor 25%, transparent);
            }</code></pre>
            <p><code>-webkit-text-stroke</code> draws a line around every letter, which makes it thicker. <code>currentColor</code> is the text color, so the same rule works for both marks. Each shadow is a copy of the letter moved a pixel or two, in the same color but partly see-through: <code>color-mix(in srgb, currentColor 45%, transparent)</code> is 45% of the color. Together they give the rough, uneven edge of a crayon.</p>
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
            <p>The last trick is wax: thin white lines on top of the mark, where the crayon didn't quite cover the paper. <code>::after</code> adds an empty box that covers the whole square, because the square has <code>position: relative</code>. <code>repeating-linear-gradient</code> fills it with stripes: transparent, white, transparent, a little white, again and again, at an angle. On the white square the white lines can't be seen, only on the mark. <code>pointer-events: none</code> lets clicks go through the stripes to the button.</p>
        """),
        ("Step 5: The smart computer", """
            <p>First, a helper: is there a line where <code>who</code> has two marks and the third square is free?</p>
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
            <p><code>marks</code> is what is in the line's three squares, like <code>["O", "", "O"]</code>. If two of them are <code>who</code>'s and one is empty, the empty one wins. <code>marks.indexOf("")</code> is where in the line it is, and <code>line[...]</code> turns that into the square's number on the board.</p>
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
            <p>Win if possible, block if needed, then take the middle, which is part of four lines, then a corner, part of three. These are the same rules as the easy computer in Four in a Row vs computer. They are enough to make Tic Tac Toe hard to win, but not impossible: if you threaten two lines at once (a <strong>fork</strong>), it can only block one.</p>
            <p>In the first version, the middle and corner rules used a variable called <code>board</code> that didn't exist. As soon as the computer had nothing to win or block, it crashed, and since "smart" was the default, the game stopped after a couple of moves.</p>
        """),
    ],
    "test": [
        "Win across, down and diagonally. The three squares should turn yellow.",
        "X should be green and O blue, also after New game.",
        "Fill the board without a winner. It should say it's a draw.",
        "Against the smart computer, start in a corner and see that it takes the middle.",
        "Make two threats at once and win.",
    ],
    "try": [
        "Make an \"impossible\" level with minimax, as in Four in a Row vs computer. A Tic Tac Toe board is small enough to look all the way to the end of the game.",
        "Let the loser start the next game.",
        "Make the board 4 by 4, where you need four in a row.",
    ],
}
