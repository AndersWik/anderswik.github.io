"""The tutorial for cave-flyer. Build it with: python3 _scripts/make-tutorial.py cave-flyer"""

SPEC = {
    "slug": "cave-flyer", "number": "12", "title": "Cave Flyer",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "side scroller", "scrolling", "random walk", "terrain", "interpolation", "collision", "levels", "keyboard", "shoot", "localStorage", "parallax", "particles", "shadowBlur", "Web Audio", "noise"],
    "intro": [
        "This is a side-scroller space game. Your ship flies through a cave that scrolls from right to left. The roof and the floor are mountains, with one white line. If the ship touches the line, the game ends.",
        "From level 2, rocks fly at you. Shoot them, or fly round them. Each level is faster, with more rocks, and a narrower cave.",
        "The game looks and sounds as an old arcade game. It has lines that glow, stars far away that move slowly, and a ship that breaks into pieces when it crashes.",
        "It uses the game loop, the screens and the keyboard from <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>, and the same ship. The new ideas are a world that scrolls, and random mountains that the game makes while you fly. You also find the height of a line between its points.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>cave-flyer.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. All the game is on a black canvas, in the same TV frame as <a href="/tutorials/web/paddle/">Paddle</a> and Rock Blaster. This is the HTML and the CSS:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:body}}

            /* The screen: a dark, rounded frame round the canvas, like an old TV. */
            {{css:.screen}}

            {{css:canvas}}

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets clicks through to the canvas. */
            {{css:.screen::after}}

            {{css:.keys}}</code></pre>
        """),
        ("Step 2: One place for the difficulty", """
            <p>One function calculates all the values that change from level to level. To make the game easier or harder, change only this function:</p>
            <pre><code class="language-javascript">{{fn:levelSettings}}</code></pre>
            <p><code>Math.max(120, 200 - n * 8)</code> makes the cave narrower on each level, but never narrower than 120 pixels.</p>
        """),
        ("Step 3: The cave is a list of points", """
            <p>A mountain line is a list of points, one each 20 pixels. Each point has the height of the roof and of the floor at that position. To scroll, the code does not move the ship forward. It moves each point to the left. The code removes the points that go off at the left, and adds new points at the right:</p>
            <pre><code class="language-javascript">{{fn:moveCave}}</code></pre>
            <p>For this reason, the list is always a little longer than the screen, for all the time that you fly. Most side-scroller games work in this way. The world comes to you.</p>
        """),
        ("Step 4: Mountains at random", """
            <p>Each new point is the last point, moved a little at random. The name of this is <strong>random walk</strong>. It moves slowly in all directions, but never jumps. The code moves two values in this way. The middle of the cave makes the cave go up and down. Its height makes it wider and narrower:</p>
            <pre><code class="language-javascript">{{fn:newCavePoint}}</code></pre>
            <ul>
                <li>The height stays between <code>minGap</code> and <code>maxGap</code> of the level. The middle stays at a position where all the cave is on the screen.</li>
                <li>The first points are straight. For this reason, a level never starts in a tight corner.</li>
                <li>A small extra spike on each line makes it look as mountains, not as a smooth tube.</li>
                <li><strong>Fair, at all speeds.</strong> At level 10, the cave moves 7.4 pixels in each step, but the ship only 4 pixels up or down. If the cave goes up faster than the ship, you cannot play the level. While the cave moves one point (20 pixels), the ship has <code>20 / speed</code> steps. For this reason, it can go up <code>4 * 20 / speed</code> pixels. Between two points, the middle of the cave never moves more than 60% of that.</li>
              </ul>
            <p>A test made sure that the game is fair. A simple autopilot flew each level from 1 to 12. It steered toward the middle of the cave a little in front of it, and it completed all the levels.</p>
        """),
        ("Step 5: The line between two points", """
            <p>To find if the ship touches the roof, the code must have the height of the line at the ship. Usually, this is between two points. Look at a straight line from one point to the next point. At 30% of the distance, the height is 30% of the distance from the first height to the second height. The name of this is <strong>linear interpolation</strong>:</p>
            <pre><code class="language-javascript">{{fn:caveAt}}</code></pre>
        """),
        ("Step 6: A collision", """
            <p>The ship is the triangle from Rock Blaster, and it points right. A test of only its three corners is not sufficient. A sharp mountain top can go in between two corners. For this reason, the code tests points all round its edge, 8 along each side:</p>
            <pre><code class="language-javascript">{{fn:shipPoints}}</code></pre>
            <p>A point touches the cave if it is above the roof or below the floor at that position. It touches a rock if the distance to the middle of the rock is less than the radius. The rocks have bumpy edges, so the code uses 85% of the radius. If not, you can hit a rock that does not touch you on the screen.</p>
        """),
        ("Step 7: Fly the ship", """
            <pre><code class="language-javascript">{{fn:moveShip}}</code></pre>
            <p>The ship moves the same in all directions, at all the speeds of the levels. It can fly back and forward on the screen, but not off it. Up and down, nothing stops the ship. The mountains are there, and if the ship touches them, the game ends.</p>
        """),
        ("Step 8: Rocks", """
            <pre><code class="language-javascript">{{fn:spawnRock}}

            {{fn:rockDue}}</code></pre>
            <ul>
                <li>Each rock has ten corners at random distances from its middle. For this reason, each rock has its own shape. It turns slowly while it flies.</li>
                <li>A rock comes in at the position of the cave at the right edge. For this reason, it is never in a mountain.</li>
                <li><code>rockDue</code> puts the rocks evenly over the level, but not in the first and last three seconds.</li>
              </ul>
        """),
        ("Step 9: The update", """
            <p>This function puts all the parts together, one time each 1/60 second:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>The score increases with the distance. Each rock that you shoot gives 50. Each complete level gives 100 times the level. <code>localStorage</code> keeps the best score. The stars, the sparks and the sounds in <code>update</code> come in the next steps.</p>
        """),
        ("Step 10: Stars far away", """
            <p>Look out of a train window. The trees near the track move past fast, but the hills far away move very little. The name of this is <strong>parallax</strong>. It is an easy way to make a flat game look deep. The stars are far behind the cave, so they move only a quarter as fast as the walls. This is the code:</p>
            <pre><code class="language-javascript">// Stars far away, behind the cave. They drift left slowly, and come back
            // at the right.
            {{js:const stars |=}}}</code></pre>
            <pre><code class="language-javascript">{{js:stars.forEac|});}}</code></pre>
            <p>A star that goes off at the left returns at the right. For this reason, 70 stars are always sufficient. The code draws them first, and then draws the cave over them:</p>
            <pre><code class="language-javascript">{{fn:drawStars}}</code></pre>
            <p>The rock behind the white lines has a very dark gray color. For this reason, the cave looks as a tunnel with stars in its opening. The shape goes along the line, then straight to the edge of the screen and back:</p>
            <pre><code class="language-javascript">{{fn:fillRock}}</code></pre>
            <p>The lines glow, with the same <code>glow</code> as in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. This is a shadow with only blur. The text is in capitals, in the typewriter font from Paddle. "Press Enter to start" blinks. The code draws it only when <code>Math.floor(performance.now() / 500)</code> is even. For this reason, it is on for half a second, and off for half a second.</p>
        """),
        ("Step 11: A crash in pieces", """
            <p>In old vector games, a ship that crashes does not only stop. It falls apart into its lines. This ship is three lines, so it breaks into three pieces. Each piece starts in the middle of its side, flies away from the middle of the ship, and turns:</p>
            <pre><code class="language-javascript">{{fn:breakShip}}</code></pre>
            <p>Sparks also fly out, from a rock that you shoot and from the crash. They go in random directions, and they fade while they move, as the sparks in Rock Blaster:</p>
            <pre><code class="language-javascript">{{fn:burst}}</code></pre>
            <p>After a crash, the game is over, and <code>update</code> stops. But the pieces must continue to fly. For this reason, they have their own function. The game loop runs it on all the screens, but not during the pause:</p>
            <pre><code class="language-javascript">{{fn:moveSparks}}</code></pre>
            <pre><code class="language-javascript">{{js:if (screen !|}}}</code></pre>
            <p>The code draws each piece as a line through its middle, at its angle, half its length in each direction:</p>
            <pre><code class="language-javascript">{{fn:drawDebris}}</code></pre>
            <p>"Game over" comes a second after the crash. For this reason, you see the ship fall apart first. <code>crash()</code> keeps the time in <code>crashTime</code>. The code draws the message only one second later.</p>
        """),
        ("Step 12: Sounds", """
            <p>The sounds work as in Rock Blaster. For the shots, <code>tone</code> slides from one pitch to a different pitch. For the explosions, <code>bang</code> plays noise through a filter. There are two small additions. With <code>delay</code>, <code>tone</code> can start a little later. For this reason, three tones can play one after the other, as a short tune at the end of a level:</p>
            <pre><code class="language-javascript">{{fn:tone}}</code></pre>
            <pre><code class="language-javascript">// Three notes going up: well done!
            {{js:[523, 659, 7|});}}</code></pre>
            <p>523, 659 and 784 hertz are the notes C, E and G. They are a major chord, one note at a time, and it sounds happy. The crash is a long, deep boom of 1.2 seconds. This is longer than the half second of noise in the buffer. <code>source.loop = true</code> plays the noise again from the start. For this reason, it continues for all the necessary time:</p>
            <pre><code class="language-javascript">{{fn:bang}}</code></pre>
            <p>As in Paddle and Rock Blaster, the game makes the <code>AudioContext</code> at the first key push. <strong>M</strong> turns the sound off and on.</p>
        """),
    ],
    "test": [
        "Fly into the roof, and into the floor. Make sure that the game ends, and that the ship falls apart before \"Game over\".",
        "Hold the left and the right arrow. Make sure that the ship stops at the edges of the screen.",
        "On level 2, shoot a rock, and fly into a rock.",
        "Complete some levels. Make sure that each level is faster, with more rocks and a narrower cave, and ends with a short tune.",
        "Look at the stars. Make sure that they move much slower than the cave.",
    ],
    "test_more": """
            <p>In a test, an autopilot stayed in the middle of the cave and shot all the time. It completed six levels, and shot 29 rocks with one explosion each. It crashed on level 7, with one large boom and the ship in three pieces.</p>
        """,
    "try": [
        "Add fuel. The fuel decreases while you fly, and sometimes a fuel can floats in the cave.",
        "When you shoot a large rock, make it break in two, as in Rock Blaster.",
        "Make the pieces of the ship fall down to the floor of the cave after a crash.",
    ],
}
