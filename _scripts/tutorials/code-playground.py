"""The tutorial for code-playground. Build it with: python3 _scripts/make-tutorial.py code-playground"""

SPEC = {
    "slug": "code-playground", "number": "01", "title": "Code playground",
    "page": "pages/tools/code-playground.html",
    "chapter": "03", "chapter_title": "Playgrounds",
    "keywords": ["javascript", "iframe", "srcdoc", "sandbox", "postMessage", "template literal", "blob", "createObjectURL", "localStorage", "setTimeout", "debounce", "console", "cdn", "libraries"],
    "open": "<a href=\"/assets/tutorials/code-playground.html\">Open the complete code playground</a> · <a href=\"/tools/code-playground/\">The full tool on this site</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a code playground, which is a very small CodePen. It has boxes for HTML, CSS and JavaScript. One more box is for more tags in <code>&lt;head&gt;</code>, for example libraries.",
        "The code puts the boxes into a template of a full HTML page. An <code>&lt;iframe&gt;</code> next to the boxes shows the page. A drop down adds usual libraries such as Bootstrap and jQuery. The output of <code>console.log()</code> in your code shows below the result.",
    ],
    "steps": [
        ("The plan", """
            <ul>
                <li>Join the boxes into one long string, which is a full HTML page.</li>
                <li>Show that string in an <code>&lt;iframe&gt;</code> with <code>srcdoc</code>.</li>
                <li>Lock the iframe with <code>sandbox</code>, so the code cannot have access to the tool page.</li>
                <li>Add a small script at the start of the page. It sends the output of <code>console.log()</code> to the tool with <code>postMessage()</code>.</li>
              </ul>
        """),
        ("Step 1: The page", """
            <p>Start from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. The page has four text boxes on the left, and the result and a console on the right. This is the HTML:</p>
            <pre><code class="language-html">&lt;div class="toolbar"&gt;
              &lt;select id="library"&gt;
                &lt;option value=""&gt;Add a library…&lt;/option&gt;
              &lt;/select&gt;
              &lt;button type="button" id="run"&gt;Run&lt;/button&gt;
              &lt;label&gt;&lt;input type="checkbox" id="auto-run" checked&gt; Run as I type&lt;/label&gt;
              &lt;button type="button" id="download"&gt;Download&lt;/button&gt;
            &lt;/div&gt;

            &lt;div class="panes"&gt;
              &lt;div&gt;
                &lt;label for="head-code"&gt;Head&lt;/label&gt;
                &lt;textarea id="head-code" rows="3" spellcheck="false"&gt;&lt;/textarea&gt;

                &lt;label for="html-code"&gt;HTML&lt;/label&gt;
                &lt;textarea id="html-code" rows="8" spellcheck="false"&gt;&lt;/textarea&gt;

                &lt;label for="css-code"&gt;CSS&lt;/label&gt;
                &lt;textarea id="css-code" rows="6" spellcheck="false"&gt;&lt;/textarea&gt;

                &lt;label for="js-code"&gt;JavaScript&lt;/label&gt;
                &lt;textarea id="js-code" rows="8" spellcheck="false"&gt;&lt;/textarea&gt;
              &lt;/div&gt;

              &lt;div&gt;
                &lt;label&gt;Result&lt;/label&gt;
                &lt;iframe id="preview" title="Result" sandbox="allow-scripts allow-modals allow-forms allow-popups"&gt;&lt;/iframe&gt;

                &lt;label&gt;Console&lt;/label&gt;
                &lt;ol id="console"&gt;&lt;/ol&gt;
              &lt;/div&gt;
            &lt;/div&gt;</code></pre>
            <p>Because of <code>spellcheck="false"</code>, the browser does not draw red lines under each <code>getElementById</code>. The two columns are a grid, which becomes one column on a narrow screen. This is the CSS:</p>
            <pre><code class="language-css">.panes {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 16px;
            }

            @media (max-width: 800px) {
                .panes {
                    grid-template-columns: 1fr;
                }
            }

            textarea {
                width: 100%;
                box-sizing: border-box;
                font-family: monospace;
                tab-size: 2;
                white-space: pre;
            }</code></pre>
            <p>Because of <code>white-space: pre</code>, long lines do not wrap, as in a code editor. The box shows a scroll bar.</p>
        """),
        ("Step 2: A page from four boxes", """
            <p>The result is only text. It has the start of an HTML page, and then each box at its location. The code makes a list of lines, and joins them with <code>"\\n"</code>. This function makes the page:</p>
            <pre><code class="language-javascript">function buildPage(code, forPreview) {
                const lines = [
                    "&lt;!DOCTYPE html&gt;",
                    '&lt;html lang="en"&gt;',
                    "&lt;head&gt;",
                    '&lt;meta charset="utf-8"&gt;',
                    '&lt;meta name="viewport" content="width=device-width, initial-scale=1"&gt;',
                    "&lt;title&gt;Playground&lt;/title&gt;"
                ];
                if (forPreview) {
                    lines.push(CONSOLE_CATCHER);         // see step 5
                }
                lines.push(code.head, "&lt;style&gt;", escapeEnd(code.css, "style"), "&lt;/style&gt;",
                           "&lt;/head&gt;", "&lt;body&gt;", code.html, "&lt;script&gt;");
                const top = lines.join("\\n") + "\\n";

                return {
                    text: top + escapeEnd(code.js, "script") + "\\n&lt;\\/script&gt;\\n&lt;/body&gt;\\n&lt;/html&gt;\\n",
                    jsFirstLine: top.split("\\n").length
                };
            }</code></pre>
            <p><code>jsFirstLine</code> is the line of the page where the JavaScript box starts. Step 5 uses it to find the line of an error.</p>
        """),
        ("Step 3: The problem with closing tags", """
            <p>For example, a person writes this in the JavaScript box:</p>
            <pre><code class="language-javascript">console.log("&lt;/script&gt;");</code></pre>
            <p>The browser reads HTML before it runs JavaScript. When it sees <code>&lt;/script&gt;</code>, it ends the script at that location, in the middle of the string. The code after it shows as text on the page. The same problem occurs with <code>&lt;/style&gt;</code> in CSS.</p>
            <p>A backslash before the slash solves the problem. For HTML, <code>&lt;\\/script&gt;</code> is not a closing tag. For JavaScript, <code>"\\/"</code> is only <code>"/"</code>. This function adds the backslashes:</p>
            <pre><code class="language-javascript">// A closing script tag in the JavaScript would end the &lt;script&gt; early.
            function escapeEnd(code, tagName) {
                return code.replace(new RegExp("&lt;/" + tagName, "gi"), "&lt;\\\\/" + tagName);
            }</code></pre>
            <p>The same problem is in the code of the tool. The script of this page is also inline. For this reason, each <code>&lt;/script&gt;</code> in it must be <code>&lt;\\/script&gt;</code>, as in <code>buildPage</code> above. This is also necessary in comments. During the work on this tutorial, a comment with <code>&lt;/script&gt;</code> in it stopped all the page.</p>
        """),
        ("Step 4: Show the page in a sandboxed iframe", """
            <p>An <code>&lt;iframe&gt;</code> shows a page in the tool page. Its <code>srcdoc</code> accepts the HTML as text, so a file or a server is not necessary. When the code sets <code>srcdoc</code>, the iframe loads the page again. This function runs the code:</p>
            <pre><code class="language-javascript">function run() {
                clearTimeout(runTimer);
                consoleList.replaceChildren();          // empty the console
                const page = buildPage(readCode(), true);
                jsFirstLine = page.jsFirstLine;
                preview.srcdoc = page.text;
            }</code></pre>
            <p>Without <code>sandbox</code>, the code in the iframe runs as the site of the tool. It can read <code>parent.document</code>, or <code>localStorage</code>, where other apps on the site keep their data. With <code>sandbox</code>, the iframe is a different site for the browser. It can do only the items in this list:</p>
            <ul>
                <li><code>allow-scripts</code>: run JavaScript, which is the purpose of the tool.</li>
                <li><code>allow-modals</code>: <code>alert()</code>, <code>confirm()</code> and <code>prompt()</code>.</li>
                <li><code>allow-forms</code>: submit forms.</li>
                <li><code>allow-popups</code>: open links in a new tab.</li>
              </ul>
            <p>The list does not have <code>allow-same-origin</code>. With <code>allow-scripts</code>, it permits the code to remove its own sandbox.</p>
        """),
        ("Step 5: Catch console.log", """
            <p>The output of <code>console.log()</code> in the iframe goes to the developer tools of the browser. On a phone, it is difficult to open them. For this reason, the code puts a small script at the start of the page. It wraps <code>console.log</code>, <code>warn</code> and <code>error</code>, and listens for errors. It sends all this data to the tool with <code>postMessage()</code>:</p>
            <pre><code class="language-javascript">const CONSOLE_CATCHER = `&lt;script&gt;
            (function () {
              function show(value) {
                if (typeof value === "string") return value;
                if (value instanceof Error) return value.name + ": " + value.message;
                try { return JSON.stringify(value); } catch (error) { return String(value); }
              }
              function send(type, values, line) {
                parent.postMessage({ playground: true, type: type, text: values.map(show).join(" "), line: line }, "*");
              }
              ["log", "warn", "error"].forEach(function (type) {
                const original = console[type];
                console[type] = function () {
                  send(type, Array.from(arguments));
                  original.apply(console, arguments);
                };
              });
              window.addEventListener("error", function (event) {
                send("error", [event.message], event.lineno);
              });
            })();
            &lt;\\/script&gt;`;</code></pre>
            <ul>
                <li>A template literal, with backticks, can have many lines. For this reason, it is easy to keep a script in a string.</li>
                <li><code>JSON.stringify</code> changes objects and lists into text. For this reason, <code>console.log({ a: 1 })</code> shows <code>{"a":1}</code>.</li>
                <li>The script also uses the original <code>console.log</code>, so the developer tools also show the output.</li>
                <li><code>"*"</code> is all receivers. A sandboxed page has no origin that the code can give.</li>
              </ul>
            <p>The tool accepts messages only from its own iframe:</p>
            <pre><code class="language-javascript">function receiveMessage(event) {
                if (event.source !== preview.contentWindow || !event.data || !event.data.playground) {
                    return;
                }
                addConsoleLine(event.data.type, String(event.data.text), event.data.line);
            }

            window.addEventListener("message", receiveMessage);</code></pre>
            <p>The <code>lineno</code> of an error counts the lines in the full page. Subtract the line where the JavaScript box starts. The result is the line in the box:</p>
            <pre><code class="language-javascript">function addConsoleLine(type, text, line) {
                const item = document.createElement("li");
                item.className = type;
                item.textContent = (line &gt;= jsFirstLine ? "Line " + (line - jsFirstLine + 1) + ": " : "") + text;
                consoleList.appendChild(item);
                consoleList.scrollTop = consoleList.scrollHeight;
            }</code></pre>
            <p>The code uses <code>textContent</code>, not <code>innerHTML</code>. A message such as <code>"&lt;img src=x onerror=...&gt;"</code> must show as text. It must not become HTML on the tool page.</p>
        """),
        ("Step 6: Run as you type", """
            <p>If the iframe loads again for each key, it flickers, and runs code that is not complete. For this reason, the code waits until you stop to type. Each key starts the timer again, so <code>run()</code> occurs only 600 ms after the last key. The name of this method is <em>debounce</em>:</p>
            <pre><code class="language-javascript">function runSoon() {
                clearTimeout(runTimer);
                if (autoRunBox.checked) {
                    runTimer = setTimeout(run, RUN_DELAY);
                }
            }</code></pre>
        """),
        ("Step 7: Libraries", """
            <p>Each library is one or more tags for the head box. The address has a fixed version, so a new version cannot suddenly stop the code. This is the list of libraries:</p>
            <pre><code class="language-javascript">const LIBRARIES = [
                { name: "Bootstrap 5.3", tags: [
                    '&lt;link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"&gt;',
                    '&lt;script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"&gt;&lt;\\/script&gt;'] },
                { name: "jQuery 3.7", tags: [
                    '&lt;script src="https://cdn.jsdelivr.net/npm/jquery@3.7.1/dist/jquery.min.js"&gt;&lt;\\/script&gt;'] }
            ];</code></pre>
            <p>The code fills the drop down from the list. <code>new Option(text, value)</code> makes an <code>&lt;option&gt;</code>. The value is the number in the list. When you select a library, the code adds its tags to the head box, if they are not there:</p>
            <pre><code class="language-javascript">function addLibrary() {
                const library = LIBRARIES[Number(librarySelect.value)];
                librarySelect.value = "";               // back to "Add a library…"
                if (!library) {
                    return;
                }
                const newTags = library.tags.filter(function (tag) {
                    return !headCode.value.includes(tag);
                });
                if (newTags.length &gt; 0) {
                    const before = headCode.value.trimEnd();
                    headCode.value = (before ? before + "\\n" : "") + newTags.join("\\n");
                    changed();
                }
            }</code></pre>
        """),
        ("Step 8: Save and download", """
            <p>For each change, the code saves all four boxes in <code>localStorage</code>, in the same way as in the <a href="/tutorials/web/discgolf/">disc golf score card</a>. <strong>Download</strong> saves the page as a file, without the console script. A <code>Blob</code> is a file in memory. <code>URL.createObjectURL()</code> gives it an address for a link. This function downloads the page:</p>
            <pre><code class="language-javascript">function download() {
                const blob = new Blob([buildPage(readCode(), false).text], { type: "text/html" });
                const url = URL.createObjectURL(blob);
                const link = document.createElement("a");
                link.href = url;
                link.download = "playground.html";
                document.body.appendChild(link);
                link.click();
                link.remove();
                setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
            }</code></pre>
        """),
        ("Step 9: The Tab key", """
            <p>In a text box, Tab moves to the next field. In a code box, Tab must add an indent. <code>setRangeText()</code> replaces the selected text. If there is no selected text, it puts text at the cursor. This code adds the indent:</p>
            <pre><code class="language-javascript">function insertTab(event) {
                if (event.key !== "Tab" || event.shiftKey) {
                    return;
                }
                event.preventDefault();
                const box = event.target;
                box.setRangeText("  ", box.selectionStart, box.selectionEnd, "end");
                changed();
            }</code></pre>
            <p>Now, a person who uses only the keyboard cannot go out of the box with Tab. In the tool on this site, <kbd>Esc</kbd> and then <kbd>Tab</kbd> go out of the box.</p>
        """),
    ],
    "test": [
        "Click the button in the example. Make sure that \"Hello!\" shows in the console.",
        "Write <code>console.log({ a: 1, list: [1, 2] })</code>. Make sure that it shows as JSON.",
        "Write <code>notDefined();</code> on line 3. Make sure that the console shows <em>\"Line 3: ReferenceError\"</em>.",
        "Write <code>console.log(\"&lt;/script&gt;\")</code>. Make sure that it shows the text, and that the page continues to work.",
        "Add jQuery, and write <code>$(\"h1\").css(\"color\", \"red\")</code>.",
        "Load the page again. Make sure that your code is there.",
    ],
    "before_complete": [
        ("As an app", """
            <p>The tool on this site is also a <a href="/pwa/">PWA</a>. You can install it, and it works offline. Libraries from a CDN must have the network the first time.</p>
            <p>Most apps on this site are also a <a href="/firefox-plugins/">Firefox extension</a>, but this tool is not. Extension pages cannot run inline scripts. An iframe with <code>srcdoc</code> has the same rule, so no code in the result can run. See <a href="/firefox-plugins/content-security-policy/">Content Security Policy</a>.</p>
        """),
    ],
    "try": [
        "Browsers do not all count lines in the same way. Find the line in the page. Put <code>&lt;script&gt;report()&lt;/script&gt;</code> immediately before the JavaScript box, and read the line from <code>new Error().stack</code>. The tool on this site does this.",
        "Save the code in the address, for example <code>#code=...</code>, so you can send the code as a link. For small examples, <code>encodeURIComponent()</code> and <code>JSON.stringify()</code> are sufficient.",
        "Add a drop down of examples, for example a Bootstrap card, a canvas drawing and a jQuery click.",
        "Make it possible to drag the line between the boxes and the result, to change their widths.",
    ],
    "file_name": None,
}
