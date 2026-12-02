"""The tutorial for pool. Build it with: python3 _scripts/make-tutorial.py pool"""

SPEC = {
    "slug": "pool", "number": "01", "title": "Pool",
    "chapter": "11", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "physics", "collision", "friction", "billiards", "8-ball", "mouse", "power bar", "clip", "radial gradient", "ray casting", "ghost ball", "setLineDash", "CSS custom properties", "Web Audio"],
    "intro": [
        "A game of 8-ball for one player. Aim with the mouse, hold the button to build up power, and let go to shoot the white ball. The first ball you pot decides your group: solids (1 to 7) or stripes (9 to 15). Pot all of your group, then the black 8. If the 8 goes in too early, you lose.",
        "This is the game with the most physics in it: sixteen balls rolling, slowing down, bouncing off the cushions and off each other. It uses the game loop and screens from <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a>, aiming by holding the mouse button from <a href=\"/tutorials/web/hock-a-loogie/\">Hock-A-Loogie</a>, and the directions from <a href=\"/tutorials/web/city-defense/\">City Defense</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>pool.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. It looks like the casino games, <a href="/tutorials/web/blackjack/">Blackjack</a> and Video Poker: a white card, and the table in a wooden rail. The canvas is the felt, and the rail is the padding round it. Under the table are the score, the shots, your group, a tray for the balls you have potted, and a New game button:</p>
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
        ("Step 2: Racking the balls", """
            <p>Each ball is an object: its number (0 is the white ball), where it is, its speed, and if it has been potted. The fifteen others go in a triangle:</p>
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
                <li>Row 0 has 1 ball, row 1 has 2, and so on: <code>col &lt;= row</code>.</li>
                <li>Each row is a little further right. Rows of touching balls are 0.87 ball widths apart, not a whole one, because each ball sits in the gap between two balls in the row before.</li>
                <li><code>col - row / 2</code> centers each row: in row 2 it is -1, 0 and 1, so the middle ball is on the center line.</li>
                <li><code>RACK</code> puts the 8 fifth, which is the middle of the third row, as in real pool. The first version racked the balls in order 1 to 15, with the 8 off to the side.</li>
                <li>The extra 1 pixel leaves a tiny gap, so the balls don't push each other apart before the first shot.</li>
              </ul>
        """),
        ("Step 3: Rolling and slowing down", """
            <p>Each step, every ball moves by its speed, and loses a little of it:</p>
            <pre><code class="language-javascript">{{js:ball.vx *= F|}}}</code></pre>
            <p>With <code>FRICTION = 0.985</code>, the ball keeps 98.5% of its speed every step. It slows down smoothly, but it would never quite stop, so below 0.05 pixels a step we set it to 0.</p>
            <p>The cushions are the canvas edges. We set the direction away from the cushion, like the walls in Brick Breaker, and also move the ball back onto the table so it can't end up inside the cushion.</p>
        """),
        ("Step 4: Two balls hit each other", """
            <p>This is the most interesting part. Two balls touch when their centers are closer than two radii. First, push them apart so they don't overlap:</p>
            <pre><code class="language-javascript">{{js:const nx = d|const ny = dy / distance;}}

            {{js:const overla|b.y += ny * overlap;}}</code></pre>
            <p><code>nx, ny</code> is the direction from ball a to ball b, one pixel long, the same trick as in City Defense. Each ball moves back half the overlap along that line.</p>
            <p>Then the bounce. Think of a hit straight on: the white ball rolls into a ball that stands still. The white ball stops, and the other one rolls on with all of its speed. When two balls of the same weight hit, they <strong>swap</strong> the part of their speed that points along the line between them. The part across that line doesn't change. That is why a ball hit at an angle goes off along the line between the centers, and the white ball goes off to the side.</p>
            <pre><code class="language-javascript">const closing = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
            if (closing &lt;= 0) {
                return;
            }

            a.vx -= closing * nx;
            a.vy -= closing * ny;
            b.vx += closing * nx;
            b.vy += closing * ny;</code></pre>
            <p><code>closing</code> is how fast a moves towards b along the line between them. It is a dot product: multiply the across parts, multiply the up-down parts, and add them. If it is 0 or less, they are already moving apart, and nothing should happen. Otherwise a gives that much speed to b, along the line.</p>
            <p>Try it with the straight hit: a moves right at 5, b stands still, and the line between them points right (<code>nx = 1, ny = 0</code>). <code>closing</code> is 5. a loses 5 and stops; b gets 5. Just like on a real table.</p>
        """),
        ("Step 5: Not too fast", """
            <p>If a ball moves further in one step than a ball is wide, it can jump right over another ball without ever touching it. The first version could shoot the white ball at 100 pixels a step, and it went through the whole rack. Now full power is <code>MAX_SPEED = 14</code>, and the balls move in two half steps, checking for hits after each:</p>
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
            <p>Every pair of balls is checked once: <code>j</code> starts at <code>i + 1</code>, so ball 3 is checked against 4, 5, 6... but not against 0, 1 and 2, which were checked already.</p>
        """),
        ("Step 6: Aiming and power", """
            <p>When all the balls have stopped, you aim with the mouse: the white ball goes from its center towards the mouse. Step 9 draws a cue and a line that show it. Pressing the button starts <code>charging</code>, and each step adds to the power, full after 1.5 seconds. Letting go shoots:</p>
            <pre><code class="language-javascript">{{fn:shoot}}</code></pre>
            <p>The mouse button only starts charging when <code>allStopped()</code>. In the first version you could shoot again while the balls were still rolling, and push the white ball around the table like a remote control car.</p>
        """),
        ("Step 7: Pockets and rules", """
            <p>A ball whose center gets within 22 pixels of a pocket's center falls in:</p>
            <ul>
                <li><strong>The white ball</strong> is a foul, and costs a point. It comes back to its start when everything has stopped.</li>
                <li><strong>The 8</strong> ends the game. You win if you have a group and none of it is left on the table. Otherwise you lose.</li>
                <li><strong>Any other ball</strong>: if you don't have a group yet, this ball decides it. A ball from your group is a point.</li>
              </ul>
        """),
        ("Step 8: Drawing a striped ball", """
            <p>A stripe is a white ball with a band of color across the middle. <code>ctx.clip()</code> makes that easy: after it, everything drawn only shows inside the last shape:</p>
            <pre><code class="language-javascript">{{js:ctx.save();|ctx.restore();}}</code></pre>
            <p>Clip to a band across the middle of the ball, then draw the whole colored ball: only the band shows. <code>save()</code> and <code>restore()</code> put the canvas back as it was, without the clip, so the next things drawn aren't cut off.</p>
        """),
        ("Step 9: A casino table", """
            <p>Every ball is drawn in a few layers: a soft shadow a little down and to the right, the ball in its color, the number on a small white disc, as on real pool balls, and last, the light. A round ball under a lamp is bright where the light hits it and darker on the other side. One radial gradient over the ball does both:</p>
            <pre><code class="language-javascript">// Light on a round ball: white at the top left, fading out, and a
            // little darker at the bottom right.
            {{js:const shine |ctx.fill();}}</code></pre>
            <p>The felt is lighter in the middle, like under a lamp over the table, and darker near the cushions. The pockets are radial gradients too, black in the middle with a leather-brown edge, so they look deep.</p>
            <p>The aiming line follows the white ball until it would touch another ball. Then it draws a <strong>ghost ball</strong> there: an outline of where the white ball will be at the moment it hits. Finding that point is called <strong>ray casting</strong>: follow a line, and find the first thing it meets:</p>
            <pre><code class="language-javascript">{{fn:aim}}</code></pre>
            <ul>
                <li><code>nx, ny</code> is the direction of the shot, one pixel long. <code>along</code> is how far each ball is along that line, and <code>beside</code> is the square of how far it is from the line, by Pythagoras.</li>
                <li>The white ball touches a ball when their centers are two radii apart. If a ball is closer to the line than that, the white ball will hit it, at <code>touch</code>: back from <code>along</code> by the other side of that right triangle.</li>
                <li>The closest ball, or the cushion if that comes first, is where the line stops.</li>
              </ul>
            <p>A short line from the ball that will be hit shows where it will go: along the line from the ghost ball through its center, as in step 4. <code>ctx.setLineDash([4, 6])</code> makes the aiming line dotted: 4 pixels of line, 6 of gap.</p>
            <p>Behind the white ball lies the cue stick, pointing at it. The more power, the further it is pulled back, so you can see the power building up:</p>
            <pre><code class="language-javascript">{{fn:drawCue}}</code></pre>
            <p>The wood is one gradient along the stick, with two stops close together for the sharp line between the light front and the dark back. The ferrule and the blue chalk on the tip are two short thick lines.</p>
            <p>The potted balls go in the tray under the table. They are not drawn on the canvas, but made as small HTML elements:</p>
            <pre><code class="language-javascript">{{fn:showPotted}}</code></pre>
            <p><code>style.setProperty("--color", ...)</code> gives each one a <strong>CSS custom property</strong> with its color, and the CSS uses it with <code>var(--color)</code>. Gradients do the rest: a white disc for the number, a shine, and for a stripe a band across the middle:</p>
            <pre><code class="language-css">{{css:.chip}}

            {{css:.chip.stripe}}</code></pre>
        """),
        ("Step 10: Sounds", """
            <p>Pool has its own sounds: the tap of the cue, the click of two balls, a soft thump off a cushion, and the clunk of a ball dropping into a pocket. They use the <code>tone</code> function from <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. A hard hit should sound louder than a soft one, so the click is as loud as the balls' <code>closing</code> speed from step 4:</p>
            <pre><code class="language-javascript">// The click of two balls: louder for a harder hit.
            {{js:tone(2200, 1|}}</code></pre>
            <p>A foul gives a low buzz, and a win a fanfare. The sound starts at the first click or key press, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Shoot straight into a ball at rest. The white ball should almost stop, and the other roll on, the way the short aim line showed.",
        "Break at full power. No ball should go through another, or leave the table.",
        "Try to shoot while balls are moving. Nothing should happen, and the cue should only show when everything has stopped.",
        "Pot the white ball. It should come back when everything stops, and cost a point.",
        "Pot the 8 early, and then play a whole game to the end. The potted balls should line up in the tray.",
    ],
    "test_more": """
            <p>A test with an autopilot, which shot at the nearest ball of its group, won a whole game in 85 shots: every shot had its tap, the balls clicked 221 times, and each of the 10 balls that went in had its clunk.</p>
        """,
    "try": [
        "Make it a game for two players, who take turns and switch when a shot pots nothing.",
        "Make the aiming line show where the white ball will hit the first ball.",
        "Let the cushions take away a little speed, by multiplying the speed by 0.9 when a ball bounces.",
    ],
}
