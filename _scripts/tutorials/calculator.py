"""The tutorial for calculator. Build it with: python3 _scripts/make-tutorial.py calculator"""

SPEC = {
    "slug": "calculator", "number": "02", "title": "Calculator",
    "page": "pages/tools/calculator.html",
    "chapter": "01", "chapter_title": "Everyday",
    "keywords": ["javascript", "calculator", "state", "data attributes", "dataset", "percent", "floating point", "isFinite", "toPrecision"],
    "open": "<a href=\"/assets/tutorials/calculator.html\">Open the finished calculator</a>",
    "keep_finished": True,
    "intro": [
        "We build a calculator: digits, <code>+ - X /</code>, a decimal point, backspace, clear, and a <code>%</code> button that works like on a pocket calculator. The new idea in this tutorial is <strong>state</strong>: the calculator has to remember what you have typed so far.",
    ],
    "steps": [
        ("State, and drawing from state", """
            <p>The calculator remembers three things, kept as text:</p>
            <pre><code class="language-plaintext">firstNumber    "200"   the number before the operator
            operator       "+"     one of + - X /
            secondNumber   "20"    the number after the operator</code></pre>
            <p>Every button press changes the state, and then one function draws the display from the state. The display is never edited directly. That makes the code easy to follow: to know what is on the screen, you only have to look at three variables.</p>
            <p>We keep the numbers as text while typing, so that <code>0.</code> and <code>12.50</code> look right. They are turned into real numbers only when we calculate.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>calculator.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. There is a display, and 19 keys. Every key is a <code>&lt;button&gt;</code> with a <code>data-val</code> attribute that says what the key is. Attributes that start with <code>data-</code> are free to use for anything, and JavaScript reads them through <code>button.dataset.val</code>.</p>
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
            <p><code>&amp;lt;</code> is how you write <code>&lt;</code> in HTML. The display is <code>readonly</code>, so only the keys can change it. The <code>0</code> key has the class <code>wide</code>, so it can be twice as wide as the others. We use <code>&lt;button&gt;</code> and not <code>&lt;div&gt;</code>, so the keys can also be reached with Tab and pressed with Enter.</p>
        """),
        ("Step 2: The CSS", """
            <p>CSS grid lays out the keys. <code>grid-template-columns: repeat(4, 1fr)</code> makes four columns of the same width, and the buttons fill them row by row. <code>grid-column: span 2</code> makes the <code>0</code> key take two columns.</p>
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
            <p>The state uses <code>let</code> because it changes. The elements use <code>const</code> because they never change. <code>querySelectorAll</code> finds every element that matches a CSS selector, here all 19 buttons.</p>
        """),
        ("Step 4: The maths", """
            <pre><code class="language-javascript">function calculate(a, op, b) {
                if (op === "+") return a + b;
                if (op === "-") return a - b;
                if (op === "X") return a * b;
                if (op === "/") return a / b;
            }</code></pre>
            <p>Percent works like on a pocket calculator. You type the total first, then the percentage:</p>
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
        ("Step 5: Showing a result", """
            <p>The result becomes the new first number, so you can keep calculating with it. Two things can go wrong. Dividing by zero gives <code>Infinity</code>, and broken input gives <code>NaN</code>. <code>isFinite()</code> is false for both:</p>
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
            <p><code>showingResult</code> remembers that the display shows an answer. If the next key is a digit, we start a new calculation. If it is an operator, we keep calculating with the answer.</p>
        """),
        ("Step 6: Typing a digit", """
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
            <p>When you press an operator after <code>200+20</code>, we first calculate <code>200+20</code>, like a pocket calculator does. Then we continue with the new operator:</p>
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
            <p><code>pressPercent()</code> is the same as <code>pressEquals()</code> but uses <code>calculatePercent</code>. Clear sets all the state back to empty. Backspace removes the last thing typed: a digit of the second number first, then the operator, then digits of the first number. <code>slice(0, -1)</code> gives a string without its last character.</p>
        """),
        ("Step 8: One click handler for all buttons", """
            <p>Instead of 19 functions, one function reads <code>data-val</code> and decides what to do. <code>event.currentTarget</code> is the element the listener is on, which is the button:</p>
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
        "<code>2 + 2 =</code> then <code>5</code> shows <code>5</code>. <code>2 + 2 =</code> then <code>X 3 =</code> shows <code>12</code>.",
        "<code>200 + 20 X</code> shows <code>220X</code>.",
        "<code>1 / 0 =</code> shows <code>Error</code>.",
        "<code>1 . . 5</code> shows <code>1.5</code>.",
        "Press Tab until a key has focus, then press Enter.",
    ],
    "try": [
        "Keyboard support: listen for <code>\"keydown\"</code> on <code>document</code> and call the same functions for <code>event.key</code>, like <code>\"7\"</code>, <code>\"+\"</code>, <code>\"Enter\"</code> and <code>\"Backspace\"</code>.",
        "Show the last calculation above the display, like <code>200 + 20 =</code>.",
    ],
}
