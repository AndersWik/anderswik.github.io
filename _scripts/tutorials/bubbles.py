"""The tutorial for bubbles. Build it with: python3 _scripts/make-tutorial.py bubbles"""

SPEC = {
    "slug": "bubbles", "page": "pages/screensavers/bubbles.html", "number": "05", "title": "Bubbles",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "createRadialGradient",
                 "createLinearGradient", "ellipse", "Math.pow", "Math.sin", "drift", "wobble", "light rays", "localStorage",
                 "display-mode"],
    "intro": [
        "A screensaver shows a picture that moves while you are away from the computer. In this one, bubbles of many sizes rise through blue water, and soft light rays come down from the surface. Like real bubbles, they drift from side to side as they rise. The large bubbles rise faster, and the shape of each bubble wobbles a little.",
        "The screensaver has the same start, stop and settings as <a href=\"/tutorials/web/terminal/\">Terminal</a>, with different drawings. You can make it alone, or after Terminal. These are the new parts:",
        "<ul><li>Many small bubbles and few large bubbles, from a power of a random number.</li><li>A movement to the sides with <code>Math.sin</code>.</li><li>A bubble that looks clear in the middle, from a radial gradient.</li><li>Light rays from a linear gradient that becomes clear.</li><li>A speed setting that makes all the animation faster or slower.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>bubbles.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, three settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>In fullscreen, the same canvas fills the screen, and <code>cursor: none</code> hides the mouse pointer. This is the CSS:</p>
            <pre><code class="language-css">{{css:canvas:fullscreen}}</code></pre>
            <p>The class <code>full</code> covers the window when the browser cannot show a canvas in fullscreen, as in <a href="/tutorials/web/terminal/">Terminal</a>.</p>
        """),
        ("Step 2: A bubble", """
            <p>Each bubble is an object with its position, its radius and its movement. This function makes a bubble:</p>
            <pre><code class="language-javascript">{{fn:makeBubble}}</code></pre>
            <ul>
              <li><code>Math.random()</code> gives all numbers from 0 to 1 with the same chance. <code>Math.pow</code> with 2.4 makes most of them small. For this reason, there are many small bubbles and few large bubbles.</li>
              <li>The speed increases with the radius. A large bubble rises faster than a small bubble.</li>
              <li><code>amp</code>, <code>freq</code> and <code>phase</code> set how far, how fast and from where the bubble drifts to the sides.</li>
              <li><code>aspect</code> makes some bubbles a little wider than they are high, and some a little narrower.</li>
            </ul>
        """),
        ("Step 3: The number of bubbles", """
            <p>A large screen must have more bubbles than a small preview. This function gives the number:</p>
            <pre><code class="language-javascript">{{fn:bubbleCount}}</code></pre>
            <p>The code gives one bubble for each 8000 square pixels, but a minimum of 30 and a maximum of 150. The setting Amount multiplies the number. This function makes the bubbles:</p>
            <pre><code class="language-javascript">{{fn:makeScene}}</code></pre>
            <p>At the start, the bubbles are at random heights. For this reason, the water is full immediately.</p>
        """),
        ("Step 4: Rise", """
            <p>This function moves the bubbles:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>Each bubble moves up by its speed. When it goes above the top, the code removes it, and adds new bubbles at the bottom. This function makes them:</p>
            <pre><code class="language-javascript">{{fn:respawn}}</code></pre>
            <p>Usually one bubble comes. Sometimes, 15 times in 100, a small cluster of three to five bubbles comes, near each other. Clusters can make too many bubbles. For this reason, <code>update</code> removes the extra bubbles, and adds bubbles if there are too few.</p>
        """),
        ("Step 5: Draw a bubble", """
            <p>This function draws a bubble:</p>
            <pre><code class="language-javascript">{{fn:drawBubble}}</code></pre>
            <ol>
              <li><code>Math.sin</code> of the time moves the bubble to the left and to the right, from <code>-amp</code> to <code>amp</code>. Each bubble has its own phase, so they do not move together.</li>
              <li>A second, faster <code>Math.sin</code> makes the bubble a little wider and lower, and then a little narrower and higher. This is the wobble.</li>
              <li>The radial gradient is almost clear in the middle, and brighter at the edge, as a real bubble.</li>
              <li>A thin bright edge, and a small white ellipse for the light that the bubble reflects.</li>
            </ol>
        """),
        ("Step 6: The water and the light rays", """
            <p>This function draws a frame:</p>
            <pre><code class="language-javascript">{{fn:draw}}</code></pre>
            <p>The water is a linear gradient from light blue at the top to dark blue at the bottom. Each light ray is a shape with four corners, narrow at the top and wide at the bottom. Its gradient goes from a little white to clear, so the ray fades. <code>Math.sin</code> of the time moves the top of each ray slowly, so the rays sway.</p>
        """),
        ("Step 7: The speed", """
            <p>The setting Speed changes the speed of all the animation. This is the bubbles, the drift and the wobble. This is the loop:</p>
            <pre><code class="language-javascript">{{fn:frame}}</code></pre>
            <p>The code multiplies the time of each step by the speed. Then it adds the time to <code>clock</code>, and draws with <code>clock</code>, not with the real time. For this reason, a slow speed also makes the drift and the wobble slow.</p>
        """),
        ("Step 8: Start and stop", """
            <p>The start, the stop, the wake lock and the settings are the same as in <a href="/tutorials/web/terminal/">Terminal</a>. This function starts the screensaver:</p>
            <pre><code class="language-javascript">{{js:async function startSaver|=}}</code></pre>
            <p>This function stops it after a key, a click, a tap or a large movement of the mouse, but not in the first half second:</p>
            <pre><code class="language-javascript">{{fn:wakeUp}}</code></pre>
        """),
    ],
    "test": [
        "Look at the preview. Make sure that the large bubbles rise faster than the small bubbles, and that they drift from side to side.",
        "Start the screensaver. Make sure that it fills the screen, and that the mouse pointer is not visible.",
        "Move the mouse a very small distance, and then more. Make sure that only the large movement stops the screensaver.",
        "Set Amount to Many, and then to Few. Make sure that the number of bubbles changes immediately.",
        "Set Speed to Slow. Make sure that the wobble and the light rays also become slow.",
        "Turn off Light rays, and reload the page. Make sure that the setting stays.",
    ],
    "try": [
        "Make a bubble pop with a small ring when it reaches the top.",
        "Add a few small fish that swim slowly across the water.",
        "Make the bubbles go around the mouse pointer in the preview.",
    ],
    "app": "As an app, an old phone or tablet can show the bubbles all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately.",
}
