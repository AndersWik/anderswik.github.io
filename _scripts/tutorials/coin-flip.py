"""The tutorial for coin-flip. Build it with: python3 _scripts/make-tutorial.py coin-flip"""

SPEC = {
    "slug": "coin-flip", "number": "04", "title": "Coin flip",
    "chapter": "13", "chapter_title": "Novelty games",
    "keywords": ["javascript", "game", "random", "svg", "setInterval", "setTimeout", "hidden", "disabled"],
    "keep_finished": True,
    "intro": [
        "Flip a coin. It spins for two seconds, and lands on heads or tails. The page counts the heads and the tails. It is a small game, but it shows two useful methods. It draws pictures with SVG in the HTML. It also makes sure that you cannot push a button again while the coin spins.",
    ],
    "steps": [
        ("Step 1: The page, with SVG pictures", """
            <p>Make <code>coin-flip.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Coin flip&lt;/h1&gt;

            &lt;div id="resultCoinHeads"&gt;
              &lt;svg viewBox="0 0 200 200" role="img" aria-label="Heads"&gt;
                &lt;circle cx="100" cy="100" r="95" fill="#f7931a" stroke="#d67e00" stroke-width="5"/&gt;
                &lt;text x="100" y="140" font-size="120" font-weight="bold" font-family="Arial" fill="white" text-anchor="middle"&gt;₿&lt;/text&gt;
              &lt;/svg&gt;
            &lt;/div&gt;
            &lt;div id="resultCoinTails" hidden&gt;
              &lt;svg viewBox="0 0 200 200" role="img" aria-label="Tails"&gt;
                &lt;circle cx="100" cy="100" r="95" fill="#f7931a" stroke="#d67e00" stroke-width="5"/&gt;
                &lt;rect x="50" y="50" width="100" height="100" fill="none" stroke="white" stroke-width="3"/&gt;
                &lt;circle cx="100" cy="100" r="20" fill="none" stroke="white" stroke-width="3"/&gt;
              &lt;/svg&gt;
            &lt;/div&gt;

            &lt;button type="button" id="flipCoinBtn"&gt;Flip coin!&lt;/button&gt;
            &lt;p id="resultHeads"&gt;Heads: 0&lt;/p&gt;
            &lt;p id="resultTails"&gt;Tails: 0&lt;/p&gt;</code></pre>
            <p>The two sides of the coin are <strong>SVG</strong>. These are pictures that tags in the HTML describe. <code>viewBox="0 0 200 200"</code> makes a 200 x 200 drawing area. These are the shapes:</p>
            <ul>
                <li><code>&lt;circle cx="100" cy="100" r="95"&gt;</code> is a circle in the middle.</li>
                <li><code>&lt;text&gt;</code> writes the ₿ sign. <code>text-anchor="middle"</code> centers it.</li>
                <li><code>&lt;rect&gt;</code> is a rectangle. <code>fill="none"</code> draws only the outline.</li>
              </ul>
            <p>SVG pictures stay sharp at all sizes. They are part of the page, so there are no files to record. <code>role="img"</code> and <code>aria-label</code> give screen readers a description of the picture.</p>
            <p>The tails side starts with <code>hidden</code>, so only heads shows. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            svg {
                width: 200px;
                height: 200px;
            }

            button {
                padding: 12px 24px;
                font-size: 18px;
            }

            p {
                font-size: 24px;
            }</code></pre>
        """),
        ("Step 2: Show one side", """
            <pre><code class="language-javascript">function showSide(isHeads) {
                headsSide.hidden = !isHeads;
                tailsSide.hidden = isHeads;
            }</code></pre>
            <p><code>!</code> changes true into false and false into true. One of the two sides is always hidden.</p>
        """),
        ("Step 3: The spin", """
            <p>While the coin spins, <code>setInterval</code> changes the side each 150 milliseconds. After two seconds, <code>setTimeout</code> stops the changes with <code>clearInterval</code>, and selects the real result:</p>
            <pre><code class="language-javascript">let showingHeads = true;
            const spin = setInterval(function () {
                showingHeads = !showingHeads;
                showSide(showingHeads);
            }, SWITCH_TIME);

            setTimeout(function () {
                clearInterval(spin);

                const isHeads = Math.random() &lt; 0.5;
                ...
            }, FLIP_TIME);</code></pre>
            <p>The changes are only for the eye. The code selects the result at the end. <code>Math.random()</code> is below 0.5 exactly half of the time.</p>
        """),
        ("Step 4: One flip at a time", """
            <p>What occurs if you click two times fast? Without a test, two flips run at the same time. Two intervals change the picture, and the counter increases by two. A <code>flipping</code> flag stops that. The disabled button shows it:</p>
            <pre><code class="language-javascript">function flipCoin() {
                if (flipping) {
                    return;
                }
                flipping = true;
                flipButton.disabled = true;
                ...
                // when the flip is done:
                flipping = false;
                flipButton.disabled = false;
            }</code></pre>
            <p>The flag is the real protection. You cannot click a disabled button. But other code can run the function, for example from the console.</p>
        """),
    ],
    "test": [
        "Flip ten times. Make sure that heads plus tails is 10.",
        "Click the button many times fast. Make sure that it counts only one flip at a time.",
        "In the console, <code>Math.random = () =&gt; 0.2</code> makes all flips heads. To undo it, reload the page.",
    ],
    "try": [
        "Also show the result in words, for example \"Heads!\", for screen readers.",
        "Add a \"Best of 5\" mode that stops when one side has 3.",
        "Make the coin turn with a CSS 3D animation, <code>transform: rotateY(...)</code>.",
    ],
}
