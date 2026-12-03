"""The tutorial for px-em-converter. Build it with: python3 _scripts/make-tutorial.py px-em-converter"""

SPEC = {
    "slug": "px-em-converter", "number": "11", "title": "PX to EM Converter",
    "page": "pages/tools/px-em-converter.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "css", "px", "em", "rem", "converter", "input event", "parseFloat", "isNaN", "toFixed", "number input", "createElement", "dataset", "event delegation", "closest", "localStorage", "clipboard"],
    "open": "<a href=\"/assets/tutorials/px-em-converter.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a converter between pixels and <code>em</code>. The <code>em</code> is the CSS unit that is relative to the font size. You type in one field, and the other field changes while you type. This works in the two directions. A table shows the usual sizes. When you click a row, the converter uses that size.",
        "The new subjects are:",
        "<ul><li>Two fields that change each other.</li><li>Numbers that the code rounds for a good appearance.</li><li>One click listener for all the rows of a table.</li></ul>",
    ],
    "steps": [
        ("px, em and rem", """
            <ul>
                <li><code>px</code> is a fixed size. <code>24px</code> is always 24 pixels.</li>
                <li><code>em</code> is relative to the font size of the parent element. If the parent has <code>font-size: 16px</code>, then <code>1.5em</code> is 24px.</li>
                <li><code>rem</code> is relative to the font size of the full page, which is the <code>&lt;html&gt;</code> element. Browsers start with 16px.</li>
              </ul>
            <p>The calculation is the same for all the units. The <strong>base</strong> is the font size for the calculation:</p>
            <pre><code class="language-javascript">em = px / base    // 24 / 16 = 1.5
            px = em * base    // 1.5 * 16 = 24</code></pre>
        """),
        ("Step 1: The page", """
            <p>Make <code>px-em-converter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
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
            <p><code>type="number"</code> gives a field for numbers. The phone shows a number keyboard, and you cannot type letters. <code>step="any"</code> permits decimals. Without it, the browser shows that <code>1.5</code> is incorrect, because the default step is 1.</p>
            <p>The table body is empty. JavaScript fills it, because the em values change with the base.</p>
        """),
        ("Step 2: Read the numbers", """
            <p>The value of an input is always text, also with <code>type="number"</code>. <code>parseFloat</code> changes text into a number with decimals. If the text is not a number, for example in an empty field, it gives <code>NaN</code>, "not a number". This code finds the elements and reads the numbers:</p>
            <pre><code class="language-javascript">parseFloat("24")     // 24
            parseFloat("1.5")    // 1.5
            parseFloat("")       // NaN</code></pre>
            <p>The base cannot be 0, because the code divides by it. This function reads the base. If the field is empty or 0, the function uses 16:</p>
            <pre><code class="language-javascript">function base() {
                const value = parseFloat(baseInput.value);
                return value &gt; 0 ? value : 16;
            }</code></pre>
            <p><code>NaN &gt; 0</code> is <code>false</code>, so an empty field also gives 16.</p>
        """),
        ("Step 3: Round the numbers", """
            <p>Computers keep decimals in binary, so the results are not always exact. <code>0.1 * 3</code> is <code>0.30000000000000004</code>. Also, 20px with base 12 is <code>1.6666666666666667</code>em, which has too many digits.</p>
            <p><code>toFixed(4)</code> rounds to 4 decimals, but it gives text with zeros at the end. For example, <code>(1.5).toFixed(4)</code> is <code>"1.5000"</code>. To remove the zeros, this function changes the text into a number, and then back into text:</p>
            <pre><code class="language-javascript">function format(number, decimals) {
                return String(Number(number.toFixed(decimals)));
            }

            format(1.5, 4)                  // "1.5"
            format(20 / 12, 4)              // "1.6667"
            format(0.30000000000000004, 4)  // "0.3"</code></pre>
        """),
        ("Step 4: Two fields that change each other", """
            <p>The <code>input</code> event occurs each time that the text in a field changes. It occurs for each key, and also when you paste text. For this reason, the other field changes while you type, without a Convert button. These functions change the fields:</p>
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
            <p>Does this loop continue without an end? <code>fromPx</code> changes the em field. Does this send <code>input</code> on the em field, which then changes the px field again? No. The <code>input</code> event occurs only when the <em>user</em> changes a field. When JavaScript sets <code>value</code>, there is no event.</p>
            <p>If the field is empty, <code>isNaN</code> is true, and the code also makes the other field empty. The field does not show <code>NaN</code>.</p>
        """),
        ("Step 5: A line of CSS", """
            <p>This line writes a line of CSS:</p>
            <pre><code class="language-javascript">cssLine.textContent = "font-size: " + format(em, 4) + "rem; /* " + format(px, 2) + "px */";</code></pre>
            <p>This gives <code>font-size: 1.5rem; /* 24px */</code>, which you can paste into a style sheet. The comment with the pixels makes the CSS easier to read later.</p>
        """),
        ("Step 6: The table", """
            <p>This function makes the table with <code>createElement</code>, with one row for each size:</p>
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
            <p>First, <code>textContent = ""</code> removes the old rows, because the code makes the table again each time that the base changes. <code>row.dataset.px = px</code> saves the size on the row as <code>data-px="24"</code>. Then the code can read the size when you click the row.</p>
        """),
        ("Step 7: One listener for all the rows", """
            <p>You can add a click listener to each row. But when the base changes, the code removes the rows and makes them again. Then you must also add the listeners again. It is better to use one listener on <code>&lt;tbody&gt;</code> for all the rows. A click on a cell goes up through the row to the table body:</p>
            <pre><code class="language-javascript">sizesBody.addEventListener("click", function (event) {
                const row = event.target.closest("tr");
                if (row) {
                    pxInput.value = row.dataset.px;
                    fromPx();
                }
            });</code></pre>
            <p><code>event.target</code> is the element that you clicked, usually a <code>&lt;td&gt;</code>. <code>closest("tr")</code> goes up from there to the nearest <code>&lt;tr&gt;</code>. The name of this method is <strong>event delegation</strong>.</p>
            <p>When the code sets <code>pxInput.value</code>, there is no <code>input</code> event, as step 4 shows. For this reason, the code itself runs <code>fromPx()</code>.</p>
        """),
        ("Step 8: Remember the base", """
            <p>Most persons always use the same base. <code>localStorage</code> keeps it after you close the page, in the same way as in the <a href="/tutorials/web/checklist/">Checklist</a>:</p>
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
            <p>When the base changes, the pixels stay, and <code>fromPx()</code> calculates the em again. At the start, <code>onBaseChange()</code> fills the table and the em field for the first time.</p>
        """),
        ("Step 9: Copy", """
            <p>This function copies the CSS line:</p>
            <pre><code class="language-javascript">copyButton.addEventListener("click", async function () {
                await navigator.clipboard.writeText(cssLine.textContent);
                copyButton.textContent = "Copied";
                setTimeout(function () {
                    copyButton.textContent = "Copy";
                }, 1500);
            });</code></pre>
            <p><code>navigator.clipboard.writeText</code> puts text on the clipboard. The browser permits this only on a secure page (<code>https://</code> or <code>localhost</code>), and only after a click. For this reason, a page cannot fill your clipboard automatically. For a short time, the button shows "Copied". Then you can see that the copy worked.</p>
        """),
    ],
    "test": [
        "Type <code>24</code> in Pixels. Make sure that EM shows <code>1.5</code>.",
        "Type <code>2</code> in EM. Make sure that Pixels shows <code>32</code>.",
        "Change the base to <code>20</code>. Make sure that the table changes, and that 16px is now <code>0.8em</code>.",
        "Load the page again. Make sure that the base is 20.",
        "Clear the Pixels field. Make sure that EM also becomes empty, and does not show <code>NaN</code>.",
    ],
    "try": [
        "Add a third field for percent, which also changes the other fields.",
        "Add a <code>vw</code> field. <code>1vw</code> is 1% of the width of the window, so the value is <code>px / window.innerWidth * 100</code>.",
        "Make one field that accepts <code>24px</code> or <code>1.5em</code>, and converts it to the other unit.",
    ],
    "after": [
        ("More about the PX to EM Converter", """
            <ul>
                <li><a href="/tools/px-em-converter/">The PX to EM Converter on this site</a></li>
                <li>To make an app that you can install, see <a href="/pwa/make-pwa/">Many apps at once</a>.</li>
                <li>To make a Firefox add-on, see <a href="/firefox-plugins/make-extension/">Many apps at once</a> in the Firefox notes.</li>
              </ul>
        """),
    ],
}
