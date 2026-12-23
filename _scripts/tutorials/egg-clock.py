"""The tutorial for egg-clock. Build it with: python3 _scripts/make-tutorial.py egg-clock"""

SPEC = {
    "slug": "egg-clock", "number": "03", "title": "Egg clock",
    "page": "pages/tools/egg-clock.html",
    "chapter": "04", "chapter_title": "Timers and dates",
    "keywords": ["javascript", "timer", "setInterval", "clearInterval", "state", "web audio", "AudioContext", "oscillator", "beep"],
    "open": "<a href=\"/assets/tutorials/egg-clock.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes an egg clock. Set the time with buttons, and push Start. At zero, the clock beeps. The new subjects are:",
        "<ul><li>A timer in the state, so that it cannot run two times.</li><li>A sound from the Web Audio API, without a sound file.</li></ul>",
        "{{open}}",
        "Read the <a href=\"/tutorials/web/countdown/\">Countdown</a> tutorial first. It explains <code>setInterval</code> and <code>clearInterval</code>.",
    ],
    "steps": [
        ("The state", """
            <p>The clock must keep three values:</p>
            <pre><code class="language-javascript">let secondsLeft = 0;  // how much time is left, in seconds
            let timer = null;     // the running countdown (null when stopped)
            let beeper = null;    // the repeating beep (null when quiet)
            let audio = null;     // for making sound, see step 5

            const MAX_SECONDS = 60 * 60; // one hour</code></pre>
            <p><code>timer</code> and <code>beeper</code> hold the ids from <code>setInterval</code>. When nothing runs, they are <code>null</code>. Then the code can always find if the clock runs, and stop it.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>egg-clock.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;h1&gt;Egg clock&lt;/h1&gt;

            &lt;div class="clock"&gt;
              &lt;div&gt;
                &lt;p class="label"&gt;Minutes&lt;/p&gt;
                &lt;p class="number" id="output-minutes"&gt;00&lt;/p&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;p class="label"&gt;Seconds&lt;/p&gt;
                &lt;p class="number" id="output-seconds"&gt;00&lt;/p&gt;
              &lt;/div&gt;
            &lt;/div&gt;

            &lt;div class="buttons"&gt;
              &lt;button type="button" id="button-start"&gt;Start&lt;/button&gt;
              &lt;button type="button" id="button-stop"&gt;Stop&lt;/button&gt;
              &lt;button type="button" id="increase-minutes"&gt;+ 1 min&lt;/button&gt;
              &lt;button type="button" id="decrease-minutes"&gt;- 1 min&lt;/button&gt;
              &lt;button type="button" id="increase-seconds"&gt;+ 1 sec&lt;/button&gt;
              &lt;button type="button" id="decrease-seconds"&gt;- 1 sec&lt;/button&gt;
            &lt;/div&gt;</code></pre>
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

            .clock {
                display: flex;
                justify-content: center;
                gap: 32px;
            }

            .label {
                margin-bottom: 0;
                color: #c98a00;
                font-size: 24px;
            }

            .number {
                margin-top: 0;
                font-size: 56px;
                font-family: monospace;
            }

            .buttons {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 8px;
                max-width: 400px;
                margin: 0 auto;
            }

            .buttons button {
                height: 60px;
                font-size: 18px;
            }</code></pre>
            <p><code>h1::after</code> adds a short gold line under the heading, without more HTML. A <code>::after</code> element must have <code>content</code> to show, also if the content is empty.</p>
            <p><code>display: grid</code> with <code>grid-template-columns: 1fr 1fr</code> puts the six buttons in two equal columns.</p>
        """),
        ("Step 2: Show the time", """
            <p>This function shows the time:</p>
            <pre><code class="language-javascript">function twoDigits(number) {
                return String(number).padStart(2, "0");
            }

            // 125 seconds -&gt; "02" minutes and "05" seconds
            function showTime() {
                minutesText.textContent = twoDigits(Math.floor(secondsLeft / 60));
                secondsText.textContent = twoDigits(secondsLeft % 60);
            }</code></pre>
        """),
        ("Step 3: Set the time", """
            <p>One function is for all four buttons. A positive number adds time, and a negative number removes time. <code>Math.min</code> and <code>Math.max</code> keep the time between 0 and one hour:</p>
            <pre><code class="language-javascript">function changeTime(seconds) {
                secondsLeft = Math.min(MAX_SECONDS, Math.max(0, secondsLeft + seconds));
                showTime();
            }

            addMinuteButton.addEventListener("click", function () { changeTime(60); });
            removeMinuteButton.addEventListener("click", function () { changeTime(-60); });
            addSecondButton.addEventListener("click", function () { changeTime(1); });
            removeSecondButton.addEventListener("click", function () { changeTime(-1); });</code></pre>
            <p><code>addEventListener</code> must receive a function to run later. <code>changeTime(60)</code> runs immediately. For this reason, the code puts it in a small function without a name, <code>function () { changeTime(60); }</code>.</p>
        """),
        ("Step 4: Start, tick and stop", """
            <p>This function starts the clock:</p>
            <pre><code class="language-javascript">function start() {
                if (audio === null) {
                    audio = new AudioContext();
                }
                if (timer !== null || secondsLeft === 0) {
                    return;
                }
                clearInterval(beeper);
                beeper = null;
                timer = setInterval(tick, 1000);
            }</code></pre>
            <p>The test <code>timer !== null</code> is important. Without it, two pushes on Start start two intervals. Then the clock runs at two times the speed, and Stop can stop only one interval. If the clock beeps from the last time, the code also stops the beep. This function runs each second:</p>
            <pre><code class="language-javascript">function tick() {
                if (secondsLeft &gt; 0) {
                    secondsLeft = secondsLeft - 1;
                    showTime();
                }
                if (secondsLeft === 0) {
                    clearInterval(timer);
                    timer = null;
                    beep();
                    beeper = setInterval(beep, 1000);
                }
            }</code></pre>
            <p>Why does the code not only subtract 1 and look for 0? While the clock runs, the user can push "- 1 min" and set the time to 0 between two ticks. If the code always subtracts, the next tick gives -1. This is never equal to 0, and the clock counts down into negative numbers with no end.</p>
            <p>For this reason, the code subtracts only when there is time. The test for zero finds the two conditions. This function stops the clock:</p>
            <pre><code class="language-javascript">function stop() {
                clearInterval(timer);
                clearInterval(beeper);
                timer = null;
                beeper = null;
            }</code></pre>
            <p>Stop is a pause, and it also stops the beep. <code>clearInterval(null)</code> does nothing, so a test before it is not necessary.</p>
        """),
        ("Step 5: A beep without a sound file", """
            <p>The Web Audio API can make sound from code. An <strong>oscillator</strong> makes a constant tone. The code connects it to the speakers, starts it, and stops it after 0.3 seconds. This function makes a beep:</p>
            <pre><code class="language-javascript">function beep() {
                const tone = audio.createOscillator();
                tone.frequency.value = 880;              // pitch in hertz, a high A
                tone.connect(audio.destination);         // to the speakers
                tone.start();
                tone.stop(audio.currentTime + 0.3);      // 0.3 seconds long
            }</code></pre>
            <p>An oscillator can play only one time, so <code>beep()</code> makes a new oscillator each time.</p>
            <p>A page can make sound only after the user clicks on the page. For this reason, pages cannot make noise automatically. For this reason, <code>audio = new AudioContext()</code> is in <code>start()</code>, which runs after a click. It is not at the top of the script.</p>
        """),
    ],
    "test": [
        "Set 5 seconds, and push Start. Make sure that the clock counts down, and beeps one time each second at zero. Make sure that Stop stops the beep.",
        "Push Start two times fast. Make sure that the clock counts one second each second.",
        "Set 1 minute, push Start, and then immediately push \"- 1 min\". Make sure that the clock stops at 00:00 and beeps. It must not show negative numbers.",
        "While the clock beeps, add 5 seconds and push Start. Make sure that the beep stops, and the clock counts down again.",
        "At 00:30, push \"- 1 min\". Make sure that the clock goes to 00:00.",
    ],
    "try": [
        "Show the time in the browser tab. Use <code>document.title = minutesText.textContent + \":\" + secondsText.textContent</code>.",
        "Add buttons with fixed times, for example \"Soft boiled (6 min)\" and \"Hard boiled (10 min)\".",
        "For a different sound, change <code>tone.type</code> to <code>\"square\"</code> or <code>\"sawtooth\"</code>.",
    ],
}
