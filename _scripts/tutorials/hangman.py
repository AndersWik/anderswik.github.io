"""The tutorial for hangman. Build it with: python3 _scripts/make-tutorial.py hangman"""

SPEC = {
    "slug": "hangman", "number": "02", "title": "Hangman",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "words", "strings", "split", "join", "includes", "filter", "every", "svg", "keyboard", "createElement"],
    "keep_finished": True,
    "intro": [
        "Guess the secret word one letter at a time. Every wrong letter adds a part to the hanging man, and after six wrong letters you lose. You can click the letters on the page or type them on your keyboard.",
        "Hangman is a game that needs no canvas and no game loop. Nothing happens until the player does something, so all the code runs from event listeners, like the tools in the first chapters. The new parts are working with the letters of a word, and building the buttons with JavaScript instead of writing them in the HTML.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>hangman.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The man is an SVG picture, like the coin in <a href="/tutorials/web/coin-flip/">Coin flip</a>:</p>
            <pre><code class="language-html">&lt;h1&gt;Hangman&lt;/h1&gt;
            &lt;svg viewBox="0 0 200 220" role="img" aria-label="The hanging man"&gt;
              &lt;line x1="20" y1="210" x2="180" y2="210"/&gt;
              &lt;line x1="60" y1="210" x2="60" y2="20"/&gt;
              &lt;line x1="60" y1="20" x2="140" y2="20"/&gt;
              &lt;line x1="140" y1="20" x2="140" y2="50"/&gt;
              &lt;circle class="part" cx="140" cy="70" r="20"/&gt;
              &lt;line class="part" x1="140" y1="90" x2="140" y2="150"/&gt;
              &lt;line class="part" x1="140" y1="105" x2="115" y2="130"/&gt;
              &lt;line class="part" x1="140" y1="105" x2="165" y2="130"/&gt;
              &lt;line class="part" x1="140" y1="150" x2="120" y2="190"/&gt;
              &lt;line class="part" x1="140" y1="150" x2="160" y2="190"/&gt;
            &lt;/svg&gt;
            &lt;p id="word"&gt;&lt;/p&gt;
            &lt;p id="wrong"&gt;&lt;/p&gt;
            &lt;p id="message" aria-live="polite"&gt;&lt;/p&gt;
            &lt;div id="keyboard"&gt;&lt;/div&gt;
            &lt;button type="button" id="newWord"&gt;New word&lt;/button&gt;</code></pre>
            <p>A <code>&lt;line&gt;</code> goes from the point <code>x1, y1</code> to <code>x2, y2</code>. In SVG, y grows <strong>downwards</strong>, so <code>y1="210"</code> is near the bottom. The first four lines are the gallows: the ground, the pole, the beam and the rope. Then come the six parts of the man, in the order they should appear: head, body, two arms and two legs. They all have <code>class="part"</code>, so the code can find them.</p>
            <p><code>#keyboard</code> is empty. The code fills it with 26 buttons. <code>aria-live="polite"</code> on the message makes screen readers read it out when it changes.</p>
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
                height: 220px;
            }

            svg line,
            svg circle {
                stroke: #333333;
                stroke-width: 5;
                stroke-linecap: round;
                fill: none;
            }

            #word {
                font-size: 28px;
                letter-spacing: 4px;
            }

            #message {
                font-size: 20px;
                font-weight: bold;
                min-height: 1.5em;
            }

            #keyboard {
                max-width: 480px;
                margin: 0 auto 20px;
            }

            #keyboard button {
                width: 40px;
                padding: 8px 0;
                margin: 2px;
                font-size: 16px;
            }

            #keyboard button.correct {
                background-color: #99e883;
            }

            #keyboard button.wrong {
                background-color: #d47575;
            }</code></pre>
            <p>SVG shapes are styled with <code>stroke</code> (the color of the line) and <code>fill</code> (the inside) instead of <code>color</code> and <code>background</code>. <code>stroke-linecap: round</code> gives the lines round ends. <code>min-height</code> on the message keeps its space on the page while it is empty, so the keyboard doesn't jump down when the game ends.</p>
        """),
        ("Step 2: The state", """
            <pre><code class="language-javascript">const WORDS = [
                "APPLE", "BANANA", "CHERRY", "COCONUT", "GRAPES", "KIWI", "LEMON",
                "LIME", "MANGO", "MELON", "ORANGE", "PEAR", "PINEAPPLE"
            ];
            const MAX_WRONG = 6;
            const LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

            let word = "";
            let guessed = [];      // every letter guessed so far, right or wrong
            let gameOver = false;</code></pre>
            <p>That is all the game needs to remember: the secret word and the letters guessed. Everything else can be worked out from those two. We don't keep a separate count of wrong guesses, or a list of the letters found so far, that could get out of step with <code>guessed</code>.</p>
        """),
        ("Step 3: Working things out from the guesses", """
            <pre><code class="language-javascript">function wrongCount() {
                return guessed.filter(function (letter) {
                    return !word.includes(letter);
                }).length;
            }

            function isSolved() {
                return word.split("").every(function (letter) {
                    return guessed.includes(letter);
                });
            }</code></pre>
            <ul>
                <li><code>word.includes(letter)</code> is true if the letter is somewhere in the word. Strings and lists both have <code>includes</code>.</li>
                <li><code>filter</code> keeps the guesses that are <strong>not</strong> in the word. Their <code>length</code> is the number of wrong guesses.</li>
                <li><code>"PEAR".split("")</code> splits the word between every letter: <code>["P", "E", "A", "R"]</code>.</li>
                <li><code>every</code> is true if the test is true for every letter. The word is solved when every one of its letters has been guessed. A word with the same letter twice, like APPLE, needs P guessed only once.</li>
              </ul>
        """),
        ("Step 4: Showing the game", """
            <pre><code class="language-javascript">function show() {
                wordText.textContent = word.split("").map(function (letter) {
                    return guessed.includes(letter) ? letter : "_";
                }).join(" ");

                const wrong = wrongCount();
                wrongText.textContent = "Wrong guesses: " + wrong + " of " + MAX_WRONG;

                parts.forEach(function (part, index) {
                    part.style.visibility = index &lt; wrong ? "visible" : "hidden";
                });
            }</code></pre>
            <p><code>map</code> turns every letter of the word into itself if it has been guessed, and into <code>_</code> if not. <code>join(" ")</code> puts the list back together with a space between them. For PEAR with E and R guessed, that is <code>_ E _ R</code>.</p>
            <p><code>parts</code> is the six parts of the man, from <code>document.querySelectorAll(".part")</code>, in the order they are in the HTML. With 2 wrong guesses, part 0 (the head) and part 1 (the body) are shown. We use <code>style.visibility</code> instead of <code>hidden</code> here, because the <code>hidden</code> attribute only works on HTML tags, not on the shapes inside an SVG.</p>
        """),
        ("Step 5: Building the keyboard", """
            <pre><code class="language-javascript">const buttons = {};

            LETTERS.split("").forEach(function (letter) {
                const button = document.createElement("button");
                button.type = "button";
                button.textContent = letter;
                button.addEventListener("click", function () {
                    guess(letter);
                });
                keyboard.appendChild(button);
                buttons[letter] = button;
            });</code></pre>
            <p><code>document.createElement("button")</code> makes a new button that isn't on the page yet. We set it up and then <code>appendChild</code> puts it at the end of <code>#keyboard</code>. Writing 26 buttons by hand in the HTML would work too, but this is shorter and can't have a typo in one of them.</p>
            <p>Each button calls <code>guess</code> with its own letter. We also keep the buttons in an object, so <code>buttons["E"]</code> is the E button. We need it to color the button when E is typed on the keyboard instead of clicked.</p>
        """),
        ("Step 6: Guessing a letter", """
            <pre><code class="language-javascript">function guess(letter) {
                if (gameOver || guessed.includes(letter)) {
                    return;
                }
                guessed.push(letter);

                const button = buttons[letter];
                button.disabled = true;
                button.classList.add(word.includes(letter) ? "correct" : "wrong");
                show();

                if (isSolved()) {
                    endGame("You win! The word was " + word + ".");
                } else if (wrongCount() &gt;= MAX_WRONG) {
                    endGame("Game over! The word was " + word + ".");
                }
            }</code></pre>
            <p>A letter that is already guessed is ignored. Without that check, typing the same wrong letter six times would lose the game. The button is disabled, so it can't be clicked again, and it gets green or red from the CSS classes.</p>
            <p><code>endGame</code> shows the message, sets <code>gameOver</code> and disables all the buttons.</p>
        """),
        ("Step 7: Typing letters", """
            <pre><code class="language-javascript">document.addEventListener("keydown", function (event) {
                if (event.ctrlKey || event.metaKey || event.altKey) {
                    return;
                }
                const letter = event.key.toUpperCase();
                if (letter.length === 1 &amp;&amp; LETTERS.includes(letter)) {
                    guess(letter);
                }
            });</code></pre>
            <p><code>event.key</code> is the character typed, like <code>"e"</code>, or a name like <code>"Enter"</code> or <code>"Shift"</code> for other keys. <code>toUpperCase()</code> makes <code>"e"</code> into <code>"E"</code>. <code>"ENTER"</code> is longer than one letter, so it is skipped. We also skip keys pressed with Ctrl, Cmd or Alt, so reloading the page with Ctrl+R doesn't guess R.</p>
        """),
        ("Step 8: A new word", """
            <pre><code class="language-javascript">function newGame() {
                word = WORDS[Math.floor(Math.random() * WORDS.length)];
                guessed = [];
                gameOver = false;
                messageText.textContent = "";
                LETTERS.split("").forEach(function (letter) {
                    buttons[letter].disabled = false;
                    buttons[letter].classList.remove("correct", "wrong");
                });
                show();
            }</code></pre>
            <p>Picking a random item from a list is the same as in <a href="/tutorials/web/8-ball/">8-ball</a>. The first version of this game reloaded the whole page to start again. Resetting the state ourselves is quicker, and it is the same code that starts the very first game.</p>
        """),
    ],
    "test": [
        "Guess a letter that is in the word twice, like P in APPLE. Both should show.",
        "Click a letter, then type the same letter. Nothing should happen the second time.",
        "Make six wrong guesses. The whole man should be shown and the keyboard locked.",
        "Press New word in the middle of a game. The man and the colors should go away.",
    ],
    "try": [
        "Add more words, or a second list with a different theme and a way to choose between them.",
        "Count wins and losses, like the heads and tails in <a href=\"/tutorials/web/coin-flip/\">Coin flip</a>.",
        "Let a second player type in the secret word, in a password field so it isn't shown.",
    ],
}
