"""The tutorial for dominoes. Build it with: python3 _scripts/make-tutorial.py dominoes"""

SPEC = {
    "slug": "dominoes", "number": "24", "title": "Dominoes",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "canvas", "dominoes", "draw game", "boneyard", "layout",
                 "computer players", "responsive canvas", "turns"],
    "intro": [
        "This tutorial makes Dominoes, the draw game. Add dominoes to the ends of a line, with the same number of dots. The first player who plays all dominoes wins. When you cannot play, you draw from the boneyard until you can. The boneyard is the dominoes that no player has.",
        "The rules are simple. For this reason, most of this tutorial is about the line. It shows how the code turns a domino, so that the half with the same dots touches the line. It also shows how the code puts on the table a line that grows at the two ends. At the edge, the line turns onto a new row.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>dominoes.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The line is on a canvas. Your dominoes are buttons below it, each with its own small canvas. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: A set of dominoes", """
            <p>A double-six set has each pair of the numbers 0 to 6 one time, which is 28 dominoes. Two loops make them. The second loop starts at the number of the first loop. For this reason, the code does not make 2-5 again as 5-2:</p>
            <pre><code class="language-javascript">{{fn:newSet}}</code></pre>
        """),
        ("Step 3: The line", """
            <p>The line is a list from its left end to its right end. Each domino is <code>{ a, b }</code>, with <code>a</code> on the left. For this reason, the open numbers are <code>a</code> of the first domino and <code>b</code> of the last domino. A domino fits at an end if one of its numbers is the same as the end:</p>
            <pre><code class="language-javascript">{{fn:fitsAt}}</code></pre>
            <p>When the code puts the domino on the table, it turns it, so that the same number touches the line:</p>
            <pre><code class="language-javascript">{{fn:place}}</code></pre>
        """),
        ("Step 4: Drawing a domino", """
            <p>A domino is an ivory rectangle with a line across the middle, and the dots of each half. The dots come from a small table of positions in a square from -1 to 1. On a domino that is flat, a six turns. For this reason, its two rows of three go along the domino:</p>
            <pre><code class="language-javascript">{{fn:drawDomino}}</code></pre>
        """),
        ("Step 5: Laying out the line", """
            <p>The first domino goes in the middle. The line grows to the right and to the left from it. When a side is at the edge of the table, it turns onto the next row and goes back, as a snake does. Doubles are across the line:</p>
            <pre><code class="language-javascript">{{fn:layOut}}</code></pre>
            <p><code>flip</code> shows if the code must draw the domino in the opposite direction. On a row that goes back, the number that touches the line is on the other side.</p>
            <p>On a phone, a table of 640 pixels that the browser makes smaller gives very small dominoes. For this reason, on a narrow screen, the canvas is 400 by 420. The rows are shorter, and there are more rows:</p>
            <pre><code class="language-javascript">{{fn:fitTable}}</code></pre>
        """),
        ("Step 6: Turns and the boneyard", """
            <p>The player with the highest double starts with it. A player who cannot play draws until a play is possible:</p>
            <pre><code class="language-javascript">{{fn:drawUntilPlayable}}</code></pre>
            <p>When the boneyard is empty, a player who cannot play passes. If all the players pass, one after the other, no player can move. Then the player with the fewest dots wins:</p>
            <pre><code class="language-javascript">{{fn:blocked}}</code></pre>
        """),
        ("Step 7: The computer players", """
            <p>The computer examines each domino at each end. It plays dominoes with many dots first, because they count against it at the end. It plays doubles a little earlier. It likes to leave an end for which it has more dominoes:</p>
            <pre><code class="language-javascript">{{fn:computerTurn}}</code></pre>
            <p>A test played 30 games, with one to three computers. Each game ended, and all 28 dominoes were always in the game. All pairs of dominoes next to each other in the line agreed.</p>
        """),
    ],
    "test": [
        "Play a domino that fits only one end. Make sure that it goes there immediately.",
        "Play a domino that fits the two ends. Make sure that the ends light, and that the domino goes to the end that you touch.",
        "When you cannot play, make sure that you draw from the boneyard until you can play.",
        "Play until the line is at the edge. Make sure that it turns onto the next row.",
        "Open the page on a phone. Make sure that the table is narrower and taller.",
    ],
    "try": [
        "Add the game All Fives. A player receives a point each time that the sum of the ends is a multiple of five.",
        "Play with a double-nine set, 55 dominoes, for more players.",
        "Make it possible to drag a domino to the end that you select.",
    ],
    "app": "In Dominoes, you touch the dominoes to play, and the table changes shape on a phone. For this reason, the game works well as an app.",
}
