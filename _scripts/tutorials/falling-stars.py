"""The tutorial for falling-stars. Build it with: python3 _scripts/make-tutorial.py falling-stars"""

SPEC = {
    "slug": "falling-stars", "page": "pages/screensavers/falling-stars.html", "number": "06", "title": "Falling Stars",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "quadraticCurveTo",
                 "createRadialGradient", "offscreen canvas", "drawImage", "depth", "parallax", "shooting star", "globalAlpha",
                 "localStorage", "display-mode"],
    "intro": [
        "A screensaver shows a picture that moves while you are away from the computer. In this one, four-pointed stars fall slowly at an angle through a purple and blue sky with soft nebulae. The near stars are larger and faster. Now and then, a shooting star goes across the sky.",
        "The screensaver has the same start, stop and settings as <a href=\"/tutorials/web/terminal/\">Terminal</a>, with different drawings. You can make it alone, or after Terminal. These are the new parts:",
        "<ul><li>A sky that the code draws one time, on a canvas that the page does not show.</li><li>A four-pointed star from four curves.</li><li>Depth: near stars that are larger and faster than far stars.</li><li>A movement at an angle, with <code>Math.sin</code> and <code>Math.cos</code>.</li><li>A shooting star with a tail that fades.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>falling-stars.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, three settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in <a href="/tutorials/web/terminal/">Terminal</a>. In fullscreen, the canvas fills the screen, and the mouse pointer is not visible.</p>
        """),
        ("Step 2: The direction", """
            <p>All the stars fall in the same direction, down and to the left. These constants give it:</p>
            <pre><code class="language-javascript">{{js:const ANGLE|const STAR_COLORS}}</code></pre>
            <p>The angle is 30 degrees from straight down. The direction is a vector with a length of 1. <code>Math.sin</code> of the angle gives the part to the side, and <code>Math.cos</code> gives the part down. The minus sign makes the side part go to the left.</p>
        """),
        ("Step 3: Near and far", """
            <p>This function makes a star:</p>
            <pre><code class="language-javascript">{{fn:makeFaller}}</code></pre>
            <p><code>depth</code> is 0 for a star far away and 1 for a near star. A near star is larger and faster. The size uses the square of the depth. For this reason, most stars are small, and few stars are large. The stars at different depths move at different speeds, so the sky looks deep. This is parallax.</p>
        """),
        ("Step 4: A sky that is drawn one time", """
            <p>The gradient and the nebulae of the sky never move. To draw them again in each frame is slow, because a radial gradient on all the screen takes much time. This function draws them one time, on a canvas of their own:</p>
            <pre><code class="language-javascript">{{fn:paintSky}}</code></pre>
            <p><code>document.createElement("canvas")</code> makes a canvas that the page does not show. Each nebula is a radial gradient from a soft color to clear. In each frame, <code>drawImage</code> copies this canvas onto the screen. A copy is very fast.</p>
            <p>The canvas has the pixel ratio of the screen, as the main canvas. For this reason, the sky stays sharp.</p>
        """),
        ("Step 5: Fall", """
            <p>This function moves the stars:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>Each star moves along the direction by its speed, and turns slowly. When a star goes out at the bottom or the left, the code makes a new star. This function puts it on the screen again:</p>
            <pre><code class="language-javascript">{{fn:reenter}}</code></pre>
            <p>The stars move down and to the left. For this reason, new stars must come in at the top and at the right. The chance of the top is the width divided by the sum of the width and the height. Then the stars come in evenly along the two edges.</p>
        """),
        ("Step 6: A four-pointed star", """
            <p>This function draws a star:</p>
            <pre><code class="language-javascript">{{fn:sparkle}}</code></pre>
            <p>The star has four points, at the top, the right, the bottom and the left. Four curves connect them. The control point of each curve is near the middle. For this reason, the sides curve in, and the points are sharp. <code>translate</code> and <code>rotate</code> move and turn the canvas, so the code draws each star at 0, 0.</p>
        """),
        ("Step 7: Draw a frame", """
            <p>This function draws a frame:</p>
            <pre><code class="language-javascript">{{fn:draw}}</code></pre>
            <ul>
              <li>The far stars are small dots. <code>globalAlpha</code> with <code>Math.sin</code> of the time makes each dot twinkle.</li>
              <li>Each star that falls has a soft glow from a radial gradient, and then the sharp star in its color.</li>
              <li>The shooting star is a line with a gradient from white to clear. The line becomes fainter, and after 0.9 seconds it goes away.</li>
            </ul>
            <p>In <code>update</code>, a new shooting star comes each 3 to 8 seconds, if the setting Shooting stars is on. It flies very fast, along the same direction as the other stars.</p>
        """),
        ("Step 8: Start and stop", """
            <p>The loop, the start, the stop, the wake lock and the settings are the same as in <a href="/tutorials/web/bubbles/">Bubbles</a> and <a href="/tutorials/web/terminal/">Terminal</a>. This is the loop:</p>
            <pre><code class="language-javascript">{{fn:frame}}</code></pre>
            <p>The setting Speed multiplies the time of each step. For this reason, the stars, the twinkle and the shooting stars become faster or slower together.</p>
        """),
    ],
    "test": [
        "Look at the preview. Make sure that the large stars fall faster than the small stars. All the stars must fall down and to the left.",
        "Wait for ten seconds. Make sure that a shooting star goes across the sky.",
        "Start the screensaver. Make sure that the sky fills the screen, and that the nebulae stay sharp.",
        "Turn off Shooting stars. Make sure that no shooting star comes.",
        "Set Amount to Many, and reload the page. Make sure that there are more stars, and that the setting stays.",
    ],
    "try": [
        "Add a planet with a ring, which moves very slowly across the sky.",
        "Give the stars a new direction, at random, each time that the screensaver starts.",
        "Make a star that the mouse pointer touches in the preview burst into sparks.",
    ],
    "app": "As an app, an old phone or tablet can show the stars all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately.",
}
