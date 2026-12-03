"""The tutorial for snakes-and-ladders. Build it with: python3 _scripts/make-tutorial.py snakes-and-ladders"""

SPEC = {
    "slug": "snakes-and-ladders", "number": "15", "title": "Snakes and Ladders",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "canvas", "dice", "Bezier curve", "animation", "requestAnimationFrame", "setTimeout", "turns", "computer players", "data"],
    "intro": [
        "Snakes and Ladders is an old race game from India. Roll the die and move along the squares from 1 to 100. If you stop at the bottom of a ladder, you climb up it. If you stop on the head of a snake, you slide down to its tail. The first player on 100 wins, but you must land on it exactly.",
        "In this game, there are no decisions. The die decides all the moves. For this reason, the rules are short, and this tutorial is about the board and the movement. The new parts are:",
        "<ul><li>Numbers that go up the board in a zigzag.</li><li>Curved snakes on a canvas.</li><li>Pieces that hop from square to square, climb and slide.</li></ul>",
        "The turns, and the drop-down list for computers and friends, are the same as in <a href=\"/tutorials/web/fia/\">Fia</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>snakes-and-ladders.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. All the board is one canvas, 500 pixels wide. It has ten squares of 50 pixels, and a row below them where the pieces start. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The die is the same as the dice in <a href="/tutorials/web/sic-bo/">Sic Bo</a>. It is a 3 x 3 grid with pips in some of the places. When you roll it, it turns over many times:</p>
            <pre><code class="language-css">{{css:.die}}

            {{css:.die.rolling}}</code></pre>
        """),
        ("Step 2: Numbers in a zigzag up the board", """
            <p>The numbers of the squares start at the bottom left. 1 to 10 go right along the bottom row, and 11 to 20 go left along the next row. This continues up to 100 at the top left. One function changes a number into the middle of its square on the canvas:</p>
            <pre><code class="language-javascript">{{fn:squareCenter}}</code></pre>
            <p><code>(n - 1) / 10</code>, rounded down, is the row. 1 to 10 are row 0, and 11 to 20 are row 1. <code>(n - 1) % 10</code> is the place in the row. On alternate rows, the place counts from the right, <code>9 - col</code>. The canvas counts y from the top. For this reason, row 0 is at the bottom, <code>9 - row</code>.</p>
            <p>All the other code uses this function, for the numbers, the ladders, the snakes, and the movement of the pieces.</p>
        """),
        ("Step 3: Ladders and snakes as data", """
            <pre><code class="language-javascript">{{js:const LADDERS|=const SNAKES = { 16: 6, 47: 26, 49: 11, 56: 53, 62: 19, 64: 60, 87: 24, 93: 73, 95: 75, 98: 78 };}}</code></pre>
            <p>Each one goes from the square where you stop to the square where you end. These are the places on the classic board. To make your own board, only change the numbers. The drawing and the movement change with them.</p>
            <p>To find if you stopped on a ladder, look in the object. <code>LADDERS[square]</code> is the end of the ladder, or <code>undefined</code> if there is no ladder there.</p>
        """),
        ("Step 4: Drawing a ladder", """
            <p>A ladder goes from the middle of one square to the middle of a different square, at any angle. Its two rails are 10 pixels to each side of that line:</p>
            <pre><code class="language-javascript">{{fn:drawLadder}}</code></pre>
            <p>(<code>dx</code>, <code>dy</code>) is the line along the ladder. With a quarter turn, (<code>-dy</code>, <code>dx</code>) goes across the ladder. Divide it by the length and multiply by 10. Then it is 10 pixels long. The rungs are at each 16 pixels along the ladder, from one rail to the other.</p>
        """),
        ("Step 5: A curved snake", """
            <p>A snake goes from its head to its tail. It bends one way and then the other way, as an S. That is a <strong>Bezier curve</strong>. A Bezier curve starts at one point and ends at a different point. Two control points pull it toward them. The control points are at a third and at two thirds of the distance, moved out to opposite sides:</p>
            <pre><code class="language-javascript">{{fn:snakePath}}</code></pre>
            <p>The canvas can draw a Bezier curve with <code>bezierCurveTo</code>. But the code must also have the points on the curve, to slide a piece down the snake. For this reason, the code calculates 41 points on the curve with the formula of <code>bezierCurveTo</code>. It uses the same points for the drawing and for the slide.</p>
            <p>The body is short lines between the points, thick at the head and thin at the tail. The code draws them three times. First comes a dark outline, then the color, and then stripes on some of the pieces:</p>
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
            <p>The head is an oval that points away from the body, with eyes and a forked tongue. <code>Math.atan2</code> gives the angle of a line from its <code>dy</code> and <code>dx</code>.</p>
        """),
        ("Step 6: Roll", """
            <p>This function rolls the die:</p>
            <pre><code class="language-javascript">{{fn:roll}}</code></pre>
            <p>The code calculates the move immediately, as a list of <strong>legs</strong>. There is one hop to each square, then a climb up a ladder, or a slide along the points of the snake. If the roll goes past 100, the piece turns at 100, and goes back by the other steps.</p>
            <p><code>busy</code> stops a second roll while the die and the piece move. <code>setTimeout</code> waits until the die lands. Then the piece starts:</p>
        """),
        ("Step 7: Move along the legs", """
            <p>A loop runs before each refresh of the screen. It moves the piece a little along its leg, and draws all the board again:</p>
            <pre><code class="language-javascript">{{fn:startMove}}

            {{fn:stepMove}}

            {{fn:frame}}</code></pre>
            <p><code>t</code> goes from 0 to 1 during a leg. The piece is at the start, plus the part <code>t</code> of the distance to the end. A hop adds a jump. <code>Math.sin(Math.PI * t)</code> goes from 0 up to 1 and back to 0. For this reason, the piece goes up and lands.</p>
            <p>When a leg is complete, the next leg starts from its end. After the last leg, the code uses <code>done</code> to end the turn.</p>
        """),
        ("Step 8: Turns", """
            <p>As in Fia, the drop-down list sets the player of each color:</p>
            <pre><code class="language-javascript">{{js:const MODES |=};}}</code></pre>
            <p>After each move, <code>update</code> shows whose turn it is. If it is a computer, the computer rolls automatically after a short time:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>When one person plays against computers, the game shows "You", not "Red".</p>
        """),
    ],
    "test": [
        "Play a game against one computer. Make sure that your piece hops from square to square, climbs the ladders, and slides down the snakes.",
        "Click Roll many times fast. Make sure that only one roll occurs at a time.",
        "Move near 100, and roll too much. Make sure that the piece goes to 100, and back.",
        "While a piece moves, push New game. Make sure that the new game starts correctly.",
        "Play many games without the animation. In the console, make <code>startMove</code> use <code>done</code> immediately. Roll until a player wins, again and again. No piece must stop at the bottom of a ladder or on the head of a snake. No piece must go past 100. Make sure that each game has a winner. This game had a test of 300 games for four players, approximately 20 rolls each in a game.",
    ],
    "try": [
        "Make your own board. Move the ladders and snakes, or add more.",
        "Add the rule that a 6 gives you one more roll.",
        "When you land on a square, show a short message, for example \"Rain: wait one turn\".",
    ],
    "app": "Snakes and Ladders does not use a keyboard, so it works well on a phone.",
}
