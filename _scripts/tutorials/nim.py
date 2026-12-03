"""The tutorial for nim. Build it with: python3 _scripts/make-tutorial.py nim"""

SPEC = {
    "slug": "nim", "number": "22", "title": "Nim",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "nim", "matchsticks", "binary", "XOR", "bitwise", "game theory",
                 "computer player", "perfect play", "buttons", "CSS transitions"],
    "intro": [
        "Nim is one of the oldest games of strategy. There are rows of sticks. Two players, in turn, take as many sticks as they like, but from one row at a time. In the usual game, the player who must take the last stick loses.",
        "It looks like a game of luck, but it has an exact answer. The mathematician Charles Bouton found it in 1901. Write the rows in binary, and add them without carry. That one method makes a computer that never makes an error. This tutorial shows it on the page, so that you can also learn it.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>nim.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The sticks go in the green box, and two menus select the rule and the rows. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: Matchsticks in CSS", """
            <p>Each stick is a button. It is a pale wooden bar, with a red head from <code>::before</code>, which is a round shape on top:</p>
            <pre><code class="language-css">{{css:.stick}}

{{css:.stick::before}}</code></pre>
            <p>Selected sticks move up and glow. Sticks that a player takes fade away and fall over. A CSS <code>transition</code> does the animation:</p>
            <pre><code class="language-css">{{css:.stick.picked}}

{{css:.stick.gone}}</code></pre>
        """),
        ("Step 3: Select and take", """
            <p>The game is a list of numbers. Each number is the number of sticks in a row. <code>show</code> makes a button for each stick. A click selects that stick and all the sticks after it in the row. A second click, or the Take button, takes them:</p>
            <pre><code class="language-javascript">{{fn:clickStick}}

{{fn:take}}</code></pre>
            <p>First, the sticks that the player takes receive the <code>gone</code> class, so they fade. Only then does the code draw the row again without them.</p>
        """),
        ("Step 4: The method", """
            <p>Write each row in binary. 7 is 111, 5 is 101, 3 is 011 and 1 is 001. Now count the ones in each column. If each column has an even number, the player who moves next will lose. Each move changes a column to odd, and the other player can always make all the columns even again. At the end, all even is no sticks.</p>
            <p>The name of addition in binary without carry is XOR, which is <code>^</code> in JavaScript. A bit of the result is 1 when the column has an odd number of ones:</p>
            <pre><code class="language-javascript">{{fn:nimSum}}</code></pre>
            <p>For this reason, the move that wins makes the nim-sum zero. For a row <code>n</code>, <code>n ^ sum</code> is the necessary new number for the row. If that is less than <code>n</code>, take the difference:</p>
            <pre><code class="language-javascript">{{fn:bestMove}}</code></pre>
            <p>The "last stick loses" game must have one change at the end. When only one row has more than one stick, leave an odd number of single sticks. Then the other player takes the last stick. A test compared <code>bestMove</code> with a search of each position from 1, 3, 5, 7 and 3, 4, 5, with the two rules. It was correct in all 1,004 positions.</p>
        """),
        ("Step 5: The computer", """
            <p>The hard computer always plays <code>bestMove</code>. Easy and medium play it only sometimes. At other times, they take some sticks at random. When there is no good move, also the hard computer can only take some sticks and hope:</p>
            <pre><code class="language-javascript">{{fn:computerMove}}</code></pre>
            <p>From 1, 3, 5, 7, the nim-sum is 0. For this reason, the player who starts loses against perfect play. For this reason, the first player changes in each game. When the computer starts, you can beat it, if you use the method.</p>
        """),
        ("Step 6: Show the mathematics", """
            <p>Below "Show the maths", the page shows each row in binary, with the count of ones in each column. The count is green when it is even, and red when it is odd. <code>n &amp; bit</code> keeps only one bit of <code>n</code>. It is not 0 when that bit is 1:</p>
            <pre><code class="language-javascript">{{fn:showBinary}}</code></pre>
            <p>If your move makes all the counts green, you will win.</p>
        """),
    ],
    "test": [
        "Select sticks, and then select other sticks. Make sure that only the second selection stays. Take them with a second click.",
        "Play against the hard computer when it starts, and keep each column even. Make sure that you win.",
        "Play against the hard computer when you start from 1, 3, 5, 7. Make sure that it wins each time, for all your moves.",
        "Change the rule to \"wins\". Make sure that the player who takes the last stick wins.",
    ],
    "try": [
        "Add more rows, or rows of up to 15 sticks. The binary table must then have a column for 8.",
        "Add a hint button that selects the sticks that win, or shows that there are none.",
        "Make a version where you can take a maximum of 3 sticks at a time. Then the method changes to the remainder of a division by 4.",
    ],
    "app": "In Nim, you touch the sticks to play, so the game works well on a phone.",
}
