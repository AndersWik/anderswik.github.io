"""The tutorial for hnefatafl. Build it with: python3 _scripts/make-tutorial.py hnefatafl"""

SPEC = {
    "slug": "hnefatafl", "number": "17", "title": "Hnefatafl",
    "chapter": "05", "chapter_title": "Board Games",
    "keywords": ["javascript", "game", "board game", "hnefatafl", "viking chess", "tafl", "rook moves", "capture",
                 "minimax", "alpha-beta", "negamax", "move ordering", "time limit", "try catch", "throw"],
    "intro": [
        "Hnefatafl (say \"neff-a-taffel\") is the board game the Vikings played, long before chess came to the north. The two sides are not the same: the <strong>defenders</strong> have a king in the middle and want to get him to a corner, and the <strong>attackers</strong> are twice as many and want to catch him.",
        "Every piece moves like a rook in chess, and you capture by trapping an enemy between two of your own pieces. The board and the clicking work as in <a href=\"/tutorials/web/checkers/\">Checkers</a>, and the computer uses the same alpha-beta search. The new parts are the capture rules, a computer that judges a game where the two sides want different things, and a time limit for its thinking.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>hnefatafl.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The 121 squares are made by JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The board is a grid of 11 columns. The throne in the middle and the four corners are darker, with a carved star:</p>
            <pre><code class="language-css">{{css:.board}}

{{css:.square.special::before}}</code></pre>
            <p>The king's crown is the chess symbol ♚. Some systems draw it as a colored emoji, so <code>\\FE0E</code> after it asks for the plain text form:</p>
            <pre><code class="language-css">{{css:.piece.king::after}}</code></pre>
        """),
        ("Step 2: The board as text", """
            <p>The start of the game is easiest to read as a picture, made of text:</p>
            <pre><code class="language-javascript">{{js:const START = [|];}}</code></pre>
            <p>In the game, the board is one list of 121 squares, row after row. Square <code>i</code> is in row <code>Math.floor(i / 11)</code> and column <code>i % 11</code>, so the throne, in row 5 and column 5, is square 60. <code>newGame</code> turns the picture into the list:</p>
            <pre><code class="language-javascript">{{js:board = START.join|});}}</code></pre>
            <p>To walk across the board, <code>step</code> gives the square <code>n</code> steps away in a direction, or -1 if that is off the board:</p>
            <pre><code class="language-javascript">{{fn:step}}</code></pre>
        """),
        ("Step 3: Moving like a rook", """
            <pre><code class="language-javascript">{{fn:legalMoves}}</code></pre>
            <p>For every piece of the side to move, and each of the four directions, we walk one square at a time until we reach the edge or another piece. Every free square on the way is a move. Only the king may stop on the throne and the corners: for the others, <code>continue</code> skips the square but keeps walking, so they can pass over the empty throne.</p>
        """),
        ("Step 4: Capturing", """
            <p>A piece is captured when it is trapped between two enemies, in a row or a column. Only the piece that moves can make a capture, so we only look at the four squares next to where it landed:</p>
            <pre><code class="language-javascript">{{fn:applyMove}}</code></pre>
            <p>The square behind the trapped piece must be hostile to it. An enemy piece is, and so are the corners and the empty throne, for both sides:</p>
            <pre><code class="language-javascript">{{fn:hostileTo}}</code></pre>
            <p>A piece that moves in between two enemies is safe: <code>applyMove</code> only captures the other side's pieces, never the one that moved. The king takes part in captures, because he is a defender piece too.</p>
        """),
        ("Step 5: Catching the king, and winning", """
            <p>The king is not captured between two pieces. The attackers must surround him on all four sides, or on three sides and the throne:</p>
            <pre><code class="language-javascript">{{fn:kingCaught}}

{{fn:winnerOf}}</code></pre>
            <p>On the edge of the board, one of his four sides is off the board, <code>step</code> gives -1, and <code>every</code> is false: the king can't be caught there.</p>
        """),
        ("Step 6: Judging the board", """
            <p>As in Checkers, the computer gives the board a score. But here the two sides want different things, so the score is not just counting pieces. It is from the defenders' side: high is good for them, low is good for the attackers:</p>
            <pre><code class="language-javascript">{{fn:scoreBoard}}</code></pre>
            <p>The king close to a corner, with room to move and free roads to the corners, is good for the defenders. Attackers next to the king, and on the squares in front of the corners, are good for the attackers. Two free roads to corners is almost a win: the attackers can only block one of them in one move.</p>
            <p>These numbers were found by letting the computers play each other. The first try had no guards and no room for the king. The hard attackers lost to the easy defenders, and the hard defenders could only draw.</p>
        """),
        ("Step 7: Looking ahead", """
            <p>This is the alpha-beta search from Checkers, written as <strong>negamax</strong>: the score is always for the side to move, so the other side's best is the opposite of ours. <code>-search(...)</code> turns it round at every level:</p>
            <pre><code class="language-javascript">{{fn:search}}</code></pre>
            <p>Alpha-beta stops looking at a move as soon as it is clear the other side would never allow it. That works best when the good moves come first, so the moves are sorted with a quick guess: king moves first, then moves next to an enemy, which might capture:</p>
            <pre><code class="language-javascript">{{fn:promise}}</code></pre>
        """),
        ("Step 8: Thinking, but not too long", """
            <p>The easy computer looks one move ahead, with a lot of chance. The hard one tries to look three moves ahead. But with 24 attackers there can be over a hundred moves to choose from, and looking three moves ahead could take several seconds on a phone. So it has a time limit:</p>
            <pre><code class="language-javascript">{{fn:computerMove}}</code></pre>
            <p>First it finds a move looking two moves ahead, which is quick. Then it starts on three. Every step of <code>search</code> checks the clock, and when <code>deadline</code> has passed, it <strong>throws</strong>: <code>throw</code> stops all the functions that are running, all the way back to the <code>try</code>. The <code>catch</code> catches it, and the computer plays the move it already had.</p>
        """),
    ],
    "test": [
        "Play a game with a friend: click a piece and check the dots. A piece must not stop on the throne or the corners, but may pass over the empty throne.",
        "Check the captures with small boards of your own, made from text like <code>START</code>: a piece between two enemies, against a corner, against the empty throne, and a piece that moves in between two enemies and is safe. This game was checked with ten such boards.",
        "Surround the king on four sides, then on three sides and the throne, and on the edge: only the first two should catch him.",
        "Let the computers play each other, without the pause: the hard one should beat the easy one, from both sides. Time each move: the hard computer should never take much more than <code>THINK_TIME</code>.",
    ],
    "try": [
        "Add the Copenhagen rules: the king is caught on the edge too, and a \"shieldwall\" captures a whole row of pieces along the edge.",
        "Make a 9 x 9 board, Tablut, the game the Swedish scientist Carl Linnaeus wrote down in Lapland in 1732.",
        "Let the hard computer keep thinking deeper, four or five moves, until its time runs out. This is called iterative deepening.",
    ],
    "app": "Hnefatafl needs no keyboard, so it works well on a phone.",
}
