"""The tutorial for reversi-ai. Build it with: python3 _scripts/make-tutorial.py reversi-ai"""

SPEC = {
    "slug": "reversi-ai", "number": "04", "title": "Reversi vs computer",
    "game": "reversi",
    "chapter": "07", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "computer player", "ai", "minimax", "greedy", "weights", "undo", "pass"],
    "keep_finished": True,
    "intro": [
        "The same game as <a href=\"/tutorials/web/reversi/\">Reversi</a>, but white can be played by the computer. The easy computer takes the move that flips the most pieces. The hard one looks four moves ahead, and knows which squares on the board are worth having.",
        "Start from your Reversi page. Taking turns with the computer works exactly as in <a href=\"/tutorials/web/four-in-a-row-ai/\">Four in a Row vs computer</a>, and the hard computer uses the same minimax. This tutorial is mostly about why the move that flips the most pieces is often a bad move.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Add the same drop-down list as in Four in a Row vs computer under the New game button:</p>
            <pre><code class="language-html">&lt;p&gt;
              &lt;label for="mode"&gt;Play against:&lt;/label&gt;
              &lt;select id="mode"&gt;
                &lt;option value="pvp"&gt;A friend&lt;/option&gt;
                &lt;option value="easy" selected&gt;The computer (easy)&lt;/option&gt;
                &lt;option value="hard"&gt;The computer (hard)&lt;/option&gt;
              &lt;/select&gt;
            &lt;/p&gt;</code></pre>
        """),
        ("Step 2: Taking turns", """
            <p>This is the same as in Four in a Row vs computer:</p>
            <ul>
                <li><code>isComputersTurn()</code> is true when the mode isn't "pvp" and it is white's turn.</li>
                <li>A click on a square only plays if it isn't the computer's turn.</li>
                <li>At the end of <code>nextTurn</code>, if the game goes on and it's the computer's turn, <code>computerTimer = setTimeout(computerMove, COMPUTER_DELAY)</code>.</li>
                <li><code>newGame</code> starts with <code>clearTimeout(computerTimer)</code>.</li>
                <li>The hints aren't shown while the computer thinks.</li>
              </ul>
            <p>Passing needs no extra code. If you can't move, <code>nextTurn</code> keeps white as the player, and the computer simply moves again. In the first version, you could click during the computer's turn, and New game didn't cancel the computer's move, so it could land on the new board.</p>
        """),
        ("Step 3: Doing and undoing a move", """
            <pre><code class="language-javascript">function doMove(move, who) {
                board[move.row][move.col] = who;
                move.flips.forEach(function ([r, c]) {
                    board[r][c] = who;
                });
            }

            function undoMove(move, who) {
                board[move.row][move.col] = null;
                move.flips.forEach(function ([r, c]) {
                    board[r][c] = other(who);
                });
            }</code></pre>
            <p>A move from <code>validMoves</code> already knows which pieces it flips. So undoing it is easy: empty the square, and flip those pieces back to the other color. <code>play</code> now uses <code>doMove</code> too.</p>
        """),
        ("Step 4: The easy computer", """
            <pre><code class="language-javascript">function computerMove() {
                const moves = validMoves(COMPUTER);
                let best = moves[0];
                let bestScore = -Infinity;
                moves.forEach(function (move) {
                    let score;
                    if (modeSelect.value === "easy") {
                        score = move.flips.length;
                    } else {
                        doMove(move, COMPUTER);
                        score = minimax(HUMAN, DEPTH - 1);
                        undoMove(move, COMPUTER);
                    }
                    if (score &gt; bestScore) {
                        bestScore = score;
                        best = move;
                    }
                });
                play(best.row, best.col);
            }</code></pre>
            <p>The easy computer's score for a move is just how many pieces it flips. This is called a <strong>greedy</strong> computer: it always takes the most it can get right now. It is fun to play against, because it falls into traps.</p>
        """),
        ("Step 5: Not all squares are equal", """
            <p>In Reversi, a piece in a corner can never be flipped: there is no square beyond it to trap it from. Pieces on the edges are hard to flip. And the squares right next to a corner are dangerous: a piece there often lets the other player into the corner. Having many pieces in the middle of the game means little, because they flip back and forth.</p>
            <p>So the hard computer gives every square a value:</p>
            <pre><code class="language-javascript">const WEIGHTS = [
                [100, -20, 10, 5, 5, 10, -20, 100],
                [-20, -50, -2, -2, -2, -2, -50, -20],
                [10, -2, 1, 1, 1, 1, -2, 10],
                [5, -2, 1, 0, 0, 1, -2, 5],
                [5, -2, 1, 0, 0, 1, -2, 5],
                [10, -2, 1, 1, 1, 1, -2, 10],
                [-20, -50, -2, -2, -2, -2, -50, -20],
                [100, -20, 10, 5, 5, 10, -20, 100]
            ];</code></pre>
            <p>Laid out like that, the code looks like the board: 100 in the corners, -50 for the squares diagonally next to them. <code>scoreBoard()</code> adds up the values of the computer's squares and takes away the values of the human's.</p>
        """),
        ("Step 6: Looking ahead", """
            <pre><code class="language-javascript">function minimax(who, depth) {
                const moves = validMoves(who);
                if (moves.length === 0) {
                    if (validMoves(other(who)).length === 0) {
                        return (count(COMPUTER) - count(HUMAN)) * 1000;
                    }
                    return minimax(other(who), depth - 1);
                }
                if (depth &lt;= 0) {
                    return scoreBoard();
                }
                let best = who === COMPUTER ? -Infinity : Infinity;
                moves.forEach(function (move) {
                    doMove(move, who);
                    const score = minimax(other(who), depth - 1);
                    undoMove(move, who);
                    best = who === COMPUTER ? Math.max(best, score) : Math.min(best, score);
                });
                return best;
            }</code></pre>
            <p>This is the minimax from Four in a Row vs computer, with two things that are special for Reversi:</p>
            <ul>
                <li>If the player can't move, but the other one can, that is a pass: go on with the other player. A pass also uses up one depth, so the search always ends.</li>
                <li>If neither can move, the game is over, and now the number of pieces is all that counts. Times 1000, so a win always beats any square values.</li>
              </ul>
            <p>Four moves deep is a few thousand boards, which takes a fraction of a second. Try changing <code>DEPTH</code> to 5 or 6 and feel the difference in strength and in waiting time.</p>
        """),
    ],
    "test": [
        "Play the easy computer. Give it a chance to flip many pieces next to a corner, and then take the corner.",
        "Try the same trap on the hard computer.",
        "Get into a position where you can't move. The computer should move again.",
        "Press New game while the computer is thinking.",
    ],
    "try": [
        "Change the weights and see if the computer gets better or worse.",
        "Add \"mobility\" to <code>scoreBoard</code>: a point for each move the computer can make, minus one for each move the human can make. Having moves to choose from is worth a lot in Reversi.",
        "Let the human choose to play white, so the computer starts.",
    ],
}
