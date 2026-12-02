"""The tutorial for sudoku. Build it with: python3 _scripts/make-tutorial.py sudoku"""

SPEC = {
    "slug": "sudoku", "number": "03", "title": "Sudoku",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "puzzle", "backtracking", "recursion", "inputs", "regex", "keyboard", "arrow keys", "unique solution"],
    "keep_finished": True,
    "intro": [
        "Fill the board so that every row, every column and every 3 by 3 box has the numbers 1 to 9 once each. The page makes a new puzzle every game, in four difficulties, and helps you along: it lights up the row, column and box you are in, can check your numbers, and gives hints.",
        "The interesting part is how the computer makes a puzzle. It fills a whole board by trying numbers and going back when it gets stuck. This is called <strong>backtracking</strong>. Then it takes numbers away, as long as the puzzle still has exactly one solution.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>sudoku.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
            <pre><code class="language-html">&lt;h1&gt;Sudoku&lt;/h1&gt;
            &lt;label&gt;
              Difficulty
              &lt;select id="difficulty"&gt;
                &lt;option value="easy" selected&gt;Easy&lt;/option&gt;
                &lt;option value="medium"&gt;Medium&lt;/option&gt;
                &lt;option value="hard"&gt;Hard&lt;/option&gt;
                &lt;option value="expert"&gt;Expert&lt;/option&gt;
              &lt;/select&gt;
            &lt;/label&gt;
            &lt;div id="board"&gt;&lt;/div&gt;
            &lt;div id="numberPad"&gt;
              &lt;button type="button" data-number="1"&gt;1&lt;/button&gt;
              ...
              &lt;button type="button" data-number="9"&gt;9&lt;/button&gt;
              &lt;button type="button" data-number="" aria-label="Erase"&gt;&amp;times;&lt;/button&gt;
            &lt;/div&gt;
            &lt;button type="button" id="check"&gt;Check&lt;/button&gt;
            &lt;button type="button" id="hint"&gt;Hint&lt;/button&gt;
            &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;</code></pre>
            <p>The number pad is for phones, where typing in a small square is fiddly. The last button has an empty <code>data-number</code>, which erases.</p>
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
                grid-template-columns: repeat(9, 1fr);
                max-width: 450px;
                aspect-ratio: 1;
                margin: 20px auto;
                border: 3px solid black;
            }

            .cell {
                min-width: 0;
                padding: 0;
                text-align: center;
                font-size: 22px;
                border: 1px solid #cccccc;
                outline: none;
                caret-color: transparent;
            }

            .cell[data-col="2"],
            .cell[data-col="5"] {
                border-right: 2px solid black;
            }

            .cell[data-row="2"],
            .cell[data-row="5"] {
                border-bottom: 2px solid black;
            }

            .cell.related {
                background-color: #eef3fb;
            }

            .cell.given {
                background-color: #e0e0e0;
                font-weight: bold;
            }

            .cell.hinted {
                background-color: #d0f0d0;
            }

            .cell.wrong {
                background-color: #ffdddd;
                color: #bb0000;
            }

            .cell.selected {
                background-color: #cfe0fa;
            }

            #numberPad {
                display: grid;
                grid-template-columns: repeat(5, 1fr);
                gap: 6px;
                max-width: 450px;
                margin: 0 auto 16px;
            }

            button {
                padding: 10px 16px;
                font-size: 18px;
            }

            #status {
                min-height: 1.5em;
                font-size: 18px;
            }</code></pre>
            <p>The thick lines between the 3 by 3 boxes come from the squares' <code>data-row</code> and <code>data-col</code> attributes. <code>.cell[data-col="2"]</code> means "a square whose <code>data-col</code> is 2", so columns 2 and 5 get a thick right border and rows 2 and 5 a thick bottom border. <code>caret-color: transparent</code> hides the blinking text cursor in the squares.</p>
        """),
        ("Step 2: Can a number go here?", """
            <pre><code class="language-javascript">function canPlace(board, row, col, num) {
                for (let i = 0; i &lt; 9; i++) {
                    if (board[row][i] === num || board[i][col] === num) {
                        return false;
                    }
                }
                const boxRow = row - row % 3;
                const boxCol = col - col % 3;
                for (let r = 0; r &lt; 3; r++) {
                    for (let c = 0; c &lt; 3; c++) {
                        if (board[boxRow + r][boxCol + c] === num) {
                            return false;
                        }
                    }
                }
                return true;
            }</code></pre>
            <p>These are all the rules of Sudoku. One loop checks the row and the column at the same time. For the box: <code>row % 3</code> is how far into its box the row is, so <code>row - row % 3</code> is the box's first row: 0, 3 or 6.</p>
        """),
        ("Step 3: Filling a board by backtracking", """
            <pre><code class="language-javascript">function fillBoard(board) {
                for (let row = 0; row &lt; 9; row++) {
                    for (let col = 0; col &lt; 9; col++) {
                        if (board[row][col] !== 0) {
                            continue;
                        }
                        for (const num of shuffle([1, 2, 3, 4, 5, 6, 7, 8, 9])) {
                            if (canPlace(board, row, col, num)) {
                                board[row][col] = num;
                                if (fillBoard(board)) {
                                    return true;
                                }
                                board[row][col] = 0;
                            }
                        }
                        return false;
                    }
                }
                return true;
            }</code></pre>
            <p>Find the first empty square (0). Try the numbers 1 to 9 in random order. For each one that fits, put it in and ask <code>fillBoard</code> to fill the <strong>rest</strong> of the board, the same way. If that works, we are done. If it gets stuck, take the number out again and try the next one. If no number works here, return false: the square <em>before</em> this one must change, and the call that asked us will try its next number.</p>
            <p>That is backtracking: go forward while you can, and step back when you are stuck. It sounds slow, but most numbers fit the first or second time, and a full board takes a few milliseconds. The random order makes every board different.</p>
        """),
        ("Step 4: Exactly one solution", """
            <p>A good Sudoku has only one solution. So we take away numbers one by one, in random order, and after each one we count the solutions. If there is more than one, the number goes back:</p>
            <pre><code class="language-javascript">for (const square of shuffle(squares)) {
                if (filled &lt;= given) {
                    break;
                }
                const row = Math.floor(square / 9);
                const col = square % 9;
                const value = puzzle[row][col];
                puzzle[row][col] = 0;
                if (countSolutions(puzzle, 2) === 1) {
                    filled--;
                } else {
                    puzzle[row][col] = value;
                }
            }</code></pre>
            <p><code>squares</code> is the numbers 0 to 80, one for each square. <code>Math.floor(square / 9)</code> is the row and <code>square % 9</code> the column.</p>
            <p><code>countSolutions</code> is backtracking again, but instead of stopping at the first solution it counts them. We only need to know if there is one or more than one, so it stops at <code>limit</code> = 2. It also has a trick to be fast: instead of the first empty square, it fills the empty square with the <em>fewest</em> possible numbers first. A square with only one possible number can't go wrong, and the search shrinks a lot.</p>
            <p>Expert asks for only 25 numbers. If the puzzle runs out of numbers that can be taken away, it keeps a few more. That is why the comment at the top says the hard puzzles can end up with more.</p>
        """),
        ("Step 5: The squares", """
            <p>Each square is an <code>&lt;input&gt;</code>, so it can be typed in. The given numbers are <code>readOnly</code> with the class <code>given</code>. Typing goes through one function:</p>
            <pre><code class="language-javascript">function setValue(cell, text) {
                if (cell.readOnly) {
                    return;
                }
                const digits = String(text).replace(/[^1-9]/g, "");
                cell.value = digits.slice(-1);
                cell.classList.remove("wrong");
                statusText.textContent = "";
            }</code></pre>
            <p><code>/[^1-9]/g</code> is a regular expression for "every character that is not 1 to 9", like the ones in the <a href="/tutorials/web/url-encoder/">Developer tools</a>. They are replaced with nothing. Then <code>slice(-1)</code> keeps only the last digit, so typing a new number replaces the old one. The number pad calls the same function, with the button's <code>data-number</code>.</p>
            <p>When a square gets the focus, <code>selectCell</code> lights up its row, column and box with <code>classList.toggle("related", ...)</code>. The arrow keys move between squares:</p>
            <pre><code class="language-javascript">cells[(row + move[0] + 9) % 9][(col + move[1] + 9) % 9].focus();</code></pre>
            <p><code>+ 9</code> and <code>% 9</code> make it wrap around: up from row 0 is row 8.</p>
        """),
        ("Step 6: Check and hint", """
            <p>We made the full solution first, so checking is easy: compare each filled square with <code>solution</code>, and mark the wrong ones red. A hint writes the right number in the chosen square, or in a random empty or wrong square, and locks it.</p>
        """),
    ],
    "test": [
        "Type a letter, and two digits. Only the last digit should stay.",
        "Put in a wrong number and press Check. It should turn red.",
        "Use Hint until the board is solved, then press Check.",
        "Try Expert. The new board should still come in a moment.",
    ],
    "try": [
        "Add a clock, and save the best time for each difficulty in <code>localStorage</code>.",
        "Let the player write small \"pencil marks\": several possible numbers in one square.",
        "Light up every square with the same number as the chosen one.",
    ],
}
