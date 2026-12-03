"""The tutorial for dice. Build it with: python3 _scripts/make-tutorial.py dice"""

SPEC = {
    "slug": "dice", "number": "05", "title": "Dice roller",
    "game": "choose-dice",
    "chapter": "13", "chapter_title": "Novelty games",
    "keywords": ["javascript", "game", "random", "dice", "select", "css classes", "background-image", "animation"],
    "open": "<a href=\"/assets/choose-dice/standalone.html\">Open the complete game</a>",
    "finished": "assets/choose-dice/standalone.html",
    "keep_finished": True,
    "intro": [
        "Select a die with 4, 6, 8, 10, 12 or 20 sides, and roll it. These are the types of dice in board games and role-play games. The die spins, and then shows the number.",
        "The most important part is a bug that is easy to make. The original version of this game never rolled the highest number. This tutorial shows the cause.",
    ],
    "steps": [
        ("The pictures", """
            <p>The dice are SVG pictures. Make a folder for the game, with the page and a folder with the name <code>images</code>. Download these pictures into it:</p>
            <p><a href="/assets/choose-dice/images/d4.svg">d4.svg</a>, <a href="/assets/choose-dice/images/d6.svg">d6.svg</a>, <a href="/assets/choose-dice/images/d8.svg">d8.svg</a>, <a href="/assets/choose-dice/images/d10.svg">d10.svg</a>, <a href="/assets/choose-dice/images/d12.svg">d12.svg</a>, <a href="/assets/choose-dice/images/d20.svg">d20.svg</a></p>
        """),
        ("Step 1: The page", """
            <p>Make <code>dice.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Dice roller&lt;/h1&gt;

            &lt;div id="dice-preview" class="d4"&gt;
              &lt;span id="preview-text"&gt;4&lt;/span&gt;
            &lt;/div&gt;

            &lt;select id="dice-type" aria-label="Die"&gt;
              &lt;option value="4" selected&gt;D4 (4 sides)&lt;/option&gt;
              &lt;option value="6"&gt;D6 (6 sides)&lt;/option&gt;
              &lt;option value="8"&gt;D8 (8 sides)&lt;/option&gt;
              &lt;option value="10"&gt;D10 (10 sides)&lt;/option&gt;
              &lt;option value="12"&gt;D12 (12 sides)&lt;/option&gt;
              &lt;option value="20"&gt;D20 (20 sides)&lt;/option&gt;
            &lt;/select&gt;
            &lt;button type="button" id="roll-dice-btn"&gt;Roll dice&lt;/button&gt;

            &lt;p id="dice-selected"&gt;&lt;/p&gt;
            &lt;p id="dice-result" aria-live="polite"&gt;&lt;/p&gt;</code></pre>
            <p>Each <code>&lt;option&gt;</code> has the number of sides as its <code>value</code>, and a longer text for people.</p>
        """),
        ("Step 2: Pictures from CSS classes", """
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            #dice-preview {
                width: 250px;
                height: 250px;
                margin: 0 auto 10px;
                background-size: contain;
                background-repeat: no-repeat;
                background-position: center;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 80px;
            }

            /* The picture for each die. The script sets the class, e.g. "d6". */
            #dice-preview.d4 { background-image: url("images/d4.svg"); }
            #dice-preview.d6 { background-image: url("images/d6.svg"); }
            #dice-preview.d8 { background-image: url("images/d8.svg"); }
            #dice-preview.d10 { background-image: url("images/d10.svg"); }
            #dice-preview.d12 { background-image: url("images/d12.svg"); }
            #dice-preview.d20 { background-image: url("images/d20.svg"); }

            .spin {
                animation: spin 1s;
            }

            @keyframes spin {
                to {
                    transform: rotate(360deg);
                }
            }

            select,
            button {
                padding: 10px;
                font-size: 18px;
            }

            p {
                font-size: 22px;
                font-weight: bold;
            }</code></pre>
            <p>The picture of the die is a <strong>background image</strong> of the preview box. There is one CSS rule for each die. The class <code>d6</code> shows <code>d6.svg</code>, and so on. To change the picture, the script only changes the class. It does not use the location of the picture files.</p>
            <p><code>background-size: contain</code> fits all the picture in the box. The number is a <code>&lt;span&gt;</code> on top, centered with flexbox.</p>
        """),
        ("Step 3: Roll a die", """
            <pre><code class="language-javascript">function roll(sides) {
                return Math.floor(Math.random() * sides) + 1;
            }</code></pre>
            <p>These are the steps for a six-sided die:</p>
              <ol>
                <li><code>Math.random()</code> is from 0 to 0.999...</li>
                <li><code>* 6</code> makes it 0 to 5.999...</li>
                <li><code>Math.floor</code> rounds down to 0, 1, 2, 3, 4 or 5, each with the same chance.</li>
                <li><code>+ 1</code> gives 1 to 6.</li>
              </ol>
            <p>The original version used <code>Math.floor(Math.random() * (sides - 1) + 1)</code>. That gives 1 to 5 on a six-sided die. 6 never came up. It is an easy error, and it is difficult to see when you play. The number that does not come seems only unlucky. To find it, roll many times and look at the results:</p>
            <pre><code class="language-javascript">const seen = new Set();
            for (let i = 0; i &lt; 6000; i++) {
                seen.add(roll(6));
            }
            console.log([...seen].sort());   // [1, 2, 3, 4, 5, 6]</code></pre>
            <p>A <code>Set</code> keeps each value only one time. For this reason, it shows all the numbers that came up.</p>
        """),
        ("Step 4: Select a die", """
            <pre><code class="language-javascript">function chooseDie() {
                const sides = Number(diceSelect.value);
                preview.className = "d" + sides;
                previewText.textContent = sides;
                selectedText.textContent = diceSelect.selectedOptions[0].text + " selected";
                resultText.textContent = "";
            }

            diceSelect.addEventListener("change", chooseDie);</code></pre>
            <p><code>selectedOptions[0].text</code> is the text of the selected option, for example "D6 (6 sides)". For this reason, the script does not have a list of names. The names are only in the HTML.</p>
        """),
        ("Step 5: Spin, then show", """
            <p>The code selects the number immediately, but shows it when the spin is over. For this reason, the answer does not show while the die turns:</p>
            <pre><code class="language-javascript">function rollDie() {
                if (preview.classList.contains("spin")) {
                    return; // still rolling
                }
                const result = roll(Number(diceSelect.value));

                resultText.textContent = "";
                preview.classList.add("spin");
                setTimeout(function () {
                    preview.classList.remove("spin");
                    previewText.textContent = result;
                    resultText.textContent = "You rolled " + result;
                }, SPIN_TIME);
            }</code></pre>
            <p>Here the <code>spin</code> class itself is the "busy" flag. While it is there, the code ignores a new roll.</p>
        """),
    ],
    "test": [
        "Select each die. Make sure that the picture changes.",
        "Roll the D6 until you see a 6. Run the <code>Set</code> test above in the console for each type of die.",
        "Click Roll many times fast. Make sure that you receive one result for each spin.",
    ],
    "try": [
        "Roll many dice at the same time, and show the total.",
        "Keep a history of the last 10 rolls.",
        "Add a \"D100\", the percentile die. It is two D10s, one for tens and one for ones.",
    ],
}
