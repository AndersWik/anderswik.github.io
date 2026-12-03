"""The tutorial for pomodoro-timer. Build it with: python3 _scripts/make-tutorial.py pomodoro-timer"""

SPEC = {
    "slug": "pomodoro-timer", "number": "04", "title": "Pomodoro timer",
    "page": "pages/tools/pomodoro-timer.html",
    "chapter": "04", "chapter_title": "Timers and dates",
    "keywords": ["javascript", "pomodoro", "timer", "setInterval", "Date.now", "svg", "circle", "stroke-dasharray", "stroke-dashoffset", "progress ring", "web audio", "state", "document.title"],
    "open": "<a href=\"/assets/tutorials/pomodoro-timer.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "The Pomodoro technique is a method of work. Focus for 25 minutes, then stop for 5 minutes, and do it again. This tutorial makes a timer for this method. It has these parts:",
        "<ul><li>A ring that fills while the time goes.</li><li>A play button in the middle.</li><li><code>-</code> and <code>+</code> to change the length.</li><li>A Focus / Break switch.</li></ul>",
        "The new subjects are a timer that uses the clock and does not count ticks, and a progress ring that an SVG circle draws.",
        "{{open}}",
        "Read the <a href=\"/tutorials/web/egg-clock/\">Egg clock</a> tutorial first. It explains <code>setInterval</code> and the beep.",
    ],
    "steps": [
        ("The state", """
            <p>This is the state:</p>
            <pre><code class="language-javascript">const minutes = { focus: 25, break: 5 };  // the length of each mode
            let mode = "focus";                       // "focus" or "break"
            let msLeft = minutes.focus * 60 * 1000;   // time left, in milliseconds
            let endTime = null;                       // when the session ends, null when paused
            let timer = null;                         // the id from setInterval, null when paused
            let audio = null;                         // for the beep</code></pre>
            <p><code>minutes</code> is an object with one length for each mode. <code>minutes[mode]</code> reads the length of the current mode. <code>minutes</code> is a <code>const</code>, but the code can change the values in it. <code>const</code> only makes sure that the name always refers to the same object.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>pomodoro-timer.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Pomodoro timer&lt;/h1&gt;

            &lt;div class="card"&gt;
              &lt;div class="ring"&gt;
                &lt;svg viewBox="0 0 120 120" aria-hidden="true"&gt;
                  &lt;circle class="track" cx="60" cy="60" r="50"&gt;&lt;/circle&gt;
                  &lt;circle class="progress" id="progress" cx="60" cy="60" r="50"&gt;&lt;/circle&gt;
                &lt;/svg&gt;
                &lt;button type="button" id="play" aria-label="Start"&gt;
                  &lt;svg viewBox="0 0 24 24" aria-hidden="true"&gt;&lt;path id="play-icon" d="M7 4.5v15l13-7.5z"&gt;&lt;/path&gt;&lt;/svg&gt;
                &lt;/button&gt;
              &lt;/div&gt;

              &lt;div class="time-row"&gt;
                &lt;button type="button" class="step" id="minus" aria-label="One minute less"&gt;&amp;minus;&lt;/button&gt;
                &lt;span id="time" aria-live="polite"&gt;25:00&lt;/span&gt;
                &lt;button type="button" class="step" id="plus" aria-label="One minute more"&gt;+&lt;/button&gt;
              &lt;/div&gt;

              &lt;div class="modes"&gt;
                &lt;button type="button" class="mode active" data-mode="focus"&gt;Focus&lt;/button&gt;
                &lt;button type="button" class="mode" data-mode="break"&gt;Break&lt;/button&gt;
              &lt;/div&gt;
            &lt;/div&gt;</code></pre>
            <p>The ring is two circles, one on top of the other. One is a gray <strong>track</strong>. The other is a green <strong>progress</strong> circle, and the code draws only a part of it.</p>
            <p>The play icon is an SVG <code>&lt;path&gt;</code>. <code>M7 4.5</code> moves the pen to a point. <code>v15</code> draws a line 15 down, and <code>l13-7.5</code> draws a line 13 right and 7.5 up. <code>z</code> closes the shape. The result is a triangle that points right.</p>
            <p>The play button has no text, so <code>aria-label</code> gives its function to screen readers. With <code>aria-live="polite"</code> on the time, a screen reader reads the new time when it changes.</p>
        """),
        ("Step 2: The CSS", """
            <p>This is the CSS for the ring:</p>
            <pre><code class="language-css">.ring {
                position: relative;
                width: 120px;
                height: 120px;
                margin: 0 auto;
            }

            .ring &gt; svg {
                width: 100%;
                height: 100%;
                transform: rotate(-90deg);
            }

            .track,
            .progress {
                fill: none;
                stroke-width: 18;
            }

            .track {
                stroke: #d8d7dc;
            }

            .progress {
                stroke: #2e9e5b;
                stroke-linecap: round;
            }

            #play {
                position: absolute;
                top: 50%;
                left: 50%;
                width: 52px;
                height: 52px;
                transform: translate(-50%, -50%);
                border: none;
                border-radius: 50%;
                background: #2e9e5b;
                display: flex;
                align-items: center;
                justify-content: center;
            }</code></pre>
            <p>Here, the circles are only lines. <code>fill: none</code> keeps the middle empty, and <code>stroke-width</code> makes the line thick.</p>
            <p>The line of an SVG circle starts at 3 o'clock. The code turns the full SVG <code>-90deg</code>. For this reason, the ring starts to fill at 12 o'clock, as a clock. The <code>&gt;</code> in <code>.ring &gt; svg</code> selects only an SVG directly in <code>.ring</code>. Without it, the rule also turns the play icon, which is an SVG lower down. Then the triangle points up.</p>
            <p>The play button is in the middle because of a usual method. <code>top: 50%; left: 50%</code> puts its top left corner in the middle. <code>translate(-50%, -50%)</code> moves it back by half of its size.</p>
            <p>The other CSS, for the card, the time row and the Focus / Break pills, is in the complete page at the bottom.</p>
        """),
        ("Step 3: The progress ring", """
            <p>Two CSS properties draw a part of a line:</p>
            <ul>
                <li><code>stroke-dasharray</code> changes the line into dashes. If the dash has the length of the full line, one dash covers all the line.</li>
                <li><code>stroke-dashoffset</code> moves the dash along the line. If you move it by the full length, nothing is visible. If you move it by half, the browser draws half of the ring.</li>
              </ul>
            <p>The length of the line is the circumference of the circle, <code>2 &times; &pi; &times; radius</code>. This code draws the ring:</p>
            <pre><code class="language-javascript">const RING_LENGTH = 2 * Math.PI * 50;   // r="50" in the HTML
            progress.style.strokeDasharray = RING_LENGTH;

            // done is 0 at the start and 1 when the time is up.
            const done = 1 - msLeft / totalMs();
            progress.style.strokeDashoffset = RING_LENGTH * (1 - done);</code></pre>
            <p><code>stroke-linecap: round</code> gives the line round ends, which look good. But the browser also draws a round end when the line has the length 0, as a small dot at 12 o'clock. For this reason, the code hides the progress circle until some time goes by:</p>
            <pre><code class="language-javascript">progress.style.visibility = done &gt; 0 ? "visible" : "hidden";</code></pre>
        """),
        ("Step 4: Use the clock, not the ticks", """
            <p>The egg clock subtracts one second each time that <code>setInterval</code> runs it. That is correct for some minutes in a tab that you look at. But in tabs that you do not look at, browsers make timers slower, to save the battery. Sometimes they run only one time each minute. Then a 25 minute timer that counts ticks can end many minutes late.</p>
            <p>For this reason, the code records the <em>time</em> when the session ends. <code>Date.now()</code> is the current time in milliseconds. These functions start the timer and tick:</p>
            <pre><code class="language-javascript">function start() {
                if (audio === null) {
                    audio = new AudioContext();
                }
                endTime = Date.now() + msLeft;
                timer = setInterval(tick, 250);
                render();
            }

            function tick() {
                msLeft = Math.max(0, endTime - Date.now());
                if (msLeft === 0) {
                    pause();
                    beep();
                    setMode(mode === "focus" ? "break" : "focus");
                    return;
                }
                render();
            }</code></pre>
            <p>If <code>tick</code> runs late, <code>endTime - Date.now()</code> is still the correct time to the end. The code ticks four times each second, not one time. For this reason, the display is never almost one second late.</p>
            <p>At the end of the time, the code beeps and changes to the other mode. Then the next push on play starts the break, or the next focus session.</p>
        """),
        ("Step 5: Pause", """
            <p>This function pauses the timer:</p>
            <pre><code class="language-javascript">function pause() {
                msLeft = Math.max(0, endTime - Date.now());
                clearInterval(timer);
                timer = null;
                endTime = null;
                render();
            }

            function isRunning() {
                return timer !== null;
            }</code></pre>
            <p>Pause saves the time to the end. Then <code>start()</code> can make a new <code>endTime</code> from it later. The play button uses <code>start()</code> or <code>pause()</code>, as <code>isRunning()</code> shows. For this reason, one button does the two tasks.</p>
        """),
        ("Step 6: Show the time", """
            <p>This function writes the time as text:</p>
            <pre><code class="language-javascript">// 90500 ms -&gt; "01:31"
            function formatTime(ms) {
                const seconds = Math.ceil(ms / 1000);
                const mm = String(Math.floor(seconds / 60)).padStart(2, "0");
                const ss = String(seconds % 60).padStart(2, "0");
                return mm + ":" + ss;
            }</code></pre>
            <p><code>Math.ceil</code> rounds up. With 400 ms to the end, it shows <code>00:01</code>, not <code>00:00</code>. For this reason, <code>00:00</code> shows only at the real end of the time.</p>
            <p>One function, <code>render()</code>, does all the drawing. It reads the state and changes the page. It also puts the time in the browser tab with <code>document.title</code>, so you can see the time from a different tab. While the timer runs, it replaces the play triangle with a pause icon:</p>
            <pre><code class="language-javascript">const PLAY_ICON = "M7 4.5v15l13-7.5z";
            const PAUSE_ICON = "M6 4h4.5v16H6zM13.5 4H18v16h-4.5z";   // two bars

            playIcon.setAttribute("d", isRunning() ? PAUSE_ICON : PLAY_ICON);</code></pre>
        """),
        ("Step 7: Change the length and the mode", """
            <p>This function changes the length:</p>
            <pre><code class="language-javascript">function changeMinutes(change) {
                if (isRunning()) {
                    return;
                }
                minutes[mode] = Math.min(99, Math.max(1, minutes[mode] + change));
                msLeft = totalMs();
                render();
            }

            function setMode(newMode) {
                if (isRunning()) {
                    pause();
                }
                mode = newMode;
                msLeft = totalMs();
                render();
            }</code></pre>
            <p>The length cannot change while the timer runs. For this reason, <code>render()</code> also disables <code>-</code> and <code>+</code> during that time. The Focus and Break buttons use <code>data-mode</code>, as the calculator keys use <code>data-val</code>. For this reason, one loop connects the two buttons:</p>
            <pre><code class="language-javascript">modeButtons.forEach(function (button) {
                button.addEventListener("click", function () { setMode(button.dataset.mode); });
            });</code></pre>
        """),
    ],
    "test": [
        "Push <code>-</code> until the timer shows <code>01:00</code>, and push play. Make sure that the ring fills, and that the timer beeps after one minute. Then it must show Break and <code>05:00</code>.",
        "Push play, and push pause after some seconds. Make sure that the time and the ring stop. Push play again. Make sure that they continue from that point.",
        "Start a session, and go to a different tab for some minutes. Then go back. Make sure that the time is correct.",
        "Make sure that <code>-</code> and <code>+</code> are gray while the timer runs, and that <code>-</code> stops at 1 minute.",
        "Set Focus to 30 minutes. Change to Break, and then back to Focus. Make sure that Focus is 30.",
    ],
    "try": [
        "Count the focus sessions that you complete. After each fourth session, give a long break of 15 minutes.",
        "When a focus session ends, start the break automatically.",
        "Show a notification with the <code>Notification</code> API. Then you see it also when you look at a different tab.",
    ],
    "after": [
        ("More about the Pomodoro timer", """
            <ul>
                <li><a href="/tools/pomodoro-timer/">The Pomodoro timer on this site</a></li>
                <li>To make an app that you can install, see <a href="/pwa/make-pwa/">Many apps at once</a>.</li>
                <li>To make a Firefox add-on, see <a href="/firefox-plugins/make-extension/">Many apps at once</a> in the Firefox notes.</li>
              </ul>
        """),
    ],
}
