"""The tutorial for forest-lights. Build it with: python3 _scripts/make-tutorial.py forest-lights"""

SPEC = {
    "slug": "forest-lights", "page": "pages/screensavers/forest-lights.html", "number": "07", "title": "Forest Lights",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "createLinearGradient",
                 "createRadialGradient", "addColorStop", "glow", "Math.sin", "Math.abs", "pulse", "localStorage",
                 "display-mode"],
    "intro": [
        "A screensaver shows a picture that moves while you are away from the computer. In this one, small lights that glow drift up through a warm evening sky in a forest, as pollen and fairy lights. They move from side to side, and their light becomes stronger and weaker.",
        "This is the shortest of the screensavers. It has the same start, stop and settings as <a href=\"/tutorials/web/terminal/\">Terminal</a> and <a href=\"/tutorials/web/bubbles/\">Bubbles</a>. These are the new parts:",
        "<ul><li>A sky from a gradient with four colors.</li><li>A soft round glow from a radial gradient.</li><li>A light that pulses, with <code>Math.abs</code> of <code>Math.sin</code>.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>forest-lights.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, two settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in <a href="/tutorials/web/terminal/">Terminal</a>.</p>
        """),
        ("Step 2: A light", """
            <p>Each light is an object with its position, its size and its movement. This function makes a light:</p>
            <pre><code class="language-javascript">{{fn:makeMote}}</code></pre>
            <p><code>vy</code> is the speed up, in pixels for each second. <code>amp</code>, <code>freq</code> and <code>phase</code> set how far, how fast and from where the light drifts to the sides. This function makes all the lights:</p>
            <pre><code class="language-javascript">{{fn:makeScene}}</code></pre>
            <p>The code gives one light for each 20000 square pixels, but a minimum of 20 and a maximum of 70. The setting Amount multiplies the number.</p>
        """),
        ("Step 3: Drift up", """
            <p>This function moves the lights:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>Each light moves up by its speed. When it goes above the top, it comes in again at the bottom, at a new random x. The movement to the sides is not in <code>update</code>. The code calculates it from the time when it draws.</p>
        """),
        ("Step 4: Draw the sky and the lights", """
            <p>This function draws a frame:</p>
            <pre><code class="language-javascript">{{fn:draw}}</code></pre>
            <ol>
              <li>The sky is a linear gradient with four color stops. They are blue green at the top, light green, warm yellow and green at the bottom.</li>
              <li><code>Math.sin</code> of the time moves each light from side to side.</li>
              <li><code>Math.abs(Math.sin(...))</code> goes from 0 to 1 and back to 0, always positive. The alpha goes from 0.4 to 1. For this reason, the light pulses.</li>
              <li>The glow is a radial gradient from a light yellow to clear, at four times the radius of the light. <code>fillRect</code> fills only the square around the light, because the gradient is clear outside the circle.</li>
            </ol>
        """),
        ("Step 5: Start and stop", """
            <p>The loop, the start, the stop, the wake lock and the settings are the same as in <a href="/tutorials/web/bubbles/">Bubbles</a>. This is the loop:</p>
            <pre><code class="language-javascript">{{fn:frame}}</code></pre>
            <p>This function starts the screensaver:</p>
            <pre><code class="language-javascript">{{js:async function startSaver|=}}</code></pre>
        """),
    ],
    "test": [
        "Look at the preview. Make sure that the lights drift up and from side to side, and pulse.",
        "Start the screensaver. Make sure that the sky fills the screen, and that the mouse pointer is not visible.",
        "Push a key. Make sure that the screensaver stops, and that the preview returns.",
        "Set Amount to Many and Speed to Fast. Reload the page. Make sure that the settings stay.",
    ],
    "try": [
        "Add dark trees at the bottom of the screen, as a shape with many points.",
        "Make a few lights green, as fireflies, which blink on and off.",
        "Make the sky change slowly from evening to night, and back again.",
    ],
    "app": "As an app, an old phone or tablet can show the lights all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately.",
}
