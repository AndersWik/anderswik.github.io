"""The tutorial for pool. Build it with: python3 _scripts/make-tutorial.py pool"""

SPEC = {
    "slug": "pool", "number": "01", "title": "Pool",
    "chapter": "11", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "physics", "collision", "friction", "billiards", "8-ball", "mouse", "power bar", "clip", "radial gradient", "ray casting", "ghost ball", "setLineDash", "CSS custom properties", "Web Audio"],
    "intro": [
        "This is a game of 8-ball for one player. Aim with the mouse, and hold the button to increase the power. Release the button to shoot the white ball. The first ball that you pot sets your group, solids (1 to 7) or stripes (9 to 15). Pot all of your group, and then the black 8. If the 8 goes in too early, you lose.",
        "This game has the most physics. Sixteen balls roll, slow down, and bounce off the cushions and off each other. It uses the game loop and the screens from <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a>. The aim with the mouse button is from <a href=\"/tutorials/web/hock-a-loogie/\">Hock-A-Loogie</a>, and the directions are from <a href=\"/tutorials/web/city-defense/\">City Defense</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>pool.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. It looks as the casino games, <a href="/tutorials/web/blackjack/">Blackjack</a> and Video Poker. It has a white card, and the table in a wooden rail. The canvas is the felt, and the rail is the padding round it.</p>
            <p>Below the table are the score, the shots, your group, and a tray for the balls that you potted. There is also a New game button. This is the HTML and the CSS:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">body {
                font-family: Arial, sans-serif;
                display: flex;
                flex-direction: column;
                align-items: center;
                background-color: #f0f0f0;
            }

            .container {
                text-align: center;
                width: 880px;
                max-width: calc(100% - 40px);
                box-sizing: border-box;
                padding: 20px;
                background-color: #ffffff;
                border-radius: 10px;
                box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
                margin: 20px;
            }

            /* The title: the site's font, and a short gold line under it. */
            h1 {
                font-family: "Ubuntu", Arial, sans-serif;
                font-weight: 700;
                color: #222222;
                letter-spacing: 0.02em;
            }

            h1::after {
                content: "";
                display: block;
                width: 48px;
                height: 3px;
                margin: 10px auto 0;
                background-color: #e8b455;
                border-radius: 2px;
            }

            /* --- The table ---------------------------------------------------------- */

            /* A wooden rail round the felt, as in Blackjack and Video Poker. The
               canvas is the felt; the rail is the padding round it. */
            .table {
                margin-top: 16px;
                padding: 16px;
                background: linear-gradient(180deg, #8a5a32 0%, #6b4423 45%, #4e2f17 100%);
                border-radius: 24px;
                box-shadow: inset 0 2px 0 rgba(255, 255, 255, 0.25), inset 0 -3px 6px rgba(0, 0, 0, 0.4), 0 4px 12px rgba(0, 0, 0, 0.35);
            }

            canvas {
                display: block;
                width: 100%;
                height: auto;
                border-radius: 4px;
                box-shadow: 0 0 0 3px #2a1a10;
                cursor: crosshair;
            }

            /* --- Score, shots, group and the potted balls ------------------------------ */

            .controls {
                display: flex;
                justify-content: space-between;
                flex-wrap: wrap;
                gap: 10px;
                margin: 16px 0 8px;
                font-size: 18px;
                font-weight: bold;
            }

            .controls p {
                margin: 0;
            }

            .number {
                display: inline-block;
                min-width: 1.6em;
                font-family: "Ubuntu", Arial, sans-serif;
                font-size: 24px;
            }

            .group {
                color: #a86a0c;
            }

            /* The potted balls: small balls in a tray. */
            .potted {
                display: flex;
                flex-wrap: wrap;
                gap: 4px;
                min-height: 34px;
                padding: 4px 8px;
                margin-bottom: 12px;
                background: #2a1a10;
                border-radius: 17px;
                box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.6);
            }

            .chip {
                width: 26px;
                height: 26px;
                border-radius: 50%;
                font: bold 10px/26px Arial, sans-serif;
                color: #111111;
                background:
                    radial-gradient(circle at 35% 30%, rgba(255, 255, 255, 0.8) 0 12%, transparent 35%),
                    radial-gradient(circle, #f7f3e8 0 34%, var(--color) 36%);
            }

            /* A stripe: white, with a colored band across the middle. */
            .chip.stripe {
                background:
                    radial-gradient(circle at 35% 30%, rgba(255, 255, 255, 0.8) 0 12%, transparent 35%),
                    radial-gradient(circle, #f7f3e8 0 34%, transparent 36%),
                    linear-gradient(180deg, #f7f3e8 0 25%, var(--color) 25% 75%, #f7f3e8 75%);
            }

            .new-game {
                width: 100%;
                padding: 12px 26px;
                font-size: 18px;
                font-weight: bold;
                color: #222222;
                background-color: #e8b455;
                border: 5px solid #c99a3b;
                border-radius: 5px;
                cursor: pointer;
            }

            /* --- The rules ---------------------------------------------------------- */

            .rules {
                margin-top: 20px;
                padding-top: 12px;
                border-top: 1px solid #dddddd;
                text-align: left;
            }

            .rules summary {
                cursor: pointer;
                font-weight: bold;
                text-align: center;
            }

            .rules ul {
                margin-top: 12px;
                padding-left: 20px;
            }

            .rules li {
                margin-bottom: 6px;
            }

            /* On a phone, less room round the table. */
            @media (max-width: 480px) {
                .container {
                    max-width: calc(100% - 16px);
                    margin: 8px;
                    padding: 12px;
                }

                .table {
                    padding: 8px;
                    border-radius: 14px;
                }
            }</code></pre>
        """),
        ("Step 2: Rack the balls", """
            <p>Each ball is an object. It has its number (0 is the white ball), its position, its speed, and if it is in a pocket. The fifteen other balls go in a triangle:</p>
            <pre><code class="language-javascript">const RACK = [1, 9, 2, 10, 8, 3, 11, 4, 12, 5, 13, 6, 14, 15, 7];

            let index = 0;
            for (let row = 0; row &lt; 5; row++) {
                for (let col = 0; col &lt;= row; col++) {
                    const x = 580 + row * (BALL_RADIUS * 2 * 0.87 + 1);
                    const y = HEIGHT / 2 + (col - row / 2) * (BALL_RADIUS * 2 + 1);
                    balls.push(newBall(RACK[index], x, y));
                    index++;
                }
            }</code></pre>
            <ul>
                <li>Row 0 has 1 ball, row 1 has 2, and so on. This is <code>col &lt;= row</code>.</li>
                <li>Each row is a little further right. The distance between rows is 0.87 ball widths, not a full width. Each ball is in the gap between two balls in the row before.</li>
                <li><code>col - row / 2</code> centers each row. In row 2, it is -1, 0 and 1, so the middle ball is on the center line.</li>
                <li><code>RACK</code> puts the 8 fifth, in the middle of the third row, as in real pool. The first version put the balls in the sequence 1 to 15, with the 8 at the side.</li>
                <li>The extra 1 pixel makes a very small gap. For this reason, the balls do not push each other apart before the first shot.</li>
              </ul>
        """),
        ("Step 3: Roll and slow down", """
            <p>In each step, each ball moves by its speed, and loses a little speed:</p>
            <pre><code class="language-javascript">{{js:ball.vx *= F|}}}</code></pre>
            <p>With <code>FRICTION = 0.985</code>, the ball keeps 98.5% of its speed in each step. It slows down smoothly, but it does not fully stop. For this reason, below 0.05 pixels each step, the code sets the speed to 0.</p>
            <p>The cushions are the edges of the canvas. The code sets the direction away from the cushion, as the walls in Brick Breaker. It also moves the ball back onto the table. For this reason, the ball cannot stay in the cushion.</p>
        """),
        ("Step 4: Two balls hit each other", """
            <p>This is the most important part. Two balls touch when the distance between their centers is less than two radii. First, push them apart, so that they do not overlap:</p>
            <pre><code class="language-javascript">{{js:const nx = d|const ny = dy / distance;}}

            {{js:const overla|b.y += ny * overlap;}}</code></pre>
            <p><code>nx, ny</code> is the direction from ball a to ball b, one pixel long, with the same method as in City Defense. Each ball moves back half the overlap along that line.</p>
            <p>Then comes the bounce. Look at a hit straight on. The white ball rolls into a ball that stands still. The white ball stops, and the other ball continues with all of its speed. When two balls of the same weight hit, they <strong>interchange</strong> the part of their speed along the line between them. The part across that line does not change.</p>
            <p>For this reason, a ball that you hit at an angle moves along the line between the centers. The white ball moves to the side. This is the code:</p>
            <pre><code class="language-javascript">const closing = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
            if (closing &lt;= 0) {
                return;
            }

            a.vx -= closing * nx;
            a.vy -= closing * ny;
            b.vx += closing * nx;
            b.vy += closing * ny;</code></pre>
            <p><code>closing</code> is the speed of a toward b, along the line between them. It is a dot product. Multiply the across parts, multiply the up-down parts, and add them. If it is 0 or less, the balls move apart, and nothing must occur. If not, a gives that speed to b, along the line.</p>
            <p>For example, a moves right at 5, b stands still, and the line between them points right (<code>nx = 1, ny = 0</code>). <code>closing</code> is 5. a loses 5 and stops. b receives 5. This is the same as on a real table.</p>
        """),
        ("Step 5: Not too fast", """
            <p>A ball can move further in one step than the width of a ball. Then it can jump over a different ball, and not touch it. In the first version, a shot at 100 pixels each step was possible, and the white ball went through all the rack. Now full power is <code>MAX_SPEED = 14</code>. The balls move in two half steps, and the code looks for hits after each half step:</p>
            <pre><code class="language-javascript">for (let half = 0; half &lt; 2; half++) {
                moving.forEach(function (ball) {
                    ball.x += ball.vx / 2;
                    ball.y += ball.vy / 2;
                    bounceOffCushions(ball);
                });
                for (let i = 0; i &lt; moving.length; i++) {
                    for (let j = i + 1; j &lt; moving.length; j++) {
                        collide(moving[i], moving[j]);
                    }
                }
            }</code></pre>
            <p>The code examines each pair of balls one time. <code>j</code> starts at <code>i + 1</code>. For this reason, the code compares ball 3 with 4, 5, 6... but not with 0, 1 and 2. It compared those before.</p>
        """),
        ("Step 6: Aim and power", """
            <p>When all the balls stop, you aim with the mouse. The white ball moves from its center toward the mouse. Step 9 draws a cue and a line that show the direction. When you push the button, <code>charging</code> starts. Each step adds to the power, to full power after 1.5 seconds. When you release the button, you shoot:</p>
            <pre><code class="language-javascript">{{fn:shoot}}</code></pre>
            <p>The mouse button starts the power only when <code>allStopped()</code> is true. In the first version, it was possible to shoot again while the balls rolled. Then you pushed the white ball around the table as a remote control car.</p>
        """),
        ("Step 7: Pockets and rules", """
            <p>When the center of a ball is less than 22 pixels from the center of a pocket, the ball falls in. These are the rules:</p>
            <ul>
                <li><strong>The white ball</strong> is a foul, and costs a point. When all the balls stop, it goes back to its start.</li>
                <li><strong>The 8</strong> ends the game. You win if you have a group and no ball of it is on the table. If not, you lose.</li>
                <li><strong>Other balls</strong>. If you do not have a group, this ball sets it. A ball from your group is a point.</li>
              </ul>
        """),
        ("Step 8: Draw a striped ball", """
            <p>A stripe is a white ball with a band of color across the middle. <code>ctx.clip()</code> makes that easy. After it, all the drawings show only in the last shape:</p>
            <pre><code class="language-javascript">{{js:ctx.save();|ctx.restore();}}</code></pre>
            <p>Clip to a band across the middle of the ball, and then draw all the colored ball. Only the band shows. <code>save()</code> and <code>restore()</code> put the canvas back to its state before the clip. For this reason, the clip does not cut the next drawings.</p>
        """),
        ("Step 9: A casino table", """
            <p>The code draws each ball in some layers:</p>
            <ul>
                <li>A soft shadow, a little down and to the right.</li>
                <li>The ball in its color.</li>
                <li>The number on a small white disc, as on real pool balls.</li>
                <li>The light.</li>
              </ul>
            <p>A round ball below a lamp is bright where the light hits it, and darker on the other side. One radial gradient over the ball does the two:</p>
            <pre><code class="language-javascript">// Light on a round ball: white at the top left, fading out, and a
            // little darker at the bottom right.
            {{js:const shine |ctx.fill();}}</code></pre>
            <p>The felt is lighter in the middle, as below a lamp over the table, and darker near the cushions. The pockets are also radial gradients, black in the middle with a leather-brown edge. For this reason, they look deep.</p>
            <p>The aim line follows the white ball to the first ball that it touches. There it draws a <strong>ghost ball</strong>. This is an outline of the white ball at the time of the hit. The name of the method that finds that point is <strong>ray casting</strong>. Follow a line, and find the first item on it:</p>
            <pre><code class="language-javascript">{{fn:aim}}</code></pre>
            <ul>
                <li><code>nx, ny</code> is the direction of the shot, one pixel long. <code>along</code> is the distance of each ball along that line. <code>beside</code> is the square of its distance from the line, by Pythagoras.</li>
                <li>The white ball touches a ball when their centers are two radii apart. If a ball is nearer to the line, the white ball hits it at <code>touch</code>. This is back from <code>along</code> by the other side of that right triangle.</li>
                <li>The line stops at the nearest ball, or at the cushion if that comes first.</li>
              </ul>
            <p>A short line from the ball that the white ball hits shows its direction. It is the line from the ghost ball through the center of the ball, as in step 4. <code>ctx.setLineDash([4, 6])</code> makes the aim line dotted, with 4 pixels of line and 6 of gap.</p>
            <p>Behind the white ball is the cue stick, and it points at the ball. With more power, the cue moves further back. For this reason, you see the power increase:</p>
            <pre><code class="language-javascript">{{fn:drawCue}}</code></pre>
            <p>The wood is one gradient along the stick. Two stops near together make the sharp line between the light front and the dark back. The ferrule and the blue chalk on the tip are two short thick lines.</p>
            <p>The potted balls go in the tray below the table. They are not on the canvas. The code makes them as small HTML elements:</p>
            <pre><code class="language-javascript">{{fn:showPotted}}</code></pre>
            <p><code>style.setProperty("--color", ...)</code> gives each ball a <strong>CSS custom property</strong> with its color. The CSS uses it with <code>var(--color)</code>. Gradients make the other parts. These are a white disc for the number, a shine, and for a stripe a band across the middle:</p>
            <pre><code class="language-css">{{css:.chip}}

            {{css:.chip.stripe}}</code></pre>
        """),
        ("Step 10: Sounds", """
            <p>Pool has its own sounds. These are the tap of the cue, the click of two balls, a soft thump off a cushion, and the clunk of a pocket. They use the <code>tone</code> function from <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. A hard hit must sound louder than a soft hit. For this reason, the volume of the click is the <code>closing</code> speed of the balls from step 4:</p>
            <pre><code class="language-javascript">// The click of two balls: louder for a harder hit.
            {{js:tone(2200, 1|}}</code></pre>
            <p>A foul gives a low buzz, and a win a fanfare. The sound starts at the first click or key press, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Shoot straight into a ball that stands still. Make sure that the white ball almost stops. The other ball must move along the short aim line.",
        "Break at full power. Make sure that no ball goes through a different ball, or off the table.",
        "Shoot while balls move. Make sure that nothing occurs, and that the cue shows only when all the balls stop.",
        "Pot the white ball. Make sure that it returns when all the balls stop, and that it costs a point.",
        "Pot the 8 early. Then play a full game to the end. Make sure that the potted balls stand in a line in the tray.",
    ],
    "test_more": """
            <p>In a test, an autopilot shot at the nearest ball of its group. It won a full game in 85 shots. Each shot had its tap, and the balls clicked 221 times. Each of the 10 balls that went in had its clunk.</p>
        """,
    "try": [
        "Make it a game for two players. The players take turns, and change when a shot pots no ball.",
        "Make the aim line show the direction of the white ball after the first hit.",
        "Make the cushions remove a little speed. When a ball bounces, multiply the speed by 0.9.",
    ],
}
