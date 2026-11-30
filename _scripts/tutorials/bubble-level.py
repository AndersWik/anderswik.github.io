"""The tutorial for bubble-level. Build it with: python3 _scripts/make-tutorial.py bubble-level"""

SPEC = {
    "slug": "bubble-level", "number": "01", "title": "Bubble level",
    "page": "pages/tools/bubble-level.html",
    "chapter": "05", "chapter_title": "Phone sensors",
    "keywords": ["javascript", "deviceorientation", "sensor", "tilt", "beta", "gamma", "requestPermission", "async", "await", "smoothing", "localStorage", "vibrate", "screen.orientation", "transform"],
    "open": "<a href=\"/assets/tutorials/bubble-level.html\">Open the finished page</a> (on a phone, a computer has no tilt sensor)",
    "keep_finished": True,
    "intro": [
        "A bubble level for your phone: lay it on a table and the bubble floats to the high side, just like the air bubble in a real level. The new ideas are reading the phone's tilt sensor with the <code>deviceorientation</code> event, asking for permission on iPhone, and smoothing a shaky signal.",
        "{{open}}",
        "Read the <a href=\"/tutorials/web/egg-clock/\">Egg clock</a> first. It explains keeping state in variables.",
    ],
    "steps": [
        ("The state", """
            <pre><code class="language-javascript">const MAX_ANGLE = 10;     // the bubble touches the edge at this many degrees
            const LEVEL_ANGLE = 0.5;  // closer to flat than this counts as level
            const SMOOTHING = 0.2;    // 1 = no smoothing, smaller = calmer but slower
            const STORAGE_KEY = "bubble-level-offset";

            let tiltX = 0;            // the tilt, smoothed, in degrees
            let tiltY = 0;
            let offsetX = 0;          // the tilt saved by Calibrate
            let offsetY = 0;
            let started = false;      // true once the sensor is on
            let wasLevel = false;     // so we only buzz once when it gets level
            let gotReading = false;   // true when the sensor has sent anything</code></pre>
        """),
        ("Step 1: The page", """
            <p>Create <code>bubble-level.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The level is a round <code>div</code> with a small ring in the middle and the bubble on top:</p>
            <pre><code class="language-html">&lt;h1&gt;Bubble level&lt;/h1&gt;
            &lt;p id="message"&gt;Lay your phone on a surface and press Start.&lt;/p&gt;

            &lt;div id="vial" class="vial"&gt;
              &lt;div class="ring"&gt;&lt;/div&gt;
              &lt;div id="bubble" class="bubble"&gt;&lt;/div&gt;
            &lt;/div&gt;

            &lt;div class="angles"&gt;
              &lt;p&gt;X &lt;span id="angle-x"&gt;0.0°&lt;/span&gt;&lt;/p&gt;
              &lt;p&gt;Y &lt;span id="angle-y"&gt;0.0°&lt;/span&gt;&lt;/p&gt;
            &lt;/div&gt;

            &lt;div class="buttons"&gt;
              &lt;button type="button" id="button-start"&gt;Start&lt;/button&gt;
              &lt;button type="button" id="button-calibrate"&gt;Calibrate&lt;/button&gt;
              &lt;button type="button" id="button-reset"&gt;Reset&lt;/button&gt;
            &lt;/div&gt;</code></pre>
            <pre><code class="language-css">h1::after {
                content: "";
                display: block;
                width: 48px;
                height: 3px;
                margin: 10px auto 0;
                background-color: #e8b455;
                border-radius: 2px;
            }

            .vial {
                position: relative;
                width: 280px;
                max-width: 100%;
                aspect-ratio: 1;
                margin: 0 auto;
                border-radius: 50%;
                background: #c9df7a;
                border: 6px solid #333;
                overflow: hidden;
            }

            .ring,
            .bubble {
                position: absolute;
                left: 50%;
                top: 50%;
                border-radius: 50%;
            }

            .ring {
                width: 22%;
                height: 22%;
                border: 2px solid #333;
                transform: translate(-50%, -50%);
            }

            .bubble {
                width: 18%;
                height: 18%;
                margin: -9% 0 0 -9%;
                background: rgba(255, 255, 255, 0.8);
            }

            .vial.level {
                border-color: green;
            }</code></pre>
            <p><code>h1::after</code> adds a short line under the heading without any extra HTML. A <code>::after</code> element needs <code>content</code>, even an empty one, to show up.</p>
            <p><code>aspect-ratio: 1</code> makes the height the same as the width, and <code>border-radius: 50%</code> makes the square a circle. <code>left: 50%; top: 50%</code> puts the ring's and the bubble's top left corner in the middle. The ring moves back by half its size with <code>transform</code>. The bubble does the same with a negative <code>margin</code>, because we will use its <code>transform</code> to move it around. A percentage margin is a percentage of the width, which here is also the height.</p>
        """),
        ("Step 2: Read the tilt", """
            <p>A phone sends a <code>deviceorientation</code> event many times a second. It has three angles in degrees:</p>
            <ul>
                <li><code>beta</code>: tilt from front to back. Positive when the top edge is up. 90 when the phone stands up.</li>
                <li><code>gamma</code>: tilt from left to right. Positive when the right edge is down.</li>
                <li><code>alpha</code>: which way the phone points, like a compass. A level doesn't need it.</li>
              </ul>
            <pre><code class="language-javascript">function onOrientation(event) {
                if (event.beta === null || event.gamma === null) {
                    return;
                }
                gotReading = true;
                tiltX = tiltX + (event.gamma - tiltX) * SMOOTHING;
                tiltY = tiltY + (event.beta - tiltY) * SMOOTHING;
                draw();
            }</code></pre>
            <p>So <code>tiltX</code> and <code>tiltY</code> point to the low side: right and down on the screen are positive, the same way as screen coordinates.</p>
            <p>The sensor is noisy, and a bubble that jumps a little on every reading is hard to read. <strong>Smoothing</strong> fixes that: instead of jumping to the new reading, we only move a fifth of the way there. A few readings later we are almost there, but the small shakes cancel out. This is called a low-pass filter. Try <code>SMOOTHING = 1</code> to see the difference.</p>
        """),
        ("Step 3: Ask for the sensor", """
            <p>On iPhone and iPad a page must ask before it can read the sensor, and it may only ask after a click. <code>DeviceOrientationEvent.requestPermission</code> only exists there, so we check for it first:</p>
            <pre><code class="language-javascript">async function start() {
                if (started) {
                    return;
                }
                if (!window.DeviceOrientationEvent) {
                    message.textContent = "This browser has no tilt sensor. Open the page on a phone.";
                    return;
                }
                if (typeof DeviceOrientationEvent.requestPermission === "function") {
                    try {
                        const answer = await DeviceOrientationEvent.requestPermission();
                        if (answer !== "granted") {
                            message.textContent = "No permission to read the tilt sensor.";
                            return;
                        }
                    } catch (error) {
                        message.textContent = "Could not ask for the tilt sensor: " + error.message;
                        return;
                    }
                }
                window.addEventListener("deviceorientation", onOrientation);
                started = true;
                startButton.disabled = true;
                message.textContent = "Lay your phone on a surface.";

                setTimeout(function () {
                    if (!gotReading) {
                        message.textContent = "No tilt sensor found. Open the page on a phone.";
                    }
                }, 2000);
            }</code></pre>
            <p><code>requestPermission()</code> shows a question to the user, and the answer comes later. It returns a <em>promise</em>. <code>await</code> waits for the answer without freezing the page, and a function that uses <code>await</code> must be marked <code>async</code>. If something goes wrong, <code>await</code> throws an error, so it is inside <code>try</code> and <code>catch</code>.</p>
            <p>Many computers have <code>DeviceOrientationEvent</code> but no sensor, so the event never comes. The <code>setTimeout</code> tells the user after two seconds of silence.</p>
            <p>The sensor only works on a page served over <code>https://</code> (or <code>localhost</code>). Opened as a file, the page can't read it.</p>
        """),
        ("Step 4: Move the bubble", """
            <pre><code class="language-javascript">function draw() {
                const tilt = toScreen(tiltX - offsetX, tiltY - offsetY);

                // The bubble goes to the high side: the other way from the tilt.
                let bx = -tilt.x / MAX_ANGLE;
                let by = -tilt.y / MAX_ANGLE;

                // Keep the bubble inside the circle.
                const distance = Math.hypot(bx, by);
                if (distance &gt; 1) {
                    bx = bx / distance;
                    by = by / distance;
                }

                const room = (vial.clientWidth - bubble.offsetWidth) / 2;
                bubble.style.transform = `translate(${bx * room}px, ${by * room}px)`;

                angleXText.textContent = tilt.x.toFixed(1) + "°";
                angleYText.textContent = tilt.y.toFixed(1) + "°";
            }</code></pre>
            <p>Dividing by <code>MAX_ANGLE</code> gives a number from -1 to 1 when the tilt is within 10 degrees. Then we multiply it by <code>room</code>, how far the bubble can move from the middle in pixels.</p>
            <p>If we only limited <code>bx</code> and <code>by</code> to -1 and 1 each, the bubble could go into the corners of a square, outside the circle. <code>Math.hypot(bx, by)</code> is the distance from the middle (Pythagoras). If it is more than 1, we divide both by it, which keeps the direction but puts the bubble right at the edge.</p>
        """),
        ("Step 5: When the screen turns", """
            <p><code>beta</code> and <code>gamma</code> are measured on the phone, not on the screen. When the phone turns to landscape, the screen turns but the phone's left-right is now the screen's up-down. <code>screen.orientation.angle</code> says how far the screen has turned (0, 90, 180 or 270), and we turn the tilt back by that much:</p>
            <pre><code class="language-javascript">function toScreen(x, y) {
                const angle = (screen.orientation ? screen.orientation.angle : window.orientation || 0) * Math.PI / 180;
                return {
                    x: x * Math.cos(angle) + y * Math.sin(angle),
                    y: -x * Math.sin(angle) + y * Math.cos(angle)
                };
            }</code></pre>
            <p>This is the usual formula for turning a point around the middle. <code>Math.cos</code> and <code>Math.sin</code> want radians, so degrees are multiplied by <code>Math.PI / 180</code>. At 90 degrees it gives <code>x = y</code> and <code>y = -x</code>. Older iPhones have no <code>screen.orientation</code>, but have <code>window.orientation</code> instead.</p>
        """),
        ("Step 6: Show when it is level", """
            <p>Add this to the end of <code>draw()</code>:</p>
            <pre><code class="language-javascript">const level = Math.abs(tilt.x) &lt; LEVEL_ANGLE &amp;&amp; Math.abs(tilt.y) &lt; LEVEL_ANGLE;
            vial.classList.toggle("level", level);
            if (level &amp;&amp; !wasLevel &amp;&amp; navigator.vibrate) {
                navigator.vibrate(40);
            }
            wasLevel = level;</code></pre>
            <p><code>classList.toggle("level", level)</code> adds the class when <code>level</code> is true and removes it when it is false, so the border turns green. <code>navigator.vibrate(40)</code> buzzes for 40 milliseconds on phones that can. <code>wasLevel</code> makes it buzz once when it gets level, not on every reading while it stays level.</p>
        """),
        ("Step 7: Calibrate", """
            <p>A phone with a camera bump doesn't lie flat on its back. Calibrate saves the current tilt as "flat", and <code>draw()</code> subtracts it from every reading. <code>localStorage</code> remembers it until next time:</p>
            <pre><code class="language-javascript">function calibrate() {
                offsetX = tiltX;
                offsetY = tiltY;
                saveOffset();
                draw();
            }

            function reset() {
                offsetX = 0;
                offsetY = 0;
                saveOffset();
                draw();
            }

            function saveOffset() {
                try {
                    localStorage.setItem(STORAGE_KEY, JSON.stringify({ x: offsetX, y: offsetY }));
                } catch (error) {
                    // Not saved, but the level still works.
                }
            }

            function loadOffset() {
                try {
                    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
                    if (saved) {
                        offsetX = saved.x;
                        offsetY = saved.y;
                    }
                } catch (error) {
                    // Nothing saved, start from 0.
                }
            }

            startButton.addEventListener("click", start);
            calibrateButton.addEventListener("click", calibrate);
            resetButton.addEventListener("click", reset);

            loadOffset();</code></pre>
            <p><code>localStorage</code> only stores text, so <code>JSON.stringify</code> turns the object into text and <code>JSON.parse</code> turns it back. In a private window <code>localStorage</code> can throw an error, so it is inside <code>try</code>.</p>
            <p>To calibrate well: lay the phone on a surface and press Calibrate. Then turn the phone around 180 degrees on the same spot. If the bubble is still in the middle, the surface is level.</p>
        """),
    ],
    "test": [
        "Put the page on a server with <code>https://</code>, or use <code>localhost</code>, and open it on a phone.",
        "On a computer, Chrome's developer tools can fake the sensor: More tools, Sensors, Orientation.",
        "Lift the top edge of the phone. The bubble should go up, to the high side.",
        "Lift the right edge. The bubble should go right.",
        "Turn the phone to landscape and do the same. The bubble should still go to the high side.",
        "Tilt it a lot. The bubble stops at the edge of the circle, also in the diagonals.",
        "Press Calibrate, reload the page and press Start. The bubble should be in the middle again.",
    ],
    "try": [
        "Add a tube level for when the phone stands on its edge, against a wall or a picture frame. Then <code>gamma</code> is the tilt to read.",
        "Make the bubble move more when it is close to the middle, so small tilts are easier to see: try <code>Math.sign(x) * Math.sqrt(Math.abs(x))</code>.",
        "Make a short beep with the Web Audio API from the <a href=\"/tutorials/web/egg-clock/\">Egg clock</a> when it gets level.",
    ],
}
