"""The tutorial for sudoku. Build it with: python3 _scripts/make-tutorial.py sudoku"""

SPEC = {
    "slug": "sudoku", "number": "03", "title": "Sudoku",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "puzzle", "backtracking", "recursion", "inputs", "regex", "keyboard", "arrow keys", "unique solution"],
    "keep_finished": True,
    "intro": [
        "Fill the board so that each row, each column and each 3 by 3 box has the numbers 1 to 9, one time each. The page makes a new puzzle in each game, with four difficulties. It also helps you. It shows the row, the column and the box of the current square. It can examine your numbers, and it gives hints.",
        "The most important part is how the computer makes a puzzle. It fills a full board. It tests numbers, and goes back when it cannot continue. The name of this is <strong>backtracking</strong>. Then it removes numbers, while the puzzle has exactly one solution.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>sudoku.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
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
            <p>The number pad is for phones, because it is difficult to type in a small square. The last button has an empty <code>data-number</code>, which erases. This is the CSS:</p>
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
            <p>The thick lines between the 3 by 3 boxes come from the <code>data-row</code> and <code>data-col</code> attributes of the squares. <code>.cell[data-col="2"]</code> means "a square whose <code>data-col</code> is 2". For this reason, columns 2 and 5 have a thick right border, and rows 2 and 5 a thick bottom border. <code>caret-color: transparent</code> hides the text cursor in the squares.</p>
        """),
        ("Step 2: The rules for a number", """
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
            <p>These are all the rules of Sudoku. One loop examines the row and the column at the same time. For the box, <code>row % 3</code> is the position of the row in its box. For this reason, <code>row - row % 3</code> is the first row of the box, 0, 3 or 6.</p>
        """),
        ("Step 3: Fill a board by backtracking", """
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
            <p>Find the first empty square (0). Test the numbers 1 to 9 in a random sequence. Put in each number that fits. Then <code>fillBoard</code> fills the <strong>other part</strong> of the board, in the same way. If that works, the board is complete. If not, remove the number and test the next number.</p>
            <p>If no number works here, return false. Then the square <em>before</em> this square must change, and the call before this call tests its next number.</p>
            <p>That is backtracking. Go forward while possible, and go back when you cannot continue. It sounds slow, but most numbers fit the first or second time. A full board takes some milliseconds. The random sequence makes each board different.</p>
        """),
        ("Step 4: Exactly one solution", """
            <p>A good Sudoku has only one solution. For this reason, the code removes numbers one at a time, in a random sequence. After each number, it counts the solutions. If there is more than one, the number goes back:</p>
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
            <p><code>countSolutions</code> is also backtracking. But it does not stop at the first solution. It counts them. The code must only find if there is one solution or more. For this reason, it stops at <code>limit</code> = 2.</p>
            <p>It also has a method to be fast. It does not fill the first empty square first. It fills the empty square with the <em>fewest</em> possible numbers first. A square with only one possible number cannot be wrong, and the search becomes much smaller.</p>
            <p>Expert asks for only 25 numbers. Sometimes the code cannot remove more numbers. Then the puzzle keeps some more numbers. For this reason, the comment at the top says that the hard puzzles can have more.</p>
        """),
        ("Step 5: The squares", """
            <p>Each square is an <code>&lt;input&gt;</code>, so you can type in it. The given numbers are <code>readOnly</code> with the class <code>given</code>. All the typed text goes through one function:</p>
            <pre><code class="language-javascript">function setValue(cell, text) {
                if (cell.readOnly) {
                    return;
                }
                const digits = String(text).replace(/[^1-9]/g, "");
                cell.value = digits.slice(-1);
                cell.classList.remove("wrong");
                statusText.textContent = "";
            }</code></pre>
            <p><code>/[^1-9]/g</code> is a regular expression for "each character that is not 1 to 9", as in the <a href="/tutorials/web/url-encoder/">Developer tools</a>. The code removes these characters. Then <code>slice(-1)</code> keeps only the last digit. For this reason, a new number replaces the old number. The number pad runs the same function, with the <code>data-number</code> of the button.</p>
            <p>When a square receives the focus, <code>selectCell</code> shows its row, column and box with <code>classList.toggle("related", ...)</code>. The arrow keys move between squares. This is the line:</p>
            <pre><code class="language-javascript">cells[(row + move[0] + 9) % 9][(col + move[1] + 9) % 9].focus();</code></pre>
            <p><code>+ 9</code> and <code>% 9</code> make it go round. Up from row 0 is row 8.</p>
        """),
        ("Step 6: Check and hint", """
            <p>The code made the full solution first, so the examination is easy. Compare each full square with <code>solution</code>, and make the wrong squares red. A hint writes the correct number in the selected square, or in a random empty or wrong square. Then it locks the square.</p>
        """),
    ],
    "test": [
        "Type a letter, and two digits. Make sure that only the last digit stays.",
        "Put in a wrong number and push Check. Make sure that it becomes red.",
        "Use Hint until the board is full, and then push Check.",
        "Select Expert. Make sure that the new board comes in a short time.",
    ],
    "try": [
        "Add a clock, and save the best time for each difficulty in <code>localStorage</code>.",
        "Make it possible to write small \"pencil marks\". These are some possible numbers in one square.",
        "Show all the squares with the same number as the selected square.",
    ],
}
