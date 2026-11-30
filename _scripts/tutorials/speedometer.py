"""The tutorial for speedometer. Build it with: python3 _scripts/make-tutorial.py speedometer"""

SPEC = {
    "slug": "speedometer", "number": "03", "title": "Speedometer",
    "page": "pages/tools/speedometer.html",
    "chapter": "05", "chapter_title": "Phone sensors",
    "keywords": ["javascript", "geolocation", "gps", "watchPosition", "clearWatch", "coords.speed", "accuracy", "haversine", "distance", "latitude", "longitude", "wake lock", "visibilitychange", "async", "await", "localStorage"],
    "open": "<a href=\"/assets/tutorials/speedometer.html\">Open the finished page</a> (on a phone, outdoors: a computer has no GPS)",
    "keep_finished": True,
    "intro": [
        "A speedometer for your phone: how fast you go, from the GPS, with the highest speed, the distance and the average speed of the trip. The new ideas are following the phone's position with the Geolocation API, working out a distance on the round Earth, and keeping the screen on.",
        "{{open}}",
        "Read the <a href=\"/tutorials/web/compass/\">Compass</a> first. It explains reading a sensor and asking for permission.",
    ],
    "steps": [
        ("The state", """
            <pre><code class="language-javascript">let watchId = null;
            let wakeLock = null;
            let last = null;
            let recent = [];
            let speed = 0;
            let maxSpeed = 0;
            let distance = 0;
            let movingTime = 0;
            let lastFixTime = 0;
            let unit = loadUnit();</code></pre>
            <p>All speeds are kept in meters a second, the unit the GPS uses, and all distances in meters. They are only turned into km/h or mph when they are shown. Then switching units can never mix them up.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>speedometer.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
            <pre><code class="language-html">&lt;h1&gt;Speedometer&lt;/h1&gt;
            &lt;p id="message"&gt;Press Start and allow the page to use your location.&lt;/p&gt;

            &lt;p id="speed" class="speed"&gt;0&lt;/p&gt;
            &lt;p id="unit" class="unit"&gt;km/h&lt;/p&gt;
            &lt;p id="gps" class="gps"&gt;GPS off&lt;/p&gt;

            &lt;div class="readings"&gt;
              &lt;p&gt;Max &lt;span id="max"&gt;0&lt;/span&gt;&lt;/p&gt;
              &lt;p&gt;Distance &lt;span id="distance"&gt;0.00&lt;/span&gt;&lt;/p&gt;
              &lt;p&gt;Average &lt;span id="average"&gt;0&lt;/span&gt;&lt;/p&gt;
            &lt;/div&gt;

            &lt;div class="buttons"&gt;
              &lt;button type="button" id="button-start"&gt;Start&lt;/button&gt;
              &lt;button type="button" id="button-unit"&gt;Show mph&lt;/button&gt;
              &lt;button type="button" id="button-reset"&gt;Reset&lt;/button&gt;
            &lt;/div&gt;

            &lt;p&gt;Don't use the phone while you drive. Put it in a holder, or give it to a passenger.&lt;/p&gt;</code></pre>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            h1::after {
                content: "";
                display: block;
                width: 48px;
                height: 3px;
                margin: 10px auto 0;
                background-color: #e8b455;
                border-radius: 2px;
            }

            .speed {
                margin: 0;
                font-size: 120px;
                font-weight: bold;
                line-height: 1;
            }

            .unit {
                margin: 0;
                color: #c98a00;
                font-size: 28px;
            }

            .gps {
                color: gray;
            }

            .gps.good {
                color: green;
            }

            .gps.poor {
                color: #c98a00;
            }

            .gps.none {
                color: red;
            }

            .readings {
                display: flex;
                justify-content: center;
                gap: 32px;
                font-size: 20px;
            }

            .buttons {
                display: grid;
                grid-template-columns: 1fr 1fr 1fr;
                gap: 8px;
                max-width: 400px;
                margin: 0 auto;
            }

            .buttons button {
                height: 60px;
                font-size: 18px;
            }</code></pre>
            <p><code>h1::after</code> adds a short gold line under the heading without any extra HTML. A <code>::after</code> element needs <code>content</code>, even an empty one, to show up.</p>
        """),
        ("Step 2: Follow the position", """
            <p><code>navigator.geolocation.watchPosition()</code> asks the browser to call a function every time the phone has a new position, about once a second. The first time, the browser asks the user for permission.</p>
            <pre><code class="language-javascript">function start() {
                if (!("geolocation" in navigator)) {
                    message.textContent = "This browser can't tell your location.";
                    return;
                }
                // enableHighAccuracy asks for the GPS, not only Wi-Fi and phone masts.
                // maximumAge: 0 means always a new position, never an old saved one.
                watchId = navigator.geolocation.watchPosition(onPosition, onError, {
                    enableHighAccuracy: true,
                    maximumAge: 0,
                    timeout: 10000
                });
                last = null;   // don't count the distance from where we stopped last time
                recent = [];
                lastFixTime = 0;
                keepScreenOn();
                startButton.textContent = "Stop";
                startButton.className = "btn btn-warning";
                showGps("Looking for GPS...", "poor");
                message.textContent = "Waiting for the first position.";
            }</code></pre>
            <ul>
                <li><code>enableHighAccuracy: true</code> asks for the GPS. Without it, the phone may only use Wi-Fi and phone masts, which can be hundreds of meters off and has no speed.</li>
                <li><code>maximumAge: 0</code> means a new position every time, never one the phone saved earlier.</li>
                <li><code>watchPosition</code> returns an id, like <code>setInterval</code>. <code>clearWatch(watchId)</code> stops it again, in <code>stop()</code>.</li>
                <li>The Geolocation API only works on pages served over <code>https://</code> (or <code>localhost</code>).</li>
              </ul>
            <p>If something goes wrong, the browser calls <code>onError</code> instead. The worst case is that the user said no: then we can only tell them how to change it.</p>
            <pre><code class="language-javascript">function onError(error) {
                if (error.code === error.PERMISSION_DENIED) {
                    message.textContent = "The page may not use your location. Allow it in the browser's settings.";
                    stop();
                } else if (error.code === error.POSITION_UNAVAILABLE) {
                    showGps("No GPS signal", "none");
                }
                // TIMEOUT: watchPosition keeps trying by itself.
            }</code></pre>
        """),
        ("Step 3: The speed", """
            <p>Each position has <code>coords.latitude</code> and <code>coords.longitude</code>, and on most phones also <code>coords.speed</code> in meters a second. The GPS measures the speed very well, from the tiny change in pitch of the signals from the satellites (the Doppler effect, the same thing you hear when an ambulance drives past). It is often more exact than the car's own speedometer, which shows a few percent too much on purpose.</p>
            <pre><code class="language-javascript">function onPosition(position) {
                const coords = position.coords;
                const time = position.timestamp;
                lastFixTime = Date.now();

                const accuracy = coords.accuracy;   // meters, about: the real place is within this
                // \\u00B1 is the ± sign.
                showGps("GPS \\u00B1" + Math.round(accuracy) + " m", accuracy &lt;= GOOD_ACCURACY ? "good" : "poor");
                message.textContent = "Measuring.";

                // How far and how long since the last position.
                let step = 0;
                let seconds = 0;
                if (last !== null) {
                    step = distanceBetween(last.latitude, last.longitude, coords.latitude, coords.longitude);
                    seconds = (time - last.time) / 1000;
                }

                // Keep the positions of the last few seconds. The oldest one stays until
                // the next one is old enough, so there is always a few seconds' worth.
                recent.push({ latitude: coords.latitude, longitude: coords.longitude, time: time });
                while (recent.length &gt; 1 &amp;&amp; time - recent[1].time &gt;= SPEED_WINDOW) {
                    recent.shift();
                }

                if (coords.speed !== null &amp;&amp; !isNaN(coords.speed)) {
                    // The phone knows the speed: use it.
                    speed = coords.speed;
                } else {
                    // Work it out ourselves: how far from the oldest of the recent
                    // positions, divided by the time. Over a few seconds, the GPS
                    // wobbling a meter or two back and forth hardly counts.
                    const oldest = recent[0];
                    const windowSeconds = (time - oldest.time) / 1000;
                    speed = windowSeconds &gt; 0
                        ? distanceBetween(oldest.latitude, oldest.longitude, coords.latitude, coords.longitude) / windowSeconds
                        : 0;
                }

                // Standing still, GPS still wobbles a few meters. Call that 0.
                if (speed &lt; STILL_SPEED) {
                    speed = 0;
                }

                // Only count distance and max from positions we can trust, and only
                // when moving, or the wobble adds up to meters while standing still.
                if (speed &gt; 0 &amp;&amp; accuracy &lt;= POOR_ACCURACY) {
                    distance += step;
                    movingTime += seconds;
                    maxSpeed = Math.max(maxSpeed, speed);
                }

                last = { latitude: coords.latitude, longitude: coords.longitude, time: time };
                showNumbers();
            }</code></pre>
            <ul>
                <li>If the phone gives no speed, <code>coords.speed</code> is <code>null</code>, and we work it out: how far from the oldest of the positions of the last 4 seconds, divided by the time. Measuring over a few seconds matters. A GPS position wobbles a meter or two back and forth even when you stand still. Over one second, that looks like walking speed; over four seconds, it hardly counts.</li>
                <li><code>recent.shift()</code> removes the first position in the list. The loop keeps the oldest one until the one after it is also 4 seconds old, so there is always about 4 seconds of positions.</li>
                <li>Anything slower than <code>STILL_SPEED</code>, about 3 km/h, is shown as 0, so the speedometer doesn't show 2 km/h at a red light.</li>
                <li>Distance and max speed only count when we are moving, and when <code>coords.accuracy</code> is good enough. Otherwise the wobble adds up to meters while you stand still, and one bad position could set a max speed of 200 km/h.</li>
              </ul>
        """),
        ("Step 4: Distance on a round Earth", """
            <p>Latitude and longitude are angles, not meters, and the lines of longitude get closer together towards the poles. So Pythagoras on the numbers doesn't work. The <strong>haversine formula</strong> gives the distance along the Earth's surface between two points:</p>
            <pre><code class="language-javascript">function toRadians(degrees) {
                return degrees * Math.PI / 180;
            }

            function distanceBetween(lat1, lon1, lat2, lon2) {
                const dLat = toRadians(lat2 - lat1);
                const dLon = toRadians(lon2 - lon1);
                const a = Math.sin(dLat / 2) ** 2 +
                    Math.cos(toRadians(lat1)) * Math.cos(toRadians(lat2)) * Math.sin(dLon / 2) ** 2;
                return 2 * EARTH_RADIUS * Math.asin(Math.sqrt(a));
            }</code></pre>
            <p>You don't need to follow the math to use it. It works out the angle between the two points as seen from the middle of the Earth, and multiplies by the Earth's radius, 6371 km. <code>x ** 2</code> is <code>x</code> squared, the same as <code>x * x</code>.</p>
            <p>Between two positions a second apart, the Earth is almost flat, so a simpler formula would do. But the haversine formula is correct for any distance, also from Stockholm to New York.</p>
        """),
        ("Step 5: Show it, in km/h or mph", """
            <pre><code class="language-javascript">// meters a second -&gt; the unit on the screen, and meters -&gt; km or miles
            const UNITS = {
                kmh: { speed: 3.6, speedName: "km/h", distance: 1 / 1000, distanceName: "km", other: "Show mph" },
                mph: { speed: 2.23694, speedName: "mph", distance: 1 / 1609.344, distanceName: "mi", other: "Show km/h" }
            };

            function showNumbers() {
                const u = UNITS[unit];
                speedText.textContent = Math.round(speed * u.speed);
                unitText.textContent = u.speedName;
                maxText.textContent = Math.round(maxSpeed * u.speed);
                // 2 decimals, but only 1 from 100 km on, so it fits on a phone.
                const shown = distance * u.distance;
                distanceText.textContent = shown.toFixed(shown &lt; 100 ? 2 : 1) + " " + u.distanceName;
                const average = movingTime &gt; 0 ? distance / movingTime : 0;
                averageText.textContent = Math.round(average * u.speed);
                unitButton.textContent = u.other;
            }</code></pre>
            <p>Each unit is an object with everything that changes: how to convert a speed (1 m/s is 3.6 km/h or 2.237 mph), how to convert a distance, and the names. <code>UNITS[unit]</code> picks the right one, so <code>showNumbers()</code> needs no <code>if</code> at all. The average is the distance divided by the time spent moving, so stops at red lights don't pull it down.</p>
            <p>The chosen unit is saved with <code>localStorage</code>, so a user in the US only has to choose mph once.</p>
        """),
        ("Step 6: No signal", """
            <p>In a tunnel the GPS loses the satellites, and positions just stop coming. No event tells us that, so we check once a second when the last one came:</p>
            <pre><code class="language-javascript">function checkSignal() {
                if (watchId !== null &amp;&amp; lastFixTime &gt; 0 &amp;&amp; Date.now() - lastFixTime &gt; SIGNAL_TIMEOUT) {
                    showGps("No GPS signal", "none");
                    speed = 0;
                    showNumbers();
                }
            }

            setInterval(checkSignal, 1000);</code></pre>
        """),
        ("Step 7: Keep the screen on", """
            <p>When the screen turns off, the browser stops sending positions, to save battery. The <strong>Screen Wake Lock API</strong> asks to keep the screen on:</p>
            <pre><code class="language-javascript">async function keepScreenOn() {
                if (!("wakeLock" in navigator)) {
                    return;
                }
                try {
                    wakeLock = await navigator.wakeLock.request("screen");
                } catch (error) {
                    wakeLock = null;
                }
            }

            // The lock is let go when the page is hidden, so ask again when it comes back.
            document.addEventListener("visibilitychange", function () {
                if (document.visibilityState === "visible" &amp;&amp; watchId !== null) {
                    keepScreenOn();
                }
            });</code></pre>
            <ul>
                <li><code>navigator.wakeLock.request("screen")</code> returns a promise, so <code>keepScreenOn</code> is <code>async</code> and <code>await</code>s it, as in the <a href="/tutorials/web/bubble-level/">Bubble level</a>.</li>
                <li>Not every browser has it, so we check for it first, and a <code>try</code> catches a no.</li>
                <li>The browser lets go of the lock when the page is hidden, for example when you switch apps. The <code>visibilitychange</code> event tells us when the page comes back, and we ask again.</li>
                <li><code>stop()</code> calls <code>wakeLock.release()</code>, so the screen can turn off as usual again.</li>
              </ul>
        """),
    ],
    "test": [
        "Put the page on a server with <code>https://</code>, and open it on a phone, outdoors. Indoors, the GPS often can't see the satellites.",
        "Press Start and say no to the location. The message should say how to allow it.",
        "Stand still for a minute. The speed should stay at 0, and the distance shouldn't grow.",
        "Walk, cycle or ride as a passenger in a car, and compare with the car's speedometer. The app should show a little less: the car's shows too much.",
        "Switch to mph and reload. It should still show mph.",
        "On a computer, Firefox and Chrome can fake a position, but no speed. That is a good way to test the haversine fallback.",
    ],
    "try": [
        "Show the speed as a needle on a round dial, with SVG like the <a href=\"/tutorials/web/compass/\">Compass</a>.",
        "Add a speed limit: the number turns red, and the phone vibrates with <code>navigator.vibrate()</code>, when you go faster.",
        "Show how long the trip has taken, in hours and minutes.",
    ],
}
