"""The tutorial for volleyball. Build it with: python3 _scripts/make-tutorial.py volleyball"""

SPEC = {
    "slug": "volleyball", "number": "07", "title": "Volleyball",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "gravity", "jumping", "bounce", "circle", "reflection", "two players", "computer player", "gradients", "shadows", "strokeText", "quadraticCurveTo", "Web Audio"],
    "intro": [
        "Two players, one on each side of the net. Each player is a half circle that can move and jump. Bounce the ball over the net with your head. If the ball lands on your side, the other player gets the point and serves. First to five wins. Play against the computer or a friend on the same keyboard. It looks like a cartoon browser game from around the year 2000: a sunny beach, shiny players with eyes that follow the ball, and chunky outlined letters.",
        "The game loop, screens and keys are the same as in <a href=\"/tutorials/web/paddle/\">Paddle</a>. The new parts are gravity pulling the players and the ball down, jumping, and a ball bouncing off a round head in the right direction.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>volleyball.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas sits in a glossy blue window, with a title bar at the top and the keys at the bottom, like the web games of around the year 2000:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">/*
             * The game sits in a glossy window, like the web games of around the year
             * 2000: a blue title bar with a shine, and a bar at the bottom with the keys.
             */

            body {
                background: linear-gradient(180deg, #dce9f7 0%, #b9d0ea 100%);
                color: #16233d;
                text-align: center;
                font-family: "Trebuchet MS", Verdana, sans-serif;
                padding-block: 24px;
            }

            .window {
                width: 808px;
                max-width: calc(100% - 32px);
                margin: 0 auto;
                padding: 0 4px 4px;
                box-sizing: border-box;
                background: #1f5fae;
                border: 2px solid #16233d;
                border-radius: 12px;
                box-shadow: 0 10px 24px rgba(22, 35, 61, 0.35);
                overflow: hidden;
            }

            /* The title bar: a blue gradient, with a light shine over its top half. */
            .title-bar {
                position: relative;
                display: flex;
                align-items: center;
                gap: 8px;
                margin: 0 -4px 4px;
                padding: 6px 12px;
                background: linear-gradient(180deg, #6cb8ff 0%, #2a7de1 50%, #1f63c2 51%, #2f7ae0 100%);
            }

            .title-bar h1 {
                margin: 0;
                font-size: 18px;
                font-weight: bold;
                font-style: italic;
                color: white;
                text-shadow: 1px 1px 0 #16233d, -1px -1px 0 #16233d, 1px -1px 0 #16233d, -1px 1px 0 #16233d, 2px 3px 2px rgba(0, 0, 0, 0.4);
            }

            /* A little volleyball as the window's icon. */
            .title-icon {
                width: 16px;
                height: 16px;
                border: 2px solid #16233d;
                border-radius: 50%;
                background: radial-gradient(circle at 35% 35%, white, #ffd95a);
            }

            canvas {
                display: block;
                width: 100%;
                height: auto;
                border-radius: 4px;
                border: 1px solid #16233d;
                box-sizing: border-box;
            }

            .status-bar {
                margin: 4px 0 0;
                padding: 4px 8px;
                font-size: 12px;
                color: white;
                background: linear-gradient(180deg, #2a6fc4, #1a4f94);
                border-radius: 0 0 8px 8px;
            }</code></pre>
            <p>The shine on the title bar is one gradient with two stops close together, at 50% and 51%: a light top half and a darker bottom half, with a sharp line between. That glassy look was everywhere in the early 2000s.</p>
        """),
        ("Step 2: Gravity and jumping", """
            <p>Gravity is a number added to the falling speed every step, like the shells in <a href="/tutorials/web/artillery/">Artillery</a>:</p>
            <pre><code class="language-javascript">{{fn:movePlayer}}</code></pre>
            <ul>
                <li>A jump sets the up speed to -8. Every step gravity adds 0.3, so the player goes up slower and slower, stops, and comes down faster and faster.</li>
                <li>You can only jump from the ground: <code>player.y === GROUND</code>.</li>
                <li>When the player lands, it is put exactly on the ground and stops falling.</li>
                <li><code>minX</code> and <code>maxX</code> keep each player on their own half. They are set once for each player, so the same function moves both.</li>
              </ul>
            <p>With one player you can use the arrows or A, D and W. With two, the left player uses A, D and W, and the right player the arrows. The first version gave the right player A and D, the keys on the left of the keyboard.</p>
        """),
        ("Step 3: Bouncing off a head", """
            <p>A player is a half circle. When the ball touches it, the ball should go off in the direction away from the center of the circle. Hit it with the middle of your head and it goes straight up. Hit it with the side and it goes off to the side. This is the same idea as the balls in <a href="/tutorials/web/pool/">Pool</a>:</p>
            <pre><code class="language-javascript">{{js:const nx = d|ball.y = player.y + ny * (PLAYER_RADIUS + BALL_RADIUS);}}

            {{js:const along |ball.dy += ny * 2;}}</code></pre>
            <ul>
                <li><code>nx, ny</code> is the direction from the center of the head to the ball, one pixel long.</li>
                <li>First the ball is moved to just outside the head, so it can't get stuck inside.</li>
                <li><code>along</code> is how fast the ball moves along that direction. It is negative when the ball moves into the head. Taking it away twice turns that part of the speed around: the ball <strong>reflects</strong>, like light off a mirror.</li>
                <li>Then a little extra: half the player's own up or down speed, so jumping into the ball hits it harder, and a small push straight out from the head, so even a ball resting on a head gets bounced away.</li>
              </ul>
            <p>Last, the speed is limited to <code>MAX_BALL_SPEED</code>, by shrinking both parts of the speed by the same amount.</p>
        """),
        ("Step 4: The net", """
            <pre><code class="language-javascript">if (ball.y &lt; NET.top) {
                ball.dy = -Math.abs(ball.dy);
            } else if (ball.x &lt; NET.x) {
                ball.x = netLeft;
                ball.dx = -Math.abs(ball.dx);
            } else {
                ball.x = netRight;
                ball.dx = Math.abs(ball.dx);
            }</code></pre>
            <p>If the ball touches the net, it either landed on top of it, and bounces up, or hit one of its sides, and bounces back that way. The first version turned both directions around for any touch, so a ball that hit the side of the net shot back up into the air.</p>
        """),
        ("Step 5: Points and serving", """
            <pre><code class="language-javascript">if (ball.y &gt; GROUND - BALL_RADIUS) {
                const winner = ball.x &lt; NET.x ? right : left;
                winner.score++;
                sandPuff(ball.x);
                thud();
                whistle();
                pop = { text: playerName(winner) + " scores!", color: winner.color, time: 70 };
                if (winner.score === WIN_SCORE) {
                    screen = "gameOver";
                    fanfare();
                } else {
                    serve(winner);
                }
            }</code></pre>
            <p>The ball landing on the left side is a point for the right player, and the other way round. The player who won the point serves: the ball hangs still over their head for <code>SERVE_TIME</code> steps, then drops onto it. The first version served with two <code>setTimeout</code>s, which kept running during the pause and could serve twice.</p>
            <p>A point also throws up a puff of sand, makes a thud and blows the whistle, and pops up a message like "You score!" (steps 7 and 8). The last point plays a fanfare.</p>
        """),
        ("Step 6: The computer player", """
            <pre><code class="language-javascript">function moveComputer(player) {
                let target = 600;
                if (ball.x &gt; NET.x) {
                    target = ball.x + 15;
                }
                const goLeft = player.x &gt; target + 3;
                const goRight = player.x &lt; target - 3;
                const above = Math.abs(ball.x - player.x) &lt; 50 &amp;&amp; ball.y &lt; player.y - 50 &amp;&amp; ball.y &gt; player.y - 160;
                movePlayer(player, goLeft, goRight, above &amp;&amp; ball.dy &gt; 0);
            }</code></pre>
            <p>When the ball is on its side, the computer stands 15 pixels to the right of it. Then the ball hits the left part of its head and bounces left, over the net. When the ball is on your side, it goes back to the middle of its half. It jumps when the ball is falling and not far above it. It uses the same <code>movePlayer</code> as you, so it has to follow the same rules. The first version had its own copy of the moving code, and the computer jumped all the time, whether the ball was near or not.</p>
        """),
        ("Step 7: A sunny beach", """
            <p>Everything is still drawn with simple shapes, but with <strong>gradients</strong> and <strong>shadows</strong> they look round and lit by the sun. The sky is one gradient from top to bottom:</p>
            <pre><code class="language-javascript">// The sky goes from deep blue at the top to a warm peach at the sea.
            {{js:const sky = |ctx.fillRect(0, 0, WIDTH, HORIZON);}}</code></pre>
            <p>The sun is a radial gradient that fades out into the sky, clouds are a few white circles, and the palm trees are a curved trunk, made with <code>quadraticCurveTo</code>, and five long ellipses that sway a little with a sine of the time.</p>
            <p>The players and the ball have shadows on the sand. A shadow is a flat ellipse on the ground, under the thing. The higher it jumps, the smaller and lighter its shadow, which is how you see that something is in the air:</p>
            <pre><code class="language-javascript">{{fn:drawShadow}}</code></pre>
            <p>A player is a half circle with a radial gradient: white where the sun shines on it, its own color, and dark at the bottom. One big eye faces the net, and its pupil looks at the ball. <code>Math.atan2</code> gives the direction from the eye to the ball, and the pupil moves 4.5 pixels that way, so it always stays inside the eye:</p>
            <pre><code class="language-javascript">{{fn:drawPlayer}}</code></pre>
            <p>The ball spins the way it flies: every step it turns a little more, by how fast it goes sideways. The panel lines are drawn turned by that angle:</p>
            <pre><code class="language-javascript">{{js:ball.angle +|}}</code></pre>
            <p>Games of that time wrote their text in chunky, slanted letters with a thick outline and a drop shadow. The canvas can do all three: <code>strokeText</code> draws the outline of the letters, and the shadow is the same text in see-through black, a little down and to the right:</p>
            <pre><code class="language-javascript">{{fn:drawText}}

            {{fn:drawTitle}}</code></pre>
            <p>The title is filled with a gradient instead of a color: <code>fillStyle</code> can be either. The scoreboards and the chosen menu item are glossy panels, the same idea as the title bar: a gradient, an outline, and a lighter shine over the top half:</p>
            <pre><code class="language-javascript">{{fn:drawPanel}}</code></pre>
            <p>After a point, "You score!" pops up. It grows quickly, a little too big, and settles, which looks like a bounce: for the first 12 steps its size follows part of a sine wave. Then it fades out:</p>
            <pre><code class="language-javascript">{{fn:drawPop}}</code></pre>
        """),
        ("Step 8: Sounds", """
            <p>A header is a "boing": a sine tone that slides up, from 260 to 620 hertz, with the <code>tone</code> function from <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. The net is a short low "thunk", and a ball in the sand a soft thud of filtered noise. A point gets the referee's whistle, and the winner a fanfare:</p>
            <pre><code class="language-javascript">{{fn:whistle}}

            {{fn:fanfare}}</code></pre>
            <p>As in the arcade games, the sound starts at the first key press, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Head the ball with the middle and with the sides of your head. Each header should boing.",
        "Jump into the ball. It should fly higher, and your shadow should shrink as you jump.",
        "Hit the ball into the side of the net, and onto its top.",
        "Watch the eyes: they should follow the ball.",
        "Play a whole game against the computer, and one with two players.",
    ],
    "test_more": """
            <p>A test that played a whole game with an autopilot against the computer heard 70 boings, and for each of the 5 points one thud and one whistle, and the fanfare once at the end.</p>
        """,
    "try": [
        "Allow at most three touches on each side before the ball must go over.",
        "Draw eyes on the players that look at the ball.",
        "Make the computer smarter: work out where the ball will land, and go there.",
    ],
}
