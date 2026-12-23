"""The tutorial for calculator. Build it with: python3 _scripts/make-tutorial.py calculator"""

SPEC = {
    "slug": "calculator", "number": "02", "title": "Calculator",
    "page": "pages/tools/calculator.html",
    "chapter": "01", "chapter_title": "Everyday",
    "keywords": ["javascript", "calculator", "state", "data attributes", "dataset", "percent", "floating point", "isFinite", "toPrecision"],
    "open": "<a href=\"/assets/tutorials/calculator.html\">Open the complete calculator</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a calculator. It has digits, <code>+ - X /</code>, a decimal point, backspace, clear, and a <code>%</code> button. The <code>%</code> button works as on a pocket calculator.",
        "The new subject in this tutorial is <strong>state</strong>. The calculator must record the keys that you pushed before.",
    ],
    "steps": [
        ("State, and a display made from state", """
            <p>The calculator keeps three values, as text:</p>
            <pre><code class="language-plaintext">firstNumber    "200"   the number before the operator
            operator       "+"     one of + - X /
            secondNumber   "20"    the number after the operator</code></pre>
            <p>Each push of a button changes the state. Then one function makes the display from the state. No other code changes the display. This makes the code easy to read. The three variables show what is on the screen.</p>
            <p>While you type, the numbers stay as text, so <code>0.</code> and <code>12.50</code> show correctly. The code changes them into numbers only when it calculates.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>calculator.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. The page has a display and 19 keys. Each key is a <code>&lt;button&gt;</code> with a <code>data-val</code> attribute, which gives the value of the key. You can use attributes that start with <code>data-</code> for all purposes. JavaScript reads them with <code>button.dataset.val</code>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Calculator&lt;/h1&gt;

            &lt;div class="calculator"&gt;
              &lt;input id="output" readonly aria-label="Display"&gt;
              &lt;div class="keys"&gt;
                &lt;button type="button" class="calc-button" data-val="ac"&gt;AC&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="&amp;lt;"&gt;&amp;lt;&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="%"&gt;%&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="/"&gt;/&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="7"&gt;7&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="8"&gt;8&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="9"&gt;9&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="X"&gt;X&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="4"&gt;4&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="5"&gt;5&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="6"&gt;6&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="-"&gt;-&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="1"&gt;1&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="2"&gt;2&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="3"&gt;3&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="+"&gt;+&lt;/button&gt;
                &lt;button type="button" class="calc-button wide" data-val="0"&gt;0&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="."&gt;.&lt;/button&gt;
                &lt;button type="button" class="calc-button" data-val="="&gt;=&lt;/button&gt;
              &lt;/div&gt;
            &lt;/div&gt;

            &lt;details&gt;
              &lt;summary&gt;How the % button works&lt;/summary&gt;
              &lt;ul&gt;
                &lt;li&gt;200 X 20 % gives 40, which is 20% of 200&lt;/li&gt;
                &lt;li&gt;200 + 20 % gives 240, which is 200 plus 20%&lt;/li&gt;
                &lt;li&gt;200 - 20 % gives 160, which is 200 minus 20%&lt;/li&gt;
              &lt;/ul&gt;
            &lt;/details&gt;</code></pre>
            <p>In HTML, you write <code>&lt;</code> as <code>&amp;lt;</code>. The display is <code>readonly</code>, so only the keys can change it. The <code>0</code> key has the class <code>wide</code>, so it can be two times as wide as the other keys. The keys are <code>&lt;button&gt;</code> elements, not <code>&lt;div&gt;</code> elements. You can also go to a key with Tab, and push it with Enter.</p>
        """),
        ("Step 2: The CSS", """
            <p>A CSS grid puts the keys in position. <code>grid-template-columns: repeat(4, 1fr)</code> makes four columns of the same width. The buttons fill the columns, one row after the other. <code>grid-column: span 2</code> gives the <code>0</code> key two columns. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            .calculator {
                max-width: 320px;
                padding: 16px;
                border-radius: 8px;
                background-color: #202020;
            }

            #output {
                width: 100%;
                box-sizing: border-box;
                margin-bottom: 12px;
                padding: 8px;
                font-size: 28px;
                text-align: right;
            }

            .keys {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 4px;
            }

            .calc-button {
                height: 60px;
                font-size: 24px;
                color: #eeeeee;
                background-color: #424242;
                border: 1px solid #bdbdbd;
            }

            .calc-button:hover {
                background-color: #555555;
            }

            .wide {
                grid-column: span 2;
            }</code></pre>
        """),
        ("Step 3: The state and the display", """
            <pre><code class="language-javascript">let firstNumber = "";
            let operator = "";
            let secondNumber = "";
            let showingResult = false;   // true right after "=" or "%"

            const display = document.getElementById("output");
            const buttons = document.querySelectorAll(".calc-button");

            function updateDisplay() {
                display.value = firstNumber + operator + secondNumber;
            }</code></pre>
            <p>The state uses <code>let</code> because it changes. The elements use <code>const</code> because they do not change. <code>querySelectorAll</code> finds all the elements for a CSS selector. Here, it finds the 19 buttons.</p>
        """),
        ("Step 4: The calculations", """
            <pre><code class="language-javascript">function calculate(a, op, b) {
                if (op === "+") return a + b;
                if (op === "-") return a - b;
                if (op === "X") return a * b;
                if (op === "/") return a / b;
            }</code></pre>
            <p>Percent works as on a pocket calculator. First you type the total, and then the percentage. This function calculates the percent:</p>
            <pre><code class="language-javascript">//   200 X 20%  -&gt;  40    (20% of 200)
            //   200 + 20%  -&gt;  240   (200 plus 20% of 200)
            //   200 - 20%  -&gt;  160   (200 minus 20% of 200)
            //   200 / 20%  -&gt;  1000  (200 divided by 0.2)
            function calculatePercent(a, op, b) {
                const percentOfA = a * (b / 100);

                if (op === "+") return a + percentOfA;
                if (op === "-") return a - percentOfA;
                if (op === "X") return percentOfA;
                if (op === "/") return a / (b / 100);
            }</code></pre>
        """),
        ("Step 5: Show a result", """
            <p>The result becomes the new first number, so you can continue to calculate with it. Two errors can occur. A division by zero gives <code>Infinity</code>, and incorrect input gives <code>NaN</code>. <code>isFinite()</code> is false for the two errors. These functions show the result:</p>
            <pre><code class="language-javascript">// 0.1 + 0.2 is 0.30000000000000004 in JavaScript. 12 significant digits hide that.
            function round(number) {
                return Number(number.toPrecision(12));
            }

            function showResult(result) {
                if (!isFinite(result)) {
                    clearAll();
                    display.value = "Error";
                    return;
                }

                firstNumber = String(round(result));
                operator = "";
                secondNumber = "";
                showingResult = true;
                updateDisplay();
            }</code></pre>
            <p><code>showingResult</code> records that the display shows a result. If the next key is a digit, a new calculation starts. If the next key is an operator, the calculation continues with the result.</p>
        """),
        ("Step 6: Type a digit", """
            <p>This function adds a digit to the current number:</p>
            <pre><code class="language-javascript">function typeDigit(digit) {
                if (showingResult) {
                    clearAll();
                }
                // Before an operator is chosen we are typing the first number.
                let current = operator === "" ? firstNumber : secondNumber;

                // A number can only have one decimal point.
                if (digit === "." &amp;&amp; current.includes(".")) {
                    return;
                }
                // Write "0.5" instead of ".5".
                if (digit === "." &amp;&amp; current === "") {
                    digit = "0.";
                }

                current = current + digit;

                if (operator === "") {
                    firstNumber = current;
                } else {
                    secondNumber = current;
                }
                updateDisplay();
            }</code></pre>
        """),
        ("Step 7: Operators, equals and percent", """
            <p>If you push an operator after <code>200+20</code>, the code first calculates <code>200+20</code>, as a pocket calculator does. Then it continues with the new operator. These functions are for the operators and for equals:</p>
            <pre><code class="language-javascript">function chooseOperator(newOperator) {
                if (firstNumber === "") {
                    return;                     // we need a number first
                }
                if (secondNumber !== "") {
                    pressEquals();
                }
                if (firstNumber === "") {
                    return;                     // that calculation was an error, like 1/0
                }
                operator = newOperator;
                showingResult = false;
                updateDisplay();
            }

            function pressEquals() {
                if (secondNumber === "") {
                    return;
                }
                showResult(calculate(Number(firstNumber), operator, Number(secondNumber)));
            }</code></pre>
            <p><code>pressPercent()</code> is the same as <code>pressEquals()</code>, but it uses <code>calculatePercent</code>. Clear makes all the state empty. Backspace removes the last character that you typed. First it removes the digits of the second number, then the operator, and then the digits of the first number. <code>slice(0, -1)</code> gives a string without its last character.</p>
        """),
        ("Step 8: One click handler for all buttons", """
            <p>One function reads <code>data-val</code> and selects the action, so 19 functions are not necessary. <code>event.currentTarget</code> is the element of the listener, which is the button. This is the click handler:</p>
            <pre><code class="language-javascript">function onButtonClick(event) {
                const value = event.currentTarget.dataset.val;

                if (value === "ac") {
                    clearAll();
                } else if (value === "&lt;") {
                    backspace();
                } else if (value === "=") {
                    pressEquals();
                } else if (value === "%") {
                    pressPercent();
                } else if (["+", "-", "X", "/"].includes(value)) {
                    chooseOperator(value);
                } else {
                    typeDigit(value); // 0-9 or "."
                }
            }

            buttons.forEach(function (button) {
                button.addEventListener("click", onButtonClick);
            });</code></pre>
        """),
    ],
    "test": [
        "<code>200 X 20 %</code> gives <code>40</code>, <code>200 + 20 %</code> gives <code>240</code>, <code>200 - 20 %</code> gives <code>160</code>.",
        "<code>0.1 + 0.2 =</code> gives <code>0.3</code>.",
        "<code>2 + 2 =</code> and then <code>5</code> shows <code>5</code>. <code>2 + 2 =</code> and then <code>X 3 =</code> shows <code>12</code>.",
        "<code>200 + 20 X</code> shows <code>220X</code>.",
        "<code>1 / 0 =</code> shows <code>Error</code>.",
        "<code>1 . . 5</code> shows <code>1.5</code>.",
        "Push Tab until a key has the focus. Then push Enter.",
    ],
    "try": [
        "Add the keyboard. Listen for <code>\"keydown\"</code> on <code>document</code>. For <code>event.key</code>, use the same functions. Examples of keys are <code>\"7\"</code>, <code>\"+\"</code>, <code>\"Enter\"</code> and <code>\"Backspace\"</code>.",
        "Show the last calculation above the display, for example <code>200 + 20 =</code>.",
    ],
}
