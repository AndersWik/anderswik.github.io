"""The tutorial for timezone-converter. Build it with: python3 _scripts/make-tutorial.py timezone-converter"""

SPEC = {
    "slug": "timezone-converter", "number": "05", "title": "Time zone converter",
    "page": "pages/tools/timezone-converter.html",
    "chapter": "04", "chapter_title": "Timers and dates",
    "keywords": ["javascript", "date", "time zone", "utc", "offset", "summer time", "daylight saving time", "Intl", "DateTimeFormat", "formatToParts", "supportedValuesOf", "datalist", "datetime-local", "Date.UTC", "localStorage"],
    "open": "<a href=\"/assets/tutorials/timezone-converter.html\">Open the complete time zone converter</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a time zone converter. Select a date and a time in one time zone. Then the converter shows the time on the clock in a different time zone. At the start, it shows the current time in your time zone. It has all the time zones in the world, and it calculates summer time correctly.",
        "Read the <a href=\"/tutorials/web/unix-timestamp/\">Unix timestamp converter</a> first. It explains a moment in time in JavaScript.",
    ],
    "steps": [
        ("The method: instants and wall time", """
            <p>A moment in time, an <strong>instant</strong>, is the same at all locations. It is the milliseconds after 1970 in UTC, as <code>Date.now()</code> gives. The <strong>wall time</strong> is different. It is the time on the clock on the wall. At the same instant, it is 22:00 in Stockholm and 06:00 the next morning in Tokyo.</p>
            <p>For this reason, a conversion has two steps. First, change the wall time in the first zone to an instant. Then change the instant to the wall time in the second zone.</p>
            <p>Time zones have names such as <code>Europe/Stockholm</code> and <code>America/New_York</code>, from the IANA time zone database. A zone is more than a number of hours. It also has rules for summer time, which are different in each country, and which change from year to year. The code does not contain these rules. The browser has them in <code>Intl.DateTimeFormat</code>.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>timezone-converter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;h1&gt;Time zone converter&lt;/h1&gt;
            &lt;p&gt;What time is it there, when it is this time here?&lt;/p&gt;

            &lt;label for="when"&gt;Date and time&lt;/label&gt;
            &lt;input type="datetime-local" id="when"&gt;
            &lt;button type="button" id="now"&gt;Now&lt;/button&gt;

            &lt;div class="columns"&gt;
              &lt;div&gt;
                &lt;label for="from"&gt;From time zone&lt;/label&gt;
                &lt;input id="from" list="zones" autocomplete="off" spellcheck="false"&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;label for="to"&gt;To time zone&lt;/label&gt;
                &lt;input id="to" list="zones" autocomplete="off" spellcheck="false"&gt;
              &lt;/div&gt;
            &lt;/div&gt;
            &lt;button type="button" id="swap"&gt;Swap ⇄&lt;/button&gt;
            &lt;datalist id="zones"&gt;&lt;/datalist&gt;

            &lt;div class="result"&gt;
              &lt;p id="from-text"&gt;&lt;/p&gt;
              &lt;p id="to-time" class="to-time"&gt;--:--&lt;/p&gt;
              &lt;p id="to-date"&gt;&lt;/p&gt;
              &lt;p id="difference"&gt;&lt;/p&gt;
              &lt;p id="note" class="note" hidden&gt;&lt;/p&gt;
            &lt;/div&gt;</code></pre>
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

            input {
                display: block;
                width: 100%;
                box-sizing: border-box;
                padding: 8px;
                margin-top: 4px;
                font-size: 18px;
            }

            /* A time zone the browser doesn't know. */
            input.is-invalid {
                border: 2px solid red;
            }

            button {
                margin-top: 8px;
                padding: 8px 16px;
                font-size: 16px;
            }

            .result {
                margin-top: 24px;
                padding: 16px;
                background-color: #f3f3f3;
                border-radius: 8px;
            }

            .result p {
                margin: 4px 0;
            }

            .to-time {
                font-size: 56px;
                font-weight: bold;
            }

            .note {
                color: red;
            }</code></pre>
            <p><code>type="datetime-local"</code> gives a box for a date and a time, with a calendar. Its value is text such as <code>2026-12-24T15:00</code>, also if the screen shows the date differently.</p>
            <p><code>list="zones"</code> connects an input to a <code>&lt;datalist&gt;</code>. While you type, the browser shows the options in the list that agree with your text. Type "Tok", and the browser shows <code>Asia/Tokyo</code>. There are more than 400 time zones, so this is much easier than a long select.</p>
        """),
        ("Step 2: All the time zones", """
            <p>This code finds the time zones:</p>
            <pre><code class="language-javascript">function systemZone() {
                return Intl.DateTimeFormat().resolvedOptions().timeZone;
            }

            function allZones() {
                if (typeof Intl.supportedValuesOf === "function") {
                    return Intl.supportedValuesOf("timeZone");
                }
                return ["UTC", "Europe/London", "Europe/Stockholm", "Europe/Berlin", "America/New_York",
                    "America/Chicago", "America/Los_Angeles", "Asia/Tokyo", "Asia/Kolkata", "Australia/Sydney"];
            }

            function isZone(name) {
                try {
                    new Intl.DateTimeFormat("en", { timeZone: name });
                    return name !== "";
                } catch (error) {
                    return false;
                }
            }</code></pre>
            <ul>
                <li><code>resolvedOptions().timeZone</code> is the time zone of the computer. The converter starts with this zone.</li>
                <li><code>Intl.supportedValuesOf("timeZone")</code> lists all the zones of the browser. It is quite new, so older browsers receive a short list.</li>
                <li>To examine a name, the code uses it. <code>Intl.DateTimeFormat</code> throws an error for an unknown time zone.</li>
              </ul>
        """),
        ("Step 3: From an instant to wall time", """
            <p>This direction is easy. <code>Intl.DateTimeFormat</code> with a <code>timeZone</code> shows an instant in all zones. <code>formatToParts</code> gives the year, the month, the day and the other parts, one at a time, as numbers. A text such as "12/24/2026, 3:00 PM" is different in each language, but these numbers are not. This function gives the wall time:</p>
            <pre><code class="language-javascript">function wallTime(zone, instant) {
                const parts = new Intl.DateTimeFormat("en-US", {
                    timeZone: zone,
                    hourCycle: "h23",
                    year: "numeric", month: "2-digit", day: "2-digit",
                    hour: "2-digit", minute: "2-digit", second: "2-digit"
                }).formatToParts(new Date(instant));
                const get = function (type) {
                    return Number(parts.find(function (part) { return part.type === type; }).value);
                };
                return {
                    year: get("year"), month: get("month"), day: get("day"),
                    hour: get("hour"), minute: get("minute"), second: get("second")
                };
            }</code></pre>
            <p><code>hourCycle: "h23"</code> asks for hours from 0 to 23. Without it, some browsers write midnight as 24.</p>
        """),
        ("Step 4: The offset", """
            <p>The <strong>offset</strong> of a zone is the difference between its clock and UTC. It is +60 minutes for Stockholm in winter, +120 in summer, and -300 for New York in winter. JavaScript has no function for it, but there is a good method. Read the wall time as UTC, and compare it with the real instant. The difference is the offset:</p>
            <pre><code class="language-javascript">function offsetMinutes(zone, instant) {
                const w = wallTime(zone, instant);
                const asUtc = Date.UTC(w.year, w.month - 1, w.day, w.hour, w.minute, w.second);
                const wholeSeconds = Math.floor(instant / 1000) * 1000;
                return Math.round((asUtc - wholeSeconds) / 60000);
            }</code></pre>
            <p>Because of summer time, the offset changes with the instant, not only with the zone. For this reason, the function must receive the two values.</p>
        """),
        ("Step 5: From wall time to an instant", """
            <p>This direction is difficult, and it is the most important part of the converter. No function gives the instant of "15:00 on 24 December in New York". For this reason, the code estimates the instant, and then corrects it:</p>
            <pre><code class="language-javascript">function wallTimeToInstant(w, zone) {
                const guess = Date.UTC(w.year, w.month - 1, w.day, w.hour, w.minute);
                const first = guess - offsetMinutes(zone, guess) * 60000;
                return guess - offsetMinutes(zone, first) * 60000;
            }</code></pre>
              <ol>
                <li>Use the wall time as UTC. The error is the offset of the zone.</li>
                <li>Subtract the offset at that estimate. Usually, that is the answer.</li>
                <li>Near a change of summer time, the estimate can be on the other side of the change. Then the offset is incorrect. For this reason, the code asks for the offset again, at the new instant, and uses it.</li>
              </ol>
            <p>Two times each year, there is a problem. When the clocks go forward from 02:00 to 03:00, the times between do not occur. 02:30 does not exist. When the clocks go back from 03:00 to 02:00, 02:30 occurs two times. The converter cannot solve this, but it can show it. If the clock time of the instant is not the time that you selected, that time did not exist.</p>
        """),
        ("Step 6: Show the result", """
            <p>This function shows the result:</p>
            <pre><code class="language-javascript">function convert() {
                const from = fromInput.value.trim();
                const to = toInput.value.trim();
                const w = readInput(whenInput.value);

                // A red box for a time zone the browser doesn't know.
                fromInput.classList.toggle("is-invalid", !isZone(from));
                toInput.classList.toggle("is-invalid", !isZone(to));
                if (!isZone(from) || !isZone(to) || w === null) {
                    toTimeText.textContent = "--:--";
                    toDateText.textContent = "";
                    fromText.textContent = "";
                    differenceText.textContent = w === null ? "Choose a date and time." : "Choose a time zone from the list.";
                    noteText.hidden = true;
                    return;
                }
                save(from, to);

                const instant = wallTimeToInstant(w, from);
                const fromOffset = offsetMinutes(from, instant);
                const toOffset = offsetMinutes(to, instant);

                fromText.textContent = formatTime(instant, from) + " in " + placeName(from) + " (" + offsetText(fromOffset) + ") is";
                toTimeText.textContent = formatTime(instant, to);
                toDateText.textContent = formatDate(instant, to) + " in " + placeName(to) + " (" + offsetText(toOffset) + ")";

                // How far ahead or behind, and if it is another day there.
                const ahead = toOffset - fromOffset;
                if (ahead === 0) {
                    differenceText.textContent = "The same time in both places.";
                } else {
                    differenceText.textContent = placeName(to) + " is " + durationText(Math.abs(ahead)) +
                        (ahead &gt; 0 ? " ahead of " : " behind ") + placeName(from) + ".";
                }
                const fromDay = wallTime(from, instant);
                const toDay = wallTime(to, instant);
                const dayChange = Math.round((Date.UTC(toDay.year, toDay.month - 1, toDay.day) -
                    Date.UTC(fromDay.year, fromDay.month - 1, fromDay.day)) / 86400000);
                if (dayChange === 1) {
                    differenceText.textContent += " It is the next day there.";
                } else if (dayChange === -1) {
                    differenceText.textContent += " It is the day before there.";
                }

                // When the clocks jump forward for summer time, an hour is skipped.
                // A time in that hour doesn't exist, and the instant we found shows
                // another time on the clock.
                if (fromDay.hour !== w.hour || fromDay.minute !== w.minute) {
                    noteText.textContent = inputValue(w).replace("T", " ") + " doesn't exist in " + placeName(from) +
                        ": the clocks jump forward that night. It is shown as " + formatTime(instant, from) + ".";
                    noteText.hidden = false;
                } else {
                    noteText.hidden = true;
                }
            }</code></pre>
            <ul>
                <li><code>classList.toggle("is-invalid", ...)</code> makes a time zone box red when the name is not a known zone. When the name is correct, it removes the red.</li>
                <li><code>formatTime</code> and <code>formatDate</code> use <code>Intl.DateTimeFormat</code> with the language <code>undefined</code>, which is the language of the browser. A Swedish browser shows 06:00, and an American browser shows 6:00 AM. No more code is necessary.</li>
                <li>The difference comes from the two offsets. Tokyo +540 minus Stockholm +60 is 480 minutes, which is 8 hours more. Some zones have a difference of half an hour or a quarter of an hour. Examples are India (+5:30) and Nepal (+5:45). For this reason, <code>durationText</code> also shows minutes.</li>
                <li>To find if it is a different day there, the code compares the two dates as days, with <code>Date.UTC</code>. 86400000 is the number of milliseconds in a day.</li>
              </ul>
            <p>These small helpers change numbers into text:</p>
            <pre><code class="language-javascript">function offsetText(minutes) {
                if (minutes === 0) {
                    return "UTC";
                }
                const sign = minutes &gt; 0 ? "+" : "-";
                const m = Math.abs(minutes);
                return "UTC" + sign + twoDigits(Math.floor(m / 60)) + ":" + twoDigits(m % 60);
            }

            function durationText(minutes) {
                const hours = Math.floor(minutes / 60);
                const rest = minutes % 60;
                const parts = [];
                if (hours &gt; 0) {
                    parts.push(hours + (hours === 1 ? " hour" : " hours"));
                }
                if (rest &gt; 0) {
                    parts.push(rest + " minutes");
                }
                return parts.join(" ");
            }

            function formatTime(instant, zone) {
                return new Intl.DateTimeFormat(undefined, { timeZone: zone, timeStyle: "short" }).format(instant);
            }

            function formatDate(instant, zone) {
                return new Intl.DateTimeFormat(undefined, { timeZone: zone, dateStyle: "full" }).format(instant);
            }</code></pre>
        """),
        ("Step 7: Now, swap and remember", """
            <p>This code is for the Now and Swap buttons, and saves the zones:</p>
            <pre><code class="language-javascript">function setNow() {
                const zone = isZone(fromInput.value.trim()) ? fromInput.value.trim() : systemZone();
                whenInput.value = inputValue(wallTime(zone, Date.now()));
                convert();
            }

            function swap() {
                const from = fromInput.value;
                fromInput.value = toInput.value;
                toInput.value = from;
                convert();
            }</code></pre>
            <p>"Now" is the current time on the clock in the "from" zone. This is not always your zone. If you convert from Tokyo, Now is the time in Tokyo. The code saves the two time zones with <code>localStorage</code>. For this reason, the next time that you open the converter, it shows the zones that you use.</p>
        """),
    ],
    "test": [
        "12:00 on 1 July in Stockholm is 06:00 in New York, 6 hours earlier.",
        "12:00 on 15 March in Stockholm is 07:00 in New York, only 5 hours earlier. The USA starts summer time three weeks before Europe.",
        "22:00 on New Year's Eve in Stockholm is 06:00 on New Year's Day in Tokyo. That is the next day.",
        "00:00 UTC is 05:30 in <code>Asia/Kolkata</code> and 05:45 in <code>Asia/Kathmandu</code>.",
        "In June, 08:00 in Sydney is 23:00 on the day before in London. In January, it is 21:00. Sydney has summer time when Europe has winter.",
        "02:30 on 29 March 2026 in Stockholm does not exist. Make sure that the note shows this.",
        "Type a zone that does not exist, for example <code>Mars/Olympus</code>. Make sure that the box becomes red.",
    ],
    "test_intro": """
            <p>Time zones have many surprises. For this reason, do tests with times for which the answer is clear:</p>
        """,
    "try": [
        "Show the time in many zones at the same time, as a wall of clocks in an office.",
        "Add a \"Meeting planner\". Show the hours from 8 to 17 in one zone. Next to them, show the same hours in a different zone. Then you can find a time that is good for the two zones.",
        "Show the date of the next change of summer time in the \"from\" zone. Go through the next year one day at a time, and look at <code>offsetMinutes</code>.",
    ],
}
