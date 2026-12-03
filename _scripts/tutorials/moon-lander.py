"""The tutorial for moon-lander. Build it with: python3 _scripts/make-tutorial.py moon-lander"""

SPEC = {
    "slug": "moon-lander", "number": "06", "title": "Moon Lander",
    "chapter": "14", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "phone", "deviceorientation", "tilt", "touch", "pointer events",
                 "physics", "gravity", "thrust", "sin and cos", "rotation", "random terrain", "canvas", "Web Audio"],
    "intro": [
        "Land gently on a flat pad on the Moon. Tilt the phone to turn the lander. Hold a finger on the screen to fire the engine. Gravity pulls you down all the time, and you have a limited quantity of fuel. If you touch down slowly and upright, you land. All other touches are a crash.",
        "Narrow pads give more points. Each landing has new ground and stronger gravity. After some landings, there is also wind.",
        "It is a game loop with a little physics, as <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>, with the same vector style that glows. The tilt comes from <a href=\"/tutorials/web/marble-maze/\">Marble Maze</a>. These are the new parts:",
        "<ul><li>An engine that pushes in the direction of the lander.</li><li>Random ground with pads on it.</li><li>The tests that find the difference between a landing and a crash.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>moon-lander.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The game is one tall canvas, with the shape of a phone. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>A finger on the screen must fire the engine. It must not scroll the page, select text or open a menu. Three CSS lines do that:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: Ground and pads", """
            <p>The ground is a line through a point each 18 pixels, which goes up and down at random. Then the code makes some parts flat. Those are the pads. Each pad has its own zone of the ground, so they never overlap:</p>
            <pre><code class="language-javascript">{{fn:makeGround}}</code></pre>
            <p>To find the height of the ground at a position, take the two points on the two sides. Then go the correct part of the distance from one point to the other:</p>
            <pre><code class="language-javascript">{{fn:groundAt}}</code></pre>
        """),
        ("Step 3: Steer with the tilt", """
            <p>The <code>gamma</code> of the phone is its tip to the left or right. The lander leans in the same direction, a little more. For this reason, you do not have to tip the phone far. When a landing starts, the angle of the phone counts as upright. With the arrow keys, the lander turns while you hold a key:</p>
            <pre><code class="language-javascript">{{fn:steer}}</code></pre>
            <p>The lander follows the phone smoothly. In each step, it goes a part of the distance to the angle of the phone. For this reason, a shaky hand does not make it shake.</p>
        """),
        ("Step 4: Gravity and the engine", """
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>Gravity adds to the speed down in each step. The engine pushes in the direction of the top of the lander. Upright, the angle is 0. <code>Math.sin(0)</code> is 0, so there is no push to the side. <code>Math.cos(0)</code> is 1, so all of the push is up.</p>
            <p>When the lander leans, part of the push goes to the side. This is how you move sideways, and how you stop again.</p>
        """),
        ("Step 5: Touch the ground", """
            <p>The lander touches the ground when one of its feet, or the top of the cabin, is lower than the ground below it. The points turn with the lander. The code uses the formula that turns a point around the middle:</p>
            <pre><code class="language-javascript">{{fn:turned}}

{{fn:worldPoint}}</code></pre>
            <p>Is it a landing or a crash? The two feet must be on the same pad, and the lander must be almost upright. It must also be slow, down and sideways:</p>
            <pre><code class="language-javascript">{{fn:touchDown}}</code></pre>
            <p>The message gives the error. For this reason, you can do better the next time.</p>
        """),
        ("Step 6: Landed!", """
            <pre><code class="language-javascript">{{fn:land}}</code></pre>
            <p>The points are the fuel in the tank plus 50, times the number of the pad. For this reason, a careful landing on a narrow pad gives the most points.</p>
        """),
        ("Step 7: The sound of the engine", """
            <p>The engine is noise in a loop, with only the low sounds. This is a rumble. It plays all the time. While the engine burns, the code increases its volume. <code>setTargetAtTime</code> turns it up and down smoothly, so it does not click:</p>
            <pre><code class="language-javascript">{{fn:engine}}</code></pre>
        """),
        ("Step 8: Fingers and keys", """
            <p>A finger at all positions on the screen fires the engine, while it stays there. <code>setPointerCapture</code> continues to send the finger events to the canvas, also when the finger slides off the edge. For this reason, the engine stops when you lift the finger, at all positions:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerdown"|});}}</code></pre>
            <p>The speeds at the top of the screen are green when they are safe for a landing, and red when they are not. Look at them before you touch down. This saves many landers.</p>
        """),
    ],
    "test": [
        "Fall without the engine. Make sure that the lander crashes, with &quot;Too fast&quot;.",
        "Land on a pad at an angle. Make sure that the message is &quot;Too far over: it tipped!&quot;",
        "Make 5,000 grounds in the console with <code>makeGround()</code>. Make sure that each pad is on the screen, with the correct width, and does not touch a different pad. This game had no bad grounds.",
        "Make an autopilot fly. It holds its height above the ground, crosses to a pad, and comes down slowly over it.",
        "On levels 1 to 6, the autopilot landed on 46 of 60 x2 pads and 47 of 60 x3 pads. It landed on 42 of 60 x5 pads, with fuel at the end.",
        "The first version used fuel faster and had narrower pads. There, the fuel of the autopilot became empty more often, and it missed the narrow pads more often.",
        "On a phone, use the tilt and hold the screen. On a computer, use the arrow keys and the space bar.",
    ],
    "try": [
        "Make the world wider than the screen, and make the view follow the lander.",
        "Add small side engines that move the lander sideways, and do not turn it.",
        "On the easy levels, show the point where the lander will hit the ground, with a dotted line.",
    ],
    "app": "Moon Lander is for a phone. Install it, and it works without the browser around it.",
}
