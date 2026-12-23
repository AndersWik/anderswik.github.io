"""The tutorial for flying-blenders. Build it with: python3 _scripts/make-tutorial.py flying-blenders"""

SPEC = {
    "slug": "flying-blenders", "page": "pages/screensavers/flying-blenders.html", "number": "01", "title": "Flying Blenders",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "devicePixelRatio",
                 "requestAnimationFrame", "depth", "clip", "Path2D", "translate", "rotate", "localStorage",
                 "display-mode"],
    "intro": [
        "A screensaver shows a picture that moves while you are away from the computer. In this one, blenders full of smoothie fly across a night sky. Each blender has a small rotor on the lid. Pieces of fruit fly with them. Move the mouse, push a key or tap the screen, and the screensaver stops.",
        "The animation loop comes from <a href=\"/tutorials/web/paddle/\">Paddle</a>, and the drawing with <code>translate</code> and <code>rotate</code> from <a href=\"/tutorials/web/puffin/\">Puffin</a>. These are the new parts:",
        "<ul><li>A canvas that fills the screen, and stays sharp on all screens.</li><li>Items far away that are smaller and slower, so the sky looks deep.</li><li>A clip path that keeps the smoothie in the glass.</li><li>A wake lock that keeps the screen on.</li><li>Events that stop the screensaver, but not by accident.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>flying-blenders.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, three settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>In fullscreen, the same canvas fills the screen. The pseudo-class <code>:fullscreen</code> sets its size, and <code>cursor: none</code> hides the mouse pointer:</p>
            <pre><code class="language-css">{{css:canvas:fullscreen}}</code></pre>
            <p>Safari on an iPhone cannot show a canvas in fullscreen. For this reason, the code adds the class <code>full</code>, and the canvas covers the window. This is the CSS for that class:</p>
            <pre><code class="language-css">{{css:canvas.full}}</code></pre>
        """),
        ("Step 2: A sharp canvas of all sizes", """
            <p>A canvas has two sizes. The CSS size is the size on the screen. The attributes <code>width</code> and <code>height</code> give the number of pixels in the drawing. On a phone, one CSS pixel is two or three pixels of the screen. If the canvas has only one pixel for each CSS pixel, the drawing is not sharp. This function sets the two sizes:</p>
            <pre><code class="language-javascript">{{fn:resize}}</code></pre>
            <p><code>setTransform</code> multiplies all the drawing by the pixel ratio. For this reason, the code draws in CSS pixels, and does not use the ratio again. The variable <code>scale</code> makes the blenders larger on a large screen. It is 1 when the shorter side of the canvas is 430 pixels.</p>
        """),
        ("Step 3: Near and far", """
            <p>Each blender and each piece of fruit is a flyer. A flyer has a random depth from 0.45 to 1. Depth 1 is near, and smaller values are far away. This function makes one flyer:</p>
            <pre><code class="language-javascript">{{fn:newFlyer}}</code></pre>
            <p>A flyer far away is smaller and slower. The code also draws it first, so the near flyers go in front of it. This function makes all the flyers, and sorts them by depth:</p>
            <pre><code class="language-javascript">{{fn:makeFlyers}}</code></pre>
        """),
        ("Step 4: Fly across the screen", """
            <p>All the flyers move in the same direction, down and to the left. Each step moves a flyer by its speed, multiplied by the time from the last step. This function moves the flyers:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>When a flyer goes off the screen at the left or at the bottom, it moves to the top or to the right side. Its new position is random. For this reason, the flyers never fly in a fixed pattern. This function moves the flyer:</p>
            <pre><code class="language-javascript">{{fn:wrap}}</code></pre>
            <p>The width and the height choose the edge. On a wide screen, more flyers enter at the top, because the top edge is longer.</p>
        """),
        ("Step 5: The loop", """
            <p>The browser gives the time to the function <code>frame</code>. When you hide the tab, the browser stops the loop. When the tab shows again, the time from the last step can be many minutes. For this reason, the code uses a maximum of a quarter of a second, and the flyers do not jump. This is the loop:</p>
            <pre><code class="language-javascript">{{fn:frame}}</code></pre>
        """),
        ("Step 6: Draw a blender", """
            <p>The code draws a blender round its middle, at the position 0, 0. <code>translate</code> moves it to the flyer. <code>scale</code> makes it the correct size, and <code>rotate</code> tilts it a little. The bob is a sine wave, so the blender goes slowly up and down. This is the start of the function:</p>
            <pre><code class="language-javascript">{{js:function drawBlender|ctx.rotate(}}</code></pre>
            <p>The smoothie must stay in the glass, also when its surface moves. A <code>Path2D</code> keeps the shape of the jar. After <code>ctx.clip(jar)</code>, the canvas draws only in that shape. This code draws the smoothie:</p>
            <pre><code class="language-javascript">{{js:// The smoothie in the jar|ctx.restore();}}</code></pre>
            <p><code>restore</code> removes the clip. Then the code draws the glass, the handle and the base on top of the smoothie.</p>
        """),
        ("Step 7: A rotor that turns", """
            <p>A real rotor turns too fast to see. The code shows a pale disk for the blur, and one line for the two blades. The length of the line is the cosine of the time. For this reason, the blades become shorter and longer, as when they turn towards you and away. This function draws the rotor:</p>
            <pre><code class="language-javascript">{{fn:drawRotor}}</code></pre>
        """),
        ("Step 8: Start the screensaver", """
            <p>A browser permits <code>requestFullscreen</code> only after a click or a key. For this reason, the button Start screensaver calls it. If the browser does not have it, or does not permit it, the code adds the class <code>full</code>. This function starts the screensaver:</p>
            <pre><code class="language-javascript">{{js:async function startSaver|=}}</code></pre>
            <p>A wake lock keeps the screen on. Without it, the computer or the phone can turn off the screen. Not all browsers have a wake lock, so the code uses it only if <code>navigator.wakeLock</code> exists.</p>
            <p>When you hide the tab, the browser removes the wake lock. This listener asks for it again:</p>
            <pre><code class="language-javascript">{{js:document.addEventListener("visibilitychange"|});}}</code></pre>
        """),
        ("Step 9: Stop it, but not by accident", """
            <p>Each key, click, tap or movement of the mouse stops the screensaver. But the click on the button and the change to fullscreen can move the mouse a little. For this reason, the code ignores the first half second. Also, a movement of the mouse must be more than 12 pixels. This function stops the screensaver:</p>
            <pre><code class="language-javascript">{{fn:wakeUp}}</code></pre>
            <p>This loop adds the function to five events:</p>
            <pre><code class="language-javascript">{{js:for (const type of|}}}</code></pre>
            <p>When the user pushes Esc, the browser closes fullscreen itself. This listener then stops the screensaver:</p>
            <pre><code class="language-javascript">{{js:document.addEventListener("fullscreenchange"|});}}</code></pre>
        """),
        ("Step 10: Settings that stay", """
            <p>The settings are in <code>localStorage</code>. A private window can block the storage, so the code uses <code>try</code> and <code>catch</code>. This function reads the settings:</p>
            <pre><code class="language-javascript">{{fn:loadSettings}}</code></pre>
            <p><code>Object.assign</code> copies the saved values over the default values. If a new version adds a setting, the old saved settings do not have it. Then the default value stays.</p>
        """),
    ],
    "test": [
        "Start the screensaver. Make sure that it fills the screen, and that the mouse pointer is not visible.",
        "Move the mouse a very small distance, and then more. Make sure that the small movement does not stop the screensaver, and that the large movement stops it.",
        "Start it again, and push Esc. Then do the same with a letter key. Make sure that each key stops the screensaver, and that the preview returns.",
        "Open the page on a phone, and start the screensaver. Wait some minutes. Make sure that the screen stays on.",
        "Change the settings, and reload the page. Make sure that the settings stay.",
        "Make the window narrow, and then wide. Make sure that the blenders stay sharp, and that they enter from the top and from the right.",
    ],
    "try": [
        "Start the screensaver when nobody moves the mouse or pushes a key for one minute. Use <code>setTimeout</code>, and start the time again at each event. A browser does not permit fullscreen without a click, so use the class <code>full</code>.",
        "Add a different kitchen machine, like a kettle with steam.",
        "Show a clock that moves slowly across the screen, so you can see the time from far away.",
        "Give the flyers a new direction at each start.",
    ],
    "app": "As an app, an old phone or tablet can show the blenders all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately.",
}
