"""The tutorial for brick-breaker. Build it with: python3 _scripts/make-tutorial.py brick-breaker"""

SPEC = {
    "slug": "brick-breaker", "number": "06", "title": "Brick Breaker",
    "chapter": "09", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "collision", "circle rectangle", "bounce", "paddle", "bricks", "levels", "power-ups", "shadowBlur", "particles", "trail", "Web Audio", "forEach arguments"],
    "intro": [
        "Bounce a ball with the paddle and break all the bricks. Some bricks drop a power-up that you catch with the paddle. There are five levels, with one more row of bricks on each.",
        "This game uses the same game loop, screens and held keys as <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>. The new parts are bouncing, and checking when a round ball touches a rectangle.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>brick-breaker.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in the same TV frame as <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, with the keys under it. The score, the level and the balls left are drawn on the canvas, like on an arcade screen:</p>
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
        ("Step 2: Building a level", """
            <p>The bricks are a list of positions. The number of rows grows with the level, and the whole wall is centered:</p>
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
            <p>The wall is 8 bricks plus 7 gaps wide. What is left of the canvas width, split in two, is the margin on each side. A broken brick is removed from the list, so the level is done when <code>bricks.length === 0</code>. Each brick also remembers its <code>row</code>, for its color (step 9).</p>
        """),
        ("Step 3: A ball on the paddle", """
            <p>Each ball starts sitting on the paddle and follows it until Space launches it:</p>
            <pre><code class="language-javascript">if (!ball.launched) {
                ball.x = paddle.x + paddle.width / 2;
                ball.y = paddle.y - BALL_RADIUS;
                return;
            }</code></pre>
            <p>There can be several balls (one of the power-ups adds one), so <code>balls</code> is a list. It's game over when it is empty.</p>
        """),
        ("Step 4: Bouncing off the walls", """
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
            <p>The obvious way is <code>ball.dx = -ball.dx</code>, turning around. But a ball can be a little inside the wall when we notice. If it is still inside in the next step, it turns around again, back into the wall, and it gets stuck shaking at the wall. Instead we only turn it when it is going <strong>into</strong> the wall: <code>ball.dx &lt; 0</code> at the left wall, <code>ball.dx &gt; 0</code> at the right. Once it has turned, it is going away from the wall, so it doesn't matter how many steps it takes to get out. And it blips exactly once per bounce.</p>
            <p>There is no wall at the bottom. A ball that falls out is lost.</p>
        """),
        ("Step 5: Does a circle touch a rectangle?", """
            <p>To check the ball against a brick or the paddle, we find the point of the rectangle that is <strong>closest</strong> to the ball's center, and check if that point is inside the circle:</p>
            <pre><code class="language-javascript">{{fn:circleTouchesRect}}</code></pre>
            <p><code>clamp</code> keeps a number between a lowest and a highest value. If the ball is to the left of the brick, the nearest x is the brick's left edge. If it is above the brick, the nearest y is the top edge. If it is in line with the brick, it is the ball's own x or y. This works for every side and every corner, and it is much better than checking only the ball's center, which lets the ball go 10 pixels into a brick before it bounces.</p>
        """),
        ("Step 6: Bouncing off the paddle", """
            <p>Where the ball hits the paddle decides where it goes. The middle sends it straight up, and the ends send it out at 45°. That is what lets the player aim:</p>
            <pre><code class="language-javascript">{{js:if (ball.dy |}}}</code></pre>
            <ul>
                <li><code>hit</code> is 0 at the left end and 1 at the right end. <code>hit - 0.5</code> is -0.5 to 0.5, and times π/2 (90°) gives -45° to +45°.</li>
                <li>The speed stays the same. Only the direction changes. sin gives the sideways part and cos the upward part, like in <a href="/tutorials/web/artillery/">Artillery</a>.</li>
                <li><code>ball.dy &gt; 0</code>: only a ball on its way down bounces. Without it, a ball that has just bounced but still touches the paddle would bounce again, back down.</li>
                <li><code>ball.y &lt; paddle.y</code>: a ball whose center is already below the top of the paddle has missed. It should fall out, not jump back up through the paddle.</li>
              </ul>
        """),
        ("Step 7: Breaking bricks", """
            <p>At most one brick per ball per step. If the ball's center is beside the brick, it hit the side, so it turns sideways. Otherwise it hit the top or bottom, so it turns up or down:</p>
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
            <p>Why only one brick? If the ball touches two bricks at once and we turned it around for each, it would turn twice, keep going the same way, and dig through the wall.</p>
        """),
        ("Step 8: Power-ups", """
            <p>A broken brick drops a power-up 20% of the time. It falls 2 pixels a step, and if it lands on the paddle, <code>pickUp()</code> runs:</p>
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
            <p>Power-ups that change balls must change <strong>every</strong> ball in the list. In the first version of this game, "slow" and "up" changed a variable called <code>ball</code> that was left over from before there could be several balls. They did nothing at all. Slow motion makes balls 20% slower, but never slower than 3 pixels a step, or the game would crawl.</p>
            <p>With cannons, Space also fires two bullets. <code>event.repeat</code> is true for the automatic repeats you get while holding a key, and we skip those. So holding Space fires once, and you have to tap it to fire again.</p>
        """),
        ("Step 9: A rainbow wall", """
            <p>The classic arcade brick games had rows in different colors. Each row gets its color from a list, by its number:</p>
            <pre><code class="language-javascript">// The color of each row of bricks, top to bottom, like a rainbow.
            {{js:const ROW_CO|}}</code></pre>
            <p>A brick is drawn as a glowing outline, with the <code>glow</code> from <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, over a fill in the same color that is mostly see-through:</p>
            <pre><code class="language-javascript">{{fn:drawBrick}}</code></pre>
            <p>The menu draws a small wall of smaller bricks over the title, so the size can be given. And that gave a bug worth knowing about. The bricks of the game were first drawn with <code>bricks.forEach(drawBrick)</code>, and none of them showed up. <code>forEach</code> calls the function with three things: the item, its index, and the whole list. So <code>drawBrick</code> got the index as its width and the list as its height! Calling it with only the brick fixes that:</p>
            <pre><code class="language-javascript">// Not forEach(drawBrick): forEach also passes the index and the list,
            // which drawBrick would take as the width and height.
            {{js:bricks.forEa|});}}</code></pre>
            <p>When a brick breaks, sparks in its color fly out and fall, and it blips: higher for the top rows, lower for the bottom ones.</p>
            <pre><code class="language-javascript">{{fn:breakBrick}}</code></pre>
            <p>The ball leaves a short trail. It remembers the last 6 places it was:</p>
            <pre><code class="language-javascript">// The last few places the ball was, for its trail.
            {{js:ball.trail.p|}}}</code></pre>
            <p><code>shift()</code> takes the oldest place out of the list, so it never gets longer than 6. Each place is drawn as a circle, smaller and fainter the older it is:</p>
            <pre><code class="language-javascript">{{fn:drawBall}}</code></pre>
        """),
        ("Step 10: Blips", """
            <p>Every hit makes a short square-wave blip, the sound of the old arcade machines. Walls are low, the paddle a bit higher, and bricks higher still:</p>
            <pre><code class="language-javascript">{{fn:blip}}</code></pre>
            <p><code>blip</code> uses the <code>tone</code> from Rock Blaster, which can also slide from one pitch to another. A lost ball is a tone that falls, which sounds sad:</p>
            <pre><code class="language-javascript">{{js:balls = ball|});}}</code></pre>
            <p>As in all the arcade games, the sound starts at the first key press, because browsers don't allow it before that, and <strong>M</strong> turns it off and on:</p>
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
        "Hit the ball with the middle of the paddle, and with each end. It should go straight up, and out to the sides.",
        "Let a ball slip just past the paddle. It should be lost, with a falling tone, not jump back up.",
        "Catch an S (slow) and a U (up) power-up while a ball is moving.",
        "Pause while holding an arrow key, let go, and go on. The paddle shouldn't keep sliding.",
        "Lose and start again. The score and level should go back to 0 and 1.",
        "Listen: one blip per wall bounce, and higher blips for higher bricks.",
    ],
    "test_more": """
            <p>A test with an autopilot that kept the paddle under the lowest falling ball played for 20 minutes. It cleared three levels, and every one of the 203 bricks it broke gave exactly one blip.</p>
        """,
    "try": [
        "Give the player 3 lives, and only end the game when the last one is lost.",
        "Make bricks in the top row need two hits, with a different color after the first.",
        "Speed the ball up a little every time it hits the paddle.",
    ],
}
