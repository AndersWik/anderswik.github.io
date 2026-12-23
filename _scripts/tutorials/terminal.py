"""The tutorial for terminal. Build it with: python3 _scripts/make-tutorial.py terminal"""

SPEC = {
    "slug": "terminal", "page": "pages/screensavers/terminal.html", "number": "03", "title": "Terminal",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "devicePixelRatio",
                 "requestAnimationFrame", "fillText", "monospace", "katakana", "code rain", "shadowBlur", "localStorage",
                 "display-mode"],
    "intro": [
        "A screensaver shows a picture that moves while you are away from the computer. In this one, columns of green characters fall down a black screen. In some columns, a light moves down through the characters and makes them almost white. Move the mouse, push a key or tap the screen, and the screensaver stops.",
        "The animation loop comes from <a href=\"/tutorials/web/paddle/\">Paddle</a>. The screensaver has the same start, stop and settings as <a href=\"/tutorials/web/flying-blenders/\">Flying Blenders</a>, with different drawings. You can make it alone, or after Flying Blenders. These are the new parts:",
        "<ul><li>A canvas that fills the screen, and stays sharp on all screens.</li><li>Columns of text on a grid, with streams of different lengths and speeds.</li><li>A light that moves through a column, with a smooth change of color.</li><li>A wake lock that keeps the screen on.</li><li>Events that stop the screensaver, but not by accident.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>terminal.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, three settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>In fullscreen, the same canvas fills the screen. The pseudo-class <code>:fullscreen</code> sets its size, and <code>cursor: none</code> hides the mouse pointer:</p>
            <pre><code class="language-css">{{css:canvas:fullscreen}}</code></pre>
            <p>Safari on an iPhone cannot show a canvas in fullscreen. For this reason, the code adds the class <code>full</code>, and the canvas covers the window. This is the CSS for that class:</p>
            <pre><code class="language-css">{{css:canvas.full}}</code></pre>
        """),
        ("Step 2: A sharp canvas of all sizes", """
            <p>A canvas has two sizes. The CSS size is the size on the screen. The attributes <code>width</code> and <code>height</code> give the number of pixels in the drawing. On a phone, one CSS pixel is two or three pixels of the screen. If the canvas has only one pixel for each CSS pixel, the drawing is not sharp. This function sets the two sizes:</p>
            <pre><code class="language-javascript">{{fn:resize}}</code></pre>
            <p><code>setTransform</code> multiplies all the drawing by the pixel ratio. For this reason, the code draws in CSS pixels, and does not use the ratio again. After each change of size, the code makes the columns again, because the number of columns and rows changes.</p>
        """),
        ("Step 3: Columns on a grid", """
            <p>The screen is a grid of squares. The size of a square is the size of the font. Each column has its characters, one for each row, and one stream. This function makes the columns:</p>
            <pre><code class="language-javascript">{{fn:makeColumns}}</code></pre>
            <p>At the start, the streams are at random positions on the screen. For this reason, the screen is full immediately, and does not start empty.</p>
        """),
        ("Step 4: Streams of different lengths", """
            <p>A stream has a head, a length and a speed. The head falls down the column, and the stream is the characters above the head. Each new stream has a random length from 25 to 125 characters, and a random speed. This function starts a new stream in a column:</p>
            <pre><code class="language-javascript">{{fn:newStream}}</code></pre>
            <p>A new stream starts a short random distance above the screen. For this reason, the streams do not all start together, but few columns stay empty. About 3 streams in 10 have a light. The value of <code>light</code> is the position of the light in the stream, and <code>null</code> is no light.</p>
        """),
        ("Step 5: Fall", """
            <p>Each step moves the head down by its speed, multiplied by the time from the last step. When the head goes into a new row, that row receives a new character. Now and then, a character in the stream also changes. When all the stream is below the screen, a new stream starts at the top. This function moves the streams:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>The light moves 2.5 times faster than the stream. It goes from the tail to the head, and then starts again at the tail. For this reason, the light moves down through the column, also when the column itself moves slowly.</p>
        """),
        ("Step 6: The light", """
            <p>The light is brightest at its middle, and becomes weaker at each side. A bell curve gives this shape. <code>Math.exp</code> of the negative square of the distance is 1 at the middle, and goes smoothly to 0. This function gives the brightness of a character:</p>
            <pre><code class="language-javascript">{{fn:lightAt}}</code></pre>
            <p>The brightness changes the color from green to almost white. This function mixes the two colors:</p>
            <pre><code class="language-javascript">{{fn:mix}}</code></pre>
        """),
        ("Step 7: Draw the characters", """
            <p>Each frame, the code fills the screen with black and draws all the streams again. In a stream, <code>k</code> is the distance from the head. The characters near the tail fade, because their alpha becomes smaller. A character in the light is never faded, and receives a glow from <code>shadowBlur</code>. This function draws the screen:</p>
            <pre><code class="language-javascript">{{fn:draw}}</code></pre>
            <p><code>shadowBlur</code> is slow. For this reason, the code uses it only for the bright characters, and sets it to 0 for all the other characters. With <code>textAlign = "center"</code>, a narrow character like 1 stays in the middle of its column.</p>
        """),
        ("Step 8: The loop", """
            <p>The browser gives the time to the function <code>frame</code>. When you hide the tab, the browser stops the loop. When the tab shows again, the time from the last step can be many minutes. For this reason, the code uses a maximum of a quarter of a second, and the streams do not jump. This is the loop:</p>
            <pre><code class="language-javascript">{{fn:frame}}</code></pre>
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
        "Look at the columns with a light. Make sure that the light moves down, and that the characters become almost white in it.",
        "Change Characters to Katakana, and then to Letters. Make sure that the columns change immediately.",
        "Open the page on a phone, and start the screensaver. Wait some minutes. Make sure that the screen stays on.",
        "Change the settings, and reload the page. Make sure that the settings stay.",
        "Make the window narrow, and then wide. Make sure that the characters stay sharp, and that the columns fill all the width.",
    ],
    "try": [
        "Start the screensaver when nobody moves the mouse or pushes a key for one minute. Use <code>setTimeout</code>, and start the time again at each event. A browser does not permit fullscreen without a click, so use the class <code>full</code>.",
        "Add a setting for the color, like amber or blue, as on old terminals.",
        "Show a word in the middle of the screen, one character at a time, as when somebody types it.",
        "Show a clock that moves slowly across the screen, so you can see the time from far away.",
        "Give the flyers a new direction at each start.",
    ],
    "app": "As an app, an old phone or tablet can show the columns all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately.",
}
