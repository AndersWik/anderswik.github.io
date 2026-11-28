"""The tutorial for code. Build it with: python3 _scripts/make-tutorial.py code"""

SPEC = {
    "slug": "code", "number": "18", "title": "Code",
    "chapter": "05", "chapter_title": "Board Games",
    "keywords": ["javascript", "game", "board game", "code breaking", "mastermind", "bulls and cows", "counting",
                 "filter", "every", "base conversion", "all combinations", "computer player", "keyboard", "localStorage"],
    "intro": [
        "Crack a secret code of four colored pegs. After each guess, small pegs say how close it was: a <strong>black</strong> one for each peg of the right color in the right place, and a <strong>white</strong> one for each right color in the wrong place. You have ten guesses. Or turn it around: make a code, and watch the computer crack it.",
        "The game is better known as Mastermind, a name owned by a toy company, and it is older than that as \"Bulls and Cows\", played with numbers on paper. The heart of it is one small function that scores a guess, and it is trickier than it looks when a color is used twice. The computer player uses the same function in a clever way: it only ever guesses codes that could still be the answer.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>code.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board and the colors are made by JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The board is wood, and everything on it is sized in <code>em</code>, so one <code>font-size</code> sets how big the whole board is: smaller on a narrow phone:</p>
            <pre><code class="language-css">{{css:.board}}</code></pre>
            <p>A peg is a circle with two gradients: its color is the background color, set by JavaScript, and a white shine at the top left on top of it, so all the colors get the same shine:</p>
            <pre><code class="language-css">{{css:.peg}}</code></pre>
        """),
        ("Step 2: Codes as lists of numbers", """
            <p>A code is a list of color numbers: red is 0, blue is 1, and so on. <code>[0, 0, 1, 1]</code> is red, red, blue, blue:</p>
            <pre><code class="language-javascript">{{js:const LEVELS = {|};}}

{{fn:randomCode}}</code></pre>
            <p>The same color may be used more than once, so each peg is picked on its own.</p>
        """),
        ("Step 3: Black and white", """
            <p>Black pegs are easy: count the places where the guess and the code have the same color. White pegs are the tricky part. Say the code is red, blue, blue, green and you guess blue, blue, blue, blue. Two blues are in the right place: 2 black. The other two blues in the guess can't be white, because the code has no more blues left over. So white must only count colors that weren't already black, and each color only as many times as it is left over in both:</p>
            <pre><code class="language-javascript">{{fn:score}}</code></pre>
            <p><code>guessLeft</code> and <code>codeLeft</code> count the colors that were not black. For each color, <code>Math.min</code> of the two counts is how many whites it gives.</p>
        """),
        ("Step 4: Making a guess", """
            <p>Clicking a color puts a peg in the next hole, and Check scores the row:</p>
            <pre><code class="language-javascript">{{fn:addPeg}}

{{fn:check}}</code></pre>
            <p>When you make a code for the computer, the same pegs go in the secret row at the top instead, and Done hands it to the computer.</p>
        """),
        ("Step 5: Cracked, or out of rows", """
            <pre><code class="language-javascript">{{fn:addGuess}}</code></pre>
            <p>All black means the code is cracked. If the last row is used and it isn't, the cover comes off the code, so you can see what it was. Your games are counted and saved, so the page can show how many you cracked, and in how many guesses on average.</p>
        """),
        ("Step 6: Drawing the board", """
            <p>On a real board, the first guess goes in the row nearest you, at the bottom. So the rows are drawn from the last one down to the first:</p>
            <pre><code class="language-javascript">{{js:// The rows, from the last|=    }}}</code></pre>
            <p>The small pegs next to a guess are blacks first, then whites, then empty holes, so they don't say which peg they mean:</p>
            <pre><code class="language-javascript">{{fn:feedbackElement}}</code></pre>
        """),
        ("Step 7: The computer cracks your code", """
            <p>With 6 colors and 4 pegs there are 6 × 6 × 6 × 6 = 1296 codes. To list them all, count from 0 to 1295 in base 6: each digit is a peg. 0 is 0000, 7 is 0011, 1295 is 5555:</p>
            <pre><code class="language-javascript">{{fn:allCodes}}</code></pre>
            <p>Now the clever part. After a few guesses, most codes are impossible: if the secret were that code, at least one guess would have got a different answer. The computer keeps only the codes that would have given exactly the same answers:</p>
            <pre><code class="language-javascript">{{fn:possibleCodes}}</code></pre>
            <p>The secret is always one of them. Then it guesses one of those at random. The first guess is always red, red, blue, blue, a good start that tells a lot whatever the answer:</p>
            <pre><code class="language-javascript">{{fn:computerGuess}}</code></pre>
            <p>That simple rule cracks any code in 4.6 guesses on average, and never needs more than 7.</p>
        """),
        ("Step 8: Keys", """
            <p>The keys 1 to 6 (1 to 8 on hard) put in a color, the number shown on each color. Backspace takes a peg away and Enter checks:</p>
            <pre><code class="language-javascript">{{js:document.addEventListener("keydown"|});}}</code></pre>
            <p>Enter is skipped when a button has focus: the browser already clicks a focused button on Enter, and the guess would be checked twice.</p>
        """),
    ],
    "test": [
        "Check the scoring with codes you make up, in the console. The tricky ones have a color twice: <code>score([2, 2, 2, 2], [1, 2, 2, 3])</code> should be 2 black and 0 white, and <code>score([0, 1, 0, 3], [0, 0, 1, 2])</code> 1 black and 2 white. This game was checked with seven such pairs.",
        "Play a game with the keys only: numbers, Backspace and Enter.",
        "Run out of rows on purpose. The code should be shown at the top.",
        "Let the computer crack every possible code, without the pause: loop over <code>allCodes()</code>, set each one as <code>secret</code>, and count the guesses. This computer needs 4.64 guesses on average, and never more than 7.",
        "Make a code for the computer, and watch it guess.",
    ],
    "try": [
        "Make the computer smarter: instead of a random possible code, pick the guess that leaves the fewest possible codes in the worst case. Donald Knuth showed in 1977 that this cracks every code in 5 guesses or less.",
        "Add a level without repeated colors, which is easier.",
        "Play \"Bulls and Cows\" with digits instead of colors.",
    ],
    "app": "Code needs no keyboard, so it works well on a phone.",
}
