"""The tutorial for four-in-a-row-ai. Build it with: python3 _scripts/make-tutorial.py four-in-a-row-ai"""

SPEC = {
    "slug": "four-in-a-row-ai", "number": "08", "title": "Four in a Row vs computer",
    "game": "four-in-a-row",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "computer player", "ai", "minimax", "recursion", "look ahead", "setTimeout", "clearTimeout", "select"],
    "keep_finished": True,
    "intro": [
        "This is the same game as <a href=\"/tutorials/web/four-in-a-row/\">Four in a Row</a>, but now the computer can play yellow. There are two levels. The easy computer uses three simple rules. The hard computer examines each move five moves ahead, and selects the best move.",
        "Start from your Four in a Row page. All its code stays the same. This tutorial shows only the new parts. These are turns with the computer, and two methods for the computer to select a move.",
    ],
    "steps": [
        ("Step 1: Select the other player", """
            <p>Below the New game button, add a drop-down list:</p>
            <pre><code class="language-html">&lt;p&gt;
              &lt;label for="mode"&gt;Play against:&lt;/label&gt;
              &lt;select id="mode"&gt;
                &lt;option value="pvp"&gt;A friend&lt;/option&gt;
                &lt;option value="easy" selected&gt;The computer (easy)&lt;/option&gt;
                &lt;option value="hard"&gt;The computer (hard)&lt;/option&gt;
              &lt;/select&gt;
            &lt;/p&gt;</code></pre>
            <p><code>selected</code> makes the easy computer the default. The code reads the choice with <code>modeSelect.value</code>, which is <code>"pvp"</code>, <code>"easy"</code> or <code>"hard"</code>. A change starts a new game:</p>
            <pre><code class="language-javascript">modeSelect.addEventListener("change", newGame);</code></pre>
            <p>The CSS is the same as before.</p>
        """),
        ("Step 2: Whose turn is it?", """
            <p>These functions find and show the turn:</p>
            <pre><code class="language-javascript">const HUMAN = 1;
            const COMPUTER = 2;

            function isComputersTurn() {
                return modeSelect.value !== "pvp" &amp;&amp; player === COMPUTER;
            }

            function showTurn() {
                if (isComputersTurn()) {
                    statusText.textContent = NAMES[player] + " is thinking...";
                } else {
                    statusText.textContent = NAMES[player] + "'s turn";
                }
            }</code></pre>
            <p>Use <code>showTurn()</code> at the locations where <code>newGame</code> and <code>play</code> set the status text before. Now, the click on a place first finds whose turn it is. For this reason, you cannot play the move of the computer:</p>
            <pre><code class="language-javascript">cell.addEventListener("click", function () {
                if (!isComputersTurn()) {
                    play(col);
                }
            });</code></pre>
            <p>In the first version of this game, that test looked only for the easy computer. Against the hard computer, you can click while it calculates, and play the move of yellow.</p>
        """),
        ("Step 3: The move of the computer", """
            <p>At the end of <code>play</code>, after the change of player, start the move of the computer if it is its turn:</p>
            <pre><code class="language-javascript">player = player === 1 ? 2 : 1;
            showTurn();
            if (isComputersTurn()) {
                computerTimer = setTimeout(computerMove, COMPUTER_DELAY);
            }</code></pre>
            <pre><code class="language-javascript">function computerMove() {
                const col = modeSelect.value === "easy" ? easyMove() : hardMove();
                play(col);
            }</code></pre>
            <p>The computer can move immediately, but then its piece comes at the same time as your piece. Then you do not see its move. Half a second (<code>COMPUTER_DELAY = 500</code>) looks like the computer calculates.</p>
            <p>The computer uses the same <code>play</code> as a click does. All the rules, the test for a win and the change of player are at one location, and the two players use them.</p>
            <p>The wait has one problem. If you push New game during that half second, the move of the computer from the old game occurs on the new board. For this reason, the code keeps the number of the timer from <code>setTimeout</code> in <code>computerTimer</code>. The first action of <code>newGame</code> is to cancel it:</p>
            <pre><code class="language-javascript">function newGame() {
                clearTimeout(computerTimer);
                ...</code></pre>
        """),
        ("Step 4: Try a move and take it back", """
            <p>The two computers must ask "what occurs if I play here?". The simplest method is to put the piece in <code>grid</code>, examine the result, and remove the piece:</p>
            <pre><code class="language-javascript">function winsIn(col, who) {
                const row = freeRow(col);
                if (row === -1) {
                    return false;
                }
                grid[row][col] = who;
                const wins = findWin(row, col) !== null;
                grid[row][col] = 0;
                return wins;
            }</code></pre>
            <p>The function changes only <code>grid</code>, not the page, so the player never sees it. It is important to always set the place back to 0, also when the move wins. For this reason, the function saves the answer in <code>wins</code> first, and gives it after it removes the piece.</p>
        """),
        ("Step 5: The easy computer", """
            <p>This function selects the move of the easy computer:</p>
            <pre><code class="language-javascript">const MIDDLE_FIRST = [3, 2, 4, 1, 5, 0, 6];

            function easyMove() {
                const open = MIDDLE_FIRST.filter(function (col) {
                    return freeRow(col) !== -1;
                });
                const win = open.find(function (col) {
                    return winsIn(col, COMPUTER);
                });
                if (win !== undefined) {
                    return win;
                }
                const block = open.find(function (col) {
                    return winsIn(col, HUMAN);
                });
                if (block !== undefined) {
                    return block;
                }
                return open[0];
            }</code></pre>
              <ol>
                <li>If a move wins, take it.</li>
                <li>If the human can win with a move in a column, play there first, and block it.</li>
                <li>If not, play as near the middle as possible. Pieces in the middle are part of more lines of four than pieces at the edge.</li>
              </ol>
            <p><code>open</code> is the columns that are not full, with the middle first. <code>find</code> gives the first column where the test is true, or <code>undefined</code> if there is no such column. The code compares with <code>undefined</code>, not only <code>if (win)</code>. Column 0 is a real answer, but 0 is false in an <code>if</code>.</p>
        """),
        ("Step 6: Looking ahead", """
            <p>The easy computer looks only one move ahead. It cannot see a trap, where you make two threats at the same time, and it can block only one of them. To see that, the computer must examine "if I play here, then you play there, then I play here..."</p>
            <p><strong>Minimax</strong> does this. It gives each board a score. The score is large when the board is good for the computer, and small when it is good for the human. Then:</p>
            <ul>
                <li>On the turn of the computer, it selects the move with the <strong>largest</strong> score.</li>
                <li>On the turn of the human, it expects the move with the <strong>smallest</strong> score. That is the best move for the human.</li>
              </ul>
            <p>To find the score of a move, it examines all the answers to it, and all the answers to those, some moves deep. This is a function that uses itself. The name of this method is <strong>recursion</strong>:</p>
            <pre><code class="language-javascript">function minimax(row, col, depth) {
                const who = grid[row][col];
                if (findWin(row, col)) {
                    return who === COMPUTER ? 1000 + depth : -1000 - depth;
                }
                if (depth === 0) {
                    return scoreBoard();
                }

                const next = who === COMPUTER ? HUMAN : COMPUTER;
                let best = next === COMPUTER ? -Infinity : Infinity;
                let anyMove = false;
                for (let c = 0; c &lt; COLS; c++) {
                    const r = freeRow(c);
                    if (r === -1) {
                        continue;
                    }
                    anyMove = true;
                    grid[r][c] = next;
                    const score = minimax(r, c, depth - 1);
                    grid[r][c] = 0;
                    best = next === COMPUTER ? Math.max(best, score) : Math.min(best, score);
                }
                return anyMove ? best : 0;
            }</code></pre>
            <p>The code uses <code>minimax</code> immediately after it puts a piece at <code>(row, col)</code>. Read it from the top:</p>
            <ul>
                <li>If that piece won, the game ends, and the score is clear. It is 1000 if the computer won, and -1000 if the human won. Because of <code>+ depth</code>, a fast win has a little more value than a slow win. For this reason, the computer does not wait to win. Also, a loss far ahead is a little better than a loss in the next turn. For this reason, the computer continues to fight.</li>
                <li>If <code>depth</code> is 0, the search is sufficiently deep. The winner is not clear, so the code estimates the score with <code>scoreBoard()</code> (next step).</li>
                <li>If not, it is the turn of <code>next</code>. The code examines each column in the same way as in <code>winsIn</code>. It puts the piece in, asks <code>minimax</code> for the score with one less depth, and removes the piece. It keeps the largest score on the turn of the computer, and the smallest on the turn of the human.</li>
                <li><code>continue</code> skips the other part of the loop for a full column. If all the columns are full, the board is full, and a draw scores 0.</li>
              </ul>
            <p>Each call has a smaller <code>depth</code> than the call before it, so it always ends. <code>hardMove</code> examines each column for the computer, and keeps the column with the largest score:</p>
            <pre><code class="language-javascript">function hardMove() {
                let bestCol = -1;
                let bestScore = -Infinity;
                for (const col of MIDDLE_FIRST) {
                    const row = freeRow(col);
                    if (row === -1) {
                        continue;
                    }
                    grid[row][col] = COMPUTER;
                    const score = minimax(row, col, DEPTH - 1);
                    grid[row][col] = 0;
                    if (score &gt; bestScore) {
                        bestScore = score;
                        bestCol = col;
                    }
                }
                return bestCol;
            }</code></pre>
            <p>It looks at the middle columns first. It takes a new column only if it is better (<code>&gt;</code>), not if it is equal. For this reason, when two moves are equally good, the move nearer the middle wins.</p>
        """),
        ("Step 7: The score of a board that no player won", """
            <p>When <code>depth</code> is 0, the code must estimate the score. Each line of four places on the board is a chance to win. A line with only yellow pieces is good for the computer, and more pieces are better. No player can win a line with the two colors in it, so it has no value:</p>
            <pre><code class="language-javascript">function scoreLine(mine, theirs) {
                if (mine &gt; 0 &amp;&amp; theirs &gt; 0) {
                    return 0;
                }
                if (mine === 3) {
                    return 5;
                }
                if (mine === 2) {
                    return 2;
                }
                if (theirs === 3) {
                    return -5;
                }
                if (theirs === 2) {
                    return -2;
                }
                return 0;
            }</code></pre>
            <p><code>scoreBoard</code> goes through each place on the board, and each direction from <code>DIRECTIONS</code>. If a line of four from there fits on the board, it counts the yellow and red pieces in it. It adds <code>scoreLine</code> for all the lines. The numbers 5 and 2 are only an estimate that works well. Change them, and find if the computer becomes better or worse.</p>
        """),
        ("Step 8: How deep?", """
            <p>With <code>DEPTH = 5</code>, the computer looks at 7 moves, then 7 answers to each, and so on, five times. That is 7 × 7 × 7 × 7 × 7 = 16,807 boards, which takes much less than a tenth of a second. Each more move ahead is 7 times more work. Depth 7 is more than 800,000 boards, and you can feel the wait. Five is sufficiently strong to beat most persons, and to never miss a simple win or block.</p>
        """),
    ],
    "test": [
        "Put three red pieces in a row with an empty place at the end. Make sure that the two computers block it.",
        "Give the computer three in a row, and do not block it. Make sure that it wins, and does not block a different line.",
        "Click the board while it shows \"Yellow is thinking...\". Make sure that nothing occurs.",
        "Push New game immediately after your move. Make sure that the move of the computer does not show on the new board.",
        "Select \"A friend\". Make sure that clicks play the two colors again.",
    ],
    "try": [
        "Add a choice for the first player, so that the computer can play first.",
        "Make the easy computer sometimes select a random empty column. Then it does not play each game in the same way.",
        "Find information about <strong>alpha-beta pruning</strong>. It skips moves that cannot change the answer. Then the hard computer can look some moves deeper in the same time.",
    ],
}
