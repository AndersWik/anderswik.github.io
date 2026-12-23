"""The tutorial for minesweeper. Build it with: python3 _scripts/make-tutorial.py minesweeper"""

SPEC = {
    "slug": "minesweeper", "number": "04", "title": "Minesweeper",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "minesweeper", "grid", "neighbors", "flood fill", "contextmenu", "right-click", "setInterval", "css variables", "container query units", "pseudo-elements", "css triangle"],
    "keep_finished": True,
    "intro": [
        "Some squares on the field hide a mine. To win, dig all the other squares. When you dig a square, a number shows the number of mines in the 8 squares around it. From the numbers, you can find the mines. Put a flag on a square where you expect a mine. For this reason, you do not dig it by accident.",
        "The field is a grid of buttons, as <a href=\"/tutorials/web/tic-tac-toe/\">Tic Tac Toe</a> on a larger board. These are the new parts:",
        "<ul><li>The code looks at all the neighbors of a square.</li><li>It opens a full empty area at one time (a <strong>flood fill</strong>).</li><li>The right mouse button.</li><li>A timer.</li><li>A flag and a mine, with only CSS.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <pre><code class="language-html">&lt;h1&gt;Minesweeper&lt;/h1&gt;
            &lt;div class="bar"&gt;
              &lt;span&gt;Mines left: &lt;strong id="mines-left"&gt;10&lt;/strong&gt;&lt;/span&gt;
              &lt;button type="button" id="tool" class="tool" aria-pressed="false"&gt;Dig&lt;/button&gt;
              &lt;span&gt;Time: &lt;strong id="time"&gt;0&lt;/strong&gt;&lt;/span&gt;
            &lt;/div&gt;
            &lt;div id="board" class="board"&gt;&lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;p&gt;
              &lt;label for="level"&gt;Size:&lt;/label&gt;
              &lt;select id="level"&gt;
                &lt;option value="easy" selected&gt;Easy: 9 × 9, 10 mines&lt;/option&gt;
                &lt;option value="medium"&gt;Medium: 12 × 12, 25 mines&lt;/option&gt;
                &lt;option value="hard"&gt;Hard: 16 × 16, 40 mines&lt;/option&gt;
              &lt;/select&gt;
              &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;
            &lt;/p&gt;</code></pre>
            <p>The field starts empty. The code makes one button for each square. There are three sizes:</p>
            <pre><code class="language-javascript">const LEVELS = {
                easy: { rows: 9, cols: 9, mines: 10 },
                medium: { rows: 12, cols: 12, mines: 25 },
                hard: { rows: 16, cols: 16, mines: 40 }
            };</code></pre>
            <p>Approximately one square in six to eight is a mine. The classic expert field is 30 squares wide. But that does not fit on a phone, so the largest field here is 16 by 16.</p>
        """),
        ("Step 2: A field of any size", """
            <pre><code class="language-css">.board {
                --cols: 9;
                display: grid;
                grid-template-columns: repeat(var(--cols), 1fr);
                width: 460px;
                max-width: 100%;
                margin: 0 auto;
                padding: 4px;
                background-color: #4f7a3a;
                border-radius: 8px;
                box-sizing: border-box;
                container-type: inline-size;
            }

            .cell {
                position: relative;
                aspect-ratio: 1;
                min-width: 0;
                padding: 0;
                border: none;
                background-color: #8ccf6f;
                font-family: "Ubuntu", Arial, sans-serif;
                font-size: calc(100cqw / var(--cols) * 0.6);
                font-weight: bold;
                line-height: 1;
                cursor: pointer;
            }</code></pre>
            <p>The number of columns changes with the size. For this reason, the CSS reads it from a <strong>CSS variable</strong>, <code>--cols</code>. The code sets it when a game starts:</p>
            <pre><code class="language-javascript">    // The CSS makes this many columns, and sizes the numbers to fit.
                boardElement.style.setProperty("--cols", level.cols);</code></pre>
            <p><code>repeat(var(--cols), 1fr)</code> then makes that number of columns, with the same width. The numbers must fit in a square, small or large. With <code>container-type: inline-size</code> on the board, all the items in it can measure the board. <code>100cqw</code> is the width of the board. Divided by the number of columns, that is the width of one square. The numbers are 60% of it.</p>
        """),
        ("Step 3: The squares", """
            <pre><code class="language-javascript">    for (let row = 0; row &lt; level.rows; row++) {
                    grid.push([]);
                    for (let col = 0; col &lt; level.cols; col++) {
                        const button = document.createElement("button");
                        button.type = "button";
                        // A checker pattern, like a lawn that has been mowed.
                        button.className = "cell" + ((row + col) % 2 === 0 ? " light" : "");
                        button.addEventListener("click", function () {
                            clickSquare(row, col);
                        });
                        button.addEventListener("contextmenu", function (event) {
                            event.preventDefault();   // no browser menu on a right-click
                            toggleFlag(row, col);
                        });
                        boardElement.appendChild(button);
                        grid[row].push({ mine: false, open: false, flag: false, count: 0, button: button });
                    }
                }</code></pre>
            <p>Each square is an object with these properties:</p>
            <ul>
                <li><code>mine</code>, if it has a mine.</li>
                <li><code>open</code>, if you dug it.</li>
                <li><code>flag</code>, if it has a flag.</li>
                <li><code>count</code>, the number of mines around it.</li>
                <li><code>button</code>, its button.</li>
              </ul>
            <p>When <code>row + col</code> is even, the square receives the class <code>light</code>. This gives a checker pattern, as a lawn that somebody mowed in stripes.</p>
        """),
        ("Step 4: The neighbors", """
            <pre><code class="language-javascript">// The squares around (row, col): up to 8 of them, fewer at the edges.
            function neighbors(row, col) {
                const list = [];
                for (let r = row - 1; r &lt;= row + 1; r++) {
                    for (let c = col - 1; c &lt;= col + 1; c++) {
                        if ((r !== row || c !== col) &amp;&amp; r &gt;= 0 &amp;&amp; r &lt; level.rows &amp;&amp; c &gt;= 0 &amp;&amp; c &lt; level.cols) {
                            list.push(grid[r][c]);
                        }
                    }
                }
                return list;
            }</code></pre>
            <p>The squares around a square are one row up, the same row and one row down. They are also one column left, the same column and one column right. These are 9 squares, minus the square itself. At the edges, some of them are outside the field, so the <code>if</code> removes them. A square in a corner has only 3 neighbors.</p>
        """),
        ("Step 5: The mines", """
            <pre><code class="language-javascript">// Put the mines anywhere but on the first square dug or next to it, and
            // count the mines around every square.
            function placeMines(safeRow, safeCol) {
                const safe = neighbors(safeRow, safeCol).concat([grid[safeRow][safeCol]]);
                const places = grid.flat().filter(function (square) {
                    return !safe.includes(square);
                });
                for (let i = 0; i &lt; level.mines; i++) {
                    const index = Math.floor(Math.random() * places.length);
                    places[index].mine = true;
                    places.splice(index, 1);   // so no square gets two mines
                }
                for (let row = 0; row &lt; level.rows; row++) {
                    for (let col = 0; col &lt; level.cols; col++) {
                        grid[row][col].count = neighbors(row, col).filter(function (square) {
                            return square.mine;
                        }).length;
                    }
                }
                minesPlaced = true;
            }</code></pre>
            <p>It is very bad to lose on the first click. For this reason, the code puts the mines after the first dig, and never on that square or next to it. That square then has no mines around it, and always opens a part of the field.</p>
            <p><code>places</code> is all the squares where a mine can go. Select one at random, and give it a mine. Remove it from the list with <code>splice</code>, so that the code cannot select it again. Then each square counts the mines around it, with <code>neighbors</code> and <code>filter</code>.</p>
        """),
        ("Step 6: Dig", """
            <pre><code class="language-javascript">function dig(row, col) {
                const square = grid[row][col];
                if (square.flag || square.open) {
                    return;
                }
                if (!minesPlaced) {
                    placeMines(row, col);
                    startTimer();
                    statusText.textContent = "";
                }
                if (square.mine) {
                    lose(square);
                    return;
                }
                openFrom(row, col);
                if (opened === level.rows * level.cols - level.mines) {
                    win();
                }
            }</code></pre>
            <p>You cannot dig a square with a flag. The first dig puts the mines and starts the clock. A mine ends the game. If there is no mine, the square opens. When the number of open squares is the number of squares without a mine, the field is clear.</p>
        """),
        ("Step 7: Open an empty area", """
            <p>A square with no mines around it shows nothing. All its neighbors are safe, so the game opens them for you. If one of them also has no mines around it, its neighbors also open, and so on. The name of this is <strong>flood fill</strong>. It is as paint that flows out until it touches the numbers around the edge.</p>
            <pre><code class="language-javascript">// Open a square. If there are no mines around it, its neighbors are safe
            // too, so open them, and go on from every neighbor that is also a 0. A list
            // of squares still to open keeps track, instead of a function calling itself.
            function openFrom(row, col) {
                const todo = [[row, col]];
                while (todo.length &gt; 0) {
                    const [r, c] = todo.pop();
                    const square = grid[r][c];
                    if (square.open || square.flag) {
                        continue;
                    }
                    square.open = true;
                    opened++;
                    showSquare(square);
                    if (square.count === 0) {
                        for (let nr = r - 1; nr &lt;= r + 1; nr++) {
                            for (let nc = c - 1; nc &lt;= c + 1; nc++) {
                                if (nr &gt;= 0 &amp;&amp; nr &lt; level.rows &amp;&amp; nc &gt;= 0 &amp;&amp; nc &lt; level.cols &amp;&amp; !grid[nr][nc].open) {
                                    todo.push([nr, nc]);
                                }
                            }
                        }
                    }
                }
            }</code></pre>
            <p><code>todo</code> is a list of squares to open. Remove one with <code>pop</code>, and open it. If its count is 0, put all its neighbors on the list. The <code>continue</code> at the top skips a square that is open. For this reason, the code opens each square only one time, and the loop ends when the list is empty.</p>
            <p>A function that runs itself for each neighbor also works. But on a large empty field, that is thousands of calls in each other. Then the browser can have no more space for them. A list can be as long as necessary.</p>
        """),
        ("Step 8: Flags and the right mouse button", """
            <pre><code class="language-javascript">            button.addEventListener("contextmenu", function (event) {
                            event.preventDefault();   // no browser menu on a right-click
                            toggleFlag(row, col);
                        });</code></pre>
            <p>A right-click sends a <code>contextmenu</code> event, because it usually opens the menu of the browser. <code>preventDefault()</code> stops the menu, and the square receives a flag.</p>
            <p>A phone has no right button. For this reason, there is a button above the field that changes between Dig and Flag. Each click looks at it:</p>
            <pre><code class="language-javascript">function clickSquare(row, col) {
                const square = grid[row][col];
                if (gameOver) {
                    return;
                }
                if (square.open) {
                    openAround(row, col);
                } else if (flagTool) {
                    toggleFlag(row, col);
                } else {
                    dig(row, col);
                }
            }</code></pre>
            <p>The button has <code>aria-pressed</code>, which the code sets to true or false. This shows a screen reader that the button is a switch, and if it is on.</p>
        """),
        ("Step 9: Open around a number", """
            <pre><code class="language-javascript">// A click on a number with as many flags around it as its number digs all
            // the other squares around it. (If a flag is wrong, that digs up a mine.)
            function openAround(row, col) {
                const square = grid[row][col];
                const around = neighbors(row, col);
                const flagged = around.filter(function (s) { return s.flag; }).length;
                if (square.count === 0 || flagged !== square.count) {
                    return;
                }
                for (let r = row - 1; r &lt;= row + 1; r++) {
                    for (let c = col - 1; c &lt;= col + 1; c++) {
                        if (r &gt;= 0 &amp;&amp; r &lt; level.rows &amp;&amp; c &gt;= 0 &amp;&amp; c &lt; level.cols &amp;&amp; !gameOver) {
                            dig(r, c);
                        }
                    }
                }
            }</code></pre>
            <p>When you put flags on all the mines around a number, the other squares around it are safe. When you click the number, the game digs all of them at the same time. This saves many clicks. But if one of the flags is wrong, it digs a mine. For this reason, use it carefully.</p>
        """),
        ("Step 10: Win and lose", """
            <pre><code class="language-javascript">function win() {
                gameOver = true;
                clearInterval(timer);
                // Every mine left is now known: flag them all.
                grid.flat().forEach(function (square) {
                    if (square.mine &amp;&amp; !square.flag) {
                        square.flag = true;
                        flags++;
                        showSquare(square);
                    }
                });
                showCounters();
                ...
            }

            function lose(hit) {
                gameOver = true;
                clearInterval(timer);
                hit.boom = true;
                // Show every mine, and the flags that were wrong.
                grid.flat().forEach(function (square) {
                    if (square.mine || square.flag) {
                        square.shown = true;
                        showSquare(square);
                    }
                });
                ...
            }</code></pre>
            <p>When you win, all the other mines are in the squares that you did not dig. For this reason, the game puts flags on them for you, and the field becomes gold. When you lose, all the mines show, and the mine that you dug is red. A flag where there was no mine has a cross. For this reason, you can see your errors.</p>
            <pre><code class="language-javascript">function startTimer() {
                clearInterval(timer);
                timer = setInterval(function () {
                    seconds++;
                    showCounters();
                }, 1000);
            }</code></pre>
            <p><code>setInterval</code> runs the function again and again, one time each second. <code>clearInterval</code> stops it when you win, when you lose, and when a new game starts.</p>
        """),
        ("Step 11: A flag and a mine in CSS", """
            <p>The flag and the mine are not pictures. Each square has two pseudo-elements, <code>::before</code> and <code>::after</code>, and they are sufficient:</p>
            <pre><code class="language-css">.cell.flag::before {
                content: "";
                position: absolute;
                left: 36%;
                top: 18%;
                width: 7%;
                height: 64%;
                background-color: #3b2a1a;
            }

            .cell.flag::after {
                content: "";
                position: absolute;
                left: 42%;
                top: 18%;
                border-left: calc(100cqw / var(--cols) * 0.32) solid #d93a3a;
                border-top: calc(100cqw / var(--cols) * 0.16) solid transparent;
                border-bottom: calc(100cqw / var(--cols) * 0.16) solid transparent;
            }

            .cell.mine::before {
                content: "";
                position: absolute;
                inset: 24%;
                border-radius: 50%;
                background-image: radial-gradient(circle at 35% 35%, #888888, #111111 60%);
                box-shadow: 0 0 0 2px rgba(17, 17, 17, 0.25);
            }</code></pre>
            <ul>
                <li>The pole is a thin dark box.</li>
                <li>The flag is a <strong>CSS triangle</strong>. This is a box with no size, and thick borders. Where two borders meet, they have an angle. Make the top and bottom borders transparent and the left border red. Then only a red triangle that points right shows.</li>
                <li>The mine is a circle with a <code>radial-gradient</code>, light up to the left and dark at the edge. For this reason, it looks as a ball.</li>
              </ul>
            <p>Their sizes are in percent, or in the same <code>100cqw / var(--cols)</code> as the numbers. For this reason, they fit squares of all sizes.</p>
        """),
    ],
    "test": [
        "Dig a square. Make sure that the first dig always opens an area.",
        "When you lose, count the mines around some numbers. Make sure that the numbers are correct.",
        "Put a flag with a right-click, and with the Dig / Flag button.",
        "Put flags on all the mines around a number, and click the number.",
        "Win a game. Make sure that each mine receives a flag, and that the clock stops.",
        "Put a flag where there is no mine, and lose. Make sure that the flag has a cross.",
        "Use the hard size in a narrow window. Make sure that the numbers become smaller with the squares.",
    ],
    "try": [
        "On a phone, put a flag when you hold a finger on a square for half a second. Look at the <code>pointerdown</code> and <code>pointerup</code> events and <code>setTimeout</code>.",
        "Save the best time for each size in <code>localStorage</code>.",
        "Add a question mark as a third state, for squares where you are not sure.",
    ],
    "app": "With the Dig / Flag button, Minesweeper also works on a phone.",
}
