"""The tutorial for peg-solitaire. Build it with: python3 _scripts/make-tutorial.py peg-solitaire"""

SPEC = {
    "slug": "peg-solitaire", "number": "20", "title": "Peg Solitaire",
    "chapter": "07", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "puzzle", "peg solitaire", "board as data", "depth-first search",
                 "backtracking", "memoization", "Set", "bits", "CSS transition", "undo", "localStorage"],
    "intro": [
        "Peg Solitaire is a puzzle for one, played in France already in the 1600s. Every hole has a peg but one. Jump a peg over the peg next to it into an empty hole, and the peg you jumped over is taken away. Leave as few pegs as you can. One peg is perfect, and one peg in the middle of the English cross is the best there is.",
        "The board is data: a list of holes, each with a row and a column, and the directions a peg may jump. The same code plays the cross and the triangle. The new idea is the Hint button: the computer solves the puzzle from where you are, by trying every jump and taking it back when it leads nowhere, and remembering every position that failed.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>peg-solitaire.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The holes and pegs are made by JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The holes and the pegs are placed inside the square board in percent, with <code>left</code> and <code>top</code>. A peg has a <strong>transition</strong> on <code>left</code> and <code>top</code>: when the code moves it to another hole, the browser slides it there:</p>
            <pre><code class="language-css">{{css:.peg}}</code></pre>
            <p>The triangle board's wood is cut into a triangle with <code>clip-path</code>:</p>
            <pre><code class="language-css">{{css:.board.triangle .wood}}</code></pre>
        """),
        ("Step 2: Boards as data", """
            <p>A board is described by its holes, the hole that starts empty, the directions a peg may jump, and where each hole goes on the screen:</p>
            <pre><code class="language-javascript">{{js:const SHAPES = {|};}}</code></pre>
            <p>The cross is a 7 x 7 square without its corners: a hole is there if its row or its column is one of the middle three. On the triangle, pegs also jump along the slanted lines: one row down and one to the right, or one up and one to the left.</p>
        """),
        ("Step 3: Every jump the board has room for", """
            <p>A jump needs three holes in a row: the peg, the peg it jumps over, and the empty hole it lands in. Which three holes are in a row never changes, so they are worked out once, when the board is made:</p>
            <pre><code class="language-javascript">{{fn:findJumps}}</code></pre>
            <p>Then the jumps you can make now are the ones with a peg, a peg, and an empty hole:</p>
            <pre><code class="language-javascript">{{fn:legalMoves}}</code></pre>
        """),
        ("Step 4: Jumping", """
            <pre><code class="language-javascript">{{fn:jump}}</code></pre>
            <p>The peg isn't drawn again in its new hole: its <code>left</code> and <code>top</code> change, and the transition slides it. The jumped peg gets the class <code>gone</code>, which shrinks and fades it, and is taken off the page when that is done.</p>
            <p>Every jump goes on the <code>history</code> list, so Undo can take it back. If you undo before the jumped peg has faded away, its timer must not take it off the page afterwards, so Undo cancels the timer:</p>
            <pre><code class="language-javascript">{{fn:undo}}</code></pre>
        """),
        ("Step 5: Clicking", """
            <pre><code class="language-javascript">{{fn:clickHole}}</code></pre>
            <p>Click a peg to lift it, and a hole to jump there. If you click an empty hole with no peg lifted, and only one peg can jump there, it jumps: a quick way to play.</p>
        """),
        ("Step 6: The end", """
            <p>When no jump is left, the game says how it went:</p>
            <pre><code class="language-javascript">{{fn:gameOver}}</code></pre>
        """),
        ("Step 7: Solving the puzzle", """
            <p>How does the computer find a way to one peg? It tries a jump, and from there another jump, and so on. When it gets stuck with more than one peg, it takes the last jump back and tries the next one. This is called a <strong>depth-first search</strong> with <strong>backtracking</strong>.</p>
            <p>There are far too many ways to play to try them all: billions. But many ways end up in the same position, just in another order. So every position that led nowhere is remembered in a <code>Set</code>, and never tried again. That is called <strong>memoization</strong>, and it makes the search fast: it solves the cross from the start in a few milliseconds.</p>
            <pre><code class="language-javascript">{{fn:solve}}</code></pre>
            <p>To look things up quickly, a position is one number: hole <code>i</code> adds 2<sup>i</sup> if it has a peg, like the bits of a binary number. A jump takes away the bits of two holes and adds one. 33 holes need numbers up to 2<sup>33</sup>, which JavaScript handles exactly.</p>
            <p>Some positions can't be solved, and proving that can take a long time, so the search gives up after 1.5 seconds. Throwing out of all the search levels at once is done with <code>throw</code>, caught by the <code>try</code>.</p>
        """),
        ("Step 8: The hint", """
            <pre><code class="language-javascript">{{fn:hint}}</code></pre>
            <p>On the cross, it first looks for a way to end in the middle, and only if that is no longer possible, a way to one peg anywhere. The hint lifts the peg, and only the hole it should jump to gets a dot.</p>
        """),
    ],
    "test": [
        "Solve a board by pressing Hint and doing what it says, over and over. The cross should end with one peg in the middle, in 31 jumps, and the triangle with one peg, in 13. Each hint took 1 to 2 milliseconds here.",
        "Play some random jumps, and ask for a hint. It should either find a way, say there is none, or give up after about 1.5 seconds. This game was checked with 103 hints after random play: 31 found a way, 54 showed there was none, and 18 gave up.",
        "Jump and press Undo at once, before the jumped peg has faded. It must come back and stay.",
        "Click an empty hole that two pegs can jump to, with no peg lifted. The game should ask you to pick one.",
        "Finish a game, and check your best after a reload.",
    ],
    "try": [
        "Add the French board, with 37 holes: the cross with four more holes in the inner corners.",
        "Let the hint show a whole solution as a little animation, from where you are.",
        "Count how many different positions the search looks at, and show it next to the hint.",
    ],
    "app": "Peg Solitaire needs no keyboard, so it works well on a phone.",
}
