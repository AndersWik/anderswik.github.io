"""The tutorial for utility-page. Build it with: python3 _scripts/make-tutorial.py utility-page"""

SPEC = {
    "slug": "utility-page", "number": "01", "title": "Building a utility page",
    "chapter": "01", "chapter_title": "Everyday",
    "keywords": ["javascript", "html", "css", "getElementById", "addEventListener", "textContent", "developer tools", "setup"],
    "open": "<a href=\"/assets/tutorials/word-counter.html\">Open the finished word counter</a>",
    "finished": "assets/tutorials/word-counter.html",
    "keep_finished": True,
    "intro": [
        "In these tutorials, you make small tools, for example a calculator and a color picker. Each tool is <strong>one HTML file</strong>, with a little CSS and the JavaScript in it. A server or a framework is not necessary. You make a file and open it in your browser.",
        "This first tutorial shows the parts that all the tools have. It makes a very small tool, a word counter.",
    ],
    "steps": [
        ("Necessary tools", """
            <ul>
                <li>A text editor.</li>
                <li>A browser with developer tools. To open them, push <code>F12</code>. The <strong>Console</strong> tab shows errors from your JavaScript. You can also type JavaScript there to test it.</li>
              </ul>
        """),
        ("The skeleton", """
            <p>All the tools start from this skeleton. Make a file with the name <code>word-counter.html</code>, and put this text in it:</p>
            <pre><code class="language-html">&lt;!DOCTYPE html&gt;
            &lt;html lang="en"&gt;
            &lt;head&gt;
              &lt;meta charset="utf-8"&gt;
              &lt;meta name="viewport" content="width=device-width, initial-scale=1"&gt;
              &lt;title&gt;Word counter&lt;/title&gt;
              &lt;style&gt;
                /* CSS goes here */
              &lt;/style&gt;
            &lt;/head&gt;
            &lt;body&gt;
              &lt;!-- HTML goes here --&gt;

              &lt;script&gt;
                // JavaScript goes here
              &lt;/script&gt;
            &lt;/body&gt;
            &lt;/html&gt;</code></pre>
            <p>The parts of the skeleton do these tasks:</p>
            <ul>
                <li><code>&lt;!DOCTYPE html&gt;</code> shows the browser that this is a modern HTML page.</li>
                <li><code>&lt;meta charset="utf-8"&gt;</code> makes characters such as <code>åäö</code> and emojis show correctly.</li>
                <li><code>&lt;meta name="viewport" ...&gt;</code> makes the page fit the screen on a phone.</li>
                <li><code>&lt;style&gt;</code> holds the CSS. The CSS sets how the page looks.</li>
                <li>The <code>&lt;script&gt;</code> is the <strong>last item in the body</strong>. The browser runs a script immediately when it reads it. When the script is after the HTML, the code finds all the elements of the page. If the script is at the top, <code>getElementById()</code> finds nothing.</li>
              </ul>
            <p>To open the file in your browser, double-click it, or drag it into a browser window. After each change, save the file. Then push <code>F5</code> to load the page again.</p>
        """),
        ("Step 1: The HTML", """
            <p>Put this HTML in the body, at the comment "HTML goes here":</p>
            <pre><code class="language-html">&lt;h1&gt;Word counter&lt;/h1&gt;

            &lt;label for="text"&gt;Text&lt;/label&gt;
            &lt;textarea id="text"&gt;&lt;/textarea&gt;

            &lt;p&gt;Words: &lt;span id="count"&gt;0&lt;/span&gt;&lt;/p&gt;</code></pre>
            <p>Each element that the script uses has an <code>id</code>. An id must be unique on the page. The <code>for</code> on a <code>label</code> refers to the id of its text box. When you click the label, the cursor goes into the box.</p>
        """),
        ("Step 2: The CSS", """
            <p>Keep the CSS small. This CSS makes the page easy to read, and makes the text box larger:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            label {
                display: block;
                margin-top: 16px;
            }

            textarea {
                width: 100%;
                height: 120px;
                box-sizing: border-box;
            }</code></pre>
            <p><code>max-width</code> and <code>margin: 40px auto</code> keep the text in a column in the middle of the screen. <code>box-sizing: border-box</code> puts the border in the <code>width: 100%</code>. Then the box stays in the column on the right.</p>
        """),
        ("Step 3: The JavaScript", """
            <p>All the scripts in these tutorials have their parts in the same sequence. A comment line comes before each part. If you learn the sequence, you can easily find the parts in each script.</p>
              <ol>
                <li>A comment at the top, which says what the tool does.</li>
                <li><strong>Elements on the page</strong>. Find the elements with <code>document.getElementById()</code>, and keep them in constants.</li>
                <li><strong>Helpers</strong>. Small functions that only calculate. They do not change the page, so you can easily test them in the console.</li>
                <li><strong>What the page does</strong>. Functions that read from the page, use the helpers, and write the result on the page.</li>
                <li><strong>Connect the page</strong>. <code>addEventListener()</code> gives the browser the function to run for an event, for example a click.</li>
                <li><strong>Start</strong>. The code that runs one time, when the page opens.</li>
              </ol>
            <pre><code class="language-javascript">/*
             * Word counter: count the words in a text while you type.
             */

            // --- Elements on the page ------------------------------------------------

            const textInput = document.getElementById("text");
            const countText = document.getElementById("count");

            // --- Helpers -------------------------------------------------------------

            // "hello  big world " -&gt; 3
            function countWords(text) {
                // trim() removes spaces at the start and end. split(/\\s+/) splits on
                // one or more spaces, tabs or new lines.
                const words = text.trim().split(/\\s+/);

                // "".split() gives [""], one empty word, so handle that on its own.
                if (words[0] === "") {
                    return 0;
                }
                return words.length;
            }

            // --- What the page does --------------------------------------------------

            function update() {
                countText.textContent = countWords(textInput.value);
            }

            // --- Connect the page ----------------------------------------------------

            // "input" fires on every change: typing, pasting, deleting...
            textInput.addEventListener("input", update);</code></pre>
            <p>Some important points about this code:</p>
            <ul>
                <li><code>textInput.value</code> is the text in a form field. For other elements, use <code>textContent</code>.</li>
                <li>Give the function <code>update</code> to <code>addEventListener</code> without brackets. With brackets, <code>update()</code> runs one time immediately. Then the browser receives the result of the function, not the function.</li>
                <li>Write text with <code>textContent</code>, not with <code>innerHTML</code>. <code>textContent</code> always shows text as text. The text that a user types cannot become HTML on the page.</li>
              </ul>
        """),
    ],
    "test": [
    ],
    "test_intro": """
            <p>Load the page again. Type some words. Then do a test with an empty box, with only spaces, and with text on many lines.</p>
            <p>If nothing occurs, look for a red error in the Console tab. The most usual error is <code>Cannot read properties of null</code>. This error shows that <code>getElementById</code> did not find the element. Usually, the id in the HTML and the id in the script are different.</p>
            <p>You can also use the helpers directly in the console:</p>
            <pre><code class="language-javascript">countWords("  one two\\nthree ")   // 3</code></pre>
        """,
    "after": [
        ("Next", """
            <p>The next tutorial makes a <a href="/tutorials/web/url-encoder/">URL encoder</a>, with two text boxes and two buttons.</p>
        """),
    ],
    "file_name": "word-counter.html",
}
