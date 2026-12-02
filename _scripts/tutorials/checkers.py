"""The tutorial for checkers. Build it with: python3 _scripts/make-tutorial.py checkers"""

SPEC = {
    "slug": "checkers", "number": "13", "title": "Checkers",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "checkers", "draughts", "board", "recursion", "multi-jump", "minimax", "alpha-beta", "pruning", "computer player", "slice", "filter"],
    "intro": [
        "Checkers, also called draughts: red against black on the dark squares of an 8 by 8 board. Pieces move one step diagonally forward and jump over the other side's pieces to take them. If you can jump, you must, and if you can jump again from where you land, you must carry on. A piece that reaches the far side becomes a king, which moves both ways. Play a friend, or the computer.",
        "It builds on <a href=\"/tutorials/web/reversi/\">Reversi</a> and <a href=\"/tutorials/web/reversi-ai/\">Reversi vs computer</a>: the same kind of board, and the same minimax for the computer. The new ideas are finding jumps with several steps with <strong>recursion</strong>, and <strong>alpha-beta pruning</strong>, which lets the computer think twice as far in the same time.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>checkers.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is an empty box; JavaScript makes the 64 squares:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The pieces are only CSS: a circle with a gradient, a shadow under it, and two rings inside, so it looks like a real checker. A king gets a crown with <code>::after</code>:</p>
            <pre><code class="language-css">.piece.king::after {
                content: "♛";</code></pre>
        """),
        ("Step 2: The board is one list", """
            <p>Instead of 8 rows of 8, the board is one list of 64 squares, row by row. Square <code>i</code> is in row <code>Math.floor(i / 8)</code> and column <code>i % 8</code>. A square is <code>null</code>, or a letter: <code>"r"</code> a red man, <code>"R"</code> a red king, <code>"b"</code> and <code>"B"</code> the same for black. One list is easy to copy with <code>slice()</code>, and the computer will copy it many thousands of times.</p>
            <pre><code class="language-javascript">{{fn:startBoard}}</code></pre>
            <p>A square is dark when its row and column add up to an odd number. Black gets the dark squares in the top three rows, red in the bottom three.</p>
        """),
        ("Step 3: Which way a piece may go", """
            <pre><code class="language-javascript">{{fn:directions}}

            {{fn:stepFrom}}</code></pre>
            <p>Red goes up the board, so its row gets smaller; black goes down. A king may do both. <code>stepFrom</code> gives the square one or two steps away, or -1 if that is off the board, which saves checking the edges everywhere else.</p>
        """),
        ("Step 4: Jumps with several steps", """
            <p>This is the hardest part of checkers. After a jump, the same piece may be able to jump again, and again, and sometimes two different ways. Every whole chain of jumps is one move.</p>
            <p>A function that calls itself, <strong>recursion</strong>, fits this well: "find the jumps from here" is the same question after every jump, just from a new square.</p>
            <pre><code class="language-javascript">{{fn:findJumps}}</code></pre>
            <ul>
                <li><code>path</code> is the squares the piece has been to so far, and <code>captured</code> the pieces it has jumped.</li>
                <li>For every direction: is there an enemy next to it, and an empty square behind? Then jump, and ask again from the new square, with the longer path.</li>
                <li>When no more jumps are possible from a square, the chain is done, and it is a move.</li>
                <li>A piece may not jump the same piece twice: <code>captured.includes(over)</code>. A king could otherwise jump round in a circle for ever.</li>
                <li>The square the piece started from counts as empty, since the piece has left it. A king can jump round in a square and land where it began.</li>
                <li>A man that becomes a king in the middle of a chain stops there. That is the rule, and the new king must wait for its next turn.</li>
              </ul>
        """),
        ("Step 5: All the legal moves", """
            <pre><code class="language-javascript">{{fn:legalMoves}}</code></pre>
            <p>Jumping is a must: if any piece can jump, only the jumps are legal. Everything else, the human's clicks, the computer and the end of the game, asks this one function, so the rules are in one place.</p>
            <p>A move changes the board, but as a <strong>new</strong> list; the old one is left as it was. Then the computer can try a move and look at the result, without having to undo it afterwards:</p>
            <pre><code class="language-javascript">{{fn:applyMove}}</code></pre>
        """),
        ("Step 6: Clicking a jump, one square at a time", """
            <p>You click a piece, and dots show where it may go. In a chain of jumps, you click each square in turn. We keep the squares clicked so far in <code>steps</code>, and keep only the moves that start the same way:</p>
            <pre><code class="language-javascript">{{fn:movesInProgress}}

            {{fn:clickSquare}}</code></pre>
            <p>When a click finishes a move, it is played. Otherwise <code>show()</code> draws the board as it is after the steps so far, with the jumped pieces gone, and dots on the squares where the chain can go on.</p>
        """),
        ("Step 7: The computer, with alpha-beta", """
            <p>As in <a href="/tutorials/web/reversi-ai/">Reversi vs computer</a>, the hard computer uses <strong>minimax</strong>: try every move, then every answer, and so on, a few moves deep. Then pick the move where the worst that can happen is the best. The number of boards grows very fast: about 8 moves each way, 6 moves deep, is 8<sup>6</sup>, over 250 000 boards.</p>
            <p><strong>Alpha-beta pruning</strong> skips most of them, without changing the answer:</p>
            <pre><code class="language-javascript">{{fn:alphaBeta}}</code></pre>
            <p>Say the computer has already found a move where it is sure to keep all its pieces (that is <code>alpha</code>). Now it looks at another move, and the first answer it finds for the human wins a piece. Then the human can do <em>at least</em> that well after this move, so it is worse than the move it already has, and there is no need to look at the human's other answers. That is the <code>break</code>. With good moves found early, it often only has to look at a few thousand boards instead of a quarter of a million. On this site, the computer's first move takes about 30 ms.</p>
            <p>At the bottom of the search, the board is given a score:</p>
            <pre><code class="language-javascript">{{fn:scoreBoard}}</code></pre>
            <p>Pieces count most. Men that have come far are worth a little more, since they are closer to becoming kings, and so are men left on the back row, which stop the other side from getting kings.</p>
            <p>The easy computer doesn't look ahead: it takes as many pieces as it can, else any move. In a test, the hard computer won 6 games out of 6 against the easy one.</p>
        """),
    ],
    "test": [
        "At the start, red has 7 moves.",
        "Make a jump possible. Click a piece that can't jump: it should say you must jump.",
        "Set up a double jump, and click both squares. The jumped pieces should go as you click.",
        "Get a man to the far side in the middle of a jump. It should become a king and stop.",
        "Take all the other side's pieces, or block them so they can't move. You should win.",
    ],
    "test_more": """
            <p>A good way to set up these tests is in the browser's console: <code>board = startBoard()</code>, change squares with <code>board[i] = "b"</code>, and call <code>show()</code>.</p>
        """,
    "try": [
        "Let the hard computer think deeper when there are few pieces left: the search gets much faster then.",
        "Add an Undo button: keep a list of the boards, as in <a href=\"/tutorials/web/klondike/\">Klondike</a>.",
        "Make International draughts: a 10 by 10 board, men that may jump backwards, and kings that fly any distance.",
    ],
    "app": "Checkers is played with clicks or taps, so it works well on a phone.",
}
