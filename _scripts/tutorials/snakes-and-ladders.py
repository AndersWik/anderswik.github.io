"""The tutorial for snakes-and-ladders. Build it with: python3 _scripts/make-tutorial.py snakes-and-ladders"""

SPEC = {
    "slug": "snakes-and-ladders", "number": "15", "title": "Snakes and Ladders",
    "chapter": "07", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "canvas", "dice", "Bezier curve", "animation", "requestAnimationFrame", "setTimeout", "turns", "computer players", "data"],
    "intro": [
        "Snakes and Ladders is an old race game from India. Roll the die and move along the squares from 1 to 100. Stop at the bottom of a ladder, and you climb up it. Stop on the head of a snake, and you slide down to its tail. The first player on 100 wins, but you must land on it exactly.",
        "There is nothing to choose in this game: the die decides everything. That makes the rules short, so this tutorial is about the board and the moving: numbers that snake up the board, curvy snakes drawn on a canvas, and pieces that hop from square to square, climb and slide. Taking turns and the drop-down list for computers and friends are as in <a href=\"/tutorials/web/fia/\">Fia</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>snakes-and-ladders.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The whole board is one canvas, 500 pixels wide: ten squares of 50 pixels, and a row under them where the pieces start:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The die is made like the dice in <a href="/tutorials/web/sic-bo/">Sic Bo</a>: a 3 x 3 grid with pips in some of the places. When it is rolled, it tumbles:</p>
            <pre><code class="language-css">{{css:.die}}

            {{css:.die.rolling}}</code></pre>
        """),
        ("Step 2: Numbers that snake up the board", """
            <p>The squares are numbered from the bottom left: 1 to 10 go right along the bottom row, 11 to 20 go left along the next row, and so on, up to 100 in the top left. One function turns a number into the middle of its square on the canvas:</p>
            <pre><code class="language-javascript">{{fn:squareCenter}}</code></pre>
            <p><code>(n - 1) / 10</code>, rounded down, is the row: 1 to 10 are row 0, 11 to 20 row 1. <code>(n - 1) % 10</code> is the place in the row. On every other row, the place is counted from the right instead: <code>9 - col</code>. The canvas counts y from the top, so row 0 is at the bottom: <code>9 - row</code>.</p>
            <p>Everything else uses this function: drawing the numbers, the ladders, the snakes, and moving the pieces.</p>
        """),
        ("Step 3: Ladders and snakes as data", """
            <pre><code class="language-javascript">{{js:const LADDERS|=const SNAKES = { 16: 6, 47: 26, 49: 11, 56: 53, 62: 19, 64: 60, 87: 24, 93: 73, 95: 75, 98: 78 };}}</code></pre>
            <p>Each one goes from the square you stop on to the square you end up on. These are the places on the classic board. To make your own board, just change the numbers: the drawing and the moving follow.</p>
            <p>To know if you stopped on a ladder, look it up: <code>LADDERS[square]</code> is where it goes, or <code>undefined</code> if there is no ladder there.</p>
        """),
        ("Step 4: Drawing a ladder", """
            <p>A ladder goes from the middle of one square to the middle of another, at any angle. Its two rails are 10 pixels to each side of that line:</p>
            <pre><code class="language-javascript">{{fn:drawLadder}}</code></pre>
            <p>(<code>dx</code>, <code>dy</code>) is the line along the ladder. Turned a quarter round, (<code>-dy</code>, <code>dx</code>), it goes across the ladder. Divided by the length and times 10, it is 10 pixels long. The rungs are placed every 16 pixels along the ladder, from one rail to the other.</p>
        """),
        ("Step 5: A curvy snake", """
            <p>A snake goes from its head to its tail, bending one way and then the other, like an S. That is a <strong>Bezier curve</strong>: a curve that starts at one point, ends at another, and is pulled towards two control points on the way. The control points are a third and two thirds of the way along, pushed out to opposite sides:</p>
            <pre><code class="language-javascript">{{fn:snakePath}}</code></pre>
            <p>The canvas can draw a Bezier curve with <code>bezierCurveTo</code>. But we need the points on the curve too, to slide a piece down the snake. So we work out 41 points on the curve with the formula behind <code>bezierCurveTo</code>, and use the same points for drawing and for sliding.</p>
            <p>The body is drawn as short lines between the points, thick at the head and thin at the tail, three times over: a dark outline, the color, and stripes on some of the pieces:</p>
            <pre><code class="language-javascript">// Three times along the body: a dark outline, the color, and stripes.
            for (let pass = 0; pass &lt; 3; pass++) {
                for (let i = 0; i &lt; last; i++) {
                    const width = 15 - 10 * i / last;
                    if (pass === 2 &amp;&amp; Math.floor(i / 2) % 3 !== 0) {
                        continue;   // the stripes are only on some pieces
                    }
                    ctx.strokeStyle = pass === 0 ? "rgba(30, 20, 10, 0.7)" : pass === 1 ? color : "rgba(0, 0, 0, 0.25)";
                    ctx.lineWidth = pass === 0 ? width + 4 : width;
                    ctx.beginPath();
                    ctx.moveTo(points[i].x, points[i].y);
                    ctx.lineTo(points[i + 1].x, points[i + 1].y);
                    ctx.stroke();
                }
            }</code></pre>
            <p>The head is an oval turned to point away from the body, with eyes and a forked tongue. <code>Math.atan2</code> gives the angle of a line from its <code>dy</code> and <code>dx</code>.</p>
        """),
        ("Step 6: Rolling", """
            <pre><code class="language-javascript">{{fn:roll}}</code></pre>
            <p>The move is worked out at once, as a list of <strong>legs</strong>: one hop to each square, then a climb up a ladder, or a slide along the snake's points. If the roll goes past 100, the piece turns round at 100 and goes back by the rest.</p>
            <p><code>busy</code> stops a second roll while the die and the piece are still moving. <code>setTimeout</code> waits for the die to land before the piece starts.</p>
        """),
        ("Step 7: Moving along the legs", """
            <p>A loop runs before every screen refresh. It moves the piece a little along its leg, and draws everything again:</p>
            <pre><code class="language-javascript">{{fn:startMove}}

            {{fn:stepMove}}

            {{fn:frame}}</code></pre>
            <p><code>t</code> goes from 0 to 1 during a leg. The piece is at the start plus <code>t</code> of the way to the end. A hop adds a jump: <code>Math.sin(Math.PI * t)</code> goes from 0 up to 1 and back to 0, so the piece rises and lands. When a leg is done, the next one starts from where it ended, and after the last leg, <code>done</code> is called to finish the turn.</p>
        """),
        ("Step 8: Taking turns", """
            <p>As in Fia, the drop-down list says who plays each color:</p>
            <pre><code class="language-javascript">{{js:const MODES |=};}}</code></pre>
            <p>After every move, <code>update</code> shows whose turn it is. If it is a computer, it rolls by itself after a moment:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>When one person plays against computers, the game says "You" instead of "Red".</p>
        """),
    ],
    "test": [
        "Play a game against one computer. Your piece should hop square by square, climb the ladders and slide down the snakes.",
        "Click Roll many times quickly. Only one roll should happen at a time.",
        "Get close to 100 and roll too much. The piece should go to 100 and back.",
        "Press New game while a piece is moving. The new game should start clean.",
        "Play many games without the animation: in the console, make <code>startMove</code> call <code>done</code> at once, and roll until someone wins, over and over. No piece should ever stop at the bottom of a ladder or on a snake's head, or go past 100, and every game should have a winner. This game was checked with 300 games for four players: about 20 rolls each per game.",
    ],
    "try": [
        "Make your own board: move the ladders and snakes, or add more.",
        "Add the rule that a 6 gives you another roll.",
        "Let each square show a short message when you land on it, like \"Rain: wait one turn\".",
    ],
    "app": "Snakes and Ladders needs no keyboard, so it works well on a phone.",
}
