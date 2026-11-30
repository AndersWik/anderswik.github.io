"""The tutorial for week-number. Build it with: python3 _scripts/make-tutorial.py week-number"""

SPEC = {
    "slug": "week-number", "number": "01", "title": "Week number",
    "game": "week",
    "page": "pages/tools/week.html",
    "chapter": "04", "chapter_title": "Timers and dates",
    "keywords": ["javascript", "date", "week number", "iso 8601", "getDay", "setDate", "modulo"],
    "open": "<a href=\"/assets/tutorials/week-number.html\">Open the finished page</a>",
    "keep_finished": True,
    "intro": [
        "The apps in this chapter are a bit bigger than the utilities, and each one shows a new idea. We start with the smallest: a page that shows today's week number in big digits. It is a good first lesson in how JavaScript handles dates.",
        "{{open}}",
        "If you haven't built a page from scratch before, read <a href=\"/tutorials/web/utility-page/\">Building a utility page</a> first. It explains the skeleton that every page here starts from.",
    ],
    "steps": [
        ("How week numbers work", """
            <p>Sweden and most of Europe use ISO week numbers:</p>
            <ul>
                <li>A week starts on Monday.</li>
                <li>Week 1 is the week with the year's first Thursday in it.</li>
              </ul>
            <p>That gives a simple way to find the week of any date:</p>
              <ol>
                <li>Find the Thursday in the same Monday-Sunday week.</li>
                <li>Count which Thursday of its year that is.</li>
              </ol>
            <p>The second rule is why the first days of January can belong to week 52 or 53 of the year before, and the last days of December to week 1 of the next year. The Thursday decides which year the week belongs to.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>week-number.html</code> from the skeleton. The HTML is only a heading, a paragraph for the number and a link:</p>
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
            <p><code>h1::after</code> adds a short gold line under the heading without any extra HTML. A <code>::after</code> element needs <code>content</code>, even an empty one, to show up.</p>
        """),
        ("Step 2: Find the element", """
            <pre><code class="language-javascript">const weekNumber = document.getElementById("number");

            const DAY_IN_MS = 24 * 60 * 60 * 1000;</code></pre>
            <p>JavaScript measures time in milliseconds, so one day is <code>24 * 60 * 60 * 1000</code>. Constants that never change are often written in capital letters.</p>
        """),
        ("Step 3: Find the Thursday", """
            <p><code>new Date(year, month, day)</code> makes a date at midnight. We use it to copy the date, so we don't change the one we were given:</p>
            <pre><code class="language-javascript">const thursday = new Date(date.getFullYear(), date.getMonth(), date.getDate());</code></pre>
            <p><code>getDay()</code> gives the day of the week, but it starts on Sunday: Sunday is 0, Monday 1 and Saturday 6. We want Monday as 0 and Sunday as 6. Adding 6 and taking the rest after dividing by 7 (<code>%</code>, modulo) does exactly that:</p>
            <pre><code class="language-plaintext">day      getDay()   + 6   % 7
            Monday   1          7     0
            Tuesday  2          8     1
            Sunday   0          6     6</code></pre>
            <pre><code class="language-javascript">const dayOfWeek = (thursday.getDay() + 6) % 7;

            // Step back to Monday, then forward 3 days to Thursday.
            thursday.setDate(thursday.getDate() - dayOfWeek + 3);</code></pre>
            <p><code>setDate()</code> handles going past the start or end of a month by itself. <code>setDate(0)</code> is the last day of the month before, and <code>setDate(32)</code> is a day in the next month.</p>
        """),
        ("Step 4: Count the Thursdays", """
            <p>Subtracting two dates gives the time between them in milliseconds. Divided by <code>DAY_IN_MS</code> it is a number of days. We round it, because a day with a summer-time change is 23 or 25 hours long.</p>
            <pre><code class="language-javascript">const januaryFirst = new Date(thursday.getFullYear(), 0, 1);
            const daysIntoYear = Math.round((thursday - januaryFirst) / DAY_IN_MS);

            return Math.floor(daysIntoYear / 7) + 1;</code></pre>
            <p>The first Thursday of a year is 0-6 days after January 1st, which gives week 1. The next is 7-13 days after, which gives week 2, and so on. We use <code>thursday.getFullYear()</code>, not the year of the date we were given, because the Thursday decides the year.</p>
        """),
        ("Step 5: Show it", """
            <pre><code class="language-javascript">weekNumber.textContent = getWeekNumber(new Date());</code></pre>
            <p><code>new Date()</code> with nothing inside is right now.</p>
        """),
    ],
    "test": [
    ],
    "test_intro": """
            <p>The page always shows today, so test the function in the console with dates where the year and the week year are different. Remember that months start at 0 in JavaScript, so <code>11</code> is December.</p>
            <pre><code class="language-javascript">getWeekNumber(new Date(2026, 0, 1))    // 1   (a Thursday)
            getWeekNumber(new Date(2027, 0, 1))    // 53  (2026 has 53 weeks)
            getWeekNumber(new Date(2024, 11, 30))  // 1   (Monday of week 1, 2025)
            getWeekNumber(new Date(2021, 0, 3))    // 53  (Sunday of week 53, 2020)</code></pre>
        """,
    "try": [
        "Show the dates of Monday and Sunday of this week under the number.",
        "Add an <code>&lt;input type=\"date\"&gt;</code> and show the week number of the chosen date.",
    ],
}
