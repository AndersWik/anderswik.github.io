"""The tutorial for checkers. Build it with: python3 _scripts/make-tutorial.py checkers"""

SPEC = {
    "slug": "checkers", "number": "13", "title": "Checkers",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "checkers", "draughts", "board", "recursion", "multi-jump", "minimax", "alpha-beta", "pruning", "computer player", "slice", "filter"],
    "intro": [
        "Checkers, also with the name draughts, is red against black on the dark squares of an 8 by 8 board. Pieces move one step diagonally forward. They jump over the pieces of the other side to take them. If you can jump, you must jump. If you can jump again from the new square, you must continue.",
        "A piece that arrives at the far side becomes a king, which moves in the two directions. Play against a friend, or against the computer.",
        "The game uses the same type of board as <a href=\"/tutorials/web/reversi/\">Reversi</a>, and the same minimax as <a href=\"/tutorials/web/reversi-ai/\">Reversi vs computer</a>. The new subjects are jumps with many steps, which <strong>recursion</strong> finds, and <strong>alpha-beta pruning</strong>. With alpha-beta pruning, the computer can look two times as far in the same time.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>checkers.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is an empty box. JavaScript makes the 64 squares. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The pieces are only CSS. Each piece is a circle with a gradient, a shadow below it, and two rings in it. For this reason, it looks like a real checker. A king has a crown from <code>::after</code>:</p>
            <pre><code class="language-css">.piece.king::after {
                content: "♛";</code></pre>
        """),
        ("Step 2: The board is one list", """
            <p>The board is not 8 rows of 8. It is one list of 64 squares, one row after the other. Square <code>i</code> is in row <code>Math.floor(i / 8)</code> and column <code>i % 8</code>. A square is <code>null</code>, or a letter. <code>"r"</code> is a red man, and <code>"R"</code> is a red king. <code>"b"</code> and <code>"B"</code> are the same for black.</p>
            <p>It is easy to copy one list with <code>slice()</code>, and the computer copies it many thousands of times. This function makes the first board:</p>
            <pre><code class="language-javascript">{{fn:startBoard}}</code></pre>
            <p>A square is dark when the sum of its row and column is an odd number. Black has the dark squares in the top three rows, and red in the bottom three rows.</p>
        """),
        ("Step 3: The directions of a piece", """
            <p>These functions give the directions and the steps:</p>
            <pre><code class="language-javascript">{{fn:directions}}

            {{fn:stepFrom}}</code></pre>
            <p>Red goes up the board, so its row becomes smaller. Black goes down. A king can go in the two directions. <code>stepFrom</code> gives the square one or two steps away, or -1 if that is off the board. Then the other code does not have to examine the edges.</p>
        """),
        ("Step 4: Jumps with many steps", """
            <p>This is the most difficult part of checkers. After a jump, the same piece can frequently jump again, and again, and sometimes in two different ways. Each full chain of jumps is one move.</p>
            <p>A function that uses itself, <strong>recursion</strong>, is good for this. "Find the jumps from here" is the same question after each jump, but from a new square:</p>
            <pre><code class="language-javascript">{{fn:findJumps}}</code></pre>
            <ul>
                <li><code>path</code> is the squares of the piece until now, and <code>captured</code> is the pieces that it jumped.</li>
                <li>For each direction, is there a piece of the other side next to it, with an empty square behind? Then jump, and ask again from the new square, with the longer path.</li>
                <li>When no more jumps are possible from a square, the chain is complete, and it is a move.</li>
                <li>A piece cannot jump the same piece two times, <code>captured.includes(over)</code>. If not, a king can jump round in a circle with no end.</li>
                <li>The start square of the piece counts as empty, because the piece is not there. A king can jump round in a square, and land on its start square.</li>
                <li>A man that becomes a king in the middle of a chain stops there. That is the rule, and the new king must wait for its next turn.</li>
              </ul>
        """),
        ("Step 5: All the legal moves", """
            <p>This function finds all the legal moves:</p>
            <pre><code class="language-javascript">{{fn:legalMoves}}</code></pre>
            <p>A jump is necessary. If a piece can jump, only the jumps are legal. All the other code, the clicks of the human, the computer and the end of the game, asks this one function. For this reason, the rules are at one location.</p>
            <p>A move changes the board, but as a <strong>new</strong> list. The old list does not change. Then the computer can do a move and look at the result. It does not have to undo the move:</p>
            <pre><code class="language-javascript">{{fn:applyMove}}</code></pre>
        """),
        ("Step 6: Click a jump, one square at a time", """
            <p>You click a piece, and dots show where it can go. In a chain of jumps, you click each square in turn. The code keeps the squares that you clicked in <code>steps</code>. It keeps only the moves that start in the same way:</p>
            <pre><code class="language-javascript">{{fn:movesInProgress}}

            {{fn:clickSquare}}</code></pre>
            <p>When a click completes a move, the code plays it. If not, <code>show()</code> draws the board after the current steps, without the jumped pieces. It puts dots on the squares where the chain can continue.</p>
        """),
        ("Step 7: The computer, with alpha-beta", """
            <p>As in <a href="/tutorials/web/reversi-ai/">Reversi vs computer</a>, the hard computer uses <strong>minimax</strong>. It examines each move, then each answer, and so on, some moves deep. Then it selects the move where the worst result is the best. The number of boards increases very fast. Approximately 8 moves for each side, 6 moves deep, is 8<sup>6</sup>, more than 250 000 boards.</p>
            <p><strong>Alpha-beta pruning</strong> skips most of them, and the answer does not change:</p>
            <pre><code class="language-javascript">{{fn:alphaBeta}}</code></pre>
            <p>For example, the computer found a move where it keeps all its pieces. That is <code>alpha</code>. Now it looks at a different move, and the first answer for the human wins a piece. After this move, the result of the human is <em>at least</em> that good. For this reason, this move is worse than the move that the computer has.</p>
            <p>The other answers of the human are not important. That is the <code>break</code>.</p>
            <p>When the computer finds good moves early, it frequently looks at only some thousand boards, not a quarter of a million. On this site, the first move of the computer takes approximately 30 ms.</p>
            <p>At the bottom of the search, the board receives a score:</p>
            <pre><code class="language-javascript">{{fn:scoreBoard}}</code></pre>
            <p>Pieces count most. Men that moved far have a little more value, because they are nearer to a king. Men on the back row also have a little more value, because they stop kings of the other side.</p>
            <p>The easy computer does not look ahead. It takes as many pieces as possible, or if not, any move. In a test, the hard computer won 6 games of 6 against the easy computer.</p>
        """),
    ],
    "test": [
        "Make sure that red has 7 moves at the start.",
        "Make a jump possible. Click a piece that cannot jump. Make sure that the message shows that you must jump.",
        "Prepare a double jump, and click the two squares. Make sure that the jumped pieces go when you click.",
        "Move a man to the far side in the middle of a jump. Make sure that it becomes a king and stops.",
        "Take all the pieces of the other side, or block them so that they cannot move. Make sure that you win.",
    ],
    "test_more": """
            <p>To prepare these tests, use the console of the browser. Type <code>board = startBoard()</code>, change squares with <code>board[i] = "b"</code>, and then type <code>show()</code>.</p>
        """,
    "try": [
        "When there are few pieces, make the hard computer look deeper. Then the search is much faster.",
        "Add an Undo button. Keep a list of the boards, as in <a href=\"/tutorials/web/klondike/\">Klondike</a>.",
        "Make International draughts. It has a 10 by 10 board, men that can jump backward, and kings that move any distance.",
    ],
    "app": "In Checkers, you click or touch to play, so the game works well on a phone.",
}
