"""The tutorial for paddle. Build it with: python3 _scripts/make-tutorial.py paddle"""

SPEC = {
    "slug": "paddle", "number": "01", "title": "Paddle",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "game loop", "two players", "keyboard", "held keys", "computer player", "angles", "bounce", "pixel font", "shadowBlur", "Web Audio", "OscillatorNode", "square wave", "\"::after\""],
    "intro": [
        "Hit the ball back with your paddle. If it gets past the other player, you get a point. First to five wins. You can play against the computer, or against a friend on the same keyboard.",
        "Paddle is <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a> turned on its side, with a second paddle instead of the bricks. It uses the same game loop, screens, held keys and bounce. The new parts are two players on one keyboard, a computer player that can miss, and a ball that gets faster. And it looks and sounds like the arcade game from 1972: scores made of blocks, a square ball, a soft TV glow, and a blip at every hit.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>paddle.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The whole game is one canvas, in a frame like an old TV screen, with the keys under it:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:body}}

            /* The screen: a dark, rounded frame round the canvas, like an old TV. */
            {{css:.screen}}

            {{css:canvas}}

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets clicks through to the canvas. */
            {{css:.screen::after}}

            {{css:.keys}}</code></pre>
            <p>The faint lines across the screen are a <code>::after</code> box laid over the canvas: a <code>repeating-linear-gradient</code> that is see-through for 2 pixels and a little dark for 1, again and again, plus a <code>radial-gradient</code> that darkens the corners. <code>pointer-events: none</code> lets clicks go through it to the canvas.</p>
        """),
        ("Step 2: Paddles and ball", """
            <pre><code class="language-javascript">{{js:const left =|=const ball = { x: 0, y: 0, dx: 0, dy: 0 };}}</code></pre>
            <p>Each paddle is an object with where it is and its player's score. Then the same code can move, draw and check both paddles: <code>ballTouches(left)</code> and <code>ballTouches(right)</code>.</p>
        """),
        ("Step 3: Serving", """
            <pre><code class="language-javascript">{{fn:serve}}</code></pre>
            <p>The ball starts in the middle and goes left (<code>direction</code> -1) or right (1). <code>Math.random() - 0.5</code> is between -0.5 and 0.5, and times π/3 (60°) gives an angle between -30° and 30°. cos gives the part across and sin the part up or down, like in <a href="/tutorials/web/artillery/">Artillery</a>.</p>
            <p>For one second (<code>SERVE_TIME</code> = 60 steps) the ball waits, so the players can get ready. While <code>serveTimer</code> is above 0, <code>update</code> counts it down and moves only the paddles.</p>
        """),
        ("Step 4: Two players, one keyboard", """
            <p>Held keys are kept in <code>keys</code>, like in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. A paddle is moved by a list of keys up and a list of keys down:</p>
            <pre><code class="language-javascript">{{fn:movePlayer}}</code></pre>
            <pre><code class="language-javascript">if (twoPlayers) {
                movePlayer(left, ["w", "W"], ["s", "S"]);
                movePlayer(right, ["ArrowUp"], ["ArrowDown"]);
            } else {
                movePlayer(left, ["w", "W", "ArrowUp"], ["s", "S", "ArrowDown"]);
                moveComputer(right);
            }</code></pre>
            <p>With two players, the left player uses W and S on the left of the keyboard, and the right player the arrow keys on the right. The first version gave the right paddle A and Z, so the two players had their hands crossed over each other. <code>"W"</code> is there too, for when Caps Lock is on. Alone, you can use either.</p>
            <p>The <code>keyup</code> listener sets <code>keys[event.key] = false</code> on every screen. The first version only did that while playing. Let go of a key during the pause, and it was still held when the game went on.</p>
        """),
        ("Step 5: A computer that can miss", """
            <pre><code class="language-javascript">{{fn:moveComputer}}</code></pre>
            <p>The computer moves its paddle towards the ball, but only when the ball is coming its way and has crossed the first third of the table. The rest of the time it goes back to the middle. The <code>10</code> lets it stand still when it is close enough, instead of shaking up and down by one step all the time.</p>
            <p>The important number is <code>COMPUTER_SPEED = 4</code>. In the first version the computer moved 5 pixels a step, and the ball only 3. It could always get to the ball in time, and it never missed, so you could never win. Now the computer is slower than the ball gets, so a fast ball that comes at a steep angle gets past.</p>
        """),
        ("Step 6: Hitting the ball", """
            <p>A ball touches a paddle with the same test as in Brick Breaker: find the point of the rectangle nearest the ball's center. Where it hits decides the new direction, like Brick Breaker's paddle, but sideways:</p>
            <pre><code class="language-javascript">{{fn:bounceOff}}</code></pre>
            <ul>
                <li><code>hit</code> is 0 at the top of the paddle and 1 at the bottom. The middle sends the ball straight across, the ends at 50°. This is how you aim, and how you beat the computer.</li>
                <li><code>50 * Math.PI / 180</code> turns 50 degrees into radians, which is what <code>Math.sin</code> and <code>Math.cos</code> use.</li>
                <li>Every hit makes the ball a little faster, up to <code>MAX_SPEED</code>. A long rally gets harder and harder, until somebody misses. In the first version the ball always had the same speed, and it hit the paddle at the same angle it came in, so nothing ever changed.</li>
              </ul>
            <pre><code class="language-javascript">if (ball.dx &lt; 0 &amp;&amp; ball.x &gt; left.x &amp;&amp; ballTouches(left)) {
                bounceOff(left, 1);
            } else if (ball.dx &gt; 0 &amp;&amp; ball.x &lt; right.x + PADDLE_WIDTH &amp;&amp; ballTouches(right)) {
                bounceOff(right, -1);
            }</code></pre>
            <p>Only a ball moving towards the paddle, and still in front of it, bounces. The first version bounced any ball near the edge of the canvas that was level with the paddle, even one already behind it.</p>
        """),
        ("Step 7: Points", """
            <pre><code class="language-javascript">if (ball.x &lt; -BALL_RADIUS) {
                right.score++;
                beep(POINT_SOUND);
                serve(-1);
            } else if (ball.x &gt; WIDTH + BALL_RADIUS) {
                left.score++;
                beep(POINT_SOUND);
                serve(1);
            }</code></pre>
            <p>A ball that leaves the canvas on the left is a point for the right player, and the other way round. Each point gets a long blip (step 9). The next serve goes towards the player who lost the point. At <code>WIN_SCORE</code> the game is over, and <code>winnerText()</code> says "You win!" or "The computer wins" with one player, and "Left player wins!" or "Right player wins!" with two.</p>
        """),
        ("Step 8: The classic look", """
            <p>The first arcade tennis game, from 1972, had no letters at all: its scores were made of blocks. We can do the same with a tiny <strong>pixel font</strong>: every letter is a few rows of 1s and 0s, where 1 is a block:</p>
            <pre><code class="language-javascript">"0": ["111", "101", "101", "101", "111"],
            "2": ["111", "001", "111", "100", "111"],
            ...
            "P": ["1110", "1001", "1110", "1000", "1000"],</code></pre>
            <p>Look at the 2: across the top, down the right, across the middle, down the left, across the bottom. <code>drawBlocks</code> goes through each letter, row by row and block by block, and draws a square for every 1:</p>
            <pre><code class="language-javascript">{{fn:drawBlocks}}</code></pre>
            <p><code>width</code> adds up the letters and the gaps between them, so the text can be centered on <code>x</code>. The scores use blocks of 10 pixels, and PADDLE on the menu blocks of 14.</p>
            <p>The ball is a square too, as in the arcade game from 1972. It still bounces as a circle with radius <code>BALL_RADIUS</code>, which is close enough: at this speed nobody can see the difference.</p>
            <p>An old TV screen glows a little round everything bright. The canvas can do that with a shadow that has no offset, only blur:</p>
            <pre><code class="language-javascript">{{js:ctx.shadowCo|ctx.shadowBlur = 8;}}</code></pre>
            <p>Everything drawn after this gets a soft white light round it, until <code>shadowBlur</code> is set back to 0. Only white things glow: on grey text the glow just looks blurry. The other text is in capitals, in a plain typewriter font, <code>'Courier New', monospace</code>, the closest thing to an arcade screen every computer has.</p>
        """),
        ("Step 9: Blips", """
            <p>That arcade game made three sounds: a blip when the ball hits a paddle, a lower one off a wall, and a long one for a point. The Web Audio API can make the same with an <strong>oscillator</strong>, a tone generator, as in the <a href="/tutorials/web/egg-clock/">Egg clock</a>. A <code>"square"</code> wave sounds like old game machines:</p>
            <pre><code class="language-javascript">{{js:const PADDLE_SO|=const POINT_SOUND = [490, 250];}}

            {{fn:beep}}</code></pre>
            <p>Each sound is a pitch in hertz and a length in milliseconds. <code>beep</code> is called from <code>bounceOff</code>, from the wall bounce, and when a point is scored.</p>
            <p>Browsers don't let a page make sound before the player has done something, so the <code>AudioContext</code> is made at the first key press, in the <code>keydown</code> listener. <strong>M</strong> turns the sound off and on:</p>
            <pre><code class="language-javascript">// Browsers only allow sound after the player has pressed something.
            if (audio === null &amp;&amp; window.AudioContext) {
                audio = new AudioContext();
            }
            if (key === "m" || key === "M") {
                sound = !sound;
            }</code></pre>
            <p>The wall bounce changed a little for the sound. Before, it set the direction away from the wall at every step the ball was near it. Now it only turns the ball, and blips, when the ball is going into the wall, so there is exactly one blip per bounce:</p>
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
        "Hit the ball with the middle and with the ends of your paddle. It should go straight, and out at an angle.",
        "Keep a rally going. The ball should get faster.",
        "Hit steep, fast balls at the computer. It should miss sometimes.",
        "Play with two players: W/S on the left, arrows on the right.",
        "Hold a key, press P, let go of the key, press P again. The paddle should not move by itself.",
        "Listen: a blip at every paddle hit, a lower one at every wall, a long one at every point. Press M, and it should be quiet.",
    ],
    "test_more": """
            <p>A test that played a whole game by itself, with a sloppy autopilot on the left paddle, counted 66 paddle blips, 63 wall blips and 5 point blips, one for each point of the 5 to 0.</p>
        """,
    "try": [
        "Add easy, normal and hard computers, with different speeds.",
        "Let the ball leave a short trail behind it.",
        "Make the paddles shorter as the rally gets longer.",
    ],
}
