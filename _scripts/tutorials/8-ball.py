"""The tutorial for 8-ball. Build it with: python3 _scripts/make-tutorial.py 8-ball"""

SPEC = {
    "slug": "8-ball", "number": "03", "title": "Magic 8 ball",
    "chapter": "12", "chapter_title": "Novelty games",
    "keywords": ["javascript", "game", "random", "Math.random", "css animation", "keyframes", "form", "setTimeout"],
    "keep_finished": True,
    "intro": [
        "This chapter builds games. We start with the smallest: a magic 8 ball. You ask a question, the ball shakes, and you get an answer. The answer is random, but random numbers are the heart of many games, and the ball is a good place to learn them.",
        "{{open}}",
        "If you haven't built a page from scratch before, read <a href=\"/tutorials/web/utility-page/\">Building a utility page</a> first.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>8-ball.html</code> from the skeleton.</p>
            <pre><code class="language-html">&lt;h1&gt;Magic 8 ball&lt;/h1&gt;

            &lt;div class="ball" id="eightball"&gt;&lt;span&gt;8&lt;/span&gt;&lt;/div&gt;

            &lt;form id="ask-form" autocomplete="off"&gt;
              &lt;input type="text" id="question" placeholder="Ask your question..." aria-label="Your question"&gt;
              &lt;button type="submit"&gt;Shake the ball&lt;/button&gt;
            &lt;/form&gt;

            &lt;p id="result" aria-live="polite"&gt;&lt;/p&gt;</code></pre>
            <p>The question box and the button are in a <code>&lt;form&gt;</code>, so pressing Enter works as well as clicking. <code>aria-live="polite"</code> makes screen readers read out the answer when it changes.</p>
        """),
        ("Step 2: A ball made with CSS", """
            <p>We don't need a picture of the ball. CSS can draw it:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            .ball {
                width: 200px;
                height: 200px;
                margin: 0 auto 20px;
                border-radius: 50%;
                background: radial-gradient(circle at 35% 30%, #555555, #000000 60%);
                display: flex;
                align-items: center;
                justify-content: center;
            }

            .ball span {
                width: 80px;
                height: 80px;
                border-radius: 50%;
                background-color: white;
                font-size: 48px;
                font-weight: bold;
                line-height: 80px;
            }

            .shake-ball {
                animation: shake 0.5s infinite;
            }

            @keyframes shake {
                0% { transform: translate(0, 0) rotate(0deg); }
                25% { transform: translate(-4px, 2px) rotate(-3deg); }
                50% { transform: translate(4px, -2px) rotate(3deg); }
                75% { transform: translate(-2px, -2px) rotate(-2deg); }
                100% { transform: translate(0, 0) rotate(0deg); }
            }

            input,
            button {
                padding: 10px;
                font-size: 18px;
            }

            #result {
                min-height: 1.5em;
                font-size: 24px;
            }</code></pre>
            <ul>
                <li><code>border-radius: 50%</code> makes a square into a circle.</li>
                <li><code>radial-gradient(circle at 35% 30%, ...)</code> paints a light spot up and to the left that fades to black. It makes the ball look round and shiny.</li>
                <li>The white circle with the 8 is a <code>&lt;span&gt;</code> inside the ball, centered with flexbox.</li>
                <li><code>@keyframes shake</code> describes a small wobble: move a few pixels and turn a few degrees, then back. The class <code>shake-ball</code> plays it over and over (<code>infinite</code>), every half second. JavaScript only has to add and remove the class.</li>
              </ul>
        """),
        ("Step 3: The answers", """
            <pre><code class="language-javascript">const ANSWERS = [
                "Yes, definitely.",
                "It is certain.",
                "Most likely.",
                "Ask again later.",
                "Cannot predict right now.",
                "Don’t count on it.",
                "Very doubtful.",
                "No way.",
                "Probably not.",
                "Maybe."
            ];</code></pre>
        """),
        ("Step 4: Picking at random", """
            <p><code>Math.random()</code> gives a random number from 0 up to, but not including, 1, like <code>0.7341</code>. To pick an item from a list:</p>
            <pre><code class="language-javascript">function randomItem(list) {
                return list[Math.floor(Math.random() * list.length)];
            }</code></pre>
            <p>With 10 answers, <code>Math.random() * 10</code> is between 0 and 9.999..., and <code>Math.floor</code> rounds down to a whole number from 0 to 9. That is exactly the range of index numbers in the list, and every answer is equally likely. You will use this little function in almost every game.</p>
        """),
        ("Step 5: Shake, wait, answer", """
            <pre><code class="language-javascript">function shake(event) {
                event.preventDefault();

                if (questionInput.value.trim() === "") {
                    resultText.textContent = "Please ask a question first!";
                    return;
                }

                if (ball.classList.contains("shake-ball")) {
                    return;
                }

                resultText.textContent = "";
                ball.classList.add("shake-ball");

                setTimeout(function () {
                    ball.classList.remove("shake-ball");
                    resultText.textContent = randomItem(ANSWERS);
                }, SHAKE_TIME);
            }

            form.addEventListener("submit", shake);</code></pre>
            <ul>
                <li><code>event.preventDefault()</code> stops the form from reloading the page.</li>
                <li><code>trim()</code> removes spaces, so a question of only spaces counts as empty.</li>
                <li>If the ball is already shaking, we ignore the click. Otherwise, clicking three times would give three answers, one after the other.</li>
                <li><code>setTimeout(function, 500)</code> runs the function once, after 500 milliseconds. Until then the ball shakes, which builds a little suspense.</li>
              </ul>
        """),
    ],
    "test": [
        "Press the button with an empty box, and with only spaces.",
        "Ask a question and press Enter instead of clicking.",
        "Click many times quickly. You should still get only one answer per shake.",
    ],
    "try": [
        "Make some answers more likely than others by putting them in the list twice.",
        "Show the answer inside the ball instead of the 8, in a blue triangle like a real magic 8 ball.",
    ],
}
