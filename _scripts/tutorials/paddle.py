"""The tutorial for paddle. Build it with: python3 _scripts/make-tutorial.py paddle"""

SPEC = {
    "slug": "paddle", "number": "01", "title": "Paddle",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "game loop", "two players", "keyboard", "held keys", "computer player", "angles", "bounce", "pixel font", "shadowBlur", "Web Audio", "OscillatorNode", "square wave", "\"::after\""],
    "intro": [
        "Hit the ball back with your paddle. If the ball goes past the other player, you receive a point. The first player with five points wins. You can play against the computer, or against a friend on the same keyboard.",
        "Paddle is <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a> turned on its side, with a second paddle and no bricks. It uses the same game loop, screens, held keys and bounce. The new parts are two players on one keyboard, a computer player that can miss, and a ball that becomes faster.",
        "It also looks and sounds like the arcade game from 1972. It has scores of blocks, a square ball, a soft TV glow, and a blip at each hit.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>paddle.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. All the game is one canvas, in a frame like an old TV screen, with the keys below it. This is the HTML and the CSS:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:body}}

            /* The screen: a dark, rounded frame round the canvas, like an old TV. */
            {{css:.screen}}

            {{css:canvas}}

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets clicks through to the canvas. */
            {{css:.screen::after}}

            {{css:.keys}}</code></pre>
            <p>The pale lines across the screen are a <code>::after</code> box on top of the canvas. It has a <code>repeating-linear-gradient</code> that is transparent for 2 pixels and a little dark for 1, again and again. It also has a <code>radial-gradient</code> that makes the corners darker. With <code>pointer-events: none</code>, clicks go through it to the canvas.</p>
        """),
        ("Step 2: Paddles and ball", """
            <pre><code class="language-javascript">{{js:const left =|=const ball = { x: 0, y: 0, dx: 0, dy: 0 };}}</code></pre>
            <p>Each paddle is an object with its position and the score of its player. Then the same code can move, draw and examine the two paddles, <code>ballTouches(left)</code> and <code>ballTouches(right)</code>.</p>
        """),
        ("Step 3: Serve", """
            <p>This function serves the ball:</p>
            <pre><code class="language-javascript">{{fn:serve}}</code></pre>
            <p>The ball starts in the middle, and goes left (<code>direction</code> -1) or right (1). <code>Math.random() - 0.5</code> is between -0.5 and 0.5. Times π/3 (60°), it gives an angle between -30° and 30°. The cosine gives the part across, and the sine gives the part up or down, as in <a href="/tutorials/web/artillery/">Artillery</a>.</p>
            <p>For one second (<code>SERVE_TIME</code> = 60 steps), the ball waits. For this reason, the players can prepare. While <code>serveTimer</code> is more than 0, <code>update</code> counts it down and moves only the paddles.</p>
        """),
        ("Step 4: Two players, one keyboard", """
            <p>The code keeps the held keys in <code>keys</code>, as in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. A list of keys moves a paddle up, and a list of keys moves it down:</p>
            <pre><code class="language-javascript">{{fn:movePlayer}}</code></pre>
            <pre><code class="language-javascript">if (twoPlayers) {
                movePlayer(left, ["w", "W"], ["s", "S"]);
                movePlayer(right, ["ArrowUp"], ["ArrowDown"]);
            } else {
                movePlayer(left, ["w", "W", "ArrowUp"], ["s", "S", "ArrowDown"]);
                moveComputer(right);
            }</code></pre>
            <p>With two players, the left player uses W and S on the left of the keyboard. The right player uses the arrow keys on the right. The first version gave A and Z to the right paddle, so the hands of the two players crossed. <code>"W"</code> is also there, for when Caps Lock is on. When you play alone, you can use the two sets of keys.</p>
            <p>The <code>keyup</code> listener sets <code>keys[event.key] = false</code> on each screen. The first version did that only during the game. If you released a key during the pause, the key stayed held when the game continued.</p>
        """),
        ("Step 5: A computer that can miss", """
            <pre><code class="language-javascript">{{fn:moveComputer}}</code></pre>
            <p>The computer moves its paddle toward the ball. But it does this only when the ball comes toward it, and is past the first third of the table. At other times, it goes back to the middle. Because of the <code>10</code>, it stands still when it is sufficiently near. Without it, the paddle moves up and down by one step all the time.</p>
            <p>The important number is <code>COMPUTER_SPEED = 4</code>. In the first version, the computer moved 5 pixels each step, and the ball only 3. It always arrived at the ball in time, and it never missed. For this reason, you can never win. Now the computer is slower than the fast ball. For this reason, a fast ball at a steep angle can go past.</p>
        """),
        ("Step 6: Hitting the ball", """
            <p>The test for a ball that touches a paddle is the same as in Brick Breaker. Find the point of the rectangle nearest to the center of the ball. The point of the hit sets the new direction, as with the paddle of Brick Breaker, but to the side:</p>
            <pre><code class="language-javascript">{{fn:bounceOff}}</code></pre>
            <ul>
                <li><code>hit</code> is 0 at the top of the paddle and 1 at the bottom. The middle sends the ball directly across, and the ends send it at 50°. For this reason, you can aim, and beat the computer.</li>
                <li><code>50 * Math.PI / 180</code> changes 50 degrees into radians, which <code>Math.sin</code> and <code>Math.cos</code> use.</li>
                <li>Each hit makes the ball a little faster, up to <code>MAX_SPEED</code>. A long rally becomes more and more difficult, until a player misses. In the first version, the ball always had the same speed. It hit the paddle at the same angle as it came in. For this reason, nothing ever changed.</li>
              </ul>
            <p>This code bounces the ball off the paddles:</p>
            <pre><code class="language-javascript">if (ball.dx &lt; 0 &amp;&amp; ball.x &gt; left.x &amp;&amp; ballTouches(left)) {
                bounceOff(left, 1);
            } else if (ball.dx &gt; 0 &amp;&amp; ball.x &lt; right.x + PADDLE_WIDTH &amp;&amp; ballTouches(right)) {
                bounceOff(right, -1);
            }</code></pre>
            <p>Only a ball that moves toward the paddle, and is in front of it, bounces. The first version bounced any ball near the edge of the canvas that was level with the paddle, also a ball behind it.</p>
        """),
        ("Step 7: Points", """
            <p>This code gives the points:</p>
            <pre><code class="language-javascript">if (ball.x &lt; -BALL_RADIUS) {
                right.score++;
                beep(POINT_SOUND);
                serve(-1);
            } else if (ball.x &gt; WIDTH + BALL_RADIUS) {
                left.score++;
                beep(POINT_SOUND);
                serve(1);
            }</code></pre>
            <p>A ball that goes off the canvas on the left is a point for the right player, and the opposite. Each point has a long blip (step 9). The next serve goes toward the player who lost the point. At <code>WIN_SCORE</code>, the game ends. <code>winnerText()</code> shows "You win!" or "The computer wins" with one player. With two players, it shows "Left player wins!" or "Right player wins!".</p>
        """),
        ("Step 8: The classic look", """
            <p>The first arcade tennis game, from 1972, had no letters. Its scores were blocks. The code does the same with a very small <strong>pixel font</strong>. Each letter is some rows of 1s and 0s, where 1 is a block:</p>
            <pre><code class="language-javascript">"0": ["111", "101", "101", "101", "111"],
            "2": ["111", "001", "111", "100", "111"],
            ...
            "P": ["1110", "1001", "1110", "1000", "1000"],</code></pre>
            <p>Look at the 2. It goes across the top, down the right, across the middle, down the left, and across the bottom. <code>drawBlocks</code> goes through each letter, one row and one block at a time. It draws a square for each 1:</p>
            <pre><code class="language-javascript">{{fn:drawBlocks}}</code></pre>
            <p><code>width</code> adds the letters and the gaps between them. For this reason, the code can put the text in the center on <code>x</code>. The scores use blocks of 10 pixels, and PADDLE on the menu uses blocks of 14.</p>
            <p>The ball is also a square, as in the arcade game from 1972. But it bounces as a circle with radius <code>BALL_RADIUS</code>. At this speed, no person can see the difference.</p>
            <p>An old TV screen glows a little round all bright parts. The canvas can do that with a shadow that has no offset, only blur:</p>
            <pre><code class="language-javascript">{{js:ctx.shadowCo|ctx.shadowBlur = 8;}}</code></pre>
            <p>All the drawings after this have a soft white light round them, until the code sets <code>shadowBlur</code> back to 0. Only white parts glow. On gray text, the glow only looks unclear. The other text is in capitals, in a plain typewriter font, <code>'Courier New', monospace</code>. All computers have this font, and it is the most similar to an arcade screen.</p>
        """),
        ("Step 9: Blips", """
            <p>That arcade game made three sounds. They were a blip when the ball hits a paddle, a lower blip off a wall, and a long blip for a point. The Web Audio API can make the same sounds with an <strong>oscillator</strong>, which is a tone generator, as in the <a href="/tutorials/web/egg-clock/">Egg clock</a>. A <code>"square"</code> wave sounds like old game machines:</p>
            <pre><code class="language-javascript">{{js:const PADDLE_SO|=const POINT_SOUND = [490, 250];}}

            {{fn:beep}}</code></pre>
            <p>Each sound is a pitch in hertz and a length in milliseconds. <code>bounceOff</code>, the wall bounce and each point use <code>beep</code>.</p>
            <p>A page can make sound only after the player does something. For this reason, the code makes the <code>AudioContext</code> at the first key push, in the <code>keydown</code> listener. <strong>M</strong> turns the sound off and on:</p>
            <pre><code class="language-javascript">// Browsers only allow sound after the player has pressed something.
            if (audio === null &amp;&amp; window.AudioContext) {
                audio = new AudioContext();
            }
            if (key === "m" || key === "M") {
                sound = !sound;
            }</code></pre>
            <p>The wall bounce changed a little for the sound. Before, it set the direction away from the wall at each step when the ball was near the wall. Now it turns the ball, and blips, only when the ball moves into the wall. For this reason, there is exactly one blip for each bounce:</p>
            <pre><code class="language-javascript">if (ball.y &lt; BALL_RADIUS &amp;&amp; ball.dy &lt; 0) {
                ball.dy = -ball.dy;
                beep(WALL_SOUND);
            } else if (ball.y &gt; HEIGHT - BALL_RADIUS &amp;&amp; ball.dy &gt; 0) {
                ball.dy = -ball.dy;
                beep(WALL_SOUND);
            }</code></pre>
        """),
    ],
    "test": [
        "Hit the ball with the middle and with the ends of your paddle. Make sure that it goes straight, and out at an angle.",
        "Continue a rally. Make sure that the ball becomes faster.",
        "Hit steep, fast balls at the computer. Make sure that it sometimes misses.",
        "Play with two players, W/S on the left and the arrows on the right.",
        "Hold a key, push P, release the key, and push P again. Make sure that the paddle does not move automatically.",
        "Listen. There must be a blip at each paddle hit, and a lower blip at each wall. There must be a long blip at each point. Push M, and make sure that there is no sound.",
    ],
    "test_more": """
            <p>A test played a full game automatically, with a bad autopilot on the left paddle. It counted 66 paddle blips, 63 wall blips and 5 point blips, one for each point of the 5 to 0.</p>
        """,
    "try": [
        "Add easy, normal and hard computers, with different speeds.",
        "Make the ball leave a short trail behind it.",
        "Make the paddles shorter when the rally becomes longer.",
    ],
}
