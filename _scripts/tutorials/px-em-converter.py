"""The tutorial for px-em-converter. Build it with: python3 _scripts/make-tutorial.py px-em-converter"""

SPEC = {
    "slug": "px-em-converter", "number": "11", "title": "PX to EM Converter",
    "page": "pages/tools/px-em-converter.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "css", "px", "em", "rem", "converter", "input event", "parseFloat", "isNaN", "toFixed", "number input", "createElement", "dataset", "event delegation", "closest", "localStorage", "clipboard"],
    "open": "<a href=\"/assets/tutorials/px-em-converter.html\">Open the finished page</a>",
    "keep_finished": True,
    "intro": [
        "We build a converter between pixels and <code>em</code>, the CSS unit that is relative to the font size. You type in one field and the other one changes as you type, in both directions. A table shows the common sizes, and a click on a row puts that size in the converter.",
        "The new ideas are two fields that update each other, rounding numbers so they look nice, and one click listener for all the rows of a table.",
    ],
    "steps": [
        ("px, em and rem", """
            <ul>
                <li><code>px</code> is a fixed size: <code>24px</code> is always 24 pixels.</li>
                <li><code>em</code> is relative to the font size of the parent element. If the parent has <code>font-size: 16px</code>, then <code>1.5em</code> is 24px.</li>
                <li><code>rem</code> is relative to the font size of the whole page, the <code>&lt;html&gt;</code> element. Browsers start with 16px.</li>
              </ul>
            <p>The math is the same for all of them. The font size we measure from is the <strong>base</strong>:</p>
            <pre><code class="language-javascript">em = px / base    // 24 / 16 = 1.5
            px = em * base    // 1.5 * 16 = 24</code></pre>
        """),
        ("Step 1: The page", """
            <p>Create <code>px-em-converter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>.</p>
            <pre><code class="language-html">&lt;h1&gt;PX to EM Converter&lt;/h1&gt;

            &lt;label for="base"&gt;Base font size (px)&lt;/label&gt;
            &lt;input type="number" id="base" value="16" min="1" step="any"&gt;

            &lt;div class="fields"&gt;
              &lt;div&gt;
                &lt;label for="px"&gt;Pixels&lt;/label&gt;
                &lt;input type="number" id="px" value="24" step="any"&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;label for="em"&gt;EM&lt;/label&gt;
                &lt;input type="number" id="em" step="any"&gt;
              &lt;/div&gt;
            &lt;/div&gt;

            &lt;code id="css-line"&gt;&lt;/code&gt;
            &lt;button type="button" id="copy"&gt;Copy&lt;/button&gt;

            &lt;table&gt;
              &lt;thead&gt;
                &lt;tr&gt;&lt;th&gt;Pixels&lt;/th&gt;&lt;th&gt;EM&lt;/th&gt;&lt;th&gt;Percent&lt;/th&gt;&lt;/tr&gt;
              &lt;/thead&gt;
              &lt;tbody id="sizes"&gt;&lt;/tbody&gt;
            &lt;/table&gt;</code></pre>
            <p><code>type="number"</code> gives a field for numbers: the phone shows a number keyboard, and letters can't be typed. <code>step="any"</code> allows decimals. Without it, the browser marks <code>1.5</code> as wrong, because the default step is 1.</p>
            <p>The table body is empty. JavaScript fills it, since the em values depend on the base.</p>
        """),
        ("Step 2: Read the numbers", """
            <p>The value of an input is always text, even with <code>type="number"</code>. <code>parseFloat</code> turns text into a number with decimals. If the text is not a number, for example an empty field, it gives <code>NaN</code>, "not a number".</p>
            <pre><code class="language-javascript">parseFloat("24")     // 24
            parseFloat("1.5")    // 1.5
            parseFloat("")       // NaN</code></pre>
            <p>The base can't be 0, since we divide by it. So a function reads the base and uses 16 if the field is empty or 0:</p>
            <pre><code class="language-javascript">function base() {
                const value = parseFloat(baseInput.value);
                return value &gt; 0 ? value : 16;
            }</code></pre>
            <p><code>NaN &gt; 0</code> is <code>false</code>, so an empty field also gives 16.</p>
        """),
        ("Step 3: Round the numbers", """
            <p>Computers store decimals in binary, so the answers are not always exact. <code>0.1 * 3</code> is <code>0.30000000000000004</code>. And 20px with base 12 is <code>1.6666666666666667</code>em, which is more digits than anyone needs.</p>
            <p><code>toFixed(4)</code> rounds to 4 decimals, but gives text with zeros at the end: <code>(1.5).toFixed(4)</code> is <code>"1.5000"</code>. Turning it into a number and back to text removes them:</p>
            <pre><code class="language-javascript">function format(number, decimals) {
                return String(Number(number.toFixed(decimals)));
            }

            format(1.5, 4)                  // "1.5"
            format(20 / 12, 4)              // "1.6667"
            format(0.30000000000000004, 4)  // "0.3"</code></pre>
        """),
        ("Step 4: Two fields that update each other", """
            <p>The <code>input</code> event fires every time the text in a field changes: on each key, and also on paste. So the other field changes as you type, without a Convert button.</p>
            <pre><code class="language-javascript">function fromPx() {
                const px = parseFloat(pxInput.value);
                emInput.value = isNaN(px) ? "" : format(px / base(), 4);
                showCss();
            }

            function fromEm() {
                const em = parseFloat(emInput.value);
                pxInput.value = isNaN(em) ? "" : format(em * base(), 2);
                showCss();
            }

            pxInput.addEventListener("input", fromPx);
            emInput.addEventListener("input", fromEm);</code></pre>
            <p>Won't this go on forever? <code>fromPx</code> changes the em field, so doesn't that fire <code>input</code> on the em field, which changes the px field, and so on? No: the <code>input</code> event only fires when the <em>user</em> changes a field. Setting <code>value</code> in JavaScript doesn't fire it.</p>
            <p>If the field is empty, <code>isNaN</code> is true and the other field is emptied too, instead of showing <code>NaN</code>.</p>
        """),
        ("Step 5: A line of CSS", """
            <pre><code class="language-javascript">cssLine.textContent = "font-size: " + format(em, 4) + "rem; /* " + format(px, 2) + "px */";</code></pre>
            <p>This gives <code>font-size: 1.5rem; /* 24px */</code>, ready to paste into a style sheet. The comment with the pixels makes the CSS easier to read later.</p>
        """),
        ("Step 6: The table", """
            <p>The table is made with <code>createElement</code>, one row per size:</p>
            <pre><code class="language-javascript">function fillTable() {
                sizesBody.textContent = "";
                for (const px of SIZES) {
                    const row = document.createElement("tr");
                    row.dataset.px = px;
                    const texts = [px + "px", format(px / base(), 4) + "em", format(px / base() * 100, 2) + "%"];
                    for (const text of texts) {
                        const cell = document.createElement("td");
                        cell.textContent = text;
                        row.append(cell);
                    }
                    sizesBody.append(row);
                }
            }</code></pre>
            <p><code>textContent = ""</code> removes the old rows first, since the table is made again each time the base changes. <code>row.dataset.px = px</code> saves the size on the row as <code>data-px="24"</code>, so we can read it when the row is clicked.</p>
        """),
        ("Step 7: One listener for all the rows", """
            <p>We could add a click listener to each row. But the rows are removed and made again when the base changes, and then the listeners must be added again too. Instead, one listener on <code>&lt;tbody&gt;</code> handles all of them. A click on a cell bubbles up through the row to the table body:</p>
            <pre><code class="language-javascript">sizesBody.addEventListener("click", function (event) {
                const row = event.target.closest("tr");
                if (row) {
                    pxInput.value = row.dataset.px;
                    fromPx();
                }
            });</code></pre>
            <p><code>event.target</code> is the element that was clicked, usually a <code>&lt;td&gt;</code>. <code>closest("tr")</code> goes up from there to the nearest <code>&lt;tr&gt;</code>. This is called <strong>event delegation</strong>.</p>
            <p>Setting <code>pxInput.value</code> doesn't fire <code>input</code>, as we saw in step 4, so we call <code>fromPx()</code> ourselves.</p>
        """),
        ("Step 8: Remember the base", """
            <p>Most people always use the same base. <code>localStorage</code> keeps it after the page is closed, the same way as in the <a href="/tutorials/web/checklist/">Checklist</a>:</p>
            <pre><code class="language-javascript">function onBaseChange() {
                localStorage.setItem("px-em-base", baseInput.value);
                fillTable();
                fromPx();
            }

            const saved = localStorage.getItem("px-em-base");
            if (saved) {
                baseInput.value = saved;
            }
            onBaseChange();</code></pre>
            <p>When the base changes, the pixels stay and the em is calculated again with <code>fromPx()</code>. At the start, <code>onBaseChange()</code> fills the table and the em field for the first time.</p>
        """),
        ("Step 9: Copy", """
            <pre><code class="language-javascript">copyButton.addEventListener("click", async function () {
                await navigator.clipboard.writeText(cssLine.textContent);
                copyButton.textContent = "Copied";
                setTimeout(function () {
                    copyButton.textContent = "Copy";
                }, 1500);
            });</code></pre>
            <p><code>navigator.clipboard.writeText</code> puts text on the clipboard. The browser only allows it on a secure page (<code>https://</code> or <code>localhost</code>) and after a click, so a page can't fill your clipboard on its own. For a short moment the button says "Copied", so you can see that it worked.</p>
        """),
    ],
    "test": [
        "Type <code>24</code> in Pixels. EM shows <code>1.5</code>.",
        "Type <code>2</code> in EM. Pixels shows <code>32</code>.",
        "Change the base to <code>20</code>. The table changes, and 16px is now <code>0.8em</code>.",
        "Reload the page. The base is still 20.",
        "Clear the Pixels field. EM is cleared too, and doesn't show <code>NaN</code>.",
    ],
    "try": [
        "Add a third field for percent, which also updates the others.",
        "Add a <code>vw</code> field: <code>1vw</code> is 1% of the width of the window, so <code>px / window.innerWidth * 100</code>.",
        "Let the user type <code>24px</code> or <code>1.5em</code> in one field, and convert to the other unit.",
    ],
    "after": [
        ("More about the PX to EM Converter", """
            <ul>
                <li><a href="/tools/px-em-converter/">The PX to EM Converter on this site</a></li>
                <li>Make it an app you can install: <a href="/pwa/make-pwa/">Many apps at once</a></li>
                <li>Make it a Firefox add-on: <a href="/firefox-plugins/make-extension/">Make an extension</a></li>
              </ul>
        """),
    ],
}
