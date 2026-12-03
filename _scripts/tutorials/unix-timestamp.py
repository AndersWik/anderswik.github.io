"""The tutorial for unix-timestamp. Build it with: python3 _scripts/make-tutorial.py unix-timestamp"""

SPEC = {
    "slug": "unix-timestamp", "number": "04", "title": "Unix timestamp converter",
    "game": "unix-timestamp-convertor",
    "page": "pages/tools/unix-timestamp-convertor.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "date", "unix timestamp", "epoch", "iso 8601", "utc", "time zone", "regex", "Intl", "RelativeTimeFormat", "setInterval"],
    "open": "<a href=\"/assets/tutorials/unix-timestamp.html\">Open the complete timestamp converter</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a Unix timestamp converter. It converts between seconds, milliseconds, a date and time, and ISO 8601, in local time or UTC. It also shows a simple description, for example \"in 3 hours\", and a clock with the current timestamp.",
        "It uses the same two boxes as the <a href=\"/tutorials/web/data-conversion/\">Data size converter</a>. Read that tutorial first.",
    ],
    "steps": [
        ("Unix timestamps", """
            <p>A Unix timestamp is the number of seconds after 1970-01-01 00:00:00 UTC. The name of this time is "the epoch". The timestamp is the same number at all locations in the world, so it is a good method to keep a time. Time zones are important only when you show the time to a person. Some examples:</p>
            <pre><code class="language-plaintext">0            1970-01-01 00:00:00 UTC
            1700000000   2023-11-14 22:13:20 UTC</code></pre>
            <p>The JavaScript <code>Date</code> uses <strong>milliseconds</strong> after the epoch. <code>Date.now()</code> gives the current time in milliseconds.</p>
        """),
        ("The method: go through milliseconds", """
            <p>The data converter goes through bits. In the same way, this converter changes each input into milliseconds. Then it changes the milliseconds into the necessary format:</p>
            <pre><code class="language-plaintext">seconds        ms = seconds x 1000
            milliseconds   ms = milliseconds
            date/time      ms = read "2026-11-01 12:00:00" in the chosen time zone
            ISO 8601       ms = Date.parse("2026-11-01T11:00:00.000Z")</code></pre>
        """),
        ("Step 1: The page", """
            <p>Make <code>unix-timestamp.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Unix timestamp converter&lt;/h1&gt;

            &lt;p&gt;
              Current Unix timestamp: &lt;span id="now-seconds"&gt;&lt;/span&gt;
              &lt;button type="button" id="now-button"&gt;Use now&lt;/button&gt;
            &lt;/p&gt;

            &lt;div class="columns"&gt;
              &lt;div&gt;
                &lt;label for="input-select"&gt;From&lt;/label&gt;
                &lt;select id="input-select"&gt;
                    &lt;option value="seconds" selected&gt;Unix timestamp (seconds)&lt;/option&gt;
                    &lt;option value="milliseconds"&gt;Unix timestamp (milliseconds)&lt;/option&gt;
                    &lt;option value="datetime"&gt;Date/Time (YYYY-MM-DD HH:MM:SS)&lt;/option&gt;
                    &lt;option value="iso"&gt;ISO 8601 (UTC)&lt;/option&gt;
                &lt;/select&gt;
                &lt;input type="text" id="input-field" placeholder="1700000000" aria-label="From value"&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;label for="output-select"&gt;To&lt;/label&gt;
                &lt;select id="output-select"&gt;
                    &lt;option value="seconds"&gt;Unix timestamp (seconds)&lt;/option&gt;
                    &lt;option value="milliseconds"&gt;Unix timestamp (milliseconds)&lt;/option&gt;
                    &lt;option value="datetime" selected&gt;Date/Time (YYYY-MM-DD HH:MM:SS)&lt;/option&gt;
                    &lt;option value="iso"&gt;ISO 8601 (UTC)&lt;/option&gt;
                &lt;/select&gt;
                &lt;input type="text" id="output-field" aria-label="To value"&gt;
              &lt;/div&gt;
            &lt;/div&gt;

            &lt;label for="zone-select"&gt;Time zone&lt;/label&gt;
            &lt;select id="zone-select"&gt;
              &lt;option value="local" id="local-option"&gt;Local&lt;/option&gt;
              &lt;option value="utc"&gt;UTC&lt;/option&gt;
            &lt;/select&gt;

            &lt;p id="details"&gt;&amp;ndash;&lt;/p&gt;

            &lt;details&gt;
              &lt;summary&gt;Durations in seconds&lt;/summary&gt;
              &lt;table&gt;
                &lt;tr&gt;&lt;td&gt;1 minute&lt;/td&gt;&lt;td&gt;60&lt;/td&gt;&lt;/tr&gt;
                &lt;tr&gt;&lt;td&gt;1 hour&lt;/td&gt;&lt;td&gt;3600&lt;/td&gt;&lt;/tr&gt;
                &lt;tr&gt;&lt;td&gt;1 day&lt;/td&gt;&lt;td&gt;86400&lt;/td&gt;&lt;/tr&gt;
                &lt;tr&gt;&lt;td&gt;1 week&lt;/td&gt;&lt;td&gt;604800&lt;/td&gt;&lt;/tr&gt;
                &lt;tr&gt;&lt;td&gt;1 month (30.44 days)&lt;/td&gt;&lt;td&gt;2629743&lt;/td&gt;&lt;/tr&gt;
                &lt;tr&gt;&lt;td&gt;1 year (365.24 days)&lt;/td&gt;&lt;td&gt;31556926&lt;/td&gt;&lt;/tr&gt;
              &lt;/table&gt;
            &lt;/details&gt;</code></pre>
            <p>The table at the bottom is in <code>&lt;details&gt;</code>. The browser shows only the <code>&lt;summary&gt;</code> until you click it. This gives a box that opens and closes without JavaScript. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            .columns {
                display: flex;
                flex-wrap: wrap;
                gap: 16px;
            }

            .columns &gt; div {
                flex: 1;
                min-width: 250px;
            }

            label {
                display: block;
                margin-top: 16px;
            }

            select,
            input {
                display: block;
                width: 100%;
                box-sizing: border-box;
                padding: 8px;
                margin-top: 4px;
                font-size: 18px;
            }

            #now-seconds {
                font-family: monospace;
                font-weight: bold;
            }

            table {
                border-collapse: collapse;
            }

            td {
                border: 1px solid #ccc;
                padding: 4px 8px;
            }</code></pre>
        """),
        ("Step 2: Elements and some small helpers", """
            <p>This code finds the elements, and has some small helpers:</p>
            <pre><code class="language-javascript">const leftFormat = document.getElementById("input-select");
            const leftValue = document.getElementById("input-field");
            const rightFormat = document.getElementById("output-select");
            const rightValue = document.getElementById("output-field");
            const zoneSelect = document.getElementById("zone-select");
            const localOption = document.getElementById("local-option");
            const details = document.getElementById("details");
            const nowSeconds = document.getElementById("now-seconds");
            const nowButton = document.getElementById("now-button");

            function useUtc() {
                return zoneSelect.value === "utc";
            }

            // 7 -&gt; "07"
            function pad(number) {
                return String(number).padStart(2, "0");
            }</code></pre>
        """),
        ("Step 3: Read a date and time", """
            <p>The code reads the text with a regular expression. Each pair of brackets <code>( )</code> captures a part. <code>\\d{4}</code> is four digits, and <code>(?: )?</code> makes a group optional. This regular expression accepts <code>2026-11-01</code>, <code>2026-11-01 12:00</code> and <code>2026-11-01 12:00:30</code>:</p>
            <pre><code class="language-javascript">const match = text.match(
                /^(\\d{4})-(\\d{1,2})-(\\d{1,2})(?:[ T](\\d{1,2}):(\\d{2})(?::(\\d{2}))?)?$/
            );</code></pre>
            <p>If the text does not agree with the regular expression, <code>match</code> is <code>null</code>. If it agrees, <code>match[1]</code> to <code>match[6]</code> are the parts. A part that is not there is <code>undefined</code>. This code changes the parts into numbers, and a part that is not there becomes 0:</p>
            <pre><code class="language-javascript">const [year, month, day, hour, minute, second] = match
                .slice(1)
                .map((part) =&gt; Number(part || 0));</code></pre>
            <p>Now the code makes the date. <strong>In JavaScript, the months start at 0</strong>, so January is 0. For this reason, the code has <code>month - 1</code>. <code>Date.UTC()</code> reads the numbers as UTC, and <code>new Date(...)</code> reads them as local time:</p>
            <pre><code class="language-javascript">const date = useUtc()
                ? new Date(Date.UTC(year, month - 1, day, hour, minute, second))
                : new Date(year, month - 1, day, hour, minute, second);</code></pre>
            <h3>Dates that are not possible</h3>
            <p><code>Date</code> gives no error for a date that is not possible. It moves the date forward and shows no message. <code>2026-02-31</code> becomes March 3, and <code>24:00</code> becomes the next day. To find this problem, the code reads the parts from the date again. Then it compares them with the text that you typed:</p>
            <pre><code class="language-javascript">const parts = useUtc()
                ? [date.getUTCFullYear(), date.getUTCMonth() + 1, date.getUTCDate(), date.getUTCHours(), date.getUTCMinutes(), date.getUTCSeconds()]
                : [date.getFullYear(), date.getMonth() + 1, date.getDate(), date.getHours(), date.getMinutes(), date.getSeconds()];

            if (parts.join() !== [year, month, day, hour, minute, second].join()) {
                return NaN;
            }
            return date.getTime();</code></pre>
            <p><code>join()</code> changes an array into a string, for example <code>"2026,2,31,0,0,0"</code>. This is an easy method to compare two arrays. The comparison also finds local times that do not exist, because the clocks go forward one hour for summer time.</p>
        """),
        ("Step 4: All formats to milliseconds, and back", """
            <p>A <code>switch</code> selects the code for a format. <code>return</code> stops the function, so <code>break</code> is not necessary. This function changes all formats into milliseconds:</p>
            <pre><code class="language-javascript">function toMilliseconds(text, format) {
                switch (format) {
                    case "seconds":
                        return Number(text) * 1000;
                    case "milliseconds":
                        return Number(text);
                    case "datetime":
                        return parseDateTime(text);
                    case "iso":
                        return Date.parse(text);
                }
            }</code></pre>
            <p>To change the milliseconds back, <code>fromMilliseconds()</code> makes the date text from <code>getFullYear()</code>, <code>getMonth() + 1</code> and the other functions. For UTC, it uses the <code>getUTC...</code> functions. It uses <code>pad()</code>, so 7 becomes <code>07</code>. <code>toISOString()</code> gives ISO 8601, which is always in UTC and ends with <code>Z</code>. The full function is in the complete script below.</p>
        """),
        ("Step 5: \"in 3 hours\"", """
            <p><code>Intl.RelativeTimeFormat</code> writes text such as "3 hours ago" or "tomorrow" in all languages. The code only selects the largest unit that is correct. This function writes the text:</p>
            <pre><code class="language-javascript">function relativeTime(ms) {
                const units = [
                    ["year", 31556926],
                    ["month", 2629743],
                    ["week", 604800],
                    ["day", 86400],
                    ["hour", 3600],
                    ["minute", 60],
                    ["second", 1],
                ];
                const seconds = Math.round((ms - Date.now()) / 1000);
                const formatter = new Intl.RelativeTimeFormat("en", { numeric: "auto" });

                for (const [unit, size] of units) {
                    if (Math.abs(seconds) &gt;= size || unit === "second") {
                        return formatter.format(Math.round(seconds / size), unit);
                    }
                }
            }</code></pre>
            <p><code>toLocaleString()</code> with <code>dateStyle: "full"</code> writes the full date. With <code>timeZone: "UTC"</code>, it shows UTC. With <code>undefined</code>, it uses the time zone of the browser.</p>
        """),
        ("Step 6: Update, and the clock", """
            <p><code>update()</code> works as in the data converter. It also examines the date, because <code>new Date()</code> can use only approximately 275 000 years before and after 1970:</p>
            <pre><code class="language-javascript">function update(fromValue, fromFormat, toValue, toFormat) {
                const text = fromValue.value.trim();
                const ms = toMilliseconds(text, fromFormat.value);

                if (text === "" || isNaN(ms) || isNaN(new Date(ms).getTime())) {
                    toValue.value = "";
                    details.textContent = text === "" ? "–" : "Can't read that value";
                    return;
                }

                toValue.value = fromMilliseconds(ms, toFormat.value);
                details.textContent = describe(ms);
            }</code></pre>
            <p>The clock uses <code>setInterval</code>, which runs a function many times, with a pause between the runs. Here the pause is 1000 milliseconds:</p>
            <pre><code class="language-javascript">function tick() {
                nowSeconds.textContent = Math.floor(Date.now() / 1000);
            }

            tick();
            setInterval(tick, 1000);</code></pre>
            <p>The code also runs <code>tick()</code> one time at the start. For this reason, the clock shows immediately, not after the first second.</p>
        """),
    ],
    "test": [
        "Convert seconds <code>0</code> to ISO 8601. The result is <code>1970-01-01T00:00:00.000Z</code>.",
        "Convert date/time <code>2024-02-29</code> to seconds. The result is <code>1709164800</code>. 2024 is a leap year.",
        "Type <code>2026-02-31</code>, and then <code>2026-01-01 24:00</code>. Make sure that the tool shows \"Can't read that value\".",
        "Convert seconds <code>2147483647</code> to date/time. The result is <code>2038-01-19 03:14:07</code>. This is the last second that a signed 32-bit number can hold.",
        "Push <strong>Use now</strong>. Then change between Local and UTC.",
    ],
    "test_intro": """
            <p>Select UTC, so that the results are the same for all persons:</p>
        """,
    "try": [
        "Add a \"Copy\" button next to the right box.",
        "Add a time zone select with names such as <code>Europe/Stockholm</code>. Give the selected name to <code>toLocaleString</code> as <code>timeZone</code>.",
    ],
}
