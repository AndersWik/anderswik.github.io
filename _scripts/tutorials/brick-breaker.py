"""The tutorial for brick-breaker. Build it with: python3 _scripts/make-tutorial.py brick-breaker"""

SPEC = {
    "slug": "brick-breaker", "number": "06", "title": "Brick Breaker",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "collision", "circle rectangle", "bounce", "paddle", "bricks", "levels", "power-ups", "shadowBlur", "particles", "trail", "Web Audio", "forEach arguments"],
    "intro": [
        "Bounce a ball with the paddle, and break all the bricks. Some bricks drop a power-up that you catch with the paddle. There are five levels, with one more row of bricks on each level.",
        "This game uses the same game loop, screens and held keys as <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>. The new parts are bounces, and a test that finds when a round ball touches a rectangle.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>brick-breaker.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in the same TV frame as <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, with the keys below it. The code draws the score, the level and the number of balls on the canvas, as on an arcade screen. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;div class="screen"&gt;
              &lt;canvas id="gameCanvas" width="800" height="500"&gt;&lt;/canvas&gt;
            &lt;/div&gt;
            &lt;p class="keys"&gt;← / → move &amp;nbsp;·&amp;nbsp; Space launch &amp;amp; fire &amp;nbsp;·&amp;nbsp; P pause &amp;nbsp;·&amp;nbsp; Esc menu &amp;nbsp;·&amp;nbsp; M sound&lt;/p&gt;</code></pre>
            <pre><code class="language-css">{{css:body}}

            /* The screen: a dark, rounded frame round the canvas, like an old TV. */
            {{css:.screen}}

            {{css:canvas}}

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets clicks through to the canvas. */
            {{css:.screen::after}}

            {{css:.keys}}</code></pre>
        """),
        ("Step 2: Make a level", """
            <p>The bricks are a list of positions. The number of rows increases with the level, and all the wall is in the center:</p>
            <pre><code class="language-javascript">bricks = [];
            const rows = 4 + level;
            const left = (WIDTH - COLUMNS * (BRICK_WIDTH + BRICK_GAP) + BRICK_GAP) / 2;
            for (let row = 0; row &lt; rows; row++) {
                for (let col = 0; col &lt; COLUMNS; col++) {
                    bricks.push({
                        x: left + col * (BRICK_WIDTH + BRICK_GAP),
                        y: 50 + row * (BRICK_HEIGHT + BRICK_GAP),
                        row: row
                    });
                }
            }</code></pre>
            <p>The wall is 8 bricks plus 7 gaps wide. The other width of the canvas, divided by two, is the margin on each side. The code removes a broken brick from the list. For this reason, the level is complete when <code>bricks.length === 0</code>. Each brick also records its <code>row</code>, for its color (step 9).</p>
        """),
        ("Step 3: A ball on the paddle", """
            <p>At the start, each ball is on the paddle, and follows it until Space launches it:</p>
            <pre><code class="language-javascript">if (!ball.launched) {
                ball.x = paddle.x + paddle.width / 2;
                ball.y = paddle.y - BALL_RADIUS;
                return;
            }</code></pre>
            <p>There can be many balls (one of the power-ups adds a ball), so <code>balls</code> is a list. When it is empty, the game ends.</p>
        """),
        ("Step 4: Bounce off the walls", """
            <p>This code bounces a ball off the walls:</p>
            <pre><code class="language-javascript">if (ball.x &lt; BALL_RADIUS &amp;&amp; ball.dx &lt; 0) {
                ball.dx = -ball.dx;
                blip(220, 0.03);
            } else if (ball.x &gt; WIDTH - BALL_RADIUS &amp;&amp; ball.dx &gt; 0) {
                ball.dx = -ball.dx;
                blip(220, 0.03);
            }
            if (ball.y &lt; BALL_RADIUS &amp;&amp; ball.dy &lt; 0) {
                ball.dy = -ball.dy;
                blip(220, 0.03);
            }</code></pre>
            <p>The clear method is <code>ball.dx = -ball.dx</code>, which changes the direction. But a ball can be a little in the wall when the code finds it. If it is in the wall at the next step, it changes direction again, back into the wall. Then it stays in the wall and shakes.</p>
            <p>For this reason, the code turns it only when it moves <strong>into</strong> the wall, <code>ball.dx &lt; 0</code> at the left wall, and <code>ball.dx &gt; 0</code> at the right wall. After the turn, it moves away from the wall. Then the number of steps until it is out is not important. Also, it blips exactly one time for each bounce.</p>
            <p>There is no wall at the bottom. You lose a ball that falls out.</p>
        """),
        ("Step 5: Does a circle touch a rectangle?", """
            <p>For a test against a brick or the paddle, the code finds the point of the rectangle <strong>nearest</strong> to the center of the ball. Then it finds if that point is in the circle:</p>
            <pre><code class="language-javascript">{{fn:circleTouchesRect}}</code></pre>
            <p><code>clamp</code> keeps a number between a lowest and a highest value. If the ball is to the left of the brick, the nearest x is the left edge of the brick. If it is above the brick, the nearest y is the top edge. If it is in line with the brick, it is the x or y of the ball.</p>
            <p>This works for each side and each corner. It is much better than a test of only the center of the ball. With that test, the ball goes 10 pixels into a brick before it bounces.</p>
        """),
        ("Step 6: Bouncing off the paddle", """
            <p>The point where the ball hits the paddle sets its direction. The middle sends it straight up, and the ends send it out at 45°. For this reason, the player can aim:</p>
            <pre><code class="language-javascript">{{js:if (ball.dy |}}}</code></pre>
            <ul>
                <li><code>hit</code> is 0 at the left end and 1 at the right end. <code>hit - 0.5</code> is -0.5 to 0.5. Times π/2 (90°), it gives -45° to +45°.</li>
                <li>The speed stays the same. Only the direction changes. The sine gives the part to the side, and the cosine gives the part up, as in <a href="/tutorials/web/artillery/">Artillery</a>.</li>
                <li><code>ball.dy &gt; 0</code>: only a ball that moves down bounces. Without it, a ball that bounced but touches the paddle bounces again, back down.</li>
                <li><code>ball.y &lt; paddle.y</code>: a ball whose center is below the top of the paddle missed. It must fall out, not jump back up through the paddle.</li>
              </ul>
        """),
        ("Step 7: Break bricks", """
            <p>Each ball can break a maximum of one brick at each step. If the center of the ball is next to the brick, it hit the side, so it changes its direction to the side. If not, it hit the top or the bottom, so it changes its direction up or down:</p>
            <pre><code class="language-javascript">const brick = bricks.find(function (b) {
                return circleTouchesRect(ball, b, BRICK_WIDTH, BRICK_HEIGHT);
            });
            if (brick) {
                if (ball.x &lt; brick.x || ball.x &gt; brick.x + BRICK_WIDTH) {
                    ball.dx = -ball.dx;
                } else {
                    ball.dy = -ball.dy;
                }
                breakBrick(brick);
            }</code></pre>
            <p>Why only one brick? The ball can touch two bricks at the same time. If the code turns it for each brick, it turns two times. Then it continues in the same direction, and goes through the wall.</p>
        """),
        ("Step 8: Power-ups", """
            <p>A broken brick drops a power-up 20% of the time. It falls 2 pixels each step. If it lands on the paddle, <code>pickUp()</code> runs:</p>
            <pre><code class="language-javascript">} else if (type === "slow") {
                balls.forEach(function (ball) {
                    const speed = Math.hypot(ball.dx, ball.dy);
                    const factor = Math.max(0.8, 3 / (speed || 3));
                    ball.dx *= factor;
                    ball.dy *= factor;
                });
            } else if (type === "up") {
                balls.forEach(function (ball) {
                    ball.dy = -Math.abs(ball.dy);
                });
            }</code></pre>
            <p>Power-ups that change balls must change <strong>each</strong> ball in the list. In the first version of this game, "slow" and "up" changed a variable <code>ball</code> from the time before the game had many balls. They did nothing. Slow motion makes balls 20% slower, but never slower than 3 pixels each step. If not, the game becomes too slow.</p>
            <p>With cannons, Space also fires two bullets. <code>event.repeat</code> is true for the automatic repeats while you hold a key, and the code ignores those. For this reason, when you hold Space, it fires one time. You must push it again to fire again.</p>
        """),
        ("Step 9: A rainbow wall", """
            <p>The classic arcade brick games had rows in different colors. Each row receives its color from a list, by its number:</p>
            <pre><code class="language-javascript">// The color of each row of bricks, top to bottom, like a rainbow.
            {{js:const ROW_CO|}}</code></pre>
            <p>A brick is an outline that glows, with the <code>glow</code> from <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. Below the outline, the brick has a color that is mostly transparent:</p>
            <pre><code class="language-javascript">{{fn:drawBrick}}</code></pre>
            <p>The menu draws a small wall of smaller bricks above the title. For this reason, the function has a parameter for the size. That gave a useful bug. First, the code drew the bricks of the game with <code>bricks.forEach(drawBrick)</code>, and no bricks showed.</p>
            <p><code>forEach</code> gives the function three values. These are the item, its index, and the full list. For this reason, <code>drawBrick</code> received the index as its width, and the list as its height! When the code gives only the brick to the function, it works:</p>
            <pre><code class="language-javascript">// Not forEach(drawBrick): forEach also passes the index and the list,
            // which drawBrick would take as the width and height.
            {{js:bricks.forEa|});}}</code></pre>
            <p>When a brick breaks, sparks in its color fly out and fall, and it blips. The blip is higher for the top rows, and lower for the bottom rows:</p>
            <pre><code class="language-javascript">{{fn:breakBrick}}</code></pre>
            <p>The ball leaves a short trail. It records its last 6 positions:</p>
            <pre><code class="language-javascript">// The last few places the ball was, for its trail.
            {{js:ball.trail.p|}}}</code></pre>
            <p><code>shift()</code> removes the oldest position from the list. For this reason, the list never becomes longer than 6. The code draws each position as a circle. The older the position, the smaller and paler the circle:</p>
            <pre><code class="language-javascript">{{fn:drawBall}}</code></pre>
        """),
        ("Step 10: Blips", """
            <p>Each hit makes a short square-wave blip, the sound of the old arcade machines. Walls are low, the paddle is a little higher, and bricks are higher:</p>
            <pre><code class="language-javascript">{{fn:blip}}</code></pre>
            <p><code>blip</code> uses the <code>tone</code> from Rock Blaster, which can also slide from one pitch to a different pitch. A lost ball is a tone that goes down, which sounds sad:</p>
            <pre><code class="language-javascript">{{js:balls = ball|});}}</code></pre>
            <p>As in all the arcade games, the sound starts at the first key push, because browsers do not permit it before that. <strong>M</strong> turns it off and on:</p>
            <pre><code class="language-javascript">// Browsers only allow sound after the player has pressed something.
            if (audio === null &amp;&amp; window.AudioContext) {
                audio = new AudioContext();
            }
            if (key === "m" || key === "M") {
                sound = !sound;
            }</code></pre>
        """),
    ],
    "test": [
        "Hit the ball with the middle of the paddle, and with each end. Make sure that it goes straight up, and out to the sides.",
        "Do not hit a ball, so that it goes immediately past the paddle. Make sure that you lose it, with a tone that goes down, and that it does not jump back up.",
        "While a ball moves, catch an S (slow) and a U (up) power-up.",
        "While you hold an arrow key, pause. Release the key, and continue. Make sure that the paddle does not continue to slide.",
        "Lose, and start again. Make sure that the score and the level go back to 0 and 1.",
        "Listen. There must be one blip for each wall bounce, and higher blips for higher bricks.",
    ],
    "test_more": """
            <p>A test used an autopilot that kept the paddle below the lowest ball that fell. It played for 20 minutes. It completed three levels. Each of the 203 bricks that it broke gave exactly one blip.</p>
        """,
    "try": [
        "Give the player 3 lives. End the game only when the player loses the last life.",
        "Make bricks in the top row break only after two hits, with a different color after the first hit.",
        "Make the ball a little faster each time that it hits the paddle.",
    ],
}
