"""The tutorial for peg-solitaire. Build it with: python3 _scripts/make-tutorial.py peg-solitaire"""

SPEC = {
    "slug": "peg-solitaire", "number": "20", "title": "Peg Solitaire",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "puzzle", "peg solitaire", "board as data", "depth-first search",
                 "backtracking", "memoization", "Set", "bits", "CSS transition", "undo", "localStorage"],
    "intro": [
        "Peg Solitaire is a puzzle for one person. People in France played it in the 1600s. All the holes but one have a peg. Jump a peg over the peg next to it into an empty hole. Then remove the peg that you jumped over.",
        "Leave as few pegs as possible. One peg is perfect. One peg in the middle of the English cross is the best result.",
        "The board is data. It is a list of holes, each with a row and a column, and the directions of the jumps. The same code plays the cross and the triangle.",
        "The new subject is the Hint button. The computer solves the puzzle from your position. It does each jump, and takes it back if it does not give a solution. It records each position that failed.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>peg-solitaire.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the holes and the pegs. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>left</code> and <code>top</code> put the holes and the pegs on the square board, in percent. A peg has a <strong>transition</strong> on <code>left</code> and <code>top</code>. When the code moves it to a different hole, the browser slides it there:</p>
            <pre><code class="language-css">{{css:.peg}}</code></pre>
            <p><code>clip-path</code> cuts the wood of the triangle board into a triangle:</p>
            <pre><code class="language-css">{{css:.board.triangle .wood}}</code></pre>
        """),
        ("Step 2: Boards as data", """
            <p>A board has its holes and the hole that is empty at the start. It also has the directions of the jumps, and the position of each hole on the screen:</p>
            <pre><code class="language-javascript">{{js:const SHAPES = {|};}}</code></pre>
            <p>The cross is a 7 x 7 square without its corners. A hole is there if its row or its column is one of the middle three. On the triangle, pegs also jump along the diagonal lines. They jump one row down and one to the right, or one up and one to the left.</p>
        """),
        ("Step 3: All the jumps on the board", """
            <p>A jump uses three holes in a row. They are the peg, the peg that it jumps over, and the empty hole where it lands. The rows of three holes never change. For this reason, the code calculates them one time, when it makes the board:</p>
            <pre><code class="language-javascript">{{fn:findJumps}}</code></pre>
            <p>Then the jumps that you can make now are the jumps with a peg, a peg, and an empty hole:</p>
            <pre><code class="language-javascript">{{fn:legalMoves}}</code></pre>
        """),
        ("Step 4: Jump", """
            <p>This function makes a jump:</p>
            <pre><code class="language-javascript">{{fn:jump}}</code></pre>
            <p>The code does not draw the peg again in its new hole. Its <code>left</code> and <code>top</code> change, and the transition slides it. The jumped peg receives the class <code>gone</code>, which makes it smaller and fades it. After that, the code removes it from the page.</p>
            <p>The code adds each jump to the <code>history</code> list, so Undo can take it back. If you undo before the jumped peg fades away, its timer must not remove it from the page later. For this reason, Undo cancels the timer:</p>
            <pre><code class="language-javascript">{{fn:undo}}</code></pre>
        """),
        ("Step 5: Clicks", """
            <p>This function is for a click on a hole:</p>
            <pre><code class="language-javascript">{{fn:clickHole}}</code></pre>
            <p>Click a peg to lift it, and click a hole to jump there. If you click an empty hole with no lifted peg, and only one peg can jump there, that peg jumps. This is a fast method to play.</p>
        """),
        ("Step 6: The end", """
            <p>When there are no more jumps, the game shows the result:</p>
            <pre><code class="language-javascript">{{fn:gameOver}}</code></pre>
        """),
        ("Step 7: Solve the puzzle", """
            <p>How does the computer find a way to one peg? It does a jump, and from there a different jump, and so on. When it cannot continue and has more than one peg, it takes back the last jump. Then it does the next jump. The name of this method is <strong>depth-first search</strong> with <strong>backtracking</strong>.</p>
            <p>There are too many ways to play. There are billions.</p>
            <p>But many ways go to the same position, only in a different sequence. For this reason, the code records each position that did not give a solution in a <code>Set</code>, and never uses it again. The name of this method is <strong>memoization</strong>. It makes the search fast. It solves the cross from the start in some milliseconds:</p>
            <pre><code class="language-javascript">{{fn:solve}}</code></pre>
            <p>For a fast search in the set, a position is one number. Hole <code>i</code> adds 2<sup>i</sup> if it has a peg, as the bits of a binary number. A jump removes the bits of two holes, and adds one. 33 holes use numbers up to 2<sup>33</sup>. JavaScript keeps these numbers exactly.</p>
            <p>Some positions have no solution. To prove this can take a long time, so the search stops after 1.5 seconds. <code>throw</code> stops all the levels of the search at the same time, and the <code>try</code> catches it.</p>
        """),
        ("Step 8: The hint", """
            <p>This function gives a hint:</p>
            <pre><code class="language-javascript">{{fn:hint}}</code></pre>
            <p>On the cross, it first looks for a way to end in the middle. Only if that is not possible, it looks for a way to one peg at any location. The hint lifts the peg. Only the hole where it must jump has a dot.</p>
        """),
    ],
    "test": [
        "Solve a board with Hint. Push Hint and do the move that it shows, again and again. The cross must end with one peg in the middle, in 31 jumps. The triangle must end with one peg, in 13 jumps. Each hint took 1 to 2 milliseconds here.",
        "Play some random jumps, and ask for a hint. It must find a way, show that there is no way, or stop after approximately 1.5 seconds. This game had a test of 103 hints after random play. 31 found a way, 54 showed that there was no way, and 18 stopped.",
        "Jump, and immediately push Undo, before the jumped peg fades. Make sure that it shows again and stays.",
        "With no lifted peg, click an empty hole where two pegs can jump. Make sure that the game asks you to select one.",
        "Complete a game. Load the page again, and examine your best result.",
    ],
    "try": [
        "Add the French board, with 37 holes. It is the cross with four more holes in the inner corners.",
        "Make the hint show a full solution from your position, as a small animation.",
        "Count the different positions that the search examines, and show the number next to the hint.",
    ],
    "app": "Peg Solitaire does not use a keyboard, so it works well on a phone.",
}
