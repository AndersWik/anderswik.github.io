"""The tutorial for volleyball. Build it with: python3 _scripts/make-tutorial.py volleyball"""

SPEC = {
    "slug": "volleyball", "number": "07", "title": "Volleyball",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "gravity", "jumping", "bounce", "circle", "reflection", "two players", "computer player", "gradients", "shadows", "strokeText", "quadraticCurveTo", "Web Audio"],
    "intro": [
        "There are two players, one on each side of the net. Each player is a half circle that can move and jump. Bounce the ball over the net with your head. If the ball lands on your side, the other player receives the point and serves. The first player with five points wins. Play against the computer, or against a friend on the same keyboard.",
        "It looks like a cartoon browser game from approximately the year 2000. It has a beach with sun, shiny players with eyes that follow the ball, and thick letters with an outline.",
        "The game loop, screens and keys are the same as in <a href=\"/tutorials/web/paddle/\">Paddle</a>. The new parts are:",
        "<ul><li>Gravity, which pulls the players and the ball down.</li><li>Jumps.</li><li>A ball that bounces off a round head in the correct direction.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>volleyball.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in a shiny blue window, as in the web games from approximately the year 2000. It has a title bar at the top and the keys at the bottom. This is the HTML and the CSS:</p>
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
            <p>The shine on the title bar is one gradient with two stops near each other, at 50% and 51%. This gives a light top half and a darker bottom half, with a sharp line between them. That look of glass was very usual in the early 2000s.</p>
        """),
        ("Step 2: Gravity and jumping", """
            <p>Gravity is a number that the code adds to the downward speed at each step, as for the shells in <a href="/tutorials/web/artillery/">Artillery</a>:</p>
            <pre><code class="language-javascript">{{fn:movePlayer}}</code></pre>
            <ul>
                <li>A jump sets the upward speed to -8. At each step, gravity adds 0.3. For this reason, the player goes up more and more slowly, stops, and comes down faster and faster.</li>
                <li>You can jump only from the ground, <code>player.y === GROUND</code>.</li>
                <li>When the player lands, the code puts it exactly on the ground, and it stops.</li>
                <li><code>minX</code> and <code>maxX</code> keep each player on its own half. The code sets them one time for each player, so the same function moves the two players.</li>
              </ul>
            <p>With one player, you can use the arrows or A, D and W. With two players, the left player uses A, D and W, and the right player uses the arrows. The first version gave A and D to the right player, which are the keys on the left of the keyboard.</p>
        """),
        ("Step 3: Bounce off a head", """
            <p>A player is a half circle. When the ball touches it, the ball must go in the direction away from the center of the circle. If you hit it with the middle of your head, it goes straight up. If you hit it with the side, it goes to the side. This is the same method as for the balls in <a href="/tutorials/web/pool/">Pool</a>:</p>
            <pre><code class="language-javascript">{{js:const nx = d|ball.y = player.y + ny * (PLAYER_RADIUS + BALL_RADIUS);}}

            {{js:const along |ball.dy += ny * 2;}}</code></pre>
            <ul>
                <li><code>nx, ny</code> is the direction from the center of the head to the ball, one pixel long.</li>
                <li>First, the code moves the ball to immediately outside the head. For this reason, it cannot stay in the head.</li>
                <li><code>along</code> is the speed of the ball along that direction. It is negative when the ball moves into the head. When the code subtracts it two times, that part of the speed changes direction. The ball <strong>reflects</strong>, as light off a mirror.</li>
                <li>Then the code adds a little more. It adds half of the upward or downward speed of the player. For this reason, a jump into the ball hits it harder. It also adds a small push straight out from the head. For this reason, also a ball that stays on a head bounces away.</li>
              </ul>
            <p>At the end, the code limits the speed to <code>MAX_BALL_SPEED</code>. It makes the two parts of the speed smaller by the same quantity.</p>
        """),
        ("Step 4: The net", """
            <p>This code bounces the ball off the net:</p>
            <pre><code class="language-javascript">if (ball.y &lt; NET.top) {
                ball.dy = -Math.abs(ball.dy);
            } else if (ball.x &lt; NET.x) {
                ball.x = netLeft;
                ball.dx = -Math.abs(ball.dx);
            } else {
                ball.x = netRight;
                ball.dx = Math.abs(ball.dx);
            }</code></pre>
            <p>If the ball touches the net, it landed on top of it and bounces up, or it hit one of its sides and bounces back. The first version changed the two directions for all touches. For this reason, a ball that hit the side of the net went back up into the air.</p>
        """),
        ("Step 5: Points and serves", """
            <p>This code gives the points:</p>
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
            <p>When the ball lands on the left side, it is a point for the right player, and the opposite. The player who won the point serves. The ball stays above the head of that player for <code>SERVE_TIME</code> steps, and then falls onto it. The first version served with two <code>setTimeout</code> timers, which continued during the pause and sometimes served two times.</p>
            <p>A point also throws up some sand, makes a thud, blows the whistle, and shows a message such as "You score!" (steps 7 and 8). The last point plays a fanfare.</p>
        """),
        ("Step 6: The computer player", """
            <p>This code moves the computer player:</p>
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
            <p>When the ball is on its side, the computer stands 15 pixels to the right of it. Then the ball hits the left part of its head and bounces left, over the net. When the ball is on your side, the computer goes back to the middle of its half. It jumps when the ball falls and is near above it.</p>
            <p>It uses the same <code>movePlayer</code> as you, so it must obey the same rules. The first version had its own copy of the code for the movement. The computer jumped all the time, also when the ball was far away.</p>
        """),
        ("Step 7: A sunny beach", """
            <p>The code draws all the items with simple shapes. With <strong>gradients</strong> and <strong>shadows</strong>, they look round, with light from the sun. The sky is one gradient from top to bottom:</p>
            <pre><code class="language-javascript">// The sky goes from deep blue at the top to a warm peach at the sea.
            {{js:const sky = |ctx.fillRect(0, 0, WIDTH, HORIZON);}}</code></pre>
            <p>The sun is a radial gradient that fades out into the sky. Clouds are some white circles. The palm trees are a curved trunk from <code>quadraticCurveTo</code>, and five long ellipses that move a little with a sine of the time.</p>
            <p>The players and the ball have shadows on the sand. A shadow is a flat ellipse on the ground, below the item. The higher the item jumps, the smaller and lighter its shadow. For this reason, you can see that the item is in the air:</p>
            <pre><code class="language-javascript">{{fn:drawShadow}}</code></pre>
            <p>A player is a half circle with a radial gradient. It is white where the sun shines on it, then its own color, and dark at the bottom. One large eye points to the net, and its pupil looks at the ball. <code>Math.atan2</code> gives the direction from the eye to the ball. The pupil moves 4.5 pixels in that direction, so it always stays in the eye:</p>
            <pre><code class="language-javascript">{{fn:drawPlayer}}</code></pre>
            <p>The ball turns in the direction of its movement. At each step, it turns a little more, by its speed to the side. The code draws the panel lines turned by that angle:</p>
            <pre><code class="language-javascript">{{js:ball.angle +|}}</code></pre>
            <p>Games of that time wrote their text in thick, slanted letters with a thick outline and a drop shadow. The canvas can do all three. <code>strokeText</code> draws the outline of the letters. The shadow is the same text in transparent black, a little down and to the right:</p>
            <pre><code class="language-javascript">{{fn:drawText}}

            {{fn:drawTitle}}</code></pre>
            <p>The title has a gradient, not a color. <code>fillStyle</code> can be the two. The scoreboards and the selected menu item are shiny panels, the same as the title bar. They have a gradient, an outline, and a lighter shine over the top half:</p>
            <pre><code class="language-javascript">{{fn:drawPanel}}</code></pre>
            <p>After a point, "You score!" shows. It grows fast, becomes a little too large, and then goes back, which looks like a bounce. For the first 12 steps, its size follows part of a sine wave. Then it fades out:</p>
            <pre><code class="language-javascript">{{fn:drawPop}}</code></pre>
        """),
        ("Step 8: Sounds", """
            <p>A header is a "boing", which is a sine tone that slides up, from 260 to 620 hertz, with the <code>tone</code> function from <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. The net is a short low "thunk", and a ball in the sand is a soft thud of filtered noise. A point has the whistle of the referee, and the winner has a fanfare:</p>
            <pre><code class="language-javascript">{{fn:whistle}}

            {{fn:fanfare}}</code></pre>
            <p>As in the arcade games, the sound starts at the first key push, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Hit the ball with the middle and with the sides of your head. Make sure that each header makes a boing.",
        "Jump into the ball. Make sure that it flies higher, and that your shadow becomes smaller while you jump.",
        "Hit the ball into the side of the net, and onto its top.",
        "Look at the eyes. Make sure that they follow the ball.",
        "Play a full game against the computer, and a game with two players.",
    ],
    "test_more": """
            <p>A test played a full game with an autopilot against the computer. It counted 70 boings, one thud and one whistle for each of the 5 points, and one fanfare at the end.</p>
        """,
    "try": [
        "Permit a maximum of three touches on each side before the ball must go over.",
        "Give the players a second eye that also looks at the ball.",
        "Make the computer smarter. Calculate where the ball will land, and go there.",
    ],
}
