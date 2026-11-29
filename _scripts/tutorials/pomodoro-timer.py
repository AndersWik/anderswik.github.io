"""The tutorial for pomodoro-timer. Build it with: python3 _scripts/make-tutorial.py pomodoro-timer"""

SPEC = {
    "slug": "pomodoro-timer", "number": "04", "title": "Pomodoro timer",
    "page": "pages/tools/pomodoro-timer.html",
    "chapter": "04", "chapter_title": "Timers and dates",
    "keywords": ["javascript", "pomodoro", "timer", "setInterval", "Date.now", "svg", "circle", "stroke-dasharray", "stroke-dashoffset", "progress ring", "web audio", "state", "document.title"],
    "open": "<a href=\"/assets/tutorials/pomodoro-timer.html\">Open the finished page</a>",
    "keep_finished": True,
    "intro": [
        "The Pomodoro technique is a way to work: focus for 25 minutes, take a 5 minute break, and repeat. We build a timer for it with a ring that fills up as time passes, a play button in the middle, <code>-</code> and <code>+</code> to change the length, and a Focus / Break switch.",
        "The new ideas are a timer that uses the clock instead of counting ticks, and drawing a progress ring with an SVG circle.",
        "{{open}}",
        "Read the <a href=\"/tutorials/web/egg-clock/\">Egg clock</a> first. It explains <code>setInterval</code> and the beep.",
    ],
    "steps": [
        ("The state", """
            <pre><code class="language-javascript">const minutes = { focus: 25, break: 5 };  // the length of each mode
            let mode = "focus";                       // "focus" or "break"
            let msLeft = minutes.focus * 60 * 1000;   // time left, in milliseconds
            let endTime = null;                       // when the session ends, null when paused
            let timer = null;                         // the id from setInterval, null when paused
            let audio = null;                         // for the beep</code></pre>
            <p><code>minutes</code> is an object with one length per mode. <code>minutes[mode]</code> reads the length of the current mode, whichever it is. <code>minutes</code> is a <code>const</code>, but we can still change what is inside it. <code>const</code> only means the name always points to the same object.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>pomodoro-timer.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>.</p>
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
            <p>The ring is two circles on top of each other: a gray <strong>track</strong>, and a green <strong>progress</strong> circle that we draw only part of. The play icon is an SVG <code>&lt;path&gt;</code>. <code>M7 4.5</code> moves the pen to a point, <code>v15</code> draws a line 15 down, <code>l13-7.5</code> draws a line 13 right and 7.5 up, and <code>z</code> closes the shape. That gives a triangle that points right.</p>
            <p>The play button has no text, so <code>aria-label</code> tells screen readers what it does. <code>aria-live="polite"</code> on the time lets a screen reader read the new time when it changes.</p>
        """),
        ("Step 2: The CSS", """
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
            <p>Circles are just lines here: <code>fill: none</code> leaves the middle empty and <code>stroke-width</code> makes the line thick.</p>
            <p>An SVG circle's line starts at 3 o'clock. We turn the whole SVG <code>-90deg</code> so the ring starts filling from 12 o'clock, like a clock. Note the <code>&gt;</code> in <code>.ring &gt; svg</code>: it means only an SVG directly inside <code>.ring</code>. Without it the rule would also turn the play icon, which is an SVG further down, and the triangle would point up.</p>
            <p>The play button sits in the middle with a common trick: <code>top: 50%; left: 50%</code> puts its top left corner in the middle, and <code>translate(-50%, -50%)</code> moves it back by half its own size.</p>
            <p>The rest of the CSS, for the card, the time row and the Focus / Break pills, is in the complete page at the bottom.</p>
        """),
        ("Step 3: The progress ring", """
            <p>Two CSS properties draw part of a line:</p>
            <ul>
                <li><code>stroke-dasharray</code> turns the line into dashes. If the dash is as long as the whole line, there is one dash that covers it all.</li>
                <li><code>stroke-dashoffset</code> moves the dash along the line. Move it by the whole length and nothing is visible. Move it by half and half the ring is drawn.</li>
              </ul>
            <p>The length of the line is the circumference of the circle, <code>2 &times; &pi; &times; radius</code>:</p>
            <pre><code class="language-javascript">const RING_LENGTH = 2 * Math.PI * 50;   // r="50" in the HTML
            progress.style.strokeDasharray = RING_LENGTH;

            // done is 0 at the start and 1 when the time is up.
            const done = 1 - msLeft / totalMs();
            progress.style.strokeDashoffset = RING_LENGTH * (1 - done);</code></pre>
            <p><code>stroke-linecap: round</code> gives the line round ends, which looks nice, but a round end is also drawn when the line has length 0, as a small dot at 12 o'clock. So we hide the progress circle until some time has passed:</p>
            <pre><code class="language-javascript">progress.style.visibility = done &gt; 0 ? "visible" : "hidden";</code></pre>
        """),
        ("Step 4: Use the clock, not the ticks", """
            <p>The egg clock subtracts one second every time <code>setInterval</code> calls it. That is fine for a few minutes in a tab you are looking at. But browsers slow down timers in tabs you are not looking at, to save battery, sometimes to once a minute. A 25 minute timer that counts ticks can then end many minutes late.</p>
            <p>Instead we remember <em>when</em> the session ends. <code>Date.now()</code> is the time right now in milliseconds, so:</p>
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
            <p>However late <code>tick</code> is called, <code>endTime - Date.now()</code> is the right time left. We tick four times a second instead of once, so the display never lags almost a whole second behind.</p>
            <p>When the time is up we beep and switch to the other mode, so the next press on play starts the break (or the next focus session).</p>
        """),
        ("Step 5: Pause", """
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
            <p>Pause saves the time left, so <code>start()</code> can make a new <code>endTime</code> from it later. The play button calls <code>start()</code> or <code>pause()</code> depending on <code>isRunning()</code>, so one button does both.</p>
        """),
        ("Step 6: Show the time", """
            <pre><code class="language-javascript">// 90500 ms -&gt; "01:31"
            function formatTime(ms) {
                const seconds = Math.ceil(ms / 1000);
                const mm = String(Math.floor(seconds / 60)).padStart(2, "0");
                const ss = String(seconds % 60).padStart(2, "0");
                return mm + ":" + ss;
            }</code></pre>
            <p><code>Math.ceil</code> rounds up. With 400 ms left it shows <code>00:01</code>, not <code>00:00</code>, so <code>00:00</code> only shows when the time is really up.</p>
            <p>All the drawing happens in one function, <code>render()</code>, which reads the state and updates the page. It also puts the time in the browser tab with <code>document.title</code>, so you can see it from another tab, and swaps the play triangle for a pause icon while running:</p>
            <pre><code class="language-javascript">const PLAY_ICON = "M7 4.5v15l13-7.5z";
            const PAUSE_ICON = "M6 4h4.5v16H6zM13.5 4H18v16h-4.5z";   // two bars

            playIcon.setAttribute("d", isRunning() ? PAUSE_ICON : PLAY_ICON);</code></pre>
        """),
        ("Step 7: Change the length and the mode", """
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
            <p>The length can't change while the timer runs, so <code>render()</code> also disables <code>-</code> and <code>+</code> then. The Focus and Break buttons use <code>data-mode</code>, like the calculator keys use <code>data-val</code>, so one loop connects both:</p>
            <pre><code class="language-javascript">modeButtons.forEach(function (button) {
                button.addEventListener("click", function () { setMode(button.dataset.mode); });
            });</code></pre>
        """),
    ],
    "test": [
        "Press <code>-</code> until it shows <code>01:00</code> and press play. The ring fills up and it beeps after one minute, then it shows Break and <code>05:00</code>.",
        "Press play, then pause after a few seconds. The time and the ring stop. Press play again and they continue from there.",
        "Start a session, switch to another tab for a few minutes, and come back. The time is still right.",
        "<code>-</code> and <code>+</code> are grey while it runs, and <code>-</code> stops at 1 minute.",
        "Set Focus to 30 minutes, switch to Break and back. Focus is still 30.",
    ],
    "try": [
        "Count finished focus sessions, and give a long 15 minute break after every fourth.",
        "Start the break by itself when a focus session ends.",
        "Show a notification with the <code>Notification</code> API, so you see it even when the tab is hidden.",
    ],
    "after": [
        ("More about the Pomodoro timer", """
            <ul>
                <li><a href="/tools/pomodoro-timer/">The Pomodoro timer on this site</a></li>
                <li>Make it an app you can install: <a href="/pwa/make-pwa/">Many apps at once</a></li>
                <li>Make it a Firefox add-on: <a href="/firefox-plugins/make-extension/">Make an extension</a></li>
              </ul>
        """),
    ],
}
