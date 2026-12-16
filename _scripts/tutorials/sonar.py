"""The tutorial for sonar. Build it with: python3 _scripts/make-tutorial.py sonar"""

SPEC = {
    "slug": "sonar", "page": "pages/screensavers/sonar.html", "number": "08", "title": "Sonar",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "sonar", "radar", "sweep",
                 "Math.atan2", "bearing", "degrees and radians", "arc", "clip", "Math.exp", "fade", "padStart",
                 "localStorage", "display-mode"],
    "intro": [
        "A screensaver shows a picture that moves while you are away from the computer. This one is the round green screen of a submarine sonar. A sweep line turns round and round, with a trail of light behind it. When the line passes a contact, the contact lights up. Then it fades slowly until the line comes round again.",
        "The screensaver has the same start, stop and settings as <a href=\"/tutorials/web/terminal/\">Terminal</a> and <a href=\"/tutorials/web/bubbles/\">Bubbles</a>, with different drawings. These are the new parts:",
        "<ul><li>Bearings, as on a compass, and how to change them to the angles of the canvas.</li><li>A sweep that finds the contacts that it passes in each step.</li><li>An echo that lights up fast and fades slowly.</li><li>A trail of light from slices of a circle that overlap.</li><li>A frame with marks and numbers around a circle.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>sonar.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, three settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in <a href="/tutorials/web/terminal/">Terminal</a>. In fullscreen, the canvas fills the screen, and the mouse pointer is not visible.</p>
        """),
        ("Step 2: Bearings", """
            <p>A sonar gives directions as bearings, as a compass does. 0 is straight up, and the bearing increases clockwise, to 90 at the right. These two functions change between bearings and the canvas:</p>
            <pre><code class="language-javascript">{{fn:bearingOf}}</code></pre>
            <pre><code class="language-javascript">{{fn:toRadians}}</code></pre>
            <ul>
              <li><code>Math.atan2(y, x)</code> usually gives the angle from the right, counterclockwise. With <code>x</code> and <code>-y</code> in the other order, it gives the angle from the top, clockwise. The y of the canvas goes down. For this reason, up is <code>-y</code>.</li>
              <li>The canvas measures angles in radians from the right. For this reason, <code>toRadians</code> subtracts 90 degrees, and multiplies by <code>Math.PI / 180</code>.</li>
            </ul>
        """),
        ("Step 3: The contacts", """
            <p>This function makes a contact:</p>
            <pre><code class="language-javascript">{{fn:makeContact}}</code></pre>
            <p>The position is in parts of the radius, from -1 to 1. For this reason, the contacts stay at the same places on the screen when the size changes. Each contact moves slowly in a straight line. The echo is a copy of the position at the last time that the sweep passed. This function makes the scene:</p>
            <pre><code class="language-javascript">{{fn:makeScene}}</code></pre>
            <p>The code makes new contacts only when their number changes. A new contact starts as if the sweep passed it some time ago. Then the screen is not empty at the start.</p>
        """),
        ("Step 4: The sweep", """
            <p>This function moves the sweep and the contacts:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <ol>
              <li>The sweep turns 360 degrees in 4 seconds, or faster or slower with the setting Speed.</li>
              <li><code>passed</code> is the part of the circle that the sweep passed in this step. The modulo makes it correct also when the sweep goes past 360 and starts again at 0.</li>
              <li>A contact is in that part if its bearing minus the old bearing of the sweep is less than <code>passed</code>. Then the contact receives a new echo.</li>
              <li>A contact that goes out of the scope starts again at a new place.</li>
            </ol>
            <p>The echo keeps the position at the time of the sweep, not the position now. On a real sonar, the screen also shows where the sound came back from.</p>
        """),
        ("Step 5: Stronger, then weaker", """
            <p>This function gives the brightness of an echo:</p>
            <pre><code class="language-javascript">{{fn:brightness}}</code></pre>
            <p>For the first 0.12 seconds, the echo becomes brighter, from 0 to 1. Then <code>Math.exp</code> makes it fade. After 1.6 seconds it has a third of its light, and after 4 seconds it is almost dark. Then the sweep comes round, and the echo lights up again. This function draws the echoes:</p>
            <pre><code class="language-javascript">{{fn:drawContacts}}</code></pre>
            <p>Each echo is a soft glow from a radial gradient. A bright echo has a larger glow. For one second after a new echo, a ring grows out from it and fades.</p>
        """),
        ("Step 6: The screen and the sweep", """
            <p>This function draws the round screen and its grid:</p>
            <pre><code class="language-javascript">{{fn:drawScreen}}</code></pre>
            <p>This function draws the sweep line and its trail:</p>
            <pre><code class="language-javascript">{{fn:drawSweep}}</code></pre>
            <p>The trail is 30 slices of the circle. Each slice starts at the line and goes back a little further than the one before it. Each slice is almost clear. Near the line, all the slices overlap, so the light is strongest there. Far behind the line, only the longest slice covers the screen.</p>
            <p>Slices that only touch each other show thin dark lines between them. For this reason, they overlap.</p>
        """),
        ("Step 7: The frame", """
            <p>This function draws the frame around the screen:</p>
            <pre><code class="language-javascript">{{fn:drawBezel}}</code></pre>
            <p>A mark is at each 5 degrees, and a longer mark at each 10 degrees. <code>padStart(3, "0")</code> writes each bearing with three digits, as 010 and 090. Four small arrows point in at 0, 90, 180 and 270. This function draws a frame:</p>
            <pre><code class="language-javascript">{{fn:draw}}</code></pre>
            <p><code>clip</code> keeps the trail and the echoes in the circle. <code>save</code> and <code>restore</code> remove the clip again before the frame.</p>
        """),
        ("Step 8: Start and stop", """
            <p>The loop, the start, the stop, the wake lock and the settings are the same as in <a href="/tutorials/web/bubbles/">Bubbles</a>. This is the loop:</p>
            <pre><code class="language-javascript">{{fn:frame}}</code></pre>
            <p>The setting Speed multiplies the time of each step. For this reason, the sweep turns faster, and the echoes also fade faster.</p>
        """),
    ],
    "test": [
        "Look at the preview. Make sure that the sweep line turns clockwise, and that the trail is behind it.",
        "Look at one contact. Make sure that it lights up when the line passes it, and then fades slowly.",
        "Wait for one minute. Make sure that the contacts move a little.",
        "Clear the box Bearings. Make sure that the numbers go away, and the marks stay.",
        "Start the screensaver on a narrow phone screen. Make sure that all the circle and the numbers are visible.",
    ],
    "try": [
        "Play a soft ping with the Web Audio API when the sweep finds a contact.",
        "Show a small label with the bearing and the distance next to the brightest echo.",
        "Add a large contact that moves slowly, as another submarine.",
    ],
    "app": "As an app, an old phone or tablet can show the sonar all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately.",
}
