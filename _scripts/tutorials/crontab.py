"""The tutorial for crontab. Build it with: python3 _scripts/make-tutorial.py crontab"""

SPEC = {
    "slug": "crontab", "number": "07", "title": "Crontab checker",
    "page": "pages/tools/crontab.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "cron", "crontab", "validation", "parser", "split", "regex", "classList", "hidden", "config object"],
    "open": "<a href=\"/assets/tutorials/crontab.html\">Open the complete crontab checker</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a crontab checker. It has five boxes, one for each time field of a crontab line. When the text in a box is not valid, the box has a red border. Below the boxes, the page shows the help for the field that you change.",
        "This is the largest tutorial in the series. The most important lesson is how to keep the code small. The five fields have the same rules with different limits. For this reason, the code has the rules only <strong>one time</strong>, and some data for each field.",
    ],
    "steps": [
        ("The crontab format", """
            <pre><code class="language-plaintext">minute  hour  day(month)  month  day(week)  command
            30      6     *           *      1-5        /home/me/backup.sh    at 06:30 Monday-Friday
            */15    *     *           *      *          /home/me/check.sh     every 15 minutes</code></pre>
            <p>Each field is a list with commas between the parts. Each part of the list is one of these forms:</p>
            <pre><code class="language-plaintext">*          every value
            */step     every step:th value       */15     -&gt; 0, 15, 30, 45
            n          one value                 5
            a-b        a range, a &lt;= b           1-5
            a-b/step   a range with a step       0-30/10  -&gt; 0, 10, 20, 30
            a~b        a random value in a-b     0~30</code></pre>
            <p>The limits are:</p>
            <ul>
                <li>minute: 0-59</li>
                <li>hour: 0-23</li>
                <li>day of month: 1-31</li>
                <li>month: 1-12, or <code>JAN-DEC</code></li>
                <li>day of week: 0-7, or <code>SUN-SAT</code>. Both 0 and 7 are Sunday.</li>
              </ul>
            <p>Some cron programs also have special symbols for the day fields, for example <code>L</code> (last), <code>W</code> (weekday) and <code>#</code> (the n-th weekday). The checker accepts these symbols, but only as the full part.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>crontab.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. The page has five inputs, and a header and a help list for each field. The ids have a pattern. For the field <code>minute</code>, the ids are <code>minute-header</code> and <code>minute-txt</code>. Because of this pattern, the script can find all the elements from the name of the field. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Crontab checker&lt;/h1&gt;

            &lt;div class="fields"&gt;
              &lt;input type="text" id="minute" value="*" aria-label="minute"&gt;
              &lt;input type="text" id="hour" value="*" aria-label="hour"&gt;
              &lt;input type="text" id="day-month" value="*" aria-label="day (month)"&gt;
              &lt;input type="text" id="month" value="*" aria-label="month"&gt;
              &lt;input type="text" id="day-week" value="*" aria-label="day (week)"&gt;
            &lt;/div&gt;

            &lt;h2 id="minute-header"&gt;minute&lt;/h2&gt;
            &lt;div id="minute-txt"&gt;
              &lt;ul&gt;
                &lt;li&gt;&lt;code&gt;0-59&lt;/code&gt; 0 is the first minute of the hour&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;*&lt;/code&gt; every value&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a-b&lt;/code&gt; a range, like &lt;code&gt;4-6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a~b&lt;/code&gt; a random value in a range, like &lt;code&gt;4~6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a,b,c&lt;/code&gt; a list, like &lt;code&gt;3,5,7&lt;/code&gt; or &lt;code&gt;3-5,7-9&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;/step&lt;/code&gt; a step after &lt;code&gt;*&lt;/code&gt; or a range, like &lt;code&gt;*/15&lt;/code&gt; or &lt;code&gt;1-10/2&lt;/code&gt;&lt;/li&gt;
              &lt;/ul&gt;
            &lt;/div&gt;
            &lt;h2 id="hour-header" hidden&gt;hour&lt;/h2&gt;
            &lt;div id="hour-txt" hidden&gt;
              &lt;ul&gt;
                &lt;li&gt;&lt;code&gt;0-23&lt;/code&gt; 0 is midnight&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;*&lt;/code&gt; every value&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a-b&lt;/code&gt; a range, like &lt;code&gt;4-6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a~b&lt;/code&gt; a random value in a range, like &lt;code&gt;4~6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a,b,c&lt;/code&gt; a list, like &lt;code&gt;3,5,7&lt;/code&gt; or &lt;code&gt;3-5,7-9&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;/step&lt;/code&gt; a step after &lt;code&gt;*&lt;/code&gt; or a range, like &lt;code&gt;*/15&lt;/code&gt; or &lt;code&gt;1-10/2&lt;/code&gt;&lt;/li&gt;
              &lt;/ul&gt;
            &lt;/div&gt;
            &lt;h2 id="day-month-header" hidden&gt;day (month)&lt;/h2&gt;
            &lt;div id="day-month-txt" hidden&gt;
              &lt;ul&gt;
                &lt;li&gt;&lt;code&gt;1-31&lt;/code&gt; 1 is the first day of the month&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;*&lt;/code&gt; every value&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a-b&lt;/code&gt; a range, like &lt;code&gt;4-6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a~b&lt;/code&gt; a random value in a range, like &lt;code&gt;4~6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a,b,c&lt;/code&gt; a list, like &lt;code&gt;3,5,7&lt;/code&gt; or &lt;code&gt;3-5,7-9&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;/step&lt;/code&gt; a step after &lt;code&gt;*&lt;/code&gt; or a range, like &lt;code&gt;*/15&lt;/code&gt; or &lt;code&gt;1-10/2&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;?&lt;/code&gt; any day, when day (week) is set&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;L&lt;/code&gt; the last day of the month, &lt;code&gt;L-1&lt;/code&gt; the day before&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;15W&lt;/code&gt; the weekday closest to the 15th, &lt;code&gt;LW&lt;/code&gt; the last weekday&lt;/li&gt;
              &lt;/ul&gt;
            &lt;/div&gt;
            &lt;h2 id="month-header" hidden&gt;month&lt;/h2&gt;
            &lt;div id="month-txt" hidden&gt;
              &lt;ul&gt;
                &lt;li&gt;&lt;code&gt;1-12&lt;/code&gt; or &lt;code&gt;JAN-DEC&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;*&lt;/code&gt; every value&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a-b&lt;/code&gt; a range, like &lt;code&gt;4-6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a~b&lt;/code&gt; a random value in a range, like &lt;code&gt;4~6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a,b,c&lt;/code&gt; a list, like &lt;code&gt;3,5,7&lt;/code&gt; or &lt;code&gt;3-5,7-9&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;/step&lt;/code&gt; a step after &lt;code&gt;*&lt;/code&gt; or a range, like &lt;code&gt;*/15&lt;/code&gt; or &lt;code&gt;1-10/2&lt;/code&gt;&lt;/li&gt;
              &lt;/ul&gt;
            &lt;/div&gt;
            &lt;h2 id="day-week-header" hidden&gt;day (week)&lt;/h2&gt;
            &lt;div id="day-week-txt" hidden&gt;
              &lt;ul&gt;
                &lt;li&gt;&lt;code&gt;0-7&lt;/code&gt; or &lt;code&gt;SUN-SAT&lt;/code&gt;, both 0 and 7 are Sunday&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;*&lt;/code&gt; every value&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a-b&lt;/code&gt; a range, like &lt;code&gt;4-6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a~b&lt;/code&gt; a random value in a range, like &lt;code&gt;4~6&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;a,b,c&lt;/code&gt; a list, like &lt;code&gt;3,5,7&lt;/code&gt; or &lt;code&gt;3-5,7-9&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;/step&lt;/code&gt; a step after &lt;code&gt;*&lt;/code&gt; or a range, like &lt;code&gt;*/15&lt;/code&gt; or &lt;code&gt;1-10/2&lt;/code&gt;&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;?&lt;/code&gt; any day, when day (month) is set&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;5L&lt;/code&gt; the last Friday of the month&lt;/li&gt;
                &lt;li&gt;&lt;code&gt;1#3&lt;/code&gt; the third Monday of the month&lt;/li&gt;
              &lt;/ul&gt;
            &lt;/div&gt;</code></pre>
            <p>The <code>hidden</code> attribute hides an element. In JavaScript, <code>element.hidden = true</code> hides it, and <code>element.hidden = false</code> shows it. This is simpler than a change to <code>style.display</code>. At the start, the page shows only the help for the minute. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            .fields {
                display: flex;
                gap: 8px;
            }

            .fields input {
                flex: 1;
                min-width: 0;
                padding: 8px;
                font-size: 28px;
                text-align: center;
            }

            .not-valid {
                border: 3px dashed #ff0000;
            }</code></pre>
            <p>The <code>.not-valid</code> class is the red border. With <code>flex: 1</code>, the five boxes have equal parts of the width. With <code>min-width: 0</code>, the boxes can become smaller than their usual size on a narrow screen.</p>
        """),
        ("Step 2: Describe the fields with data", """
            <p>This data describes the five fields:</p>
            <pre><code class="language-javascript">const MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];
            const DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];

            const fields = [
                { id: "minute", min: 0, max: 59 },
                { id: "hour", min: 0, max: 23 },
                {
                    id: "day-month", min: 1, max: 31,
                    special: /^(\\?|L|LW|L-([1-9]|[12][0-9]|30)|([1-9]|[12][0-9]|3[01])W)$/
                },
                { id: "month", min: 1, max: 12, names: MONTHS },
                {
                    id: "day-week", min: 0, max: 7, names: DAYS,
                    special: /^(\\?|L|[0-7]L|[0-7]#[1-5])$/
                }
            ];</code></pre>
            <p>To add a sixth field, for example seconds, add one line here. New code is not necessary.</p>
            <p>The <code>special</code> regular expressions list the special forms. In a regular expression, <code>|</code> is "or", <code>[12][0-9]</code> is 10-29, and <code>\\?</code> is a question mark. A plain <code>?</code> is "optional".</p>
        """),
        ("Step 3: One value", """
            <p><code>toNumber()</code> changes one value into a number. If the field does not permit the value, the result is <code>NaN</code>. The code finds names in the list of the field. <code>MONTHS</code> starts at 1 (JAN), and <code>DAYS</code> starts at 0 (SUN). This is the same as the <code>min</code> of the field. For this reason, the position in the list plus <code>min</code> is the correct number:</p>
            <pre><code class="language-javascript">function toNumber(text, field) {
                if (field.names &amp;&amp; field.names.includes(text)) {
                    return field.names.indexOf(text) + field.min;
                }
                if (!/^[0-9]+$/.test(text)) {
                    return NaN;
                }
                const number = Number(text);
                if (number &lt; field.min || number &gt; field.max) {
                    return NaN;
                }
                return number;
            }</code></pre>
            <p>First, the code looks for digits with a regular expression. <code>Number()</code> also accepts text such as <code>" 5"</code>, <code>"1e1"</code> and <code>"0x10"</code>, but cron does not.</p>
        """),
        ("Step 4: One part of the list", """
            <p><code>split("/")</code> cuts <code>"0-30/10"</code> into <code>["0-30", "10"]</code>. With destructuring, <code>const [range, step, extra] = ...</code> gives names to the pieces. A piece that is not there is <code>undefined</code>. This function examines one part:</p>
            <pre><code class="language-javascript">function isValidPart(part, field) {
                const [range, step, extra] = part.split("/");

                if (extra !== undefined) {
                    return false;                           // more than one "/"
                }
                if (step !== undefined &amp;&amp; !/^[1-9][0-9]*$/.test(step)) {
                    return false;                           // a step must be 1 or more
                }
                if (range === "*") {
                    return true;                            // "*" or "*/step"
                }

                const isRandom = range.includes("~");
                const ends = range.split(isRandom ? "~" : "-");

                if (ends.length === 1) {
                    // A single value can't have a step: "5/2" is not allowed.
                    return step === undefined &amp;&amp; !isNaN(toNumber(ends[0], field));
                }
                if (ends.length !== 2 || (isRandom &amp;&amp; step !== undefined)) {
                    return false;
                }

                const first = toNumber(ends[0], field);
                const last = toNumber(ends[1], field);

                return first &lt;= last;
            }</code></pre>
            <p>The last line does two tasks. It makes sure that the range goes up, so <code>10-5</code> is not valid. Also, all comparisons with <code>NaN</code> are false. For this reason, the test also fails when the field does not permit one of the ends. <code>NaN === NaN</code> is also false. For this reason, the code uses <code>isNaN()</code> to find <code>NaN</code>.</p>
        """),
        ("Step 5: The full field", """
            <p>This function examines a full field:</p>
            <pre><code class="language-javascript">function isValidField(text, field) {
                const value = text.trim().toUpperCase();

                if (field.special &amp;&amp; field.special.test(value)) {
                    return true;
                }
                return value.split(",").every(function (part) {
                    return isValidPart(part, field);
                });
            }</code></pre>
            <p>Because of <code>toUpperCase()</code>, you can type <code>mon</code> and also <code>MON</code>. <code>every()</code> is true only if the function is true for all the parts of the list. The code examines each part separately, so mixed lists such as <code>1,5-10,*/20</code> also work. <code>"1,,2"</code> fails, because the empty part between the commas is not a valid value.</p>
            <p>Do a test in the console:</p>
            <pre><code class="language-javascript">isValidField("1,5-10", fields[0])     // true
            isValidField("60", fields[0])         // false
            isValidField("mon-fri", fields[4])    // true</code></pre>
        """),
        ("Step 6: Connect the page", """
            <p>One loop prepares all five boxes:</p>
            <pre><code class="language-javascript">function showHelp(id) {
                fields.forEach(function (field) {
                    document.getElementById(field.id + "-header").hidden = field.id !== id;
                    document.getElementById(field.id + "-txt").hidden = field.id !== id;
                });
            }

            fields.forEach(function (field) {
                const input = document.getElementById(field.id);

                input.addEventListener("focus", function () {
                    showHelp(field.id);
                });

                input.addEventListener("input", function () {
                    input.classList.toggle("not-valid", !isValidField(input.value, field));
                });
            });</code></pre>
            <p><code>field.id !== id</code> is <code>true</code> for all fields but the current field, so the code hides all the other fields. <code>classList.toggle(name, true)</code> adds the class, and <code>toggle(name, false)</code> removes it. For this reason, one line replaces an if/else.</p>
        """),
    ],
    "test": [
        "minute: <code>60</code>, <code>*/0</code>, <code>5/2</code>, <code>10-5</code>, <code>1,,2</code>, <code>-1</code>, <code>1-2-3</code>",
        "day of month: <code>0</code>, <code>32</code>, <code>L,5</code>",
        "month: <code>13</code>, <code>MON</code>, <code>DEC-JAN</code>",
        "day of week: <code>8</code>, <code>1#6</code>, <code>JAN</code>",
    ],
    "test_intro": """
            <p>Make sure that these values are valid, with no red border:</p>
            <ul>
                <li>minute: <code>*</code>, <code>*/15</code>, <code>0</code>, <code>59</code>, <code>1,5-10</code>, <code>0-30/10</code>, <code>0~30</code>, <code>5-9,10-20/2</code></li>
                <li>day of month: <code>24</code>, <code>31</code>, <code>L</code>, <code>LW</code>, <code>L-3</code>, <code>15W</code>, <code>?</code></li>
                <li>month: <code>jan</code>, <code>JAN-MAR</code>, <code>1-12/3</code></li>
                <li>day of week: <code>MON-FRI</code>, <code>0</code>, <code>7</code>, <code>5L</code>, <code>1#3</code>, <code>mon,wed,fri</code></li>
              </ul>
            <p>Make sure that these values have a red border:</p>
        """,
    "test_more": """
            <p>Click in each box. Make sure that the page shows the correct help table.</p>
        """,
    "try": [
        "Below the boxes, show the full line, for example <code>30 6 * * 1-5</code>, so that you can copy it.",
        "Write the line in plain English, for example \"At 06:30, Monday to Friday\". Start with the simple forms, <code>*</code> and single values.",
        "Show the next five times that the line runs. Count forward one minute at a time from now. Compare each minute with the five fields.",
    ],
}
