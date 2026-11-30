"""The tutorial for moon-lander. Build it with: python3 _scripts/make-tutorial.py moon-lander"""

SPEC = {
    "slug": "moon-lander", "number": "06", "title": "Moon Lander",
    "chapter": "13", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "phone", "deviceorientation", "tilt", "touch", "pointer events",
                 "physics", "gravity", "thrust", "sin and cos", "rotation", "random terrain", "canvas", "Web Audio"],
    "intro": [
        "Land gently on a flat pad on the Moon. Tilt the phone to turn the lander, and hold a finger on the screen to fire the engine. Gravity pulls you down all the time, and fuel is limited. Touch down slowly and upright, and you land; anything else is a crash. Narrow pads give more points, and every landing has new ground, stronger gravity and, after a while, wind.",
        "It is a game loop with a little physics, like <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>, drawn in the same glowing vector style, and the tilt from <a href=\"/tutorials/web/marble-maze/\">Marble Maze</a>. The new parts are an engine that pushes the way the lander points, ground made at random with pads on it, and the checks that tell a landing from a crash.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>moon-lander.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The game is one tall canvas, the shape of a phone:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>Holding a finger on the screen must fire the engine, not scroll the page, select text or open a menu. Three CSS lines take care of that:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: Ground and pads", """
            <p>The ground is a line through a point every 18 pixels, going up and down at random. Then some stretches are made flat: those are the pads. Each pad gets a zone of the ground of its own, so they never overlap:</p>
            <pre><code class="language-javascript">{{fn:makeGround}}</code></pre>
            <p>To know how high the ground is anywhere, take the two points on either side and go the right part of the way from one to the other:</p>
            <pre><code class="language-javascript">{{fn:groundAt}}</code></pre>
        """),
        ("Step 3: Steering with the tilt", """
            <p>The phone's <code>gamma</code> is how far it is tipped to the left or right. The lander leans the same way, a bit more, so you don't have to tip the phone far. How you hold the phone when a landing starts counts as upright. With the arrow keys, the lander turns while a key is held:</p>
            <pre><code class="language-javascript">{{fn:steer}}</code></pre>
            <p>The lander follows the phone smoothly: each step it goes a part of the way to where the phone points. A shaky hand doesn't make it shake.</p>
        """),
        ("Step 4: Gravity and the engine", """
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>Gravity adds to the speed down every step. The engine pushes the way the top of the lander points. Upright, the angle is 0: <code>Math.sin(0)</code> is 0, so no push to the side, and <code>Math.cos(0)</code> is 1, all of it up. Leaning, part of the push goes to the side: that is how you move sideways, and how you stop again.</p>
        """),
        ("Step 5: Touching the ground", """
            <p>The lander touches the ground when one of its feet, or the top of the cabin, is lower than the ground under it. The points are turned with the lander, with the formula for turning a point around the middle:</p>
            <pre><code class="language-javascript">{{fn:turned}}

{{fn:worldPoint}}</code></pre>
            <p>Then: a landing or a crash? Both feet must be on the same pad, the lander must be nearly upright, and it must be slow, down and sideways:</p>
            <pre><code class="language-javascript">{{fn:touchDown}}</code></pre>
            <p>The message says what went wrong, so you know what to do better next time.</p>
        """),
        ("Step 6: Landed!", """
            <pre><code class="language-javascript">{{fn:land}}</code></pre>
            <p>Points are the fuel left plus 50, times the pad's number. So a careful landing on a narrow pad is worth the most.</p>
        """),
        ("Step 7: The engine's sound", """
            <p>The engine is noise, played over and over, with only the low sounds left: a rumble. It plays all the time, and its volume is turned up while the engine burns. <code>setTargetAtTime</code> turns it up and down smoothly, so it doesn't click:</p>
            <pre><code class="language-javascript">{{fn:engine}}</code></pre>
        """),
        ("Step 8: Fingers and keys", """
            <p>A finger anywhere on the screen fires the engine, as long as it stays there. <code>setPointerCapture</code> keeps telling the canvas about the finger, even if it slides off the edge, so the engine stops when the finger is lifted, wherever that is:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerdown"|});}}</code></pre>
            <p>The speeds at the top of the screen are green when they are safe to land, and red when they aren't: a look at them before touching down saves a lot of landers.</p>
        """),
    ],
    "test": [
        "Fall without the engine: the lander should crash, &quot;Too fast&quot;.",
        "Land leaning over on a pad: &quot;Too far over: it tipped!&quot;",
        "Make 5,000 grounds in the console with <code>makeGround()</code>, and check that every pad is there, on the screen, the right width, and not touching another. This game had no bad grounds.",
        "Let an autopilot fly: hold height above the ground, cross to a pad, and come down slowly over it. Here it landed on 46 of 60 x2 pads, 47 of 60 x3 pads and 42 of 60 x5 pads, on levels 1 to 6, with fuel to spare. The first version used fuel faster and had narrower pads, and the autopilot ran out of fuel and missed the narrow pads far more often.",
        "On a phone, try the tilt and holding the screen. On a computer, the arrow keys and the space bar.",
    ],
    "try": [
        "Make the world wider than the screen, and let the view follow the lander.",
        "Add small side engines that move the lander sideways without turning it.",
        "Show where the lander will hit the ground, as a dotted line, on the easy levels.",
    ],
    "app": "Moon Lander is made for a phone: install it, and it works without the browser around it.",
}
