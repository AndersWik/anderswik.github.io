"""The tutorial for hnefatafl. Build it with: python3 _scripts/make-tutorial.py hnefatafl"""

SPEC = {
    "slug": "hnefatafl", "number": "17", "title": "Hnefatafl",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "hnefatafl", "viking chess", "tafl", "rook moves", "capture",
                 "minimax", "alpha-beta", "negamax", "move ordering", "time limit", "try catch", "throw"],
    "intro": [
        "Hnefatafl (say \"neff-a-taffel\") is the board game of the Vikings, long before chess came to the north. The two sides are not the same. The <strong>defenders</strong> have a king in the middle, and must move the king to a corner. The <strong>attackers</strong> are two times as many, and must catch the king.",
        "Each piece moves as a rook in chess. To capture an enemy piece, trap it between two of your pieces. The board and the clicks work as in <a href=\"/tutorials/web/checkers/\">Checkers</a>, and the computer uses the same alpha-beta search. The new parts are:",
        "<ul><li>The capture rules.</li><li>A computer that gives a score to a game where the two sides have different goals.</li><li>A time limit for the search of the computer.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>hnefatafl.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the 121 squares. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The board is a grid of 11 columns. The throne in the middle and the four corners are darker, with a carved star. This is the CSS:</p>
            <pre><code class="language-css">{{css:.board}}

{{css:.square.special::before}}</code></pre>
            <p>The crown of the king is the chess symbol ♚. Some systems draw it as a colored emoji. For this reason, <code>\\FE0E</code> after it asks for the plain text form:</p>
            <pre><code class="language-css">{{css:.piece.king::after}}</code></pre>
        """),
        ("Step 2: The board as text", """
            <p>The start of the game is easiest to read as a picture of text:</p>
            <pre><code class="language-javascript">{{js:const START = [|];}}</code></pre>
            <p>In the game, the board is one list of 121 squares, one row after the other. Square <code>i</code> is in row <code>Math.floor(i / 11)</code> and column <code>i % 11</code>. For this reason, the throne, in row 5 and column 5, is square 60. <code>newGame</code> changes the picture into the list:</p>
            <pre><code class="language-javascript">{{js:board = START.join|});}}</code></pre>
            <p>To go across the board, <code>step</code> gives the square <code>n</code> steps away in a direction. If that is off the board, it gives -1:</p>
            <pre><code class="language-javascript">{{fn:step}}</code></pre>
        """),
        ("Step 3: Move as a rook", """
            <p>This function finds the legal moves:</p>
            <pre><code class="language-javascript">{{fn:legalMoves}}</code></pre>
            <p>For each piece of the side that moves, and each of the four directions, the code goes one square at a time. It stops at the edge or at a different piece. Each empty square on the way is a move. Only the king can stop on the throne and the corners. For the other pieces, <code>continue</code> skips the square but continues. For this reason, they can go over the empty throne.</p>
        """),
        ("Step 4: Capture", """
            <p>When two enemy pieces trap a piece, in a row or a column, they capture it. Only the piece that moves can make a capture. For this reason, the code looks only at the four squares next to its new square:</p>
            <pre><code class="language-javascript">{{fn:applyMove}}</code></pre>
            <p>The square behind the trapped piece must be hostile to it. An enemy piece is hostile. The corners and the empty throne are also hostile, for the two sides:</p>
            <pre><code class="language-javascript">{{fn:hostileTo}}</code></pre>
            <p>A piece that moves between two enemy pieces is safe. <code>applyMove</code> captures only the pieces of the other side, never the piece that moved. The king is part of captures, because it is also a defender piece.</p>
        """),
        ("Step 5: Catch the king, and win", """
            <p>Two pieces cannot capture the king. The attackers must surround it on all four sides, or on three sides and the throne:</p>
            <pre><code class="language-javascript">{{fn:kingCaught}}

{{fn:winnerOf}}</code></pre>
            <p>On the edge of the board, one of its four sides is off the board. Then <code>step</code> gives -1, and <code>every</code> is false. The attackers cannot catch the king there.</p>
        """),
        ("Step 6: The score of the board", """
            <p>As in Checkers, the computer gives the board a score. But here, the two sides have different goals. For this reason, the score is not only a count of the pieces. It is for the side of the defenders. High is good for them, and low is good for the attackers:</p>
            <pre><code class="language-javascript">{{fn:scoreBoard}}</code></pre>
            <p>The king near a corner, with space to move and open roads to the corners, is good for the defenders. Attackers next to the king, and on the squares in front of the corners, are good for the attackers. Two open roads to corners are almost a win. In one move, the attackers can block only one of them.</p>
            <p>The computers played against each other to find these numbers. The first version had no guards, and no space for the king. The hard attackers lost to the easy defenders, and the best result of the hard defenders was a draw.</p>
        """),
        ("Step 7: Looking ahead", """
            <p>This is the alpha-beta search from Checkers, written as <strong>negamax</strong>. The score is always for the side that moves. For this reason, the best score of the other side is the opposite of the score of this side. <code>-search(...)</code> changes the sign at each level:</p>
            <pre><code class="language-javascript">{{fn:search}}</code></pre>
            <p>Alpha-beta stops the search of a move immediately when it is clear that the other side never permits it. That works best when the good moves come first. For this reason, the code sorts the moves with a fast estimate. King moves come first. Then come moves next to an enemy piece, which can capture:</p>
            <pre><code class="language-javascript">{{fn:promise}}</code></pre>
        """),
        ("Step 8: A search with a time limit", """
            <p>The easy computer looks one move ahead, with much chance. The hard computer looks three moves ahead, if it has time. But with 24 attackers, there can be more than a hundred possible moves. A search three moves ahead can take many seconds on a phone. For this reason, it has a time limit:</p>
            <pre><code class="language-javascript">{{fn:computerMove}}</code></pre>
            <p>First, it finds a move two moves ahead, which is fast. Then it starts to search three moves ahead. Each step of <code>search</code> examines the clock. After <code>deadline</code>, it <strong>throws</strong>. <code>throw</code> stops all the functions that run, back to the <code>try</code>. The <code>catch</code> catches it, and the computer plays the move that it had before.</p>
        """),
    ],
    "test": [
        "Play a game with a friend. Click a piece, and look at the dots. Make sure that a piece cannot stop on the throne or the corners, but can go over the empty throne.",
        "Test the captures with your own small boards of text, as <code>START</code>. Test a piece between two enemy pieces, against a corner, and against the empty throne. Test a piece that moves between two enemy pieces and is safe. This game had a test with ten such boards.",
        "Surround the king on four sides, then on three sides and the throne, and on the edge. Make sure that only the first two catch the king.",
        "Make the computers play against each other, without the pause. Make sure that the hard computer beats the easy computer, from the two sides. Measure the time of each move. The hard computer must never take much more than <code>THINK_TIME</code>.",
    ],
    "try": [
        "Add the Copenhagen rules. The attackers can also catch the king on the edge. A \"shieldwall\" captures a full row of pieces along the edge.",
        "Make a 9 x 9 board, Tablut. This is the game that the Swedish scientist Carl Linnaeus wrote down in Lapland in 1732.",
        "Make the hard computer continue to search deeper, four or five moves, until the end of its time. The name of this method is iterative deepening.",
    ],
    "app": "Hnefatafl does not use a keyboard, so it works well on a phone.",
}
