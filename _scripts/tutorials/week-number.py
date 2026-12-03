"""The tutorial for week-number. Build it with: python3 _scripts/make-tutorial.py week-number"""

SPEC = {
    "slug": "week-number", "number": "01", "title": "Week number",
    "game": "week",
    "page": "pages/tools/week.html",
    "chapter": "04", "chapter_title": "Timers and dates",
    "keywords": ["javascript", "date", "week number", "iso 8601", "getDay", "setDate", "modulo"],
    "open": "<a href=\"/assets/tutorials/week-number.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "The apps in this chapter are a little larger than the utilities, and each app shows a new subject. The first app is the smallest. It shows the week number of today in large digits. It is a good first lesson about dates in JavaScript.",
        "{{open}}",
        "If this is your first page, read <a href=\"/tutorials/web/utility-page/\">Building a utility page</a> first. It explains the skeleton, which is the start of all the pages here.",
    ],
    "steps": [
        ("Week numbers", """
            <p>Sweden and most of Europe use ISO week numbers:</p>
            <ul>
                <li>A week starts on Monday.</li>
                <li>Week 1 is the week with the first Thursday of the year.</li>
              </ul>
            <p>With these rules, it is easy to find the week of a date:</p>
              <ol>
                <li>Find the Thursday in the same week, from Monday to Sunday.</li>
                <li>Count the number of that Thursday in its year.</li>
              </ol>
            <p>Because of the second rule, the first days of January can be in week 52 or 53 of the year before. The last days of December can be in week 1 of the next year. The Thursday sets the year of the week.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>week-number.html</code> from the skeleton. The HTML is only a heading, a paragraph for the number and a link. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;h1&gt;Week&lt;/h1&gt;
            &lt;p id="number"&gt;00&lt;/p&gt;
            &lt;p&gt;&lt;a href="https://weeknumber.net/how-to/javascript"&gt;How week numbers work&lt;/a&gt;&lt;/p&gt;</code></pre>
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

            #number {
                margin: 0;
                font-size: 160px;
            }</code></pre>
            <p><code>h1::after</code> adds a short gold line under the heading, without more HTML. A <code>::after</code> element must have <code>content</code> to show, also if the content is empty.</p>
        """),
        ("Step 2: Find the element", """
            <p>This code finds the element:</p>
            <pre><code class="language-javascript">const weekNumber = document.getElementById("number");

            const DAY_IN_MS = 24 * 60 * 60 * 1000;</code></pre>
            <p>JavaScript measures time in milliseconds, so one day is <code>24 * 60 * 60 * 1000</code>. Frequently, the names of constants have capital letters.</p>
        """),
        ("Step 3: Find the Thursday", """
            <p><code>new Date(year, month, day)</code> makes a date at midnight. The code uses it to copy the date. Then it does not change the date that it received:</p>
            <pre><code class="language-javascript">const thursday = new Date(date.getFullYear(), date.getMonth(), date.getDate());</code></pre>
            <p><code>getDay()</code> gives the day of the week, but it starts on Sunday. Sunday is 0, Monday is 1, and Saturday is 6. The code must have Monday as 0 and Sunday as 6. To do this, add 6, divide by 7, and keep the remainder (<code>%</code>, modulo):</p>
            <pre><code class="language-plaintext">day      getDay()   + 6   % 7
            Monday   1          7     0
            Tuesday  2          8     1
            Sunday   0          6     6</code></pre>
            <pre><code class="language-javascript">const dayOfWeek = (thursday.getDay() + 6) % 7;

            // Step back to Monday, then forward 3 days to Thursday.
            thursday.setDate(thursday.getDate() - dayOfWeek + 3);</code></pre>
            <p>If the day is before the start or after the end of a month, <code>setDate()</code> moves to the correct month automatically. <code>setDate(0)</code> is the last day of the month before. <code>setDate(32)</code> is a day in the next month.</p>
        """),
        ("Step 4: Count the Thursdays", """
            <p>When you subtract two dates, the result is the time between them in milliseconds. Divide it by <code>DAY_IN_MS</code>, and the result is a number of days. The code rounds the number, because a day with a change to or from summer time is 23 or 25 hours. This function calculates the week:</p>
            <pre><code class="language-javascript">const januaryFirst = new Date(thursday.getFullYear(), 0, 1);
            const daysIntoYear = Math.round((thursday - januaryFirst) / DAY_IN_MS);

            return Math.floor(daysIntoYear / 7) + 1;</code></pre>
            <p>The first Thursday of a year is 0-6 days after January 1st, which gives week 1. The next Thursday is 7-13 days after, which gives week 2, and so on. The code uses <code>thursday.getFullYear()</code>, not the year of the date that it received, because the Thursday sets the year.</p>
        """),
        ("Step 5: Show the week number", """
            <p>This line shows the week number:</p>
            <pre><code class="language-javascript">weekNumber.textContent = getWeekNumber(new Date());</code></pre>
            <p><code>new Date()</code> without arguments is the current time.</p>
        """),
    ],
    "test": [
    ],
    "test_intro": """
            <p>The page always shows today. For this reason, test the function in the console with dates where the year and the year of the week are different. In JavaScript, months start at 0, so <code>11</code> is December.</p>
            <pre><code class="language-javascript">getWeekNumber(new Date(2026, 0, 1))    // 1   (a Thursday)
            getWeekNumber(new Date(2027, 0, 1))    // 53  (2026 has 53 weeks)
            getWeekNumber(new Date(2024, 11, 30))  // 1   (Monday of week 1, 2025)
            getWeekNumber(new Date(2021, 0, 3))    // 53  (Sunday of week 53, 2020)</code></pre>
        """,
    "try": [
        "Below the number, show the dates of Monday and Sunday of this week.",
        "Add an <code>&lt;input type=\"date\"&gt;</code>, and show the week number of the date that you select.",
    ],
}
