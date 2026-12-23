"""The tutorial for reversi-ai. Build it with: python3 _scripts/make-tutorial.py reversi-ai"""

SPEC = {
    "slug": "reversi-ai", "number": "04", "title": "Reversi vs computer",
    "game": "reversi",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "computer player", "ai", "minimax", "greedy", "weights", "undo", "pass"],
    "keep_finished": True,
    "intro": [
        "This is the same game as <a href=\"/tutorials/web/reversi/\">Reversi</a>, but the computer can play white. The easy computer takes the move that turns over the most pieces. The hard computer looks four moves ahead, and uses the squares on the board that have a high value.",
        "Start from your Reversi page. The turns with the computer work exactly as in <a href=\"/tutorials/web/four-in-a-row-ai/\">Four in a Row vs computer</a>, and the hard computer uses the same minimax. This tutorial mostly explains why the move that turns over the most pieces is frequently a bad move.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Below the New game button, add the same drop-down list as in Four in a Row vs computer:</p>
            <pre><code class="language-html">&lt;p&gt;
              &lt;label for="mode"&gt;Play against:&lt;/label&gt;
              &lt;select id="mode"&gt;
                &lt;option value="pvp"&gt;A friend&lt;/option&gt;
                &lt;option value="easy" selected&gt;The computer (easy)&lt;/option&gt;
                &lt;option value="hard"&gt;The computer (hard)&lt;/option&gt;
              &lt;/select&gt;
            &lt;/p&gt;</code></pre>
        """),
        ("Step 2: Turns", """
            <p>This is the same as in Four in a Row vs computer:</p>
            <ul>
                <li><code>isComputersTurn()</code> is true when the mode is not "pvp", and it is the turn of white.</li>
                <li>A click on a square plays only if it is not the turn of the computer.</li>
                <li>At the end of <code>nextTurn</code>, if it is the turn of the computer, the code sets <code>computerTimer = setTimeout(computerMove, COMPUTER_DELAY)</code>.</li>
                <li><code>newGame</code> starts with <code>clearTimeout(computerTimer)</code>.</li>
                <li>The hints do not show while the computer calculates.</li>
              </ul>
            <p>A pass does not have more code. If you cannot move, <code>nextTurn</code> keeps white as the player, and the computer moves again. In the first version, you can click during the turn of the computer. Also, New game does not cancel the move of the computer, so the move can occur on the new board.</p>
        """),
        ("Step 3: Do and undo a move", """
            <p>These functions do and undo a move:</p>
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
            <p>A move from <code>validMoves</code> contains the pieces that it turns over. For this reason, it is easy to undo it. Make the square empty, and turn those pieces back to the other color. <code>play</code> now also uses <code>doMove</code>.</p>
        """),
        ("Step 4: The easy computer", """
            <p>This function selects a move:</p>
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
            <p>For the easy computer, the score of a move is only the number of pieces that it turns over. The name of this type of computer is <strong>greedy</strong>. It always takes the most that it can have now. It is fun to play against it, because it falls into traps.</p>
        """),
        ("Step 5: Not all squares are equal", """
            <p>In Reversi, a piece in a corner can never turn over. There is no square beyond it, so no piece can trap it. Pieces on the edges are difficult to turn over. The squares directly next to a corner are dangerous. A piece there frequently gives the corner to the other player. Many pieces in the middle of the game are not important, because they turn over again and again.</p>
            <p>For this reason, the hard computer gives each square a value:</p>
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
            <p>In this form, the code looks like the board. The corners have 100, and the squares diagonally next to them have -50. <code>scoreBoard()</code> adds the values of the squares of the computer, and subtracts the values of the squares of the human.</p>
        """),
        ("Step 6: Look ahead", """
            <p>This is the search:</p>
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
            <p>This is the minimax from Four in a Row vs computer, with two special parts for Reversi:</p>
            <ul>
                <li>If the player cannot move, but the other player can, that is a pass. Then the search continues with the other player. A pass also uses one depth, so the search always ends.</li>
                <li>If no player can move, the game ends. Then only the number of pieces counts. The code multiplies it by 1000, so a win always beats all square values.</li>
              </ul>
            <p>Four moves deep is some thousand boards, which takes less than a second. Change <code>DEPTH</code> to 5 or 6, and see the difference in strength and in time.</p>
        """),
    ],
    "test": [
        "Play against the easy computer. Give it a chance to turn over many pieces next to a corner, and then take the corner.",
        "Use the same trap against the hard computer.",
        "Go to a position where you cannot move. Make sure that the computer moves again.",
        "While the computer calculates, push New game.",
    ],
    "try": [
        "Change the weights. Find if the computer becomes better or worse.",
        "Add \"mobility\" to <code>scoreBoard</code>. Add a point for each possible move of the computer. Subtract one for each possible move of the human. In Reversi, many possible moves have a high value.",
        "Make it possible for the human to play white. Then the computer starts.",
    ],
}
