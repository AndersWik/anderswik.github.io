"""The tutorial for speedometer. Build it with: python3 _scripts/make-tutorial.py speedometer"""

SPEC = {
    "slug": "speedometer", "number": "03", "title": "Speedometer",
    "page": "pages/tools/speedometer.html",
    "chapter": "05", "chapter_title": "Phone sensors",
    "keywords": ["javascript", "geolocation", "gps", "watchPosition", "clearWatch", "coords.speed", "accuracy", "haversine", "distance", "latitude", "longitude", "wake lock", "visibilitychange", "async", "await", "localStorage"],
    "open": "<a href=\"/assets/tutorials/speedometer.html\">Open the complete page</a> (on a phone, outdoors, because a computer has no GPS)",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a speedometer for your phone. It shows your speed from the GPS. It also shows the highest speed, the distance and the average speed of the trip. The new subjects are:",
        "<ul><li>The position of the phone from the Geolocation API.</li><li>A distance on the round Earth.</li><li>A screen that stays on.</li></ul>",
        "{{open}}",
        "Read the <a href=\"/tutorials/web/compass/\">Compass</a> tutorial first. It explains how to read a sensor and ask for permission.",
    ],
    "steps": [
        ("The state", """
            <p>This is the state:</p>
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
            <p>The code keeps all speeds in meters each second, which is the unit of the GPS. It keeps all distances in meters. It changes them into km/h or mph only when it shows them. Then a change of units can never mix them.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>speedometer.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML and the CSS:</p>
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
            <p><code>h1::after</code> adds a short gold line under the heading, without more HTML. A <code>::after</code> element must have <code>content</code> to show, also if the content is empty.</p>
        """),
        ("Step 2: Follow the position", """
            <p><code>navigator.geolocation.watchPosition()</code> asks the browser to run a function each time that the phone has a new position. This occurs approximately one time each second. The first time, the browser asks the user for permission. This function starts the speedometer:</p>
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
                <li><code>enableHighAccuracy: true</code> asks for the GPS. Without it, the phone can use only Wi-Fi and phone masts. Their position can have an error of hundreds of meters, and they give no speed.</li>
                <li><code>maximumAge: 0</code> asks for a new position each time, never a position that the phone saved before.</li>
                <li><code>watchPosition</code> gives an id, as <code>setInterval</code> does. <code>clearWatch(watchId)</code> in <code>stop()</code> stops it.</li>
                <li>The Geolocation API works only on pages from <code>https://</code> (or <code>localhost</code>).</li>
              </ul>
            <p>If an error occurs, the browser runs <code>onError</code>. The worst problem is when the user refused. Then the page can only show the user how to change the permission:</p>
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
            <p>Each position has <code>coords.latitude</code> and <code>coords.longitude</code>. On most phones, it also has <code>coords.speed</code> in meters each second. The GPS measures the speed very accurately, from the very small change in the frequency of the signals from the satellites. This is the Doppler effect, which you also hear when an ambulance goes past. The GPS is frequently more accurate than the speedometer of a car, which intentionally shows some percent too much. This function receives each position:</p>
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
                <li>If the phone gives no speed, <code>coords.speed</code> is <code>null</code>. Then the code calculates the speed. It divides the distance from the oldest position of the last 4 seconds by the time.</li>
                <li>A time of some seconds is important. A GPS position moves one or two meters back and forth, also when you stand still. In one second, that looks like the speed of a walk. In four seconds, it is almost nothing.</li>
                <li><code>recent.shift()</code> removes the first position in the list. The loop keeps the oldest position until the next position is also 4 seconds old. For this reason, the list always has approximately 4 seconds of positions.</li>
                <li>The page shows 0 for all speeds below <code>STILL_SPEED</code>, which is approximately 3 km/h. For this reason, the speedometer does not show 2 km/h at a red light.</li>
                <li>The code adds to the distance and the maximum speed only when you move, and when <code>coords.accuracy</code> is sufficiently good. If not, the small movements make meters of distance while you stand still. Also, one bad position can set a maximum speed of 200 km/h.</li>
              </ul>
        """),
        ("Step 4: Distance on a round Earth", """
            <p>Latitude and longitude are angles, not meters. Near the poles, the lines of longitude are closer together. For this reason, Pythagoras with these numbers does not work. The <strong>haversine formula</strong> gives the distance between two points along the surface of the Earth:</p>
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
            <p>You can use the formula without the mathematics. It calculates the angle between the two points from the middle of the Earth. Then it multiplies the angle by the radius of the Earth, 6371 km. <code>x ** 2</code> is <code>x</code> squared, the same as <code>x * x</code>.</p>
            <p>Between two positions with one second between them, the Earth is almost flat. A simpler formula is also good there. But the haversine formula is correct for all distances, also from Stockholm to New York.</p>
        """),
        ("Step 5: Show the speed, in km/h or mph", """
            <p>This code shows the numbers:</p>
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
            <p>Each unit is an object with all the values that change. These are the conversion of a speed (1 m/s is 3.6 km/h or 2.237 mph), the conversion of a distance, and the names. <code>UNITS[unit]</code> selects the correct unit, so <code>showNumbers()</code> has no <code>if</code>. The average is the distance divided by the time in movement. For this reason, stops at red lights do not make it lower.</p>
            <p>The code saves the unit with <code>localStorage</code>. For this reason, a user in the US must select mph only one time.</p>
        """),
        ("Step 6: No signal", """
            <p>In a tunnel, the GPS loses the satellites, and positions stop. No event shows this. For this reason, the code examines the time of the last position one time each second:</p>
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
            <p>When the screen goes off, the browser stops the positions, to save the battery. The <strong>Screen Wake Lock API</strong> asks the browser to keep the screen on:</p>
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
                <li><code>navigator.wakeLock.request("screen")</code> gives a promise. For this reason, <code>keepScreenOn</code> is <code>async</code>, and uses <code>await</code>, as in the <a href="/tutorials/web/bubble-level/">Bubble level</a>.</li>
                <li>Not all browsers have it. For this reason, the code first looks for it, and a <code>try</code> catches a refusal.</li>
                <li>When the page is not visible, for example when you change apps, the browser releases the lock. The <code>visibilitychange</code> event shows when the page is visible again. Then the code asks again.</li>
                <li><code>stop()</code> uses <code>wakeLock.release()</code>. Then the screen can go off as usual.</li>
              </ul>
        """),
    ],
    "test": [
        "Put the page on a server with <code>https://</code>, and open it on a phone, outdoors. Indoors, the GPS frequently cannot see the satellites.",
        "Push Start, and refuse the location. Make sure that the message shows how to give the permission.",
        "Stand still for one minute. Make sure that the speed stays at 0, and that the distance does not increase.",
        "Walk, ride a bicycle, or be a passenger in a car. Compare with the speedometer of the car. The app must show a little less, because the car shows too much.",
        "Change to mph, and load the page again. Make sure that it shows mph.",
        "On a computer, Firefox and Chrome can simulate a position, but no speed. This is a good test of the haversine formula.",
    ],
    "try": [
        "Show the speed as a needle on a round dial, with SVG, as in the <a href=\"/tutorials/web/compass/\">Compass</a>.",
        "Add a speed limit. When you go faster than the limit, the number becomes red, and the phone vibrates with <code>navigator.vibrate()</code>.",
        "Show the time of the trip in hours and minutes.",
    ],
}
