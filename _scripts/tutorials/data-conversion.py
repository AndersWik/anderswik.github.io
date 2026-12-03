"""The tutorial for data-conversion. Build it with: python3 _scripts/make-tutorial.py data-conversion"""

SPEC = {
    "slug": "data-conversion", "number": "03", "title": "Data size converter",
    "page": "pages/tools/data-conversion.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "convert", "units", "bit", "byte", "kb", "mb", "kib", "select", "input event", "toPrecision", "floating point"],
    "open": "<a href=\"/assets/tutorials/data-conversion.html\">Open the complete data size converter</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a data size converter. It converts between bit, byte, KB, MB, GB and TB, with 1000 or 1024 as the step. You can type in each of the two boxes. While you type, the other box changes.",
    ],
    "steps": [
        ("The method: convert through one base unit", """
            <p>With six units, there are 30 pairs, for example KB to MB or bit to GB. A rule for each pair makes long code with many possible errors. For this reason, the code first changes each value into <strong>bits</strong>. Then it changes the bits into the necessary unit. Then only one rule for each unit is necessary:</p>
            <pre><code class="language-plaintext">1 bit  = 1 bit
            1 byte = 8 bits
            1 KB   = 8 x 1000 bits        (or 8 x 1024)
            1 MB   = 8 x 1000 x 1000 bits (or 8 x 1024 x 1024)
            ...</code></pre>
            <p>The rule is <code>8 x base</code> to the power of the number of steps from byte. KB is 1 step, MB is 2, GB is 3 and TB is 4. The same method works for all unit converters. For example, lengths go through meters, and times go through seconds.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>data-conversion.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. The page has two selects for the units, two inputs for the values, and one select for the base. The script reads the <code>value</code> of each option. The text between the tags is only for the user. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Data size converter&lt;/h1&gt;
            &lt;p&gt;bit, byte, KB, MB, GB and TB&lt;/p&gt;

            &lt;div class="columns"&gt;
              &lt;div&gt;
                &lt;label for="input-select"&gt;From&lt;/label&gt;
                &lt;select id="input-select"&gt;
                    &lt;option value="bit"&gt;bit&lt;/option&gt;
                    &lt;option value="byte"&gt;byte&lt;/option&gt;
                    &lt;option value="KB"&gt;KB&lt;/option&gt;
                    &lt;option value="MB"&gt;MB&lt;/option&gt;
                    &lt;option value="GB"&gt;GB&lt;/option&gt;
                    &lt;option value="TB"&gt;TB&lt;/option&gt;
                &lt;/select&gt;
                &lt;input type="text" id="input-field" aria-label="From value"&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;label for="output-select"&gt;To&lt;/label&gt;
                &lt;select id="output-select"&gt;
                    &lt;option value="bit"&gt;bit&lt;/option&gt;
                    &lt;option value="byte"&gt;byte&lt;/option&gt;
                    &lt;option value="KB"&gt;KB&lt;/option&gt;
                    &lt;option value="MB"&gt;MB&lt;/option&gt;
                    &lt;option value="GB"&gt;GB&lt;/option&gt;
                    &lt;option value="TB"&gt;TB&lt;/option&gt;
                &lt;/select&gt;
                &lt;input type="text" id="output-field" aria-label="To value"&gt;
              &lt;/div&gt;
            &lt;/div&gt;

            &lt;label for="base-select"&gt;Base&lt;/label&gt;
            &lt;select id="base-select"&gt;
              &lt;option value="decimal"&gt;Decimal: 1000&lt;/option&gt;
              &lt;option value="binary"&gt;Binary: 1024&lt;/option&gt;
            &lt;/select&gt;</code></pre>
            <p>The <code>div class="columns"</code> puts the From box and the To box next to each other. On a narrow phone screen, one box is below the other box. <code>flex-wrap</code> and <code>min-width</code> in this CSS do that:</p>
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
            }</code></pre>
            <p>At the start, the script finds the elements:</p>
            <pre><code class="language-javascript">const leftUnit = document.getElementById("input-select");
            const leftValue = document.getElementById("input-field");
            const rightUnit = document.getElementById("output-select");
            const rightValue = document.getElementById("output-field");
            const baseSelect = document.getElementById("base-select");</code></pre>
        """),
        ("Step 2: The number of bits in a unit", """
            <p>An object can be a lookup table. <code>steps["MB"]</code> gives <code>2</code>. This function gives the bits in a unit:</p>
            <pre><code class="language-javascript">const steps = {
                byte: 0,
                KB: 1,
                MB: 2,
                GB: 3,
                TB: 4
            };

            function bitsIn(unit) {
                if (unit === "bit") {
                    return 1;
                }
                const base = baseSelect.value === "binary" ? 1024 : 1000;
                return 8 * base ** steps[unit];
            }</code></pre>
            <p><code>a ? b : c</code> is a short if/else. If <code>a</code> is true, the result is <code>b</code>. If not, the result is <code>c</code>. <code>**</code> is "to the power of", so <code>1000 ** 2</code> is one million. Type <code>bitsIn("KB")</code> in the console. Make sure that it gives <code>8000</code>.</p>
        """),
        ("Step 3: Convert", """
            <p>This function converts a value:</p>
            <pre><code class="language-javascript">function convert(value, fromUnit, toUnit) {
                const bits = value * bitsIn(fromUnit);
                return bits / bitsIn(toUnit);
            }</code></pre>
        """),
        ("Step 4: Hide floating point errors", """
            <p>Computers keep decimal numbers in binary, and they cannot keep most decimals exactly. For this reason, <code>0.1 + 0.2</code> gives <code>0.30000000000000004</code> in JavaScript, and also in almost all other languages. <code>toPrecision(12)</code> rounds to 12 significant digits. <code>Number()</code> changes the result back into a number, without the zeros at the end. This function rounds a number:</p>
            <pre><code class="language-javascript">function tidy(number) {
                return Number(number.toPrecision(12));
            }</code></pre>
            <p>The function rounds to significant digits, not to decimals. For this reason, very small numbers, for example <code>0.000000125</code>, do not become 0.</p>
        """),
        ("Step 5: Update the other box", """
            <p>The two boxes work in the same way. One function is sufficient. It receives the value and the unit to read, and the box and the unit to write. Then each direction is one short line:</p>
            <pre><code class="language-javascript">function update(fromValue, fromUnit, toValue, toUnit) {
                const value = Number(fromValue.value);

                if (fromValue.value === "" || isNaN(value)) {
                    toValue.value = "";
                    return;
                }

                toValue.value = tidy(convert(value, fromUnit.value, toUnit.value));
            }

            function updateRight() {
                update(leftValue, leftUnit, rightValue, rightUnit);
            }

            function updateLeft() {
                update(rightValue, rightUnit, leftValue, leftUnit);
            }</code></pre>
            <p><code>Number("abc")</code> gives <code>NaN</code>, "not a number". <code>isNaN()</code> finds it. The code also looks for the empty string, because <code>Number("")</code> is 0. An empty box must give an empty result, not 0.</p>
        """),
        ("Step 6: Connect the page", """
            <p>A text box sends <code>"input"</code> for each change. A select sends <code>"change"</code> when you select a different option. This code connects the page:</p>
            <pre><code class="language-javascript">leftValue.addEventListener("input", updateRight);
            rightValue.addEventListener("input", updateLeft);

            leftUnit.addEventListener("change", updateRight);
            rightUnit.addEventListener("change", updateRight);
            baseSelect.addEventListener("change", updateRight);</code></pre>
            <p>When a unit or the base changes, the left value stays the same, and the code calculates the right value again.</p>
        """),
    ],
    "test": [
        "Convert 1 KB to bit. Make sure that the result is <code>8000</code> with decimal, and <code>8192</code> with binary.",
        "Select bit to KB and binary. Type <code>16384</code> in the right box. Make sure that the left box shows <code>2</code>.",
        "Convert 1 bit to TB. The result is <code>1.25e-13</code>. JavaScript writes very small and very large numbers in this form. It is 1.25 times 10 to the power of -13.",
        "Type <code>abc</code>. Make sure that the other box becomes empty.",
    ],
    "try": [
        "Add PB (petabyte). Add one option in each select, and <code>PB: 5</code> in <code>steps</code>.",
        "The correct names of the binary units are KiB, MiB and GiB. When the base select changes, change the text of the options.",
    ],
}
