"""The tutorial for plinko. Build it with: python3 _scripts/make-tutorial.py plinko"""

SPEC = {
    "slug": "plinko", "number": "13", "title": "Plinko",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "canvas", "physics", "gravity", "bounce", "collision", "circles", "vectors", "dot product", "game loop", "requestAnimationFrame", "hsl", "localStorage"],
    "intro": [
        "Drop a ball through rows of pegs. It bounces left and right, and lands in a slot at the bottom. The slot shows the number of times that you receive your bet back. The middle slots, where most balls land, have small numbers. The slots at the edges have large numbers.",
        "The ball moves with a little physics. Gravity pulls it down, and it bounces off the pegs. It uses the game loop from the <a href=\"/tutorials/web/paddle/\">arcade games</a>. The new parts are a circle that bounces off a different circle, and tests that find the correct prizes.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>plinko.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is one canvas. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: The pegs", """
            <p>The pegs make a triangle. The first row has 3 pegs, and each row has one more. The code calculates them one time, at the start:</p>
            <pre><code class="language-javascript">{{js:const PEGS =|=}}}</code></pre>
            <p>The last row has 14 pegs, and the 13 gaps between them are the slots. <code>(count - 1) / 2</code> is the middle of a row. When the code subtracts it, the row is in the center.</p>
        """),
        ("Step 3: Fall and bounce", """
            <p>Each ball has a position, <code>x</code> and <code>y</code>, and a speed, <code>vx</code> and <code>vy</code>. At each step, gravity adds a little to the speed down, and the air removes a little of the speed to the side. Then the ball moves by its speed:</p>
            <pre><code class="language-javascript">{{fn:moveBall}}</code></pre>
            <p>The bounce is the clever part. When the ball touches a peg, the code finds the direction from the peg to the ball. This is an arrow of length 1, (<code>nx</code>, <code>ny</code>). <code>ball.vx * nx + ball.vy * ny</code> is the speed of the ball along that arrow. The name of this calculation is the <strong>dot product</strong>.</p>
            <p>If the dot product is negative, the ball moves into the peg. Then the code removes that part of the speed, and adds it back in the opposite direction, smaller, <code>(1 + BOUNCE)</code> times. The speed along the edge of the peg stays, so the ball rolls off to the side.</p>
            <p>A small random push at each bounce makes sure that no ball can stay on top of a peg. Also, no two balls fall in the same way.</p>
        """),
        ("Step 4: The sides", """
            <p>No ball can fall past the side of the triangle. For this reason, the code keeps the ball between the outermost pegs:</p>
            <pre><code class="language-javascript">{{fn:halfWidth}}</code></pre>
        """),
        ("Step 5: Land in a slot", """
            <p>When a ball is below the last row, it is in a slot. The code calculates the slot from <code>x</code>. It is the distance from the middle, in pegs, plus 6 for the middle slot. Then the code removes the ball from the board, and pays:</p>
            <pre><code class="language-javascript">{{fn:update}}

            {{fn:land}}</code></pre>
            <p><code>filter</code> keeps the balls that fall, and lands the other balls. Many balls can fall at the same time, each with its own bet.</p>
        """),
        ("Step 6: Draw", """
            <p>The slots go from yellow in the middle to red at the edges. With <code>hsl</code> colors, this is only one number, the hue. It is 50 for yellow and 0 for red:</p>
            <pre><code class="language-javascript">{{fn:slotColor}}</code></pre>
            <p>The pegs have a soft glow from <code>shadowBlur</code>. When a ball hits a slot, the slot jumps down and back, along half of a sine wave.</p>
        """),
        ("Step 7: Find the correct prizes", """
            <p>These are the prizes:</p>
            <pre><code class="language-javascript">{{js:const SLOTS |}}</code></pre>
            <p>If each bounce is exactly 50/50 left or right, mathematics can calculate the probability of each slot. But real bounces are not 50/50. A ball that bounces hard can jump over a peg. For this reason, tests found the prizes.</p>
            <p>In the console, the test dropped 60,000 balls without a drawing, and counted them. From the edge to the middle, the slots received 0.7, 1.8, 4.4, 7.8, 11.8, 15.3 and 16.8 percent of the balls. With these prizes, the game pays back 95 percent. The first version had much larger prizes, and paid back 188 percent!</p>
            <p>The same test also made sure that no ball stops on the board, and that a ball falls in approximately 4 seconds.</p>
        """),
    ],
    "test": [
        "Drop a ball. Make sure that it bounces down and lands in a slot, and that the slot jumps.",
        "Drop many balls fast. Make sure that they all land, and that each ball pays its own bet.",
        "While balls fall, change the bet. Make sure that each ball pays the bet from the time of its drop.",
        "Drop many balls without a drawing, as in step 7, and count the slots where they land. Change <code>BOUNCE</code> or <code>GRAVITY</code>, and look at the change in the results.",
        "Lose all your coins, and load the page again.",
    ],
    "try": [
        "Make it possible to select the number of rows, 8 to 16, with prizes for each number.",
        "Make the balls also hit each other.",
        "Add a click sound at each bounce, louder for a harder bounce.",
    ],
    "app": "Plinko does not use a keyboard, so it works well on a phone.",
}
