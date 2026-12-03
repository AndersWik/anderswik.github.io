"""The tutorial for pop-and-bump. Build it with: python3 _scripts/make-tutorial.py pop-and-bump"""

SPEC = {
    "slug": "pop-and-bump", "number": "10", "title": "Pop and Bump",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "dice", "computer player", "ai", "circle", "sin", "cos", "angles", "position absolute", "percent", "css animation", "animationend", "reflow", "container query units"],
    "keep_finished": True,
    "intro": [
        "This is a game of this site, in the same family as <a href=\"/tutorials/web/ludo/\">Ludo</a>. Each player moves four pieces one time around a ring of 28 holes, and into four home holes in the middle. You do not roll a die. You pop a bubble in the middle of the board.",
        "You must have a 6 to come out, and a 6 gives you one more pop. When you land on a piece of a different player, it goes back to its base. The new rule is that each hole holds one piece. For this reason, you can never land on your own piece. The first player with all four pieces home wins.",
        "Start from your Ludo page. The turns, the rolls, the moves, the bumps and the computer players are almost the same. This tutorial is about the new parts:",
        "<ul><li>A round board, with positions from <code>Math.cos</code> and <code>Math.sin</code>.</li><li>Holes that are elements, not grid squares.</li><li>A bubble that pops with a CSS animation.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Pop and Bump&lt;/h1&gt;
            &lt;div id="board"&gt;
              &lt;button type="button" id="roll" aria-label="Pop the bubble to roll the die"&gt;&lt;/button&gt;
            &lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;p id="message"&gt;&lt;/p&gt;
            &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;</code></pre>
            <p>Below the New game button, add the same drop-down list as in Ludo. The die and the Roll button are now one element, the bubble. It is a <code>&lt;button&gt;</code> in the middle of the board. Because it is a button, you can go to it with Tab, and push it with Enter or Space. <code>aria-label</code> gives its purpose to screen readers, because it shows only a die.</p>
        """),
        ("Step 2: Positions in percent", """
            <p>The board of Ludo was a grid, and each square had a row and a column. A ring of holes does not fit in a grid. For this reason, each hole has its own position on the board, as <code>[x, y]</code> in percent from the top left corner:</p>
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
            <p>With <code>position: relative</code> on the board, <code>left</code> and <code>top</code> on the holes count from the corner of the board. In percent, the board can have any size. On a phone, all the parts only become smaller.</p>
            <p><code>left</code> and <code>top</code> set the position of the top left corner of a hole. <code>translate(-50%, -50%)</code> moves it back by half of its size. For this reason, the point is the middle of the hole. This function puts a hole on the board:</p>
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
            <p>To find a point on a circle, you must have the angle and the distance from the middle. For a circle of size 1, <code>Math.cos</code> gives the distance to the side, and <code>Math.sin</code> gives the distance down:</p>
            <pre><code class="language-javascript">function pointAt(angle, radius) {
                const radians = angle * Math.PI / 180;
                return [50 + radius * Math.cos(radians), 50 + radius * Math.sin(radians)];
            }</code></pre>
            <p>JavaScript uses the angle in radians, where a full turn is <code>2 * Math.PI</code>, not 360 degrees. Angle 0 points to the right. On a screen, y increases downward, so a larger angle goes clockwise. 90 is directly down, and 225 is toward the top left corner. The middle of the board is <code>[50, 50]</code>.</p>
            <p>Now the ring is 28 holes, each a 28th of a turn farther:</p>
            <pre><code class="language-javascript">const RED_ANGLE = 225;                // red's corner, the top left
            const RING = 38;                      // how far the ring is from the middle
            const HOME_HOLES = [31, 24.5, 18, 11.5];   // and the four home holes

            for (let i = 0; i &lt; TRACK; i++) {
                const angle = RED_ANGLE + (i + 0.5) * 360 / TRACK;
                const start = i % QUARTER === 0 ? "start " + COLORS[i / QUARTER] : "";
                trackHoles.push(addHole(pointAt(angle, RING), start));
            }</code></pre>
            <p>The home holes of each color go in a straight line from its corner toward the middle. They have the same angle, but each hole is nearer to the middle. The <code>+ 0.5</code> moves the ring by half a step. For this reason, the home holes are exactly between two holes of the ring, not on top of one hole. Each 7th hole is a start hole, and has a colored ring.</p>
            <p>The bases use <code>turn</code> from Ludo. With <code>[x, y]</code> in percent, a quarter turn clockwise is <code>[100 - y, x]</code>:</p>
            <pre><code class="language-javascript">COLORS.forEach(function (color, quarter) {
                homeHoles[color] = HOME_HOLES.map(function (radius) {
                    return addHole(pointAt(RED_ANGLE + 90 * quarter, radius), "home-hole " + color);
                });
                baseHoles[color] = RED_BASE.map(function (point) {
                    return addHole(turn(point, quarter), "base " + color);
                });
            });</code></pre>
            <p>The line through the ring is only CSS. It is a circle with a border, 12% in from each side, which is a radius of 38%:</p>
            <pre><code class="language-css">#board::before {
                content: "";
                position: absolute;
                inset: 12%;
                border: 2px solid #3e5873;
                border-radius: 50%;
            }</code></pre>
        """),
        ("Step 4: Holes instead of squares", """
            <p>In Ludo, <code>squareOf</code> gave a <code>[row, col]</code>. Here, the code keeps the holes in lists when it makes them. For this reason, the function can give the hole:</p>
            <pre><code class="language-javascript">function holeAt(color, index, steps) {
                if (steps === BASE) {
                    return baseHoles[color][index];
                }
                if (steps &lt;= LAST_ON_TRACK) {
                    return trackHoles[trackIndex(color, steps)];
                }
                return homeHoles[color][steps - LAST_ON_TRACK - 1];
            }</code></pre>
            <p>To show a piece, the code uses <code>holeOf(who, index).appendChild(piece)</code>. When you click a hole, the code looks for a piece in that hole. Two elements are the same if <code>===</code> is true:</p>
            <pre><code class="language-javascript">const index = movablePieces(color, dice).find(function (i) {
                return holeOf(color, i) === hole;
            });</code></pre>
        """),
        ("Step 5: A shorter track", """
            <p>These are the numbers of the track:</p>
            <pre><code class="language-javascript">const TRACK = 28;             // holes in the ring
            const QUARTER = TRACK / 4;    // holes from one start hole to the next
            const LAST_ON_TRACK = 27;     // a piece goes 27 steps around the ring,
            const LAST = 31;              // then into its home holes: steps 28 to 31</code></pre>
            <p>A piece is again only its number of steps. Steps 0 to 27 are in the ring, and 28 to 31 are the four home holes. <code>trackIndex</code> is the same as in Ludo, with <code>QUARTER</code> holes between two start holes. A piece is home immediately when it is in a home hole:</p>
            <pre><code class="language-javascript">function isHome(steps) {
                return steps &gt; LAST_ON_TRACK;
            }</code></pre>
            <p>For this reason, you win when <code>pieces[color].every(isHome)</code> is true. You can give a function by its name to <code>every</code>. A new function is not necessary.</p>
        """),
        ("Step 6: One piece in each hole", """
            <p>This function finds if a piece can move:</p>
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
            <p>Two of your pieces are in the same hole only when they have the same number of steps. For this reason, the question "is one of my pieces there?" is <code>pieces[color].includes(to)</code>. This also stops a piece that must come out while a piece is on your start hole. It also puts one piece in each of the four home holes. As in Ludo, pieces of the other players go back to their base.</p>
            <p>The new rule makes the end of the game a little puzzle. The first piece home must go to the last hole. If not, it blocks the other pieces.</p>
        """),
        ("Step 7: The bubble pops", """
            <p>The bubble is a round button with a shiny <code>radial-gradient</code>, and a colored ring for the player of the turn. While it waits for a pop, it slowly grows and shrinks:</p>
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
            <p><code>scale(0.8, 1.2)</code> makes it narrow and tall, and <code>scale(1.2, 0.85)</code> makes it wide and flat. For this reason, it changes shape as a bubble. The position of the bubble comes from <code>left: 42%; top: 42%; width: 16%</code>, not from <code>translate</code>. The <code>transform</code> of the animation replaces a translate, and then the bubble jumps.</p>
            <p>For a pop, the code adds the class <code>pop</code>. But an animation starts only when the code adds the class. If the class is there from the last pop, nothing occurs:</p>
            <pre><code class="language-javascript">function pop(number) {
                bubble.textContent = DIE_FACES[number - 1];
                bubble.classList.remove("pop");
                void bubble.offsetWidth;   // let the browser see the class is gone...
                bubble.classList.add("pop");   // ...so the animation starts again
            }</code></pre>
            <p>When the code reads <code>offsetWidth</code>, the browser calculates the page immediately, without the class. Then, when the code adds the class again, the browser sees a change. <code>void</code> shows that the code does not use the number. When the pop ends, the code removes the class. Then the bubble can grow and shrink again:</p>
            <pre><code class="language-javascript">bubble.addEventListener("animationend", function (event) {
                if (event.animationName === "pop") {
                    bubble.classList.remove("pop");
                }
            });</code></pre>
            <p>The die in the bubble must grow with the board. <code>container-type: inline-size</code> on the board makes it a container. Then <code>font-size: 11cqw</code> on the bubble is 11% of the width of the board.</p>
        """),
        ("Step 8: The rest is Ludo", """
            <p><code>roll</code>, <code>move</code>, <code>startTurn</code>, <code>nextPlayer</code>, <code>MODES</code>, <code>update</code> and the easy computer are the same as in Ludo. <code>roll</code> uses <code>pop(number)</code>, and does not set the die. The messages show "bump" and "pop".</p>
            <p>The hard computer gives points in the same way, with one change. A piece in a home hole can move farther in, but that is not urgent:</p>
            <pre><code class="language-javascript">if (isHome(from)) {
                return 1;                         // moving up inside home can wait
            }</code></pre>
            <p>Without this, a move from 29 to 31 in home receives more points than most moves on the ring, because farther along is better. On a short track, the dice decide more. For this reason, the hard computer wins less frequently than in Ludo. If red moves a random piece against three hard computers, red wins approximately 1 game in 7, not 1 in 4.</p>
        """),
    ],
    "test": [
        "Pop until you have a 6. Make sure that a piece comes out, and that you pop again.",
        "With a piece on your start hole, roll a 6. Make sure that that piece can move, but that no new piece can come out.",
        "Move a piece home to the first home hole. Then move a different piece to that hole. Make sure that the game does not permit it.",
        "Bump a piece of a computer. Then make the computer bump your piece.",
        "Make the window narrow. Make sure that the board, the holes and the die become smaller together.",
        "Use Tab and Enter to pop the bubble.",
    ],
    "try": [
        "Change <code>TRACK</code> to 40. <code>QUARTER</code> changes automatically. Does the ring fit, or must the holes be smaller?",
        "Add shortcut holes. When you land on one, you move to the next shortcut hole across the ring.",
        "Make pieces in home move only into the holes in front of them. They must not jump over their own pieces.",
        "Add an animation that moves a piece one hole at a time, with a <code>setTimeout</code> for each step.",
    ],
    "app": "Pop and Bump does not use a keyboard, so it works well on a phone.",
}
