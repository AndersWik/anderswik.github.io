"""The tutorial for countdown. Build it with: python3 _scripts/make-tutorial.py countdown"""

SPEC = {
    "slug": "countdown", "number": "02", "title": "Countdown",
    "page": "pages/tools/countdown.html",
    "chapter": "04", "chapter_title": "Timers and dates",
    "keywords": ["javascript", "countdown", "setInterval", "clearInterval", "URLSearchParams", "form", "get", "css animation", "keyframes"],
    "open": "<a href=\"/assets/tutorials/countdown.html?to=2099-01-01T00:00&title=Year%202099\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a countdown to a date, in days, hours, minutes and seconds. The page reads the date, a title, and an image for the end from the address. This is an example:",
        "<pre><code class=\"language-plaintext\">countdown.html?to=2026-12-24T15:00&amp;title=Christmas&amp;url=https://example.com/tree.jpg</code></pre>",
        "Then all persons can make a countdown and send it as a link, without a server or a database. A plain HTML form writes the address.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>countdown.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1 id="countdown-title"&gt;Countdown&lt;/h1&gt;

            &lt;div class="clock"&gt;
              &lt;div&gt;
                &lt;p class="label"&gt;Days&lt;/p&gt;
                &lt;p class="number" id="output-days"&gt;00&lt;/p&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;p class="label"&gt;Hours&lt;/p&gt;
                &lt;p class="number" id="output-hours"&gt;00&lt;/p&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;p class="label"&gt;Minutes&lt;/p&gt;
                &lt;p class="number" id="output-minutes"&gt;00&lt;/p&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;p class="label"&gt;Seconds&lt;/p&gt;
                &lt;p class="number" id="output-seconds"&gt;00&lt;/p&gt;
              &lt;/div&gt;
            &lt;/div&gt;

            &lt;div id="image-container"&gt;&lt;/div&gt;

            &lt;form method="get"&gt;
              &lt;label for="to"&gt;Count down to&lt;/label&gt;
              &lt;input type="datetime-local" id="to" name="to" required&gt;

              &lt;label for="title"&gt;Title&lt;/label&gt;
              &lt;input type="text" id="title" name="title"&gt;

              &lt;label for="url"&gt;Image when done&lt;/label&gt;
              &lt;input type="url" id="url" name="url" placeholder="https://"&gt;

              &lt;button type="submit"&gt;Start countdown&lt;/button&gt;
            &lt;/form&gt;</code></pre>
            <p>Look at the form at the bottom. It has <code>method="get"</code> and no <code>action</code>. When you push the button, the browser opens the same page again, with the fields in the address. The address is <code>?to=...&amp;title=...&amp;url=...</code>. The <code>name</code> of each field becomes the name in the address. This is plain HTML, and JavaScript is not necessary.</p>
            <p><code>type="datetime-local"</code> shows a date and time picker. It gives text such as <code>2026-12-24T15:00</code>, which <code>new Date()</code> can read. With <code>required</code>, the browser does not send the form without a date. This is the CSS:</p>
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

            .blink {
                animation: blink 400ms infinite alternate;
            }

            @keyframes blink {
                from {
                    opacity: 1;
                }
                to {
                    opacity: 0;
                }
            }

            #image-container img {
                max-width: 100%;
            }

            form {
                max-width: 400px;
                margin: 40px auto 0;
                text-align: left;
            }

            form label {
                display: block;
                margin-top: 12px;
            }

            form input {
                display: block;
                width: 100%;
                box-sizing: border-box;
                padding: 8px;
            }

            form button {
                margin-top: 16px;
                padding: 8px 16px;
            }</code></pre>
            <p><code>h1::after</code> adds a short gold line under the heading, without more HTML. A <code>::after</code> element must have <code>content</code> to show, also if the content is empty.</p>
            <p>The <code>.blink</code> class uses a CSS animation. <code>@keyframes blink</code> sets the change, from <code>opacity: 1</code> (visible) to <code>opacity: 0</code> (not visible). <code>animation: blink 400ms infinite alternate</code> runs the animation every 400 milliseconds, forward and back, with no end. JavaScript must only add the class.</p>
        """),
        ("Step 2: Read the address", """
            <p><code>window.location.search</code> is the part of the address from <code>?</code>. <code>URLSearchParams</code> reads it, and also decodes details such as <code>%20</code> for spaces. This code reads the address:</p>
            <pre><code class="language-javascript">const params = new URLSearchParams(window.location.search);
            const endDate = new Date(params.get("to"));
            const imageUrl = params.get("url");</code></pre>
            <p><code>params.get("to")</code> gives the text. If the address has no <code>to</code>, it gives <code>null</code>.</p>
        """),
        ("Step 3: Divide seconds into days, hours, minutes and seconds", """
            <p>These functions show the time until the date:</p>
            <pre><code class="language-javascript">function showTimeLeft(totalSeconds) {
                const days = Math.floor(totalSeconds / (24 * 60 * 60));
                const hours = Math.floor(totalSeconds / (60 * 60)) % 24;
                const minutes = Math.floor(totalSeconds / 60) % 60;
                const seconds = totalSeconds % 60;

                daysText.textContent = twoDigits(days);
                hoursText.textContent = twoDigits(hours);
                minutesText.textContent = twoDigits(minutes);
                secondsText.textContent = twoDigits(seconds);
            }</code></pre>
            <p><code>%</code> gives the remainder. For example, <code>Math.floor(totalSeconds / 60)</code> is the total number of minutes. <code>% 60</code> keeps only the minutes that do not fill a full hour. Type <code>showTimeLeft(90061)</code> in the console. That is 1 day, 1 hour, 1 minute and 1 second, so it shows <code>01 01 01 01</code>.</p>
            <p><code>twoDigits()</code> uses <code>padStart(2, "0")</code> to change <code>7</code> into <code>"07"</code>.</p>
        """),
        ("Step 4: Tick every second", """
            <p>This function runs each second:</p>
            <pre><code class="language-javascript">function tick() {
                const secondsLeft = Math.ceil((endDate - new Date()) / 1000);

                if (secondsLeft &lt;= 0) {
                    showTimeLeft(0);
                    finish();
                } else {
                    showTimeLeft(secondsLeft);
                }
            }</code></pre>
            <p>When you subtract two dates, the result is in milliseconds. <code>Math.ceil</code> rounds up. For this reason, the clock shows <code>00:01</code> during the last second, not <code>00:00</code>.</p>
            <p><code>setInterval(tick, 1000)</code> runs <code>tick</code> each second, and gives an id. <code>clearInterval(id)</code> stops it:</p>
            <pre><code class="language-javascript">function finish() {
                clearInterval(timer);

                [daysText, hoursText, minutesText, secondsText].forEach(function (element) {
                    element.classList.add("blink");
                });

                if (imageUrl) {
                    const image = document.createElement("img");
                    image.src = imageUrl;
                    image.style.width = "100%";
                    imageContainer.appendChild(image);
                }
            }</code></pre>
        """),
        ("Step 5: Start carefully", """
            <p>All the data in the address comes from the person who made the link. For this reason, the code must be careful with it:</p>
            <pre><code class="language-javascript">if (params.get("title")) {
                titleText.textContent = params.get("title");
            }

            if (params.get("to") &amp;&amp; isValidDate(endDate)) {
                timer = setInterval(tick, 1000);
                tick();
            }</code></pre>
            <ul>
                <li>The code writes the title with <code>textContent</code>, never with <code>innerHTML</code>. If not, a link with <code>?title=&lt;img src=x onerror=...&gt;</code> can run all scripts on the page. The name of this type of attack is cross-site scripting, or XSS.</li>
                <li>If there is no title, <code>params.get("title")</code> is <code>null</code>. If the form field was empty, it is <code>""</code>. The two values are false. For this reason, an empty field keeps the heading "Countdown".</li>
                <li><code>new Date("not a date")</code> gives an "Invalid Date", with the time <code>NaN</code>. <code>isValidDate()</code> finds that with <code>isNaN(date.getTime())</code>.</li>
                <li><strong>A problem:</strong> <code>new Date(null)</code> is valid. It is 1 January 1970. Without the <code>params.get("to")</code> test, a page with no date shows a countdown at its end, with zeros that blink. With the test, the page shows 00, and waits until you complete the form.</li>
                <li>The code itself runs <code>tick()</code> one time. For this reason, the numbers show immediately, not after the first second.</li>
              </ul>
        """),
    ],
    "test": [
        "Open the page with no text after <code>.html</code>. Make sure that it shows the heading \"Countdown\" and 00 in all the boxes, and that nothing blinks.",
        "In the form, write a time two minutes from now, and an image address. Make sure that at zero, the numbers blink and the image shows.",
        "Do a test with <code>?to=nonsense</code> and <code>?to=2000-01-01T00:00</code>.",
        "Do a test with <code>?to=2099-01-01T00:00&amp;title=&lt;b&gt;hi&lt;/b&gt;</code>. Make sure that the title shows the tags as text.",
    ],
    "try": [
        "Fill the form with the current settings. Then it is easy to change one of them.",
        "Show \"Starts in\" before the date, and \"Started ago\" after it. After the date, count up and do not stop.",
    ],
}
