"""The tutorial for pop-and-bump. Build it with: python3 _scripts/make-tutorial.py pop-and-bump"""

SPEC = {
    "slug": "pop-and-bump", "number": "10", "title": "Pop and Bump",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "dice", "computer player", "ai", "circle", "sin", "cos", "angles", "position absolute", "percent", "css animation", "animationend", "reflow", "container query units"],
    "keep_finished": True,
    "intro": [
        "Our own game in the same family as <a href=\"/tutorials/web/ludo/\">Ludo</a>. Each player races four pieces once around a ring of 28 holes and into four home holes in the middle. Instead of rolling a die, you pop a bubble in the middle of the board. You need a 6 to come out, a 6 gives you another pop, and landing on another player's piece bumps it back to its base. The new rule: every hole holds one piece, so you can never land on your own piece. The first player with all four pieces home wins.",
        "Start from your Ludo page. Taking turns, rolling, moving, bumping and the computer players are almost the same. This tutorial is about what is new: a round board placed with <code>Math.cos</code> and <code>Math.sin</code>, holes that are elements instead of grid squares, and a bubble that pops with a CSS animation.",
    ],
    "steps": [
        ("Step 1: The page", """
            <pre><code class="language-html">&lt;h1&gt;Pop and Bump&lt;/h1&gt;
            &lt;div id="board"&gt;
              &lt;button type="button" id="roll" aria-label="Pop the bubble to roll the die"&gt;&lt;/button&gt;
            &lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;p id="message"&gt;&lt;/p&gt;
            &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;</code></pre>
            <p>Add the same drop-down list as in Ludo under the New game button. The die and the Roll button are now one thing: the bubble, a <code>&lt;button&gt;</code> in the middle of the board. Being a button, it can be reached with Tab and pressed with Enter or Space. <code>aria-label</code> tells screen readers what it is for, since all it shows is a die.</p>
        """),
        ("Step 2: Placing things in percent", """
            <p>Ludo's board was a grid, and every square had a row and a column. A ring of holes doesn't fit in a grid. Instead, every hole gets its own place on the board, as <code>[x, y]</code> in percent from the top left corner:</p>
            <pre><code class="language-css">#board {
                position: relative;
                width: 450px;
                max-width: 100%;
                aspect-ratio: 1;
                margin: 0 auto;
                background-color: #23364a;
                border-radius: 8%;
                container-type: inline-size;
            }

            .hole {
                position: absolute;
                width: 6.4%;
                aspect-ratio: 1;
                transform: translate(-50%, -50%);
                display: flex;
                align-items: center;
                justify-content: center;
                border-radius: 50%;
                background-color: #10202f;
                box-shadow: inset 0 2px 3px rgba(0, 0, 0, 0.6);
            }</code></pre>
            <p><code>position: relative</code> on the board makes <code>left</code> and <code>top</code> on the holes count from the board's corner. In percent, the board can be any size: on a phone everything simply gets smaller. <code>left</code> and <code>top</code> place a hole's top left corner, and <code>translate(-50%, -50%)</code> moves it back half its own size, so the point we give is the middle of the hole.</p>
            <pre><code class="language-javascript">function addHole([x, y], classes) {
                const hole = document.createElement("div");
                hole.className = "hole " + classes;
                hole.style.left = x + "%";
                hole.style.top = y + "%";
                hole.addEventListener("click", function () {
                    clickHole(hole);
                });
                boardElement.appendChild(hole);
                return hole;
            }</code></pre>
        """),
        ("Step 3: A circle with cos and sin", """
            <p>To find a point on a circle, you need the angle and the distance from the middle. <code>Math.cos</code> gives how far to go sideways, and <code>Math.sin</code> how far to go down, for a circle of size 1:</p>
            <pre><code class="language-javascript">function pointAt(angle, radius) {
                const radians = angle * Math.PI / 180;
                return [50 + radius * Math.cos(radians), 50 + radius * Math.sin(radians)];
            }</code></pre>
            <p>JavaScript wants the angle in radians, where a whole turn is <code>2 * Math.PI</code> instead of 360 degrees. Angle 0 points to the right. On a screen, y grows downwards, so a bigger angle goes clockwise: 90 is straight down and 225 is towards the top left corner. The middle of the board is <code>[50, 50]</code>.</p>
            <p>Now the ring is 28 holes, each a 28th of a turn further on:</p>
            <pre><code class="language-javascript">const RED_ANGLE = 225;                // red's corner, the top left
            const RING = 38;                      // how far the ring is from the middle
            const HOME_HOLES = [31, 24.5, 18, 11.5];   // and the four home holes

            for (let i = 0; i &lt; TRACK; i++) {
                const angle = RED_ANGLE + (i + 0.5) * 360 / TRACK;
                const start = i % QUARTER === 0 ? "start " + COLORS[i / QUARTER] : "";
                trackHoles.push(addHole(pointAt(angle, RING), start));
            }</code></pre>
            <p>Each color's home holes go in a straight line from its corner towards the middle: the same angle, but closer and closer. The <code>+ 0.5</code> moves the ring half a step, so the home holes come out right between two holes of the ring, instead of on top of one. Every 7th hole is a start hole, and gets a colored ring.</p>
            <p>The bases use <code>turn</code> from Ludo. With <code>[x, y]</code> in percent, a quarter turn clockwise is <code>[100 - y, x]</code>:</p>
            <pre><code class="language-javascript">COLORS.forEach(function (color, quarter) {
                homeHoles[color] = HOME_HOLES.map(function (radius) {
                    return addHole(pointAt(RED_ANGLE + 90 * quarter, radius), "home-hole " + color);
                });
                baseHoles[color] = RED_BASE.map(function (point) {
                    return addHole(turn(point, quarter), "base " + color);
                });
            });</code></pre>
            <p>The line through the ring is just CSS: a circle with a border, 12% in from every side, which is a radius of 38%.</p>
            <pre><code class="language-css">#board::before {
                content: "";
                position: absolute;
                inset: 12%;
                border: 2px solid #3e5873;
                border-radius: 50%;
            }</code></pre>
        """),
        ("Step 4: Holes instead of squares", """
            <p>In Ludo, <code>squareOf</code> gave a <code>[row, col]</code>. Here the holes are kept in lists when they are made, so we can give back the hole itself:</p>
            <pre><code class="language-javascript">function holeAt(color, index, steps) {
                if (steps === BASE) {
                    return baseHoles[color][index];
                }
                if (steps &lt;= LAST_ON_TRACK) {
                    return trackHoles[trackIndex(color, steps)];
                }
                return homeHoles[color][steps - LAST_ON_TRACK - 1];
            }</code></pre>
            <p>Showing a piece is <code>holeOf(who, index).appendChild(piece)</code>. And when you click a hole, we look for a piece in that very hole. Two elements are the same if <code>===</code> says so:</p>
            <pre><code class="language-javascript">const index = movablePieces(color, dice).find(function (i) {
                return holeOf(color, i) === hole;
            });</code></pre>
        """),
        ("Step 5: A shorter track", """
            <pre><code class="language-javascript">const TRACK = 28;             // holes in the ring
            const QUARTER = TRACK / 4;    // holes from one start hole to the next
            const LAST_ON_TRACK = 27;     // a piece goes 27 steps around the ring,
            const LAST = 31;              // then into its home holes: steps 28 to 31</code></pre>
            <p>A piece is still just the number of steps it has gone. Steps 0 to 27 are in the ring, and 28 to 31 are the four home holes. <code>trackIndex</code> is the same as in Ludo, with <code>QUARTER</code> holes between two start holes. A piece is home as soon as it is in any home hole:</p>
            <pre><code class="language-javascript">function isHome(steps) {
                return steps &gt; LAST_ON_TRACK;
            }</code></pre>
            <p>So you win with <code>pieces[color].every(isHome)</code>. You can pass a function by its name to <code>every</code>, no need to write a new one.</p>
        """),
        ("Step 6: One piece per hole", """
            <pre><code class="language-javascript">function stepsAfter(color, index, number) {
                const steps = pieces[color][index];
                return steps === BASE ? 0 : steps + number;
            }

            function canMove(color, index, number) {
                const steps = pieces[color][index];
                if (steps === BASE &amp;&amp; number !== 6) {
                    return false;
                }
                const to = stepsAfter(color, index, number);
                if (to &gt; LAST) {
                    return false;                    // past the last home hole
                }
                // Every hole holds one piece: you can't land on your own.
                return !pieces[color].includes(to);
            }</code></pre>
            <p>Two of your pieces are in the same hole exactly when they have gone the same number of steps. So "is one of my pieces already there?" is <code>pieces[color].includes(to)</code>. This also stops a piece from coming out while your start hole is taken, and fills the four home holes one piece each. The other players' pieces are still bumped, as in Ludo.</p>
            <p>The new rule makes the end of the game a little puzzle: the first piece home should go all the way to the last hole, or it is in the way of the others.</p>
        """),
        ("Step 7: The bubble pops", """
            <p>The bubble is a round button with a shiny <code>radial-gradient</code> and a colored ring for the player whose turn it is. While it waits to be popped, it slowly grows and shrinks:</p>
            <pre><code class="language-css">#roll:not(:disabled) {
                animation: breathe 1s ease-in-out infinite alternate;
            }

            @keyframes breathe {
                to { transform: scale(1.08); }
            }

            #roll.pop {
                animation: pop 0.4s ease-out;
            }

            @keyframes pop {
                0% { transform: scale(1); }
                30% { transform: scale(0.8, 1.2); }
                60% { transform: scale(1.2, 0.85); }
                100% { transform: scale(1); }
            }</code></pre>
            <p><code>scale(0.8, 1.2)</code> makes it narrow and tall, and <code>scale(1.2, 0.85)</code> wide and flat, so it squashes like a bubble. The bubble is placed with <code>left: 42%; top: 42%; width: 16%</code> rather than with <code>translate</code>, because the animation's <code>transform</code> would replace the translate and the bubble would jump.</p>
            <p>A pop is adding the class <code>pop</code>. But an animation only starts when the class is added. If it is already there from the last pop, nothing happens:</p>
            <pre><code class="language-javascript">function pop(number) {
                bubble.textContent = DIE_FACES[number - 1];
                bubble.classList.remove("pop");
                void bubble.offsetWidth;   // let the browser see the class is gone...
                bubble.classList.add("pop");   // ...so the animation starts again
            }</code></pre>
            <p>Reading <code>offsetWidth</code> makes the browser work out the page right now, without the class. Then adding it again is a change it notices. <code>void</code> just says we don't need the number. When the pop is over, we take the class away, so the bubble can breathe again:</p>
            <pre><code class="language-javascript">bubble.addEventListener("animationend", function (event) {
                if (event.animationName === "pop") {
                    bubble.classList.remove("pop");
                }
            });</code></pre>
            <p>The die inside the bubble should grow with the board. <code>container-type: inline-size</code> on the board makes it a container, and then <code>font-size: 11cqw</code> on the bubble means 11% of the board's width.</p>
        """),
        ("Step 8: The rest is Ludo", """
            <p><code>roll</code>, <code>move</code>, <code>startTurn</code>, <code>nextPlayer</code>, <code>MODES</code>, <code>update</code> and the easy computer are the same as in Ludo. <code>roll</code> calls <code>pop(number)</code> instead of setting the die, and the messages say "bump" and "pop".</p>
            <p>The hard computer gives points the same way, with one change. A piece in a home hole may still move further in, but that can wait:</p>
            <pre><code class="language-javascript">if (isHome(from)) {
                return 1;                         // moving up inside home can wait
            }</code></pre>
            <p>Without this, moving 29 to 31 inside home would get more points than most moves on the ring, since further along is better. On a short track the dice decide more, so the hard computer wins less often than in Ludo. If red moves a random piece against three hard computers, red wins about 1 game in 7, instead of 1 in 4.</p>
        """),
    ],
    "test": [
        "Pop until you get a 6. A piece comes out, and you pop again.",
        "With a piece on your start hole, roll a 6: that piece can move, but no new one can come out.",
        "Get a piece home to the first home hole, then try to move another piece there.",
        "Bump a computer's piece, and get bumped.",
        "Make the window narrow, and see the board, the holes and the die get smaller together.",
        "Use Tab and Enter to pop the bubble.",
    ],
    "try": [
        "Change <code>TRACK</code> to 40. <code>QUARTER</code> follows by itself. Does the ring still fit, or do the holes need to be smaller?",
        "Add shortcut holes: landing on one moves you to the next shortcut hole across the ring.",
        "Let pieces in home only move into the holes in front of them, not jump over their own pieces.",
        "Animate a piece moving hole by hole, with a <code>setTimeout</code> for each step.",
    ],
    "app": "Pop and Bump needs no keyboard, so it works well on a phone.",
}
