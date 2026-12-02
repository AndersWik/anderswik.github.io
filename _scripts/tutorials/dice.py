"""The tutorial for dice. Build it with: python3 _scripts/make-tutorial.py dice"""

SPEC = {
    "slug": "dice", "number": "05", "title": "Dice roller",
    "game": "choose-dice",
    "chapter": "13", "chapter_title": "Novelty games",
    "keywords": ["javascript", "game", "random", "dice", "select", "css classes", "background-image", "animation"],
    "open": "<a href=\"/assets/choose-dice/standalone.html\">Open the finished game</a>",
    "finished": "assets/choose-dice/standalone.html",
    "keep_finished": True,
    "intro": [
        "Choose a die with 4, 6, 8, 10, 12 or 20 sides, the kinds used in board games and role-playing games, and roll it. The die spins, then shows the number.",
        "The interesting part is a bug that is easy to make: the original version of this game could never roll the highest number. We'll see why.",
    ],
    "steps": [
        ("The pictures", """
            <p>The dice are SVG pictures. Make a folder for the game with the page and a folder called <code>images</code>, and download these into it:</p>
            <p><a href="/assets/choose-dice/images/d4.svg">d4.svg</a>, <a href="/assets/choose-dice/images/d6.svg">d6.svg</a>, <a href="/assets/choose-dice/images/d8.svg">d8.svg</a>, <a href="/assets/choose-dice/images/d10.svg">d10.svg</a>, <a href="/assets/choose-dice/images/d12.svg">d12.svg</a>, <a href="/assets/choose-dice/images/d20.svg">d20.svg</a></p>
        """),
        ("Step 1: The page", """
            <p>Create <code>dice.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>.</p>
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
            <p>Each <code>&lt;option&gt;</code> has the number of sides as its <code>value</code> and a longer text for people.</p>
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
            <p>The picture of the die is a <strong>background image</strong> of the preview box, and there is one CSS rule per die: the class <code>d6</code> shows <code>d6.svg</code>, and so on. To change the picture, the script only changes the class. It never needs to know where the picture files are.</p>
            <p><code>background-size: contain</code> fits the whole picture in the box. The number is a <code>&lt;span&gt;</code> on top, centered with flexbox.</p>
        """),
        ("Step 3: Rolling a die", """
            <pre><code class="language-javascript">function roll(sides) {
                return Math.floor(Math.random() * sides) + 1;
            }</code></pre>
            <p>Step by step for a six-sided die:</p>
              <ol>
                <li><code>Math.random()</code> is from 0 to 0.999...</li>
                <li><code>* 6</code> makes it 0 to 5.999...</li>
                <li><code>Math.floor</code> rounds down to 0, 1, 2, 3, 4 or 5, each equally likely.</li>
                <li><code>+ 1</code> gives 1 to 6.</li>
              </ol>
            <p>The original version wrote <code>Math.floor(Math.random() * (sides - 1) + 1)</code>. That gives 1 to 5 on a six-sided die. 6 could never come up. It is an easy mistake, and it is hard to notice by playing, because the missing number just seems unlucky. The way to catch it is to roll many times and look at what comes out:</p>
            <pre><code class="language-javascript">const seen = new Set();
            for (let i = 0; i &lt; 6000; i++) {
                seen.add(roll(6));
            }
            console.log([...seen].sort());   // [1, 2, 3, 4, 5, 6]</code></pre>
            <p>A <code>Set</code> keeps each value only once, so it shows which numbers came up at all.</p>
        """),
        ("Step 4: Choosing a die", """
            <pre><code class="language-javascript">function chooseDie() {
                const sides = Number(diceSelect.value);
                preview.className = "d" + sides;
                previewText.textContent = sides;
                selectedText.textContent = diceSelect.selectedOptions[0].text + " selected";
                resultText.textContent = "";
            }

            diceSelect.addEventListener("change", chooseDie);</code></pre>
            <p><code>selectedOptions[0].text</code> is the text of the chosen option, like "D6 (6 sides)". So we don't need a list of names in the script, and the HTML is the only place they are written.</p>
        """),
        ("Step 5: Spin, then show", """
            <p>The number is decided right away, but shown when the spin is over, so the answer doesn't appear while the die is still turning:</p>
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
            <p>Here the <code>spin</code> class itself works as the "busy" flag: while it is there, a new roll is ignored.</p>
        """),
    ],
    "test": [
        "Choose each die and check the picture changes.",
        "Roll the D6 until you have seen a 6. Run the <code>Set</code> test above in the console for each kind of die.",
        "Click Roll many times quickly. You should get one result per spin.",
    ],
    "try": [
        "Roll several dice at once and show the total.",
        "Keep a history of the last 10 rolls.",
        "Add a \"D100\", the percentile die: two D10s, one for tens and one for ones.",
    ],
}
