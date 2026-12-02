"""The tutorial for four-in-a-row-ai. Build it with: python3 _scripts/make-tutorial.py four-in-a-row-ai"""

SPEC = {
    "slug": "four-in-a-row-ai", "number": "08", "title": "Four in a Row vs computer",
    "game": "four-in-a-row",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "computer player", "ai", "minimax", "recursion", "look ahead", "setTimeout", "clearTimeout", "select"],
    "keep_finished": True,
    "intro": [
        "The same game as <a href=\"/tutorials/web/four-in-a-row/\">Four in a Row</a>, but now yellow can be played by the computer. There are two levels. The easy computer follows three simple rules. The hard one tries every move five moves ahead and picks the best one.",
        "Start from your Four in a Row page. Everything from it stays the same. This tutorial only shows what is new: taking turns with the computer, and two ways for the computer to choose a move.",
    ],
    "steps": [
        ("Step 1: Choosing who to play", """
            <p>Add a drop-down list under the New game button:</p>
            <pre><code class="language-html">&lt;p&gt;
              &lt;label for="mode"&gt;Play against:&lt;/label&gt;
              &lt;select id="mode"&gt;
                &lt;option value="pvp"&gt;A friend&lt;/option&gt;
                &lt;option value="easy" selected&gt;The computer (easy)&lt;/option&gt;
                &lt;option value="hard"&gt;The computer (hard)&lt;/option&gt;
              &lt;/select&gt;
            &lt;/p&gt;</code></pre>
            <p><code>selected</code> makes the easy computer the default. The code reads the choice with <code>modeSelect.value</code>, which is <code>"pvp"</code>, <code>"easy"</code> or <code>"hard"</code>. Changing it starts a new game:</p>
            <pre><code class="language-javascript">modeSelect.addEventListener("change", newGame);</code></pre>
            <p>The CSS is the same as before.</p>
        """),
        ("Step 2: Whose turn is it?", """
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
            <p>Use <code>showTurn()</code> where <code>newGame</code> and <code>play</code> used to set the status text. The click on a place now checks whose turn it is first, so you can't play the computer's move for it:</p>
            <pre><code class="language-javascript">cell.addEventListener("click", function () {
                if (!isComputersTurn()) {
                    play(col);
                }
            });</code></pre>
            <p>In the first version of this game, that check only looked for the easy computer. Against the hard one, you could click while it was thinking and play yellow's move yourself.</p>
        """),
        ("Step 3: Letting the computer move", """
            <p>At the end of <code>play</code>, after switching player, start the computer's move if it is its turn:</p>
            <pre><code class="language-javascript">player = player === 1 ? 2 : 1;
            showTurn();
            if (isComputersTurn()) {
                computerTimer = setTimeout(computerMove, COMPUTER_DELAY);
            }</code></pre>
            <pre><code class="language-javascript">function computerMove() {
                const col = modeSelect.value === "easy" ? easyMove() : hardMove();
                play(col);
            }</code></pre>
            <p>The computer could move right away, but then its piece would show up at the same time as yours, and you wouldn't see what it did. Half a second (<code>COMPUTER_DELAY = 500</code>) feels like it is thinking.</p>
            <p>The computer calls the same <code>play</code> as a click does. All the rules, the win check and switching player are in one place, and both players use them.</p>
            <p>The waiting has one trap. If you press New game during that half second, the computer's move from the old game would land on the new board. So <code>setTimeout</code> gives us a number for the timer, we keep it in <code>computerTimer</code>, and the first thing <code>newGame</code> does is cancel it:</p>
            <pre><code class="language-javascript">function newGame() {
                clearTimeout(computerTimer);
                ...</code></pre>
        """),
        ("Step 4: Trying a move and taking it back", """
            <p>Both computers need to ask "what if I played here?". The simplest way is to really put the piece in <code>grid</code>, check, and take it out again:</p>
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
            <p>Only <code>grid</code> is changed, not the page, so the player never sees it. It is important to always put it back to 0, also when the move wins. That is why we save the answer in <code>wins</code> first, and return it after cleaning up.</p>
        """),
        ("Step 5: The easy computer", """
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
                <li>If the human would win by playing in a column, play there first and block it.</li>
                <li>Otherwise, play as near the middle as possible. Pieces in the middle are part of more lines of four than pieces at the edge.</li>
              </ol>
            <p><code>open</code> is the columns that aren't full, middle first. <code>find</code> gives the first column where the test is true, or <code>undefined</code> if there is none. We compare with <code>undefined</code> and not just <code>if (win)</code>, because column 0 is a real answer, but 0 counts as false in an <code>if</code>.</p>
        """),
        ("Step 6: Looking ahead", """
            <p>The easy computer only looks one move ahead. It can't see a trap, where you make two threats at once and it can only block one of them. To see that, the computer has to think "if I play here, then you play there, then I play here..."</p>
            <p>That is what <strong>minimax</strong> does. Give every board a score: big when it is good for the computer, small when it is good for the human. Then:</p>
            <ul>
                <li>On the computer's turn, it picks the move with the <strong>biggest</strong> score.</li>
                <li>On the human's turn, it expects the human to pick the move with the <strong>smallest</strong> score, the best move for the human.</li>
              </ul>
            <p>To find the score of a move, it tries all the answers to it, and all the answers to those, and so on, a few moves deep. That is a function that calls itself, which is called <strong>recursion</strong>:</p>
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
            <p><code>minimax</code> is called right after a piece was put at <code>(row, col)</code>. Read it from the top:</p>
            <ul>
                <li>If that piece won, the game is over, and we know the score: 1000 if the computer won, -1000 if the human did. <code>+ depth</code> makes a quick win worth a little more than a slow one, so the computer doesn't wait to win. And a loss far away is a little less bad than one next turn, so it fights on.</li>
                <li>If <code>depth</code> is 0, we have looked far enough. We don't know who will win, so we make a guess with <code>scoreBoard()</code> (next step).</li>
                <li>Otherwise it is <code>next</code>'s turn. Try each column the same way as in <code>winsIn</code>: put the piece in, ask <code>minimax</code> for the score with one less depth, and take the piece out. Keep the biggest score if it is the computer's turn, the smallest if it is the human's.</li>
                <li><code>continue</code> skips the rest of the loop for a full column. If every column is full, the board is full, and a draw scores 0.</li>
              </ul>
            <p>Every call has a smaller <code>depth</code> than the one before, so it always ends. <code>hardMove</code> tries each column for the computer and keeps the one with the biggest score:</p>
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
            <p>It looks at the middle columns first, and only takes a new column if it is strictly better (<code>&gt;</code>). So when two moves are just as good, the one nearer the middle wins.</p>
        """),
        ("Step 7: Scoring a board nobody has won", """
            <p>When <code>depth</code> runs out, we need a guess. Every line of four places on the board is a chance to win. A line with only yellow pieces in it is good for the computer, the more the better. A line with both colors in it can never be won by anyone, so it is worth nothing:</p>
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
            <p><code>scoreBoard</code> goes through every place on the board and every direction from <code>DIRECTIONS</code>. If a line of four from there fits on the board, it counts the yellow and red pieces in it, and adds up <code>scoreLine</code> for all of them. The numbers 5 and 2 are just a guess that works well. Try changing them and see if the computer gets better or worse.</p>
        """),
        ("Step 8: How deep?", """
            <p>With <code>DEPTH = 5</code>, the computer looks at 7 moves, then 7 answers to each, and so on, five times: 7 × 7 × 7 × 7 × 7 = 16,807 boards. That takes well under a tenth of a second. Each extra move ahead is 7 times more work: depth 7 is over 800,000 boards and you would notice the wait. Five is strong enough to beat most people, and to never miss a simple win or block.</p>
        """),
    ],
    "test": [
        "Put three red in a row with an empty place at the end. Both computers should block it.",
        "Give the computer three in a row and don't block it. It should win, not block something else.",
        "Click the board while it says \"Yellow is thinking...\". Nothing should happen.",
        "Press New game right after your move. The computer's move should not show up on the new board.",
        "Choose \"A friend\". Both colors should be played by clicking again.",
    ],
    "try": [
        "Add a choice for who starts, so the computer can play first.",
        "Make the easy computer pick a random free column sometimes, so it doesn't play the same way every game.",
        "Look up <strong>alpha-beta pruning</strong>. It skips moves that can't change the answer, and lets the hard computer look a few moves deeper in the same time.",
    ],
}
