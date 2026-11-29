"""The tutorial for timezone-converter. Build it with: python3 _scripts/make-tutorial.py timezone-converter"""

SPEC = {
    "slug": "timezone-converter", "number": "05", "title": "Time zone converter",
    "page": "pages/tools/timezone-converter.html",
    "chapter": "04", "chapter_title": "Timers and dates",
    "keywords": ["javascript", "date", "time zone", "utc", "offset", "summer time", "daylight saving time", "Intl", "DateTimeFormat", "formatToParts", "supportedValuesOf", "datalist", "datetime-local", "Date.UTC", "localStorage"],
    "open": "<a href=\"/assets/tutorials/timezone-converter.html\">Open the finished time zone converter</a>",
    "keep_finished": True,
    "intro": [
        "We build a time zone converter: pick a date and time in one time zone, and see what the clock shows in another. It starts with the time now in your own time zone, knows every time zone in the world, and gets summer time right.",
        "Read the <a href=\"/tutorials/web/unix-timestamp/\">Unix timestamp converter</a> first. It explains what a moment in time is in JavaScript.",
    ],
    "steps": [
        ("The idea: instants and wall time", """
            <p>A moment in time, an <strong>instant</strong>, is the same everywhere: milliseconds since 1970 in UTC, like <code>Date.now()</code>. What differs is the <strong>wall time</strong>, what the clock on the wall shows. At the same instant it is 22:00 in Stockholm and 06:00 the next morning in Tokyo.</p>
            <p>So converting is two steps: from the wall time in the first zone to an instant, and from the instant to the wall time in the second zone.</p>
            <p>Time zones have names like <code>Europe/Stockholm</code> and <code>America/New_York</code>, from a list called the IANA time zone database. A zone is more than a number of hours: it also has rules for summer time, which change from country to country and from year to year. We never write those rules ourselves. The browser knows them, through <code>Intl.DateTimeFormat</code>.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>timezone-converter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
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
            <p><code>type="datetime-local"</code> gives a box for a date and a time, with a calendar to pick from. Its value is text like <code>2026-12-24T15:00</code>, whatever it looks like on the screen.</p>
            <p><code>list="zones"</code> connects an input to a <code>&lt;datalist&gt;</code>: as you type, the browser suggests the options in the list. Type "Tok" and it suggests <code>Asia/Tokyo</code>. With over 400 time zones, that is much easier than scrolling a long select.</p>
        """),
        ("Step 2: All the time zones", """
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
                <li><code>resolvedOptions().timeZone</code> is the time zone the computer is set to. That is where we start.</li>
                <li><code>Intl.supportedValuesOf("timeZone")</code> lists every zone the browser knows. It is quite new, so older browsers get a short list instead.</li>
                <li>To check a name, we just try to use it: <code>Intl.DateTimeFormat</code> throws an error for a time zone it doesn't know.</li>
              </ul>
        """),
        ("Step 3: From an instant to wall time", """
            <p>This direction is easy: <code>Intl.DateTimeFormat</code> with a <code>timeZone</code> shows an instant in any zone. <code>formatToParts</code> gives us the year, month, day and so on one by one, as numbers we can count with, instead of a text like "12/24/2026, 3:00 PM" that looks different in every language:</p>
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
            <p>A zone's <strong>offset</strong> is how far its clock is ahead of UTC: +60 minutes for Stockholm in winter, +120 in summer, -300 for New York in winter. JavaScript has no function for it, but there is a neat trick: take the wall time, read it as if it were UTC, and compare with the real instant. The difference is the offset.</p>
            <pre><code class="language-javascript">function offsetMinutes(zone, instant) {
                const w = wallTime(zone, instant);
                const asUtc = Date.UTC(w.year, w.month - 1, w.day, w.hour, w.minute, w.second);
                const wholeSeconds = Math.floor(instant / 1000) * 1000;
                return Math.round((asUtc - wholeSeconds) / 60000);
            }</code></pre>
            <p>The offset depends on the instant, not only on the zone, because of summer time. That is why it takes both.</p>
        """),
        ("Step 5: From wall time to an instant", """
            <p>This is the hard direction, and the heart of the converter. There is no function that says "15:00 on 24 December in New York, what instant is that?". So we guess, and correct:</p>
            <pre><code class="language-javascript">function wallTimeToInstant(w, zone) {
                const guess = Date.UTC(w.year, w.month - 1, w.day, w.hour, w.minute);
                const first = guess - offsetMinutes(zone, guess) * 60000;
                return guess - offsetMinutes(zone, first) * 60000;
            }</code></pre>
              <ol>
                <li>Pretend the wall time is UTC. That is wrong by exactly the zone's offset.</li>
                <li>Take away the offset at that guess. Most of the time, that is the answer.</li>
                <li>But near a summer time change, the guess can be on the other side of the change, with the wrong offset. So we ask for the offset again, at the instant we got, and use that one.</li>
              </ol>
            <p>Twice a year it gets strange. When the clocks jump forward, from 02:00 to 03:00, the times in between never happen: 02:30 doesn't exist. When they go back, from 03:00 to 02:00, 02:30 happens twice. The converter can't fix that, but it can tell you: if the instant we found shows another time on the clock than the one you asked for, the time didn't exist.</p>
        """),
        ("Step 6: Show the result", """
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
                <li><code>classList.toggle("is-invalid", ...)</code> marks a time zone box red when the name isn't a known zone, and takes the red away again when it is.</li>
                <li><code>formatTime</code> and <code>formatDate</code> use <code>Intl.DateTimeFormat</code> with the language <code>undefined</code>, which means the browser's own. A Swedish browser shows 06:00 and an American one 6:00 AM, with no code from us.</li>
                <li>The difference comes from the two offsets: Tokyo +540 minus Stockholm +60 is 480 minutes, 8 hours ahead. Some zones are half or a quarter hour off, like India (+5:30) and Nepal (+5:45), so <code>durationText</code> shows minutes too.</li>
                <li>To see if it is another day there, we compare the two dates as days, with <code>Date.UTC</code>. 86400000 is the number of milliseconds in a day.</li>
              </ul>
            <p>These small helpers turn numbers into text:</p>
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
            <p>"Now" is the time now as the clock shows it in the "from" zone, which isn't always your own: if you convert from Tokyo, Now is the time in Tokyo. The two time zones are saved with <code>localStorage</code>, so the next time you open the converter, it remembers the places you use.</p>
        """),
    ],
    "test": [
        "12:00 on 1 July in Stockholm is 06:00 in New York, 6 hours behind.",
        "12:00 on 15 March in Stockholm is 07:00 in New York: only 5 hours behind, because the USA starts summer time three weeks before Europe.",
        "22:00 on New Year's Eve in Stockholm is 06:00 on New Year's Day in Tokyo: the next day.",
        "00:00 UTC is 05:30 in <code>Asia/Kolkata</code> and 05:45 in <code>Asia/Kathmandu</code>.",
        "08:00 in Sydney is 23:00 the day before in London in June, but 21:00 in January: Sydney has summer time when Europe has winter.",
        "02:30 on 29 March 2026 in Stockholm doesn't exist. The note should say so.",
        "Type a zone that doesn't exist, like <code>Mars/Olympus</code>. The box should turn red.",
    ],
    "test_intro": """
            <p>Time zones are full of surprises, so test with times you know the answer to:</p>
        """,
    "try": [
        "Show the time in several zones at once, like a wall of clocks in an office.",
        "Add a \"Meeting planner\": the hours from 8 to 17 in one zone, side by side with the same hours in another, so you can find a time that works for both.",
        "Show when the next summer time change in the \"from\" zone is. Hint: step through the next year one day at a time and watch <code>offsetMinutes</code>.",
    ],
}
