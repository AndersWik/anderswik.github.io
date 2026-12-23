"""The tutorial for hangman. Build it with: python3 _scripts/make-tutorial.py hangman"""

SPEC = {
    "slug": "hangman", "number": "02", "title": "Hangman",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "words", "strings", "split", "join", "includes", "filter", "every", "svg", "keyboard", "createElement"],
    "keep_finished": True,
    "intro": [
        "Guess the secret word, one letter at a time. Each wrong letter adds a part to the man on the gallows. After six wrong letters, you lose. You can click the letters on the page, or type them on your keyboard.",
        "Hangman does not use a canvas or a game loop. Nothing occurs until the player does something. For this reason, all the code runs from event listeners, as the tools in the first chapters. The new parts are the work with the letters of a word, and buttons that JavaScript makes. The HTML does not have them.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>hangman.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The man is an SVG picture, as the coin in <a href="/tutorials/web/coin-flip/">Coin flip</a>. This is the HTML:</p>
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
            <p>A <code>&lt;line&gt;</code> goes from the point <code>x1, y1</code> to <code>x2, y2</code>. In SVG, y increases <strong>downward</strong>, so <code>y1="210"</code> is near the bottom. The first four lines are the gallows. These are the ground, the pole, the beam and the rope.</p>
            <p>Then come the six parts of the man, in the sequence that they come on the page. These are the head, the body, two arms and two legs. They all have <code>class="part"</code>, so the code can find them.</p>
            <p><code>#keyboard</code> is empty. The code fills it with 26 buttons. With <code>aria-live="polite"</code> on the message, screen readers read the message when it changes. This is the CSS:</p>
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
            <p>SVG shapes use <code>stroke</code> (the color of the line) and <code>fill</code> (the inner part), not <code>color</code> and <code>background</code>. <code>stroke-linecap: round</code> gives the lines round ends. <code>min-height</code> on the message keeps its space on the page while it is empty. For this reason, the keyboard does not jump down when the game ends.</p>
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
            <p>The game keeps only these two values, the secret word and the letters that you guessed. The code can calculate all the other values from them. It does not keep a separate count of wrong guesses, or a list of the letters that you found. Such values can become different from <code>guessed</code>.</p>
        """),
        ("Step 3: Calculate from the guesses", """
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
                <li><code>word.includes(letter)</code> is true if the letter is in the word. Strings and lists both have <code>includes</code>.</li>
                <li><code>filter</code> keeps the guesses that are <strong>not</strong> in the word. Their <code>length</code> is the number of wrong guesses.</li>
                <li><code>"PEAR".split("")</code> divides the word between all the letters, into <code>["P", "E", "A", "R"]</code>.</li>
                <li><code>every</code> is true if the test is true for each letter. You solve the word when you guess each of its letters. In a word with the same letter two times, for example APPLE, you guess P only one time.</li>
              </ul>
        """),
        ("Step 4: Show the game", """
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
            <p><code>map</code> keeps each letter of the word that you guessed. It changes the other letters into <code>_</code>. <code>join(" ")</code> connects the list again, with a space between the letters. For PEAR with E and R guessed, that is <code>_ E _ R</code>.</p>
            <p><code>parts</code> is the six parts of the man, from <code>document.querySelectorAll(".part")</code>, in the sequence of the HTML. With 2 wrong guesses, part 0 (the head) and part 1 (the body) show. Here the code uses <code>style.visibility</code>, not <code>hidden</code>. The <code>hidden</code> attribute works only on HTML tags, not on the shapes in an SVG.</p>
        """),
        ("Step 5: Build the keyboard", """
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
            <p><code>document.createElement("button")</code> makes a new button that is not on the page. The code prepares it, and then <code>appendChild</code> puts it at the end of <code>#keyboard</code>. 26 buttons in the HTML also work, but this code is shorter. It also cannot have a wrong letter in one of the buttons.</p>
            <p>Each button runs <code>guess</code> with its own letter. The code also keeps the buttons in an object, so <code>buttons["E"]</code> is the E button. When you type E on the keyboard, the code uses it to give the button a color.</p>
        """),
        ("Step 6: Guess a letter", """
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
            <p>The code ignores a letter that you guessed before. Without that test, if you type the same wrong letter six times, you lose the game. The code disables the button, so you cannot click it again. It becomes green or red from the CSS classes.</p>
            <p><code>endGame</code> shows the message, sets <code>gameOver</code> and disables all the buttons.</p>
        """),
        ("Step 7: Type letters", """
            <pre><code class="language-javascript">document.addEventListener("keydown", function (event) {
                if (event.ctrlKey || event.metaKey || event.altKey) {
                    return;
                }
                const letter = event.key.toUpperCase();
                if (letter.length === 1 &amp;&amp; LETTERS.includes(letter)) {
                    guess(letter);
                }
            });</code></pre>
            <p><code>event.key</code> is the character that you typed, for example <code>"e"</code>. For other keys, it is a name, for example <code>"Enter"</code> or <code>"Shift"</code>. <code>toUpperCase()</code> changes <code>"e"</code> into <code>"E"</code>. <code>"ENTER"</code> is longer than one letter, so the code skips it. It also skips keys with Ctrl, Cmd or Alt. For this reason, when you reload the page with Ctrl+R, it does not guess R.</p>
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
            <p>The code selects a random item from a list, as in <a href="/tutorials/web/8-ball/">8-ball</a>. The first version of this game reloaded all the page to start again. A reset of the state is faster, and it is the same code that starts the first game.</p>
        """),
    ],
    "test": [
        "Guess a letter that is two times in the word, for example P in APPLE. Make sure that the two letters show.",
        "Click a letter, and then type the same letter. Make sure that nothing occurs the second time.",
        "Make six wrong guesses. Make sure that all the man shows, and that you cannot use the keyboard.",
        "Push New word in the middle of a game. Make sure that the man and the colors go away.",
    ],
    "try": [
        "Add more words, or a second list with a different theme. Make it possible to select the list.",
        "Count wins and losses, as the heads and tails in <a href=\"/tutorials/web/coin-flip/\">Coin flip</a>.",
        "Make it possible for a second player to type the secret word. Use a password field, so the word does not show.",
    ],
}
