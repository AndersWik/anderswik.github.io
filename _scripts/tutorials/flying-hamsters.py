"""The tutorial for flying-hamsters. Build it with: python3 _scripts/make-tutorial.py flying-hamsters"""

SPEC = {
    "slug": "flying-hamsters", "page": "pages/screensavers/flying-hamsters.html", "number": "02", "title": "Flying Hamsters",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "devicePixelRatio",
                 "requestAnimationFrame", "depth", "drawing order", "sine wave", "translate", "scale", "localStorage",
                 "display-mode"],
    "intro": [
        "A screensaver shows a picture that moves while you are away from the computer. In this one, Syrian hamsters fly across a night sky. Each hamster runs in a clear hamster ball. Seeds and pieces of carrot fly with them. Move the mouse, push a key or tap the screen, and the screensaver stops.",
        "The animation loop comes from <a href=\"/tutorials/web/paddle/\">Paddle</a>, and the drawing with <code>translate</code> and <code>rotate</code> from <a href=\"/tutorials/web/puffin/\">Puffin</a>. It is the same screensaver as <a href=\"/tutorials/web/flying-blenders/\">Flying Blenders</a>, with different drawings. You can make it alone, or after Flying Blenders. These are the new parts:",
        "<ul><li>A canvas that fills the screen, and stays sharp on all screens.</li><li>Items far away that are smaller and slower, so the sky looks deep.</li><li>A ball in front of and behind the hamster.</li><li>Air slots that turn, so the ball seems to roll.</li><li>Legs that move in turns, so the hamster seems to run.</li><li>A wake lock that keeps the screen on.</li><li>Events that stop the screensaver, but not by accident.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>flying-hamsters.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, three settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>In fullscreen, the same canvas fills the screen. The pseudo-class <code>:fullscreen</code> sets its size, and <code>cursor: none</code> hides the mouse pointer:</p>
            <pre><code class="language-css">{{css:canvas:fullscreen}}</code></pre>
            <p>Safari on an iPhone cannot show a canvas in fullscreen. For this reason, the code adds the class <code>full</code>, and the canvas covers the window. This is the CSS for that class:</p>
            <pre><code class="language-css">{{css:canvas.full}}</code></pre>
        """),
        ("Step 2: A sharp canvas of all sizes", """
            <p>A canvas has two sizes. The CSS size is the size on the screen. The attributes <code>width</code> and <code>height</code> give the number of pixels in the drawing. On a phone, one CSS pixel is two or three pixels of the screen. If the canvas has only one pixel for each CSS pixel, the drawing is not sharp. This function sets the two sizes:</p>
            <pre><code class="language-javascript">{{fn:resize}}</code></pre>
            <p><code>setTransform</code> multiplies all the drawing by the pixel ratio. For this reason, the code draws in CSS pixels, and does not use the ratio again. The variable <code>scale</code> makes the hamsters larger on a large screen. It is 1 when the shorter side of the canvas is 430 pixels.</p>
        """),
        ("Step 3: Near and far", """
            <p>Each hamster and each treat is a flyer. A flyer has a random depth from 0.45 to 1. Depth 1 is near, and smaller values are far away. This function makes one flyer:</p>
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
        ("Step 6: A hamster in a ball", """
            <p>The code draws a hamster ball round its middle, at the position 0, 0. <code>translate</code> moves it to the flyer, and <code>scale</code> makes it the correct size. The bob is a sine wave, so the ball goes slowly up and down. This is the start of the function:</p>
            <pre><code class="language-javascript">{{js:function drawHamster|ctx.scale(}}</code></pre>
            <p>A ball has a back and a front. The code draws the back of the ball first, then the hamster, and then the front of the ball. For this reason, the hamster is in the ball, not on top of it. This code draws the back of the ball and the hamster:</p>
            <pre><code class="language-javascript">{{js:// The back of the ball|ctx.restore();}}</code></pre>
            <p>The hamster sits low in the ball, because it runs on the bottom of the ball. <code>save</code> and <code>restore</code> keep its <code>translate</code> and <code>rotate</code> away from the ball.</p>
        """),
        ("Step 7: A ball that rolls", """
            <p>A clear ball does not seem to turn. The air slots show the turn. Each slot is a short arc. The start angle of the arcs uses the phase, so the slots move round the ball. The angle becomes smaller with time, so the ball turns to the left, in the same direction as the flight. This code draws the slots:</p>
            <pre><code class="language-javascript">{{js:// The front of the ball|ctx.lineCap = "butt";}}</code></pre>
            <p>After the slots, the code draws the rim of the ball and a white shine at the top left.</p>
        """),
        ("Step 8: A Syrian hamster", """
            <p>A Syrian hamster has golden fur, a cream belly, full cheeks and round ears. The code draws the parts from the back to the front. The legs on the far side come first, then the body and the head. The legs on the near side come last. This function draws the hamster:</p>
            <pre><code class="language-javascript">{{fn:drawHamsterBody}}</code></pre>
            <p>The variable <code>step</code> is a sine wave. The near legs move in one direction when the far legs move in the other direction. For this reason, the legs move in turns, as when a hamster runs. A gradient makes the back darker than the sides, as on a real Syrian hamster.</p>
        """),
        ("Step 9: Start the screensaver", """
            <p>A browser permits <code>requestFullscreen</code> only after a click or a key. For this reason, the button Start screensaver calls it. If the browser does not have it, or does not permit it, the code adds the class <code>full</code>. This function starts the screensaver:</p>
            <pre><code class="language-javascript">{{js:async function startSaver|=}}</code></pre>
            <p>A wake lock keeps the screen on. Without it, the computer or the phone can turn off the screen. Not all browsers have a wake lock, so the code uses it only if <code>navigator.wakeLock</code> exists.</p>
            <p>When you hide the tab, the browser removes the wake lock. This listener asks for it again:</p>
            <pre><code class="language-javascript">{{js:document.addEventListener("visibilitychange"|});}}</code></pre>
        """),
        ("Step 10: Stop it, but not by accident", """
            <p>Each key, click, tap or movement of the mouse stops the screensaver. But the click on the button and the change to fullscreen can move the mouse a little. For this reason, the code ignores the first half second. Also, a movement of the mouse must be more than 12 pixels. This function stops the screensaver:</p>
            <pre><code class="language-javascript">{{fn:wakeUp}}</code></pre>
            <p>This loop adds the function to five events:</p>
            <pre><code class="language-javascript">{{js:for (const type of|}}}</code></pre>
            <p>When the user pushes Esc, the browser closes fullscreen itself. This listener then stops the screensaver:</p>
            <pre><code class="language-javascript">{{js:document.addEventListener("fullscreenchange"|});}}</code></pre>
        """),
        ("Step 11: Settings that stay", """
            <p>The settings are in <code>localStorage</code>. A private window can block the storage, so the code uses <code>try</code> and <code>catch</code>. This function reads the settings:</p>
            <pre><code class="language-javascript">{{fn:loadSettings}}</code></pre>
            <p><code>Object.assign</code> copies the saved values over the default values. If a new version adds a setting, the old saved settings do not have it. Then the default value stays.</p>
        """),
    ],
    "test": [
        "Start the screensaver. Make sure that it fills the screen, and that the mouse pointer is not visible.",
        "Move the mouse a very small distance, and then more. Make sure that the small movement does not stop the screensaver, and that the large movement stops it.",
        "Start it again, and push Esc. Then do the same with a letter key. Make sure that each key stops the screensaver, and that the preview returns.",
        "Look at a near ball. Make sure that the air slots turn to the left, and that the legs of the hamster move.",
        "Open the page on a phone, and start the screensaver. Wait some minutes. Make sure that the screen stays on.",
        "Change the settings, and reload the page. Make sure that the settings stay.",
        "Make the window narrow, and then wide. Make sure that the hamsters stay sharp, and that they enter from the top and from the right.",
    ],
    "try": [
        "Start the screensaver when nobody moves the mouse or pushes a key for one minute. Use <code>setTimeout</code>, and start the time again at each event. A browser does not permit fullscreen without a click, so use the class <code>full</code>.",
        "Add a different animal, like a mouse on a wheel.",
        "Make a hamster stop sometimes, and clean its face with its paws.",
        "Show a clock that moves slowly across the screen, so you can see the time from far away.",
        "Give the flyers a new direction at each start.",
    ],
    "app": "As an app, an old phone or tablet can show the hamsters all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately.",
}
