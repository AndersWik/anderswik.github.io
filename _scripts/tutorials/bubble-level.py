"""The tutorial for bubble-level. Build it with: python3 _scripts/make-tutorial.py bubble-level"""

SPEC = {
    "slug": "bubble-level", "number": "01", "title": "Bubble level",
    "page": "pages/tools/bubble-level.html",
    "chapter": "05", "chapter_title": "Phone sensors",
    "keywords": ["javascript", "deviceorientation", "sensor", "tilt", "beta", "gamma", "requestPermission", "async", "await", "smoothing", "localStorage", "vibrate", "screen.orientation", "transform"],
    "open": "<a href=\"/assets/tutorials/bubble-level.html\">Open the complete page</a> (on a phone, because a computer has no tilt sensor)",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a bubble level for your phone. Put the phone on a table. The bubble moves to the high side, as the air bubble in a real level does.",
        "The new subjects are:",
        "<ul><li>The tilt sensor of the phone, and the <code>deviceorientation</code> event.</li><li>The permission on iPhone.</li><li>A filter that makes an unstable signal smooth.</li></ul>",
        "{{open}}",
        "Read the <a href=\"/tutorials/web/egg-clock/\">Egg clock</a> tutorial first. It explains state in variables.",
    ],
    "steps": [
        ("The state", """
            <p>This is the state:</p>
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
            <p>Make <code>bubble-level.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The level is a round <code>div</code> with a small ring in the middle, and the bubble on top. This is the HTML and the CSS:</p>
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
            <p><code>h1::after</code> adds a short line under the heading, without more HTML. A <code>::after</code> element must have <code>content</code> to show, also if the content is empty.</p>
            <p><code>aspect-ratio: 1</code> makes the height the same as the width. <code>border-radius: 50%</code> changes the square into a circle. <code>left: 50%; top: 50%</code> puts the top left corner of the ring and of the bubble in the middle. The ring moves back by half of its size with <code>transform</code>.</p>
            <p>The bubble does the same with a negative <code>margin</code>, because the code uses its <code>transform</code> to move it. A margin in percent is a percentage of the width. Here, the width is also the height.</p>
        """),
        ("Step 2: Read the tilt", """
            <p>A phone sends a <code>deviceorientation</code> event many times each second. The event has three angles in degrees:</p>
            <ul>
                <li><code>beta</code>: the tilt from front to back. It is positive when the top edge is up, and 90 when the phone stands up.</li>
                <li><code>gamma</code>: the tilt from left to right. It is positive when the right edge is down.</li>
                <li><code>alpha</code>: the direction of the phone, as a compass shows. A level does not use it.</li>
              </ul>
            <p>This function reads the tilt:</p>
            <pre><code class="language-javascript">function onOrientation(event) {
                if (event.beta === null || event.gamma === null) {
                    return;
                }
                gotReading = true;
                tiltX = tiltX + (event.gamma - tiltX) * SMOOTHING;
                tiltY = tiltY + (event.beta - tiltY) * SMOOTHING;
                draw();
            }</code></pre>
            <p>For this reason, <code>tiltX</code> and <code>tiltY</code> point to the low side. Right and down on the screen are positive, as in screen coordinates.</p>
            <p>The signal of the sensor is not stable. A bubble that moves a little at each new value is difficult to read. A <strong>low-pass filter</strong> solves this problem. The bubble does not move fully to the new value. It moves only one fifth of the distance.</p>
            <p>After some values, the bubble is almost at the new position, but the small movements cancel. To see the difference, set <code>SMOOTHING = 1</code>.</p>
        """),
        ("Step 3: Ask for the sensor", """
            <p>On iPhone and iPad, a page must ask for permission before it can read the sensor. It can ask only after a click. <code>DeviceOrientationEvent.requestPermission</code> exists only on these devices. For this reason, the code first looks for it:</p>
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
            <p><code>requestPermission()</code> shows a question to the user, and the answer comes later. It gives a <em>promise</em>. <code>await</code> waits for the answer, and the page continues to work. A function that uses <code>await</code> must be <code>async</code>. If an error occurs, <code>await</code> throws it. For this reason, the code is in <code>try</code> and <code>catch</code>.</p>
            <p>Many computers have <code>DeviceOrientationEvent</code> but no sensor, so the event never comes. If no event comes in two seconds, the <code>setTimeout</code> shows a message to the user.</p>
            <p>The sensor works only on a page from <code>https://</code> (or <code>localhost</code>). If you open the page as a file, it cannot read the sensor.</p>
        """),
        ("Step 4: Move the bubble", """
            <p>This function moves the bubble:</p>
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
            <p>When the tilt is less than 10 degrees, a division by <code>MAX_ANGLE</code> gives a number from -1 to 1. The code multiplies it by <code>room</code>, which is the maximum distance in pixels from the middle.</p>
            <p>If the code only limits <code>bx</code> and <code>by</code> to -1 and 1, the bubble can go into the corners of a square, outside the circle. <code>Math.hypot(bx, by)</code> is the distance from the middle (Pythagoras). If it is more than 1, the code divides the two values by it. The direction stays the same, and the bubble is at the edge.</p>
        """),
        ("Step 5: When the screen turns", """
            <p>The sensor measures <code>beta</code> and <code>gamma</code> on the phone, not on the screen. When the phone turns to landscape, the screen turns. Then left and right of the phone are up and down of the screen. <code>screen.orientation.angle</code> gives the angle of the screen (0, 90, 180 or 270). The code turns the tilt back by that angle:</p>
            <pre><code class="language-javascript">function toScreen(x, y) {
                const angle = (screen.orientation ? screen.orientation.angle : window.orientation || 0) * Math.PI / 180;
                return {
                    x: x * Math.cos(angle) + y * Math.sin(angle),
                    y: -x * Math.sin(angle) + y * Math.cos(angle)
                };
            }</code></pre>
            <p>This is the usual formula to turn a point around the middle. <code>Math.cos</code> and <code>Math.sin</code> use radians, so the code multiplies the degrees by <code>Math.PI / 180</code>. At 90 degrees, the result is <code>x = y</code> and <code>y = -x</code>. Older iPhones have no <code>screen.orientation</code>. They have <code>window.orientation</code>.</p>
        """),
        ("Step 6: Show when it is level", """
            <p>Add this to the end of <code>draw()</code>:</p>
            <pre><code class="language-javascript">const level = Math.abs(tilt.x) &lt; LEVEL_ANGLE &amp;&amp; Math.abs(tilt.y) &lt; LEVEL_ANGLE;
            vial.classList.toggle("level", level);
            if (level &amp;&amp; !wasLevel &amp;&amp; navigator.vibrate) {
                navigator.vibrate(40);
            }
            wasLevel = level;</code></pre>
            <p><code>classList.toggle("level", level)</code> adds the class when <code>level</code> is true, and removes it when it is false. The class makes the border green. On phones that can vibrate, <code>navigator.vibrate(40)</code> vibrates for 40 milliseconds. Because of <code>wasLevel</code>, the phone vibrates one time when it becomes level. It does not vibrate at each new value while it stays level.</p>
        """),
        ("Step 7: Calibrate", """
            <p>If the camera of a phone is higher than its back, the phone is not flat on a table. Calibrate saves the current tilt as "flat", and <code>draw()</code> subtracts it from each value. <code>localStorage</code> keeps it until the next time:</p>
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
            <p><code>localStorage</code> keeps only text. For this reason, <code>JSON.stringify</code> changes the object into text, and <code>JSON.parse</code> changes it back. In a private window, <code>localStorage</code> can throw an error, so it is in <code>try</code>.</p>
            <p>To calibrate correctly, put the phone on a surface and push Calibrate. Then turn the phone 180 degrees at the same location. If the bubble stays in the middle, the surface is level.</p>
        """),
    ],
    "test": [
        "Put the page on a server with <code>https://</code>, or use <code>localhost</code>. Open the page on a phone.",
        "On a computer, the developer tools of Chrome can simulate the sensor. Go to More tools, Sensors, Orientation.",
        "Lift the top edge of the phone. Make sure that the bubble goes up, to the high side.",
        "Lift the right edge. Make sure that the bubble goes right.",
        "Turn the phone to landscape, and do the same tests. Make sure that the bubble goes to the high side.",
        "Tilt the phone very much. Make sure that the bubble stops at the edge of the circle, also on the diagonals.",
        "Push Calibrate, load the page again, and push Start. Make sure that the bubble is in the middle.",
    ],
    "try": [
        "Add a tube level, for when the phone stands on its edge against a wall or a picture frame. Then read the tilt from <code>gamma</code>.",
        "Make the bubble move more near the middle, so that small tilts are easier to see. Use <code>Math.sign(x) * Math.sqrt(Math.abs(x))</code>.",
        "When the phone becomes level, make a short beep with the Web Audio API, as in the <a href=\"/tutorials/web/egg-clock/\">Egg clock</a>.",
    ],
}
