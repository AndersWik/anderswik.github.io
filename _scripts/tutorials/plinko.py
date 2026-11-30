"""The tutorial for plinko. Build it with: python3 _scripts/make-tutorial.py plinko"""

SPEC = {
    "slug": "plinko", "number": "13", "title": "Plinko",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "canvas", "physics", "gravity", "bounce", "collision", "circles", "vectors", "dot product", "game loop", "requestAnimationFrame", "hsl", "localStorage"],
    "intro": [
        "Drop a ball through rows of pegs. It bounces left and right, and lands in a slot at the bottom. The slot says how many times your bet you get back: small numbers in the middle, where most balls land, and big ones at the edges.",
        "The ball moves with a little physics: gravity pulls it down, and it bounces off the pegs. It uses the game loop from the <a href=\"/tutorials/web/paddle/\">arcade games</a>. The new parts are bouncing a circle off another circle, and finding the right prizes by testing.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>plinko.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is one canvas:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: The pegs", """
            <p>The pegs make a triangle: the first row has 3 pegs, and every row one more. They are worked out once, at the start:</p>
            <pre><code class="language-javascript">{{js:const PEGS =|=}}}</code></pre>
            <p>The last row has 14 pegs, and the 13 gaps between them are the slots. <code>(count - 1) / 2</code> is the middle of a row, so subtracting it centers the row.</p>
        """),
        ("Step 3: Falling and bouncing", """
            <p>Every ball has a position, <code>x</code> and <code>y</code>, and a speed, <code>vx</code> and <code>vy</code>. Each step, gravity adds a little to the speed down, the air takes a little of the speed sideways, and the ball moves by its speed:</p>
            <pre><code class="language-javascript">{{fn:moveBall}}</code></pre>
            <p>The bounce is the clever part. When the ball touches a peg, we take the direction from the peg to the ball, as an arrow of length 1: (<code>nx</code>, <code>ny</code>). <code>ball.vx * nx + ball.vy * ny</code> is how fast the ball moves along that arrow; this is called the <strong>dot product</strong>. If it is negative, the ball moves into the peg. Then we take that part of the speed away, and add it back the other way, smaller: <code>(1 + BOUNCE)</code> times. The speed along the peg's edge stays, so the ball rolls off to the side.</p>
            <p>A small random push at every bounce makes sure no ball can balance on top of a peg, and that no two balls fall the same way.</p>
        """),
        ("Step 4: The sides", """
            <p>No ball may fall past the side of the triangle, so the ball is kept within the outermost pegs:</p>
            <pre><code class="language-javascript">{{fn:halfWidth}}</code></pre>
        """),
        ("Step 5: Landing in a slot", """
            <p>When a ball gets below the last row, it is in a slot. Which one is worked out from <code>x</code>: the distance from the middle, in pegs, plus 6 for the middle slot. Then the ball is taken off the board, and paid:</p>
            <pre><code class="language-javascript">{{fn:update}}

            {{fn:land}}</code></pre>
            <p><code>filter</code> keeps the balls that are still falling, and lands the others on the way. Several balls can fall at once, each with the bet it was dropped with.</p>
        """),
        ("Step 6: Drawing", """
            <p>The slots go from yellow in the middle to red at the edges. With <code>hsl</code> colors, that is just one number: the hue, 50 for yellow and 0 for red:</p>
            <pre><code class="language-javascript">{{fn:slotColor}}</code></pre>
            <p>The pegs get a soft glow with <code>shadowBlur</code>, and a slot that was just hit jumps down and back, along half a sine wave.</p>
        """),
        ("Step 7: Finding the right prizes", """
            <pre><code class="language-javascript">{{js:const SLOTS |}}</code></pre>
            <p>If every bounce were exactly 50/50 left or right, the chances of each slot could be worked out with maths. But real bounces aren't: a ball that bounces hard can skip a peg. So the prizes were found by testing. In the console, 60,000 balls were dropped without drawing them, and counted. From the edge to the middle, the slots got 0.7, 1.8, 4.4, 7.8, 11.8, 15.3 and 16.8 percent of the balls. With these prizes, that pays back 95 percent. The first try had much bigger prizes and paid back 188 percent!</p>
            <p>The same test also checked that no ball ever gets stuck, and that a ball takes about 4 seconds to fall.</p>
        """),
    ],
    "test": [
        "Drop a ball. It should bounce down and land in a slot, and the slot should jump.",
        "Drop many balls quickly. They should all land, and each one pays its own bet.",
        "Change the bet while balls are falling. They should still pay the bet they were dropped with.",
        "Drop many balls without drawing, as in step 7, and count where they land. Try changing <code>BOUNCE</code> or <code>GRAVITY</code> and see how the spread changes.",
        "Lose all your coins, and reload the page.",
    ],
    "try": [
        "Let the player choose the number of rows, 8 to 16, with prizes for each.",
        "Let the balls bump into each other too.",
        "Add a click sound at every bounce, louder for a harder bounce.",
    ],
    "app": "Plinko needs no keyboard, so it works well on a phone.",
}
