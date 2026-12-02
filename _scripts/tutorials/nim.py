"""The tutorial for nim. Build it with: python3 _scripts/make-tutorial.py nim"""

SPEC = {
    "slug": "nim", "number": "22", "title": "Nim",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "nim", "matchsticks", "binary", "XOR", "bitwise", "game theory",
                 "computer player", "perfect play", "buttons", "CSS transitions"],
    "intro": [
        "Nim is one of the oldest games of strategy: rows of sticks, and two players who take turns taking as many as they like, but from one row at a time. In the usual game, whoever has to take the last stick loses.",
        "It looks like a game of feel, but it has an exact answer, found by the mathematician Charles Bouton in 1901: write the rows in binary, and add them up without carrying. That one trick makes a computer that never makes a mistake, and this tutorial shows it on the page, so you can learn it too.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>nim.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The sticks go in the green box, and two menus choose the rule and the rows:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: Matchsticks in CSS", """
            <p>Each stick is a button: a pale wooden bar, with its red head drawn by <code>::before</code>, a round shape on top:</p>
            <pre><code class="language-css">{{css:.stick}}

{{css:.stick::before}}</code></pre>
            <p>Picked sticks lift and glow, and taken ones fade away and fall over, with a CSS <code>transition</code> doing the animation:</p>
            <pre><code class="language-css">{{css:.stick.picked}}

{{css:.stick.gone}}</code></pre>
        """),
        ("Step 3: Picking and taking", """
            <p>The game is a list of numbers: how many sticks are left in each row. <code>show</code> makes a button for every stick. A click picks that stick and all after it in the row; a second click, or the Take button, takes them:</p>
            <pre><code class="language-javascript">{{fn:clickStick}}

{{fn:take}}</code></pre>
            <p>The taken sticks get the <code>gone</code> class first, so they fade, and only then is the row drawn again without them.</p>
        """),
        ("Step 4: The trick", """
            <p>Write each row in binary: 7 is 111, 5 is 101, 3 is 011 and 1 is 001. Now count the ones in each column. If every column has an even number, the player to move is lost: whatever they take changes some column to odd, and the other player can always make them all even again. In the end, all even means no sticks at all.</p>
            <p>Adding in binary without carrying is called XOR, written <code>^</code> in JavaScript. A bit of the result is 1 when the column has an odd number of ones:</p>
            <pre><code class="language-javascript">{{fn:nimSum}}</code></pre>
            <p>So the winning move is the one that makes the nim-sum zero. For a row <code>n</code>, <code>n ^ sum</code> is what the row would have to be: if that is less than <code>n</code>, take the difference:</p>
            <pre><code class="language-javascript">{{fn:bestMove}}</code></pre>
            <p>The "last stick loses" game needs one change at the end: when only one row has more than one stick, leave an odd number of single sticks, so the other player takes the last. A test checked <code>bestMove</code> against a search of every position from 1, 3, 5, 7 and 3, 4, 5, with both rules: it was right in all 1,004.</p>
        """),
        ("Step 5: The computer", """
            <p>The hard computer always plays <code>bestMove</code>. Easy and medium play it only sometimes, and otherwise take a few sticks at random. When there is no good move, even the hard computer can only take a few and hope:</p>
            <pre><code class="language-javascript">{{fn:computerMove}}</code></pre>
            <p>From 1, 3, 5, 7 the nim-sum is 0, so the player who starts is lost against perfect play. That's why the starter changes every game: when the computer starts, you can beat it, if you know the trick.</p>
        """),
        ("Step 6: Showing the maths", """
            <p>Under "Show the maths", each row is shown in binary, with the count of ones in each column, green when even and red when odd. <code>n &amp; bit</code> keeps just one bit of <code>n</code>: it is not 0 when that bit is set:</p>
            <pre><code class="language-javascript">{{fn:showBinary}}</code></pre>
            <p>Make every count green with your move, and you're winning.</p>
        """),
    ],
    "test": [
        "Pick sticks, then pick other ones: only the second pick should stay. Take them with a second click.",
        "Play the hard computer when it starts, and keep every column even: you should win.",
        "Play the hard computer when you start from 1, 3, 5, 7: it should win every time, whatever you do.",
        "Change the rule to \"wins\", and check that taking the last stick wins.",
    ],
    "try": [
        "Add more rows, or rows of up to 15 sticks: the binary table needs a column for 8.",
        "Add a hint button that picks the winning sticks, or says there are none.",
        "Make a version where you may take at most 3 sticks at a time: the trick changes to the remainder after dividing by 4.",
    ],
    "app": "Nim is played by tapping the sticks, so it works well on a phone.",
}
