"""The tutorial for roulette. Build it with: python3 _scripts/make-tutorial.py roulette"""

SPEC = {
    "slug": "roulette", "number": "03", "title": "Roulette",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "canvas", "arc", "radial gradient", "rotate", "translate", "animation", "easing", "requestAnimationFrame", "bets", "functions in objects", "css grid", "\"::after\"", "pseudo-element"],
    "intro": [
        "Select a bet on the table, and then spin the wheel. Each bet costs 10 coins. A single number pays 35 times the bet. A dozen (1 to 12, 13 to 24 or 25 to 36) pays two times the bet. Red, black, even, odd, 1 to 18 and 19 to 36 pay the same as the bet. On 0 and 00, only a bet on that number wins.",
        "The new parts are:",
        "<ul><li>A wheel with turned text on a canvas.</li><li>An animation that becomes slower smoothly, and stops at the correct number. The ball falls into the correct pocket.</li><li>Bets that hold their own rule as a function.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>roulette.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The wheel is a canvas. The board for the bets is two boxes, which the code fills with buttons. The two are on green felt, as the cards in <a href="/tutorials/web/blackjack/">Blackjack</a> are. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The felt, the gold Spin button and the rules look the same as in Blackjack and Video Poker. All the CSS is in the complete page below. Two parts are new.</p>
            <p>The numbers are three in a row, but 0 and 00 must share the top row. You cannot divide three columns into two. For this reason, the grid has <strong>six</strong> columns. Each number spans two columns. 0 and 00, which are green, span three columns each:</p>
            <pre><code class="language-css">{{css:#numbers}}

            {{css:#numbers button}}

            {{css:#numbers button.green}}</code></pre>
            <p>The bet that you select has a chip on it. The chip is not an element in the HTML. <code>::after</code> makes one more box at the end of the button, which is a <strong>pseudo-element</strong>. It does this only while the button has the class <code>selected</code>.</p>
            <p>Its text comes from <code>content</code>. <code>position: absolute</code> puts it at the right end of the button, which is <code>position: relative</code>. A short animation moves it down from above:</p>
            <pre><code class="language-css">{{css:.board button.selected::after}}

            {{css:@keyframes drop-chip}}</code></pre>
            <p><code>flex-wrap: wrap</code> on <code>.layout</code> puts the board next to the wheel on a wide screen, and below it on a phone.</p>
        """),
        ("Step 2: The wheel as data", """
            <pre><code class="language-javascript">{{js:const WHEEL |=const SLICE = Math.PI * 2 / WHEEL.length;}}</code></pre>
            <p>These are the 38 numbers in their sequence on an American wheel. They are text, not numbers, because <code>"0"</code> and <code>"00"</code> are different. As numbers, the two are 0. <code>SLICE</code> is the angle of one slice, which is a full circle (2π) divided by 38. This function gives the color of a number:</p>
            <pre><code class="language-javascript">{{fn:colorOf}}</code></pre>
        """),
        ("Step 3: Bets with their own rule", """
            <p>Each bet is an object with a label, the payment, and a function that shows if it wins:</p>
            <pre><code class="language-javascript">const OUTSIDE_BETS = [
                { label: "1st 12", pays: 2, test: function (n) { return n &gt;= 1 &amp;&amp; n &lt;= 12; } },
                { label: "2nd 12", pays: 2, test: function (n) { return n &gt;= 13 &amp;&amp; n &lt;= 24; } },
                ...
                { label: "Even", pays: 1, test: function (n) { return n &gt; 0 &amp;&amp; n % 2 === 0; } },
                { label: "Odd", pays: 1, test: function (n) { return n % 2 === 1; } },
                { label: "Red", pays: 1, test: function (n) { return RED.includes(n); } },
                { label: "Black", pays: 1, test: function (n) { return n &gt; 0 &amp;&amp; !RED.includes(n); } }
            ];</code></pre>
            <p>An object can hold a function, as it holds all other values. The code can use the function later, for example <code>bet.test(17)</code>. The tests receive the result as a number, and 0 and 00 are both 0. All the tests refuse 0. 0 is not "1 to 12", not odd and not red. <code>n &gt; 0</code> keeps it out of even and black.</p>
            <p>The first version had one long <code>switch</code> that calculated all the types of bet at one location. It had two bugs. Even and odd were in the opposite sequence, so a bet that won showed "you lose". A dozen bet on 0 showed the word "false". With a small rule on each bet, each bet is easy to read and to test separately.</p>
            <p>The single numbers also receive a rule, when the code makes their buttons:</p>
            <pre><code class="language-javascript">{{js:numbers.forE|});}}</code></pre>
            <p>Each small function keeps its own <code>number</code>, in the same way as each cell in Four in a Row kept its column. <code>addBetButton</code> makes the button. When you click it, that bet becomes the selected bet, with a chip on it. The function also gives back the button. The code keeps the number buttons in <code>numberButtons</code>, to light the number that wins later.</p>
        """),
        ("Step 4: Drawing the wheel", """
            <p>A real wheel is a set of rings. It has a wooden bowl and a track for the ball. It has a ring of numbers, a ring of pockets below them, and a cone in the middle. Each ring is a distance from the center, as a part of <code>RADIUS</code>:</p>
            <pre><code class="language-javascript">// The rings of the wheel, as parts of RADIUS, from the outside in.
            {{js:const TRACK |=const COLORS = { red: "#b3202a", black: "#1d1d1d", green: "#1e7a3c" };}}</code></pre>
            <p>A number and its pocket are one piece of a ring. The path goes along the outer edge with <code>arc</code>. Then it goes back along the inner edge with a second <code>arc</code> in the opposite direction (<code>true</code> at the end). <code>closePath()</code> joins the ends:</p>
            <pre><code class="language-javascript">{{fn:ringSlice}}</code></pre>
            <p>Then each slice receives its color and its number:</p>
            <pre><code class="language-javascript">{{js:WHEEL.forEac|});}}</code></pre>
            <p>The number must stand on the rim, with its bottom toward the center. For this reason, the code turns the canvas. <code>translate</code> moves the start point (0, 0) to the center of the wheel. <code>rotate</code> turns all the drawings after it.</p>
            <p>The code turns to the middle of the slice plus a quarter turn (π/2). Then "up" points out along the slice. For this reason, the code writes the number directly up from the center, at <code>-RADIUS * ...</code> on the y axis. After this, <code>save()</code> and <code>restore()</code> cancel the move and the turn, as the clip in <a href="/tutorials/web/pool/">Pool</a> does.</p>
            <p>The other part of <code>drawWheel</code> draws on top. It draws a dark ring over the pockets, so they look deeper, and gold walls between them. It draws gold rings, and a wooden cone with a <code>createRadialGradient</code>, which is light at the top left and dark at the edge. It also draws a gold cross on the cone. The ball is a white gradient with a shadow, as the marble in <a href="/tutorials/web/marble-maze/">Marble Maze</a>.</p>
            <p>The code draws all the wheel, also the cross, at <code>wheelAngle</code>. When this one number changes, the wheel turns.</p>
        """),
        ("Step 5: Spin to a selected number", """
            <p>First, the code selects the result at random. Then it turns the wheel, so that the number stops below the pointer at the top:</p>
            <pre><code class="language-javascript">{{js:const index |target += Math.PI * 2 * 5;}}</code></pre>
            <p>On a canvas, the angle 0 points right, and angles go clockwise. For this reason, the top is -π/2. The middle of slice <code>index</code> is at <code>wheelAngle + (index + 0.5) * SLICE</code>. To make that -π/2, <code>wheelAngle</code> must be <code>-π/2 - (index + 0.5) * SLICE</code>.</p>
            <p>Full turns (2π) do not change the end position. For this reason, the code adds full turns until the target is ahead of the current position of the wheel. Then it adds five more turns, so that the wheel spins correctly.</p>
        """),
        ("Step 6: Slow down", """
            <p>This function draws each frame of the spin:</p>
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
            <p><code>t</code> goes from 0 to 1 during the four seconds. If the wheel turns the part <code>t</code> of the distance at each moment, it turns at one speed and then stops suddenly. <code>easeOut(t)</code> also goes from 0 to 1. But it is fast at the start, and becomes slower at the end, as a real wheel does. At <code>t = 0.5</code>, it is 0.875. The name of such functions is <strong>easing</strong> functions.</p>
            <p>The ball goes in the opposite direction, eight turns. It also stops at the top, in the slice that wins. For most of the spin, it moves on the outer track. In the last 30 percent, <code>drop</code> goes from 1 to 0. The ball moves in from the track (<code>TRACK</code>) to its pocket (<code>POCKET</code>), while the wheel below it becomes slower.</p>
            <p><code>Math.min(1, ...)</code> makes sure that the last frame is exactly at the end. In the first version, it can go a little past the end.</p>
        """),
        ("Step 7: Pay", """
            <p>This code pays the bet:</p>
            <pre><code class="language-javascript">if (bet.wins(result)) {
                coins += BET * (bet.pays + 1);
                text += "You win " + BET * bet.pays + " coins!";
            } else {
                text += "You lose.";
            }</code></pre>
            <p>Then the number that won lights on the board, with a gold glow that pulses three times:</p>
            <pre><code class="language-javascript">{{js:numberButtons[r|}}</code></pre>
            <p>The game took the bet when you pushed Spin. A win gives back the bet and the payment. On red, you receive 10 back and 10 more. While the wheel spins, <code>spinning</code> is true, and the code locks Spin and the table. The first version started a spin immediately when you clicked a bet. A second click started a second spin on top of the first spin.</p>
        """),
    ],
    "test": [
        "Push Spin without a bet. Make sure that the game asks you to select a bet.",
        "Bet on red, and spin until a red number and a black number occur. Examine the coins each time.",
        "Bet on even. Make sure that the result is correct when an even number occurs.",
        "While the wheel turns, change your bet. Make sure that the game does not accept the change.",
        "Make sure that the ball stops in the pocket below the pointer. Make sure that the message shows this number, and that it lights on the board.",
        "Select a bet, and then a different bet. Make sure that the chip moves to the new bet.",
        "Make the window narrow. Make sure that the board moves below the wheel.",
    ],
    "try": [
        "Make it possible to select the bet, 1, 5, 10 or 25 coins.",
        "Permit many bets on one spin, and show the coins on each bet on the table.",
        "Show the last ten numbers that occurred, in their colors.",
    ],
}
