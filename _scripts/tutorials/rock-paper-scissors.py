"""The tutorial for rock-paper-scissors. Build it with: python3 _scripts/make-tutorial.py rock-paper-scissors"""

SPEC = {
    "slug": "rock-paper-scissors", "number": "01", "title": "Rock Paper Scissors",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "random", "objects", "lookup table", "data attributes", "images", "querySelectorAll"],
    "open": "<a href=\"/assets/rock-paper-scissors/standalone.html\">Open the complete game</a>",
    "finished": "assets/rock-paper-scissors/standalone.html",
    "keep_finished": True,
    "intro": [
        "Select rock, paper or scissors. The computer selects at random. Rock beats scissors, scissors beat paper, and paper beats rock. The page counts the score.",
        "This is a short game to start the chapter. The new part is the rules of a game as data in an object, not as a long <code>if</code>.",
    ],
    "steps": [
        ("The pictures", """
            <p>Make a folder for the game, with the page and a folder with the name <code>images</code>. Download these files into <code>images</code>. Right-click a link, and save the file:</p>
            <p><a href="/assets/rock-paper-scissors/images/Rock.svg">Rock.svg</a>, <a href="/assets/rock-paper-scissors/images/Paper.svg">Paper.svg</a>, <a href="/assets/rock-paper-scissors/images/Scissors.svg">Scissors.svg</a></p>
            <p>The names start with a capital letter, the same as the choices in the code. For this reason, the code can make the file name from the choice.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>rock-paper-scissors.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Rock Paper Scissors&lt;/h1&gt;
            &lt;div class="score"&gt;
              &lt;div id="player"&gt;
                &lt;p&gt;You&lt;/p&gt;
                &lt;p id="playerScore"&gt;0&lt;/p&gt;
                &lt;img id="playerImage" src="images/Rock.svg" alt="Rock"&gt;
                &lt;p id="playerChoice"&gt;Rock&lt;/p&gt;
              &lt;/div&gt;
              &lt;div id="cpu"&gt;
                &lt;p&gt;Computer&lt;/p&gt;
                &lt;p id="computerScore"&gt;0&lt;/p&gt;
                &lt;img id="computerImage" src="images/Scissors.svg" alt="Scissors"&gt;
                &lt;p id="computerChoice"&gt;Scissors&lt;/p&gt;
              &lt;/div&gt;
            &lt;/div&gt;
            &lt;p id="result" aria-live="polite"&gt;Make your choice!&lt;/p&gt;
            &lt;div class="choices"&gt;
              &lt;button type="button" data-choice="Rock"&gt;Rock&lt;/button&gt;
              &lt;button type="button" data-choice="Paper"&gt;Paper&lt;/button&gt;
              &lt;button type="button" data-choice="Scissors"&gt;Scissors&lt;/button&gt;
            &lt;/div&gt;</code></pre>
            <p>Each button has a <code>data-choice</code> attribute. Attributes that start with <code>data-</code> are for your own use. The browser ignores them, and the code reads them with <code>button.dataset.choice</code>. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            .score {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 16px;
                max-width: 450px;
                margin: 0 auto;
                font-size: 22px;
            }

            .score img {
                width: 100%;
            }

            #cpu img {
                transform: scaleX(-1);
            }

            #result {
                font-size: 22px;
                font-weight: bold;
            }

            .choices button {
                padding: 12px 20px;
                font-size: 18px;
            }</code></pre>
            <p>The pictures are hands that point right. <code>transform: scaleX(-1)</code> turns over the hand of the computer, so that the two hands point at each other.</p>
        """),
        ("Step 2: The rules as data", """
            <p>This is the data:</p>
            <pre><code class="language-javascript">const CHOICES = ["Rock", "Paper", "Scissors"];

            const BEATS = { Rock: "Scissors", Paper: "Rock", Scissors: "Paper" };</code></pre>
            <p><code>BEATS</code> shows the choice that each choice beats. <code>BEATS["Rock"]</code> is <code>"Scissors"</code>. Now the question "does the player win?" is simple. Does the choice of the player beat the choice of the computer? This function plays a round:</p>
            <pre><code class="language-javascript">if (playerChoice === computerChoice) {
                resultText.textContent = "It's a draw!";
            } else if (BEATS[playerChoice] === computerChoice) {
                playerScore++;
                resultText.textContent = playerChoice + " beats " + computerChoice + ". You win!";
            } else {
                computerScore++;
                resultText.textContent = computerChoice + " beats " + playerChoice + ". The computer wins!";
            }</code></pre>
            <p>If it is not a draw, and the player did not win, the computer won. The first version had all three pairs that win in one long <code>if</code> with <code>||</code>. The two methods work, but the object is easier to read and to change. In Rock Paper Scissors Lizard Spock, each choice beats two other choices. Then <code>BEATS</code> can hold a list for each choice.</p>
        """),
        ("Step 3: Show a choice", """
            <p>This function shows a choice:</p>
            <pre><code class="language-javascript">const IMAGE_FOLDER = "images/";

            function showChoice(choice, image, text) {
                image.src = IMAGE_FOLDER + choice + ".svg";
                image.alt = choice;
                text.textContent = choice;
            }</code></pre>
            <p>The same function shows the choice of the player and the choice of the computer. It only receives different elements. <code>"images/" + "Paper" + ".svg"</code> is <code>"images/Paper.svg"</code>. For this reason, the file names are exactly the same as the choices.</p>
        """),
        ("Step 4: Connect the buttons", """
            <p>This code connects the buttons:</p>
            <pre><code class="language-javascript">document.querySelectorAll("[data-choice]").forEach(function (button) {
                button.addEventListener("click", function () {
                    play(button.dataset.choice);
                });
            });</code></pre>
            <p><code>[data-choice]</code> finds all the elements that have that attribute. One loop connects all three buttons, and each button gives its own choice to <code>play</code>. The first version had a variable and a listener for each button. Now, to add a choice, you only add a button.</p>
        """),
    ],
    "test": [
        "Play until you see a win, a loss and a draw with each choice.",
        "Make sure that the correct score increases, and that a draw changes nothing.",
    ],
    "try": [
        "Play best of five. Stop when a player has three wins, and show a New game button.",
        "Make the computer a little smarter. Record the most frequent choice of the player, and select the choice that beats it.",
        "Add Lizard and Spock. Rock beats lizard, lizard beats Spock, and Spock beats scissors. Scissors beat lizard, lizard beats paper, paper beats Spock, and Spock beats rock.",
    ],
}
