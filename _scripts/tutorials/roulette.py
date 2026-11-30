"""The tutorial for roulette. Build it with: python3 _scripts/make-tutorial.py roulette"""

SPEC = {
    "slug": "roulette", "number": "03", "title": "Roulette",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "canvas", "arc", "radial gradient", "rotate", "translate", "animation", "easing", "requestAnimationFrame", "bets", "functions in objects", "css grid", "\"::after\"", "pseudo-element"],
    "intro": [
        "Choose a bet on the table, then spin the wheel. Every bet costs 10 coins. A single number pays 35 times the bet. A dozen (1 to 12, 13 to 24 or 25 to 36) pays twice the bet. Red, black, even, odd, 1 to 18 and 19 to 36 pay the same as the bet. On 0 and 00, only a bet on that number wins.",
        "The new parts are drawing a wheel with turned text on a canvas, an animation that slows down smoothly to land exactly where we want, with the ball dropping into the right pocket, and bets that carry their own rule as a function.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>roulette.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The wheel is a canvas, and the betting board is two boxes the code fills with buttons. Both lie on green felt, like the cards in <a href="/tutorials/web/blackjack/">Blackjack</a>:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The felt, the gold Spin button and the rules look the same as in Blackjack and Video Poker; it is all in the complete page below. Two parts are new. The numbers are three in a row, but 0 and 00 should share the top row. Three columns can't be split in two, so the grid has <strong>six</strong> columns: every number spans two of them, and 0 and 00, which are green, span three each:</p>
            <pre><code class="language-css">{{css:#numbers}}

            {{css:#numbers button}}

            {{css:#numbers button.green}}</code></pre>
            <p>The bet you choose gets a chip on it. The chip is not an element in the HTML: <code>::after</code> makes an extra box at the end of the button, a <strong>pseudo-element</strong>, only while the button has the class <code>selected</code>. Its text comes from <code>content</code>. <code>position: absolute</code> puts it at the right end of the button, which is <code>position: relative</code>, and a short animation drops it in from above:</p>
            <pre><code class="language-css">{{css:.board button.selected::after}}

            {{css:@keyframes drop-chip}}</code></pre>
            <p><code>flex-wrap: wrap</code> on <code>.layout</code> puts the board beside the wheel on a wide screen, and under it on a phone.</p>
        """),
        ("Step 2: The wheel as data", """
            <pre><code class="language-javascript">{{js:const WHEEL |=const SLICE = Math.PI * 2 / WHEEL.length;}}</code></pre>
            <p>These are the 38 numbers in the order they sit on an American wheel. They are text, not numbers, because <code>"0"</code> and <code>"00"</code> are different, but as numbers both would be 0. <code>SLICE</code> is the angle of one slice: a whole circle (2π) shared by 38.</p>
            <pre><code class="language-javascript">{{fn:colorOf}}</code></pre>
        """),
        ("Step 3: Bets with their own rule", """
            <p>Every bet is an object with a label, what it pays, and a function that tells if it wins:</p>
            <pre><code class="language-javascript">const OUTSIDE_BETS = [
                { label: "1st 12", pays: 2, test: function (n) { return n &gt;= 1 &amp;&amp; n &lt;= 12; } },
                { label: "2nd 12", pays: 2, test: function (n) { return n &gt;= 13 &amp;&amp; n &lt;= 24; } },
                ...
                { label: "Even", pays: 1, test: function (n) { return n &gt; 0 &amp;&amp; n % 2 === 0; } },
                { label: "Odd", pays: 1, test: function (n) { return n % 2 === 1; } },
                { label: "Red", pays: 1, test: function (n) { return RED.includes(n); } },
                { label: "Black", pays: 1, test: function (n) { return n &gt; 0 &amp;&amp; !RED.includes(n); } }
            ];</code></pre>
            <p>A function can be stored in an object like any other value, and called later: <code>bet.test(17)</code>. The tests get the result as a number, where 0 and 00 are both 0. Then every test says no to them: 0 is not "1 to 12", not odd, not red, and <code>n &gt; 0</code> keeps it out of even and black.</p>
            <p>The first version had one long <code>switch</code> that worked out every kind of bet in one place. It had two bugs: even and odd were the wrong way round, so a winning bet said "you lose", and a dozen bet on 0 showed the word "false". With a small rule on each bet, each one is easy to read and test on its own.</p>
            <p>The single numbers get a rule too, when their buttons are made:</p>
            <pre><code class="language-javascript">{{js:numbers.forE|});}}</code></pre>
            <p>Each little function remembers its own <code>number</code>, the same way each Four in a Row cell remembered its column. <code>addBetButton</code> makes the button, and clicking it makes that bet the chosen one, with a chip on it. It also gives the button back, and we keep the number buttons in <code>numberButtons</code>, to light up the winning number later.</p>
        """),
        ("Step 4: Drawing the wheel", """
            <p>A real wheel is a set of rings: a wooden bowl, a track where the ball runs, a ring of numbers, a ring of pockets below them, and a cone in the middle. Each ring is a distance from the center, as a part of <code>RADIUS</code>:</p>
            <pre><code class="language-javascript">// The rings of the wheel, as parts of RADIUS, from the outside in.
            {{js:const TRACK |=const COLORS = { red: "#b3202a", black: "#1d1d1d", green: "#1e7a3c" };}}</code></pre>
            <p>A number and its pocket are one piece of a ring: out along the outer edge with <code>arc</code>, then back along the inner edge with a second <code>arc</code> the other way round (<code>true</code> at the end), and <code>closePath()</code> joins the ends:</p>
            <pre><code class="language-javascript">{{fn:ringSlice}}</code></pre>
            <p>Then every slice gets its color and its number:</p>
            <pre><code class="language-javascript">{{js:WHEEL.forEac|});}}</code></pre>
            <p>The number should stand on the rim, with its foot to the center, so we turn the canvas itself. <code>translate</code> moves the starting point (0, 0) to the center of the wheel, and <code>rotate</code> turns everything drawn after it. Turned to the middle of the slice plus a quarter turn (π/2), "up" points out along the slice, so we write the number straight up from the center, at <code>-RADIUS * ...</code> on the y axis. <code>save()</code> and <code>restore()</code> undo the move and turn afterwards, like the clip in <a href="/tutorials/web/pool/">Pool</a>.</p>
            <p>The rest of <code>drawWheel</code> draws on top: a dark ring over the pockets so they look deeper, gold walls between them, gold rings, a wooden cone made with a <code>createRadialGradient</code>, light at the top left and dark at the edge, and a gold cross on the cone. The ball is a white gradient with a shadow, like the marble in <a href="/tutorials/web/marble-maze/">Marble Maze</a>.</p>
            <p>The whole wheel, the cross too, is drawn at <code>wheelAngle</code>. Changing that one number turns the wheel.</p>
        """),
        ("Step 5: Spinning to a chosen number", """
            <p>We pick the result first, at random, and then turn the wheel so that number ends under the pointer at the top:</p>
            <pre><code class="language-javascript">{{js:const index |target += Math.PI * 2 * 5;}}</code></pre>
            <p>On a canvas, the angle 0 points right and angles go clockwise, so the top is -π/2. The middle of slice <code>index</code> is at <code>wheelAngle + (index + 0.5) * SLICE</code>. For that to be -π/2, <code>wheelAngle</code> must be <code>-π/2 - (index + 0.5) * SLICE</code>. Adding whole turns (2π) doesn't change where it ends, so we add them until the target is ahead of where the wheel is now, and then five more so it spins properly.</p>
        """),
        ("Step 6: Slowing down", """
            <pre><code class="language-javascript">function easeOut(t) {
                return 1 - Math.pow(1 - t, 3);
            }

            function animate(now) {
                if (startTime === null) {
                    startTime = now;
                }
                const t = Math.min(1, (now - startTime) / SPIN_TIME);
                wheelAngle = startAngle + (target - startAngle) * easeOut(t);
                // The ball runs the other way, and ends at the top too. In the
                // last 30 percent of the spin, it drops from the track into the pocket.
                ballAngle = -Math.PI / 2 - Math.PI * 2 * 8 * (1 - easeOut(t));
                const drop = Math.min(1, (1 - t) / 0.3);
                ballDistance = POCKET + (TRACK - POCKET) * drop;
                drawWheel();
                if (t &lt; 1) {
                    requestAnimationFrame(animate);
                } else {
                    finish(result);
                }
            }</code></pre>
            <p><code>t</code> goes from 0 to 1 over the four seconds. If the wheel turned <code>t</code> of the way each moment, it would turn at one speed and then stop dead. <code>easeOut(t)</code> also goes from 0 to 1, but fast at the start and slower and slower at the end, like a real wheel. (At <code>t = 0.5</code> it is already 0.875.) Functions like this are called <strong>easing</strong> functions.</p>
            <p>The ball goes the other way, eight turns, and ends at the top too, right in the winning slice. For most of the spin it runs on the outer track. In the last 30 percent, <code>drop</code> goes from 1 to 0, and the ball rolls in from the track (<code>TRACK</code>) to its pocket (<code>POCKET</code>), while the wheel slows down under it.</p>
            <p><code>Math.min(1, ...)</code> makes sure the last frame is exactly at the end. The first version could go a little past it.</p>
        """),
        ("Step 7: Paying out", """
            <pre><code class="language-javascript">if (bet.wins(result)) {
                coins += BET * (bet.pays + 1);
                text += "You win " + BET * bet.pays + " coins!";
            } else {
                text += "You lose.";
            }</code></pre>
            <p>Then the winning number lights up on the board, with a gold glow that pulses three times:</p>
            <pre><code class="language-javascript">{{js:numberButtons[r|}}</code></pre>
            <p>The bet was taken when you pressed Spin. A win gives it back, plus what the bet pays: on red, 10 back plus 10. While the wheel spins, <code>spinning</code> is true, and Spin and the table are locked. The first version started a spin the moment you clicked a bet, and a second click started a second spin on top of the first.</p>
        """),
    ],
    "test": [
        "Spin without a bet. It should ask you to choose one.",
        "Bet on red and spin until both a red and a black number come up. Check the coins each time.",
        "Bet on even, and check what happens when an even number comes up.",
        "Try to change your bet while the wheel is spinning.",
        "Check that the ball lands in the pocket under the pointer, and that this number is the one in the message and lights up on the board.",
        "Choose a bet, then another. The chip should move to the new one.",
        "Make the window narrow. The board should move under the wheel.",
    ],
    "try": [
        "Let the player choose how much to bet: 1, 5, 10 or 25 coins.",
        "Allow several bets on one spin, and show the coins on each bet on the table.",
        "Show the last ten numbers that came up, in their colors.",
    ],
}
