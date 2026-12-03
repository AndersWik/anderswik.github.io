"""The tutorial for compass. Build it with: python3 _scripts/make-tutorial.py compass"""

SPEC = {
    "slug": "compass", "number": "02", "title": "Compass",
    "page": "pages/tools/compass.html",
    "chapter": "05", "chapter_title": "Phone sensors",
    "keywords": ["javascript", "compass", "deviceorientation", "deviceorientationabsolute", "webkitCompassHeading", "alpha", "heading", "svg", "createElementNS", "rotate", "transform", "angles", "smoothing", "requestPermission"],
    "open": "<a href=\"/assets/tutorials/compass.html\">Open the complete page</a> (on a phone, because a computer has no compass)",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a compass for your phone. The dial turns, so that N always points north. A marker at the top shows your direction. The new subjects are:",
        "<ul><li>SVG drawings from JavaScript.</li><li>The compass, which phones give in two different ways.</li><li>Calculations with angles that go round in a circle.</li></ul>",
        "{{open}}",
        "Read the <a href=\"/tutorials/web/bubble-level/\">Bubble level</a> tutorial first. It explains the <code>deviceorientation</code> event, the permission on iPhone, and the low-pass filter.",
    ],
    "steps": [
        ("The state", """
            <p>This is the state:</p>
            <pre><code class="language-javascript">const SMOOTHING = 0.2;   // 1 = no smoothing, smaller = calmer but slower
            const DIRECTIONS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];

            let heading = null;      // which way the phone points, 0 to 360
            let started = false;
            let gotEvent = false;    // the sensor has sent anything
            let gotReading = false;  // the sensor has sent a heading we can use</code></pre>
            <p>At the start, <code>heading</code> is <code>null</code>, not 0, because 0 is north. <code>null</code> shows that there is no value.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>compass.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The compass is an SVG picture. All the parts that turn with the dial are in the group <code>&lt;g id="dial"&gt;</code>. For this reason, one <code>transform</code> turns all of them. The pin in the middle and the gold marker at the top are outside the group, so they do not move. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Compass&lt;/h1&gt;
            &lt;p id="message"&gt;Hold your phone flat and press Start.&lt;/p&gt;

            &lt;div class="rose"&gt;
              &lt;svg viewBox="-100 -100 200 200"&gt;
                &lt;g id="dial"&gt;
                  &lt;circle class="face" r="96"&gt;&lt;/circle&gt;
                  &lt;g id="ticks"&gt;&lt;/g&gt;
                  &lt;text class="point north" y="-62"&gt;N&lt;/text&gt;
                  &lt;text class="point" x="62"&gt;E&lt;/text&gt;
                  &lt;text class="point" y="62"&gt;S&lt;/text&gt;
                  &lt;text class="point" x="-62"&gt;W&lt;/text&gt;
                  &lt;polygon class="needle-north" points="0,-50 9,0 -9,0"&gt;&lt;/polygon&gt;
                  &lt;polygon class="needle-south" points="0,50 9,0 -9,0"&gt;&lt;/polygon&gt;
                &lt;/g&gt;
                &lt;circle r="4"&gt;&lt;/circle&gt;
                &lt;polygon class="marker" points="0,-90 -7,-104 7,-104"&gt;&lt;/polygon&gt;
              &lt;/svg&gt;
            &lt;/div&gt;

            &lt;div class="readings"&gt;
              &lt;p id="heading"&gt;---°&lt;/p&gt;
              &lt;p id="direction"&gt;--&lt;/p&gt;
            &lt;/div&gt;

            &lt;button type="button" id="button-start"&gt;Start&lt;/button&gt;</code></pre>
            <p><code>viewBox="-100 -100 200 200"</code> makes a drawing area with a width of 200 units, with 0,0 in the middle. Then the dial is in the center without calculations, and <code>rotate()</code> turns items around the middle. In SVG, y increases downward, so <code>y="-62"</code> is above the middle. A <code>polygon</code> is a shape from a list of corners. The north needle goes from the tip at 0,-50 to two corners next to the middle. This is the CSS:</p>
            <pre><code class="language-css">h1::after {
                content: "";
                display: block;
                width: 48px;
                height: 3px;
                margin: 10px auto 0;
                background-color: #e8b455;
                border-radius: 2px;
            }

            .rose {
                width: 300px;
                max-width: 100%;
                margin: 0 auto;
            }

            .rose svg {
                display: block;
                width: 100%;
                height: auto;
                overflow: visible;
            }

            .face {
                fill: #f7f3ea;
                stroke: #333;
                stroke-width: 5;
            }

            .tick {
                stroke: #333;
                stroke-width: 1;
            }

            .tick-big {
                stroke-width: 2.5;
            }

            .degrees {
                font-size: 9px;
                fill: #777;
                text-anchor: middle;
                dominant-baseline: central;
            }

            .point {
                font-weight: bold;
                font-size: 20px;
                text-anchor: middle;
                dominant-baseline: central;
            }

            .north,
            .needle-north {
                fill: #d63a2f;
            }

            .needle-south {
                fill: #aaa;
            }

            .marker {
                fill: #e8b455;
            }</code></pre>
            <p>SVG shapes receive their color from <code>fill</code> (the inner area) and <code>stroke</code> (the outline), not from <code>background-color</code> and <code>border</code>. <code>text-anchor: middle</code> and <code>dominant-baseline: central</code> put the middle of a letter on its x and y, not its bottom left corner. The marker is partly above the circle, so the SVG must have <code>overflow: visible</code>.</p>
        """),
        ("Step 2: Draw the ticks", """
            <p>It is much work to type 36 ticks, so a loop draws them. Each tick is the same short line at the top of the dial, turned round the middle by its angle:</p>
            <pre><code class="language-javascript">const SVG = "http://www.w3.org/2000/svg";

            function drawTicks() {
                for (let degrees = 0; degrees &lt; 360; degrees += 10) {
                    const big = degrees % 30 === 0;
                    const line = document.createElementNS(SVG, "line");
                    line.setAttribute("y1", -96);
                    line.setAttribute("y2", big ? -82 : -88);
                    line.setAttribute("class", big ? "tick tick-big" : "tick");
                    line.setAttribute("transform", `rotate(${degrees})`);
                    ticks.appendChild(line);

                    // N, E, S and W already have letters.
                    if (big &amp;&amp; degrees % 90 !== 0) {
                        const text = document.createElementNS(SVG, "text");
                        text.setAttribute("class", "degrees");
                        text.setAttribute("y", -72);
                        text.setAttribute("transform", `rotate(${degrees})`);
                        text.textContent = degrees;
                        ticks.appendChild(text);
                    }
                }
            }</code></pre>
            <p>SVG elements are in their own <em>namespace</em>. <code>document.createElement("line")</code> makes an HTML element with the name "line", which the browser cannot draw. <code>createElementNS</code> with the SVG namespace makes a real SVG line. The code sets SVG attributes with <code>setAttribute</code>. It also sets <code>class</code> in this way, not with <code>className</code>.</p>
            <p><code>degrees % 30 === 0</code> is true for 0, 30, 60 and so on. Each third tick is a large tick with a number.</p>
        """),
        ("Step 3: Find north", """
            <p>The <a href="/tutorials/web/bubble-level/">Bubble level</a> uses <code>beta</code> and <code>gamma</code>. A compass uses the third angle, <code>alpha</code>, which is the direction of the phone. But in a usual <code>deviceorientation</code> event, <code>alpha</code> frequently starts from the direction of the phone at the start of the page, not from north. Also, phones give north in two different ways:</p>
            <ul>
                <li><strong>iPhone</strong>: <code>event.webkitCompassHeading</code>, in degrees clockwise from north. It is -1 when the compass is not ready.</li>
                <li><strong>Android</strong>: a different <code>deviceorientationabsolute</code> event. In this event, <code>event.absolute</code> is true, and <code>alpha</code> starts from north. But <code>alpha</code> goes counterclockwise, so the heading is <code>360 - alpha</code>.</li>
              </ul>
            <p>This function finds the heading:</p>
            <pre><code class="language-javascript">function onOrientation(event) {
                gotEvent = true;
                let reading;
                if (typeof event.webkitCompassHeading === "number" &amp;&amp; event.webkitCompassHeading &gt;= 0) {
                    reading = event.webkitCompassHeading;          // iPhone
                } else if (event.absolute &amp;&amp; event.alpha !== null) {
                    reading = 360 - event.alpha;                    // Android
                } else {
                    return;   // only a tilt, no north
                }
                gotReading = true;

                reading = (reading + screenAngle()) % 360;
                ...
            }</code></pre>
            <p>When the screen turns to landscape, the top of the screen is one of the sides of the phone. That side points 90 degrees farther round. For this reason, the code adds the angle of the screen, and <code>% 360</code> keeps the result below 360:</p>
            <pre><code class="language-javascript">function screenAngle() {
                return screen.orientation ? screen.orientation.angle : window.orientation || 0;
            }</code></pre>
            <p><code>start()</code> is the same as in the Bubble level, but it listens to a different event. If the browser has the Android event, the code uses it:</p>
            <pre><code class="language-javascript">if ("ondeviceorientationabsolute" in window) {
                window.addEventListener("deviceorientationabsolute", onOrientation);
            } else {
                window.addEventListener("deviceorientation", onOrientation);
            }</code></pre>
            <p>A device can have a tilt sensor but no compass. Then events come, but no event has a heading. <code>gotEvent</code> and <code>gotReading</code> identify the two conditions. For this reason, the message after two seconds can show the correct problem:</p>
            <pre><code class="language-javascript">setTimeout(function () {
                if (!gotEvent) {
                    message.textContent = "No compass found. Open the page on a phone.";
                } else if (!gotReading) {
                    message.textContent = "This device can tell its tilt, but not where north is.";
                }
            }, 2000);</code></pre>
        """),
        ("Step 4: Smoothing round a circle", """
            <p>The Bubble level uses the filter <code>tilt = tilt + (new - tilt) * 0.2</code>. Use that filter with a compass that points almost north. The heading is 359, and the new value is 1. Then <code>new - tilt</code> is -358. The dial turns almost one full turn, in the long direction, through south. The real difference is only +2.</p>
            <p>The code must find the <em>shortest</em> distance from one angle to the other:</p>
            <pre><code class="language-javascript">function angleDifference(from, to) {
                return ((to - from + 540) % 360) - 180;
            }</code></pre>
            <p>From 359 to 1, the result is (1 - 359 + 540) % 360 - 180 = 182 - 180 = 2. From 10 to 350, it is (350 - 10 + 540) % 360 - 180 = 160 - 180 = -20. The code adds 540 (360 + 180), so the number is positive before <code>%</code>. In JavaScript, <code>%</code> of a negative number is negative. The answer is always from -180 to 180. This function uses the filter:</p>
            <pre><code class="language-javascript">if (heading === null) {
                heading = reading;
            } else {
                heading = (heading + angleDifference(heading, reading) * SMOOTHING + 360) % 360;
            }
            draw();</code></pre>
            <p>The code uses the first value without a change. For this reason, the dial does not turn from north when you push Start. The <code>+ 360</code> and <code>% 360</code> keep the heading between 0 and 360 when it moves past north.</p>
        """),
        ("Step 5: Turn the dial", """
            <p>This function turns the dial:</p>
            <pre><code class="language-javascript">function directionName(degrees) {
                return DIRECTIONS[Math.round(degrees / 45) % 8];
            }

            function draw() {
                dial.setAttribute("transform", `rotate(${-heading})`);
                const rounded = Math.round(heading) % 360;
                headingText.textContent = rounded + "°";
                directionText.textContent = directionName(rounded);
            }

            startButton.addEventListener("click", start);
            drawTicks();</code></pre>
            <p>If the phone points east (90), north is to the left. For this reason, the dial turns in the opposite direction, <code>rotate(-90)</code>. Then the number below the gold marker is 90, which is the heading.</p>
            <p>There are 8 directions, with 45 degrees between them. <code>Math.round(degrees / 45)</code> gives the nearest direction. 40 / 45 rounds to 1, "NE". 350 / 45 rounds to 8, and <code>% 8</code> changes that back into 0, "N". <code>Math.round(heading) % 360</code> does the same for 359.6. Without it, 359.6 rounds to 360, not 0.</p>
        """),
    ],
    "test": [
        "Put the page on a server with <code>https://</code>, or use <code>localhost</code>. Open the page on a phone.",
        "On a computer, the developer tools of Chrome can simulate the sensor. Go to More tools, Sensors, Orientation. Change alpha, and make sure that the dial turns.",
        "Turn slowly. Make sure that the heading increases when you turn right (clockwise).",
        "Turn past north. Make sure that the dial moves a little, and does not turn fully round.",
        "Turn the phone to landscape. Make sure that the heading is the direction of the top of the screen.",
        "Compare with a real compass or a map app. Keep away from metal, magnets and speakers, because they cause errors in the sensor. If the heading is incorrect, move the phone in a figure 8 to calibrate it.",
    ],
    "test_more": """
            <p>The compass of the phone finds <em>magnetic</em> north. On a map, north is <em>true</em> north, the North Pole. At most locations, the difference is some degrees, and it changes from one location to a different location.</p>
        """,
    "try": [
        "Show 16 directions, not 8. Add \"NNE\", \"ENE\" and the other directions, with 22.5 degrees between them.",
        "Add a button that saves the current heading, and an arrow that points back to it. This is a \"find my way back\" compass.",
        "Each time that the heading goes past north, vibrate with <code>navigator.vibrate(40)</code>.",
    ],
}
