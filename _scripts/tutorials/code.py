"""The tutorial for code. Build it with: python3 _scripts/make-tutorial.py code"""

SPEC = {
    "slug": "code", "number": "18", "title": "Code",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "code breaking", "mastermind", "bulls and cows", "counting",
                 "filter", "every", "base conversion", "all combinations", "computer player", "keyboard", "localStorage"],
    "intro": [
        "Find a secret code of four colored pegs. After each guess, small pegs show how good the guess was. A <strong>black</strong> peg is for each peg of the correct color in the correct place. A <strong>white</strong> peg is for each correct color in the incorrect place. You have ten guesses. You can also make a code, and the computer finds it.",
        "A better known name of the game is Mastermind, which is the name of a toy company. The game is older, with the name \"Bulls and Cows\", and players used numbers on paper.",
        "The most important part is one small function that gives the score of a guess. It is more difficult than it looks when a color is in the code two times. The computer uses the same function in a clever way. It guesses only codes that can be the answer.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>code.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the board and the colors. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The board is wood. All its parts have sizes in <code>em</code>. For this reason, one <code>font-size</code> sets the size of all the board, which is smaller on a narrow phone:</p>
            <pre><code class="language-css">{{css:.board}}</code></pre>
            <p>A peg is a circle with two gradients. Its color is the background color, which JavaScript sets. On top of it is a white shine at the top left. For this reason, all the colors have the same shine:</p>
            <pre><code class="language-css">{{css:.peg}}</code></pre>
        """),
        ("Step 2: Codes as lists of numbers", """
            <p>A code is a list of color numbers. Red is 0, blue is 1, and so on. <code>[0, 0, 1, 1]</code> is red, red, blue, blue:</p>
            <pre><code class="language-javascript">{{js:const LEVELS = {|};}}

{{fn:randomCode}}</code></pre>
            <p>A code can contain a color more than one time. For this reason, the code selects each peg separately.</p>
        """),
        ("Step 3: Black and white", """
            <p>Black pegs are easy. Count the places where the guess and the code have the same color. White pegs are the difficult part. For example, the code is red, blue, blue, green, and you guess blue, blue, blue, blue. Two blues are in the correct place, which gives 2 black.</p>
            <p>The other two blues in the guess cannot be white, because the code has no more blues. For this reason, white must count only colors that were not black. It counts each color only as many times as it is in the two lists of colors that were not black:</p>
            <pre><code class="language-javascript">{{fn:score}}</code></pre>
            <p><code>guessLeft</code> and <code>codeLeft</code> count the colors that were not black. For each color, <code>Math.min</code> of the two counts is the number of whites.</p>
        """),
        ("Step 4: Making a guess", """
            <p>A click on a color puts a peg in the next hole, and Check gives the row its score:</p>
            <pre><code class="language-javascript">{{fn:addPeg}}

{{fn:check}}</code></pre>
            <p>When you make a code for the computer, the same pegs go in the secret row at the top. Done gives the code to the computer.</p>
        """),
        ("Step 5: Found, or no more rows", """
            <p>This function adds a guess:</p>
            <pre><code class="language-javascript">{{fn:addGuess}}</code></pre>
            <p>When all the pegs are black, you found the code. If you used the last row and did not find it, the cover goes off the code. Then you can see it. The code counts and saves your games. For this reason, the page can show the number of codes that you found, and the average number of guesses.</p>
        """),
        ("Step 6: Drawing the board", """
            <p>On a real board, the first guess goes in the row nearest to you, at the bottom. For this reason, the code draws the rows from the last row down to the first row:</p>
            <pre><code class="language-javascript">{{js:// The rows, from the last|=    }}}</code></pre>
            <p>The small pegs next to a guess are blacks first, then whites, and then empty holes. For this reason, they do not show which pegs they are for:</p>
            <pre><code class="language-javascript">{{fn:feedbackElement}}</code></pre>
        """),
        ("Step 7: The computer finds your code", """
            <p>With 6 colors and 4 pegs, there are 6 × 6 × 6 × 6 = 1296 codes. To list all of them, count from 0 to 1295 in base 6. Each digit is a peg. 0 is 0000, 7 is 0011, and 1295 is 5555:</p>
            <pre><code class="language-javascript">{{fn:allCodes}}</code></pre>
            <p>Now comes the clever part. After some guesses, most codes are not possible. If the secret is that code, one or more guesses have a different answer. The computer keeps only the codes that give exactly the same answers:</p>
            <pre><code class="language-javascript">{{fn:possibleCodes}}</code></pre>
            <p>The secret is always one of them. Then the computer guesses one of them at random. The first guess is always red, red, blue, blue. This is a good start, which gives much information for all answers:</p>
            <pre><code class="language-javascript">{{fn:computerGuess}}</code></pre>
            <p>That simple rule finds any code in 4.6 guesses on average, and never more than 7.</p>
        """),
        ("Step 8: Keys", """
            <p>The keys 1 to 6 (1 to 8 on hard) put in a color, as the number on each color shows. Backspace removes a peg, and Enter examines the guess:</p>
            <pre><code class="language-javascript">{{js:document.addEventListener("keydown"|});}}</code></pre>
            <p>The code ignores Enter when a button has the focus. The browser clicks a button with the focus when you push Enter. Without this rule, the code examines the guess two times.</p>
        """),
    ],
    "test": [
        "In the console, test the score with codes that you make. The difficult codes have a color two times. <code>score([2, 2, 2, 2], [1, 2, 2, 3])</code> must be 2 black and 0 white. <code>score([0, 1, 0, 3], [0, 0, 1, 2])</code> must be 1 black and 2 white. This game had a test with seven such pairs.",
        "Play a game with only the keys, which are numbers, Backspace and Enter.",
        "Use all the rows intentionally. Make sure that the code shows at the top.",
        "Make the computer find each possible code, without the pause. Go through <code>allCodes()</code>, set each code as <code>secret</code>, and count the guesses. This computer uses 4.64 guesses on average, and never more than 7.",
        "Make a code for the computer, and look at its guesses.",
    ],
    "try": [
        "Make the computer smarter. Do not select a random possible code. Select the guess that leaves the fewest possible codes in the worst condition. Donald Knuth showed in 1977 that this method finds each code in 5 guesses or fewer.",
        "Add a level without repeated colors, which is easier.",
        "Play \"Bulls and Cows\" with digits, not colors.",
    ],
    "app": "Code does not use a keyboard, so it works well on a phone.",
}
