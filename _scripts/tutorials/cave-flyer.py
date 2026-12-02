"""The tutorial for cave-flyer. Build it with: python3 _scripts/make-tutorial.py cave-flyer"""

SPEC = {
    "slug": "cave-flyer", "number": "12", "title": "Cave Flyer",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "side scroller", "scrolling", "random walk", "terrain", "interpolation", "collision", "levels", "keyboard", "shoot", "localStorage", "parallax", "particles", "shadowBlur", "Web Audio", "noise"],
    "intro": [
        "A side-scrolling space game. Your ship flies through a cave that scrolls past from right to left. The roof and the floor are mountains drawn with a single white line, and touching it ends the game. From level 2, rocks fly at you: shoot them, or fly round them. Every level is faster, with more rocks, and a narrower cave. It looks and sounds like an old arcade game: glowing lines, stars drifting past far away, and a ship that breaks into pieces when it crashes.",
        "It uses the game loop, screens and keyboard from <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>, and the same ship. The new ideas are a world that scrolls, mountains made at random as you fly, and finding where a line is between its points.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>cave-flyer.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Everything happens on a black canvas, in the same TV frame as <a href="/tutorials/web/paddle/">Paddle</a> and Rock Blaster:</p>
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
            <p>Everything that changes from level to level is worked out in one function. To make the game easier or harder, this is the only place to change:</p>
            <pre><code class="language-javascript">{{fn:levelSettings}}</code></pre>
            <p><code>Math.max(120, 200 - n * 8)</code> makes the cave narrower every level, but never narrower than 120 pixels.</p>
        """),
        ("Step 3: The cave is a list of points", """
            <p>A mountain line is a list of points, one every 20 pixels, and each point has the height of the roof and of the floor there. To scroll, we don't move the ship forward: we move every point to the left. Points that leave at the left are thrown away, and new ones are made at the right:</p>
            <pre><code class="language-javascript">{{fn:moveCave}}</code></pre>
            <p>So the list is always just a little longer than the screen, however long you fly. This is how most side-scrolling games work: the world comes to you.</p>
        """),
        ("Step 4: Mountains at random", """
            <p>Each new point is the last one, moved a little at random. That is called a <strong>random walk</strong>: it wanders, but never jumps. We walk two things: the middle of the cave, which makes it wind up and down, and its height, which makes it wider and narrower:</p>
            <pre><code class="language-javascript">{{fn:newCavePoint}}</code></pre>
            <ul>
                <li>The height stays between the level's <code>minGap</code> and <code>maxGap</code>, and the middle stays so that the whole cave is on the screen.</li>
                <li>The first few points are straight, so a level never starts in a tight corner.</li>
                <li>A small extra spike on each line makes it look like mountains, not like a smooth tube.</li>
                <li><strong>Fair, at every speed.</strong> At level 10 the cave moves 7.4 pixels a step, but the ship only 4 pixels up or down. If the cave climbed faster than the ship can follow, the level couldn't be played. While the cave moves one point (20 pixels), the ship has <code>20 / speed</code> steps, so it can climb <code>4 * 20 / speed</code> pixels. The middle of the cave is never allowed to move more than 60% of that between two points.</li>
              </ul>
            <p>How do we know it is fair? A test flew every level from 1 to 12 with a simple autopilot, which steers towards the middle of the cave a little ahead, and it got through them all.</p>
        """),
        ("Step 5: Where is the line between two points?", """
            <p>To know if the ship touches the roof, we need the height of the line at the ship, which is usually between two points. On a straight line from one point to the next, a place 30% of the way along has a height 30% of the way from the first height to the second. That is called <strong>linear interpolation</strong>:</p>
            <pre><code class="language-javascript">{{fn:caveAt}}</code></pre>
        """),
        ("Step 6: Did the ship touch?", """
            <p>The ship is the triangle from Rock Blaster, pointing right. Testing only its three corners isn't enough: a sharp mountain top could poke in between two corners. So we test points all round its edge, 8 along each side:</p>
            <pre><code class="language-javascript">{{fn:shipPoints}}</code></pre>
            <p>A point touches the cave if it is above the roof or below the floor there. It touches a rock if it is closer to the rock's middle than the rock's radius. The rocks are drawn with bumpy edges, so we use 85% of the radius, or you would hit a rock you can see is not touching you.</p>
        """),
        ("Step 7: Flying", """
            <pre><code class="language-javascript">{{fn:moveShip}}</code></pre>
            <p>The ship moves the same in every direction, whatever the level's speed. It may fly back and forward on the screen, but not out of it. Up and down there is nothing to stop: the mountains are in the way, and touching them ends the game.</p>
        """),
        ("Step 8: Rocks", """
            <pre><code class="language-javascript">{{fn:spawnRock}}

            {{fn:rockDue}}</code></pre>
            <ul>
                <li>Each rock gets ten corners at random distances from its middle, so every rock has its own shape. It turns slowly as it flies.</li>
                <li>A rock comes in where the cave is at the right edge, so it is never inside a mountain.</li>
                <li><code>rockDue</code> spreads the level's rocks evenly over the level, but not in the first and last three seconds.</li>
              </ul>
        """),
        ("Step 9: The update", """
            <p>Everything comes together once every 1/60 second:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>The score grows with the distance flown, every rock shot gives 50, and every level done gives 100 times the level. The best score is saved with <code>localStorage</code>. The stars, the sparks and the sounds in <code>update</code> come in the next steps.</p>
        """),
        ("Step 10: Stars far away", """
            <p>Look out of a train window: the trees by the track rush past, but the hills far away hardly move. That is called <strong>parallax</strong>, and it is an easy way to make a flat game look deep. The stars are far behind the cave, so they move only a quarter as fast as the walls:</p>
            <pre><code class="language-javascript">// Stars far away, behind the cave. They drift left slowly, and come back
            // at the right.
            {{js:const stars |=}}}</code></pre>
            <pre><code class="language-javascript">{{js:stars.forEac|});}}</code></pre>
            <p>A star that leaves at the left comes back at the right, so 70 stars are enough for ever. They are drawn first, so the cave is drawn over them:</p>
            <pre><code class="language-javascript">{{fn:drawStars}}</code></pre>
            <p>The rock beyond the white lines is filled with a very dark grey, so the cave looks like a tunnel with stars in its opening. The shape goes along the line, then straight to the edge of the screen and back:</p>
            <pre><code class="language-javascript">{{fn:fillRock}}</code></pre>
            <p>The lines glow, with the same <code>glow</code> as in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>: a shadow with only blur. The text is in capitals in the typewriter font from Paddle, and "Press Enter to start" blinks: it is only drawn when <code>Math.floor(performance.now() / 500)</code> is even, half a second on and half a second off.</p>
        """),
        ("Step 11: Crashing in pieces", """
            <p>In old vector games, a ship that crashes doesn't just stop: it falls apart into its lines. Our ship is three lines, so it breaks into three. Each piece starts in the middle of its side, flies away from the middle of the ship, and turns:</p>
            <pre><code class="language-javascript">{{fn:breakShip}}</code></pre>
            <p>Sparks fly out too, from a shot rock and from the crash, in random directions, fading as they go, like the sparks in Rock Blaster:</p>
            <pre><code class="language-javascript">{{fn:burst}}</code></pre>
            <p>After a crash the game is over, and <code>update</code> doesn't run any more. But the pieces should keep flying. So they have their own function, which the game loop calls on every screen except the pause:</p>
            <pre><code class="language-javascript">{{fn:moveSparks}}</code></pre>
            <pre><code class="language-javascript">{{js:if (screen !|}}}</code></pre>
            <p>Each piece is drawn as a line through its middle, at its angle, half its length each way:</p>
            <pre><code class="language-javascript">{{fn:drawDebris}}</code></pre>
            <p>"Game over" waits a second after the crash, so you can see the ship fall apart first. <code>crash()</code> notes the time in <code>crashTime</code>, and the message is only drawn a second later.</p>
        """),
        ("Step 12: Sounds", """
            <p>The sounds work as in Rock Blaster: <code>tone</code> slides from one pitch to another for the shots, and <code>bang</code> plays noise through a filter for the explosions. Two small additions. <code>tone</code> can start a little later, with <code>delay</code>, so three tones can play one after the other: a short tune when a level is done:</p>
            <pre><code class="language-javascript">{{fn:tone}}</code></pre>
            <pre><code class="language-javascript">// Three notes going up: well done!
            {{js:[523, 659, 7|});}}</code></pre>
            <p>523, 659 and 784 hertz are the notes C, E and G: a major chord, played one note at a time, which sounds happy. And the crash is a long, deep boom of 1.2 seconds, longer than the half second of noise we made. <code>source.loop = true</code> plays the noise again from the start, so it lasts as long as we want:</p>
            <pre><code class="language-javascript">{{fn:bang}}</code></pre>
            <p>As in Paddle and Rock Blaster, the <code>AudioContext</code> is made at the first key press, and <strong>M</strong> turns the sound off and on.</p>
        """),
    ],
    "test": [
        "Fly into the roof, and into the floor. Both should end the game, with the ship falling apart before \"Game over\".",
        "Hold the left and the right arrow. The ship should stop at the edges of the screen.",
        "On level 2, shoot a rock, and fly into one.",
        "Get through a few levels. Each should be faster, with more rocks, and a narrower cave, and end with a short tune.",
        "Watch the stars: they should drift past much slower than the cave.",
    ],
    "test_more": """
            <p>A test with an autopilot, which kept to the middle of the cave and kept shooting, got through six levels, shot 29 rocks with one explosion each, and crashed on level 7: one big boom, and the ship in three pieces.</p>
        """,
    "try": [
        "Add fuel: it runs out as you fly, and a fuel can floats in the cave now and then.",
        "Let some rocks break in two when they are shot, like in Rock Blaster.",
        "Make the ship explode in a few lines that fly apart, when the game is over.",
    ],
}
