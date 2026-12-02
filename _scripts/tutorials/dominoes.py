"""The tutorial for dominoes. Build it with: python3 _scripts/make-tutorial.py dominoes"""

SPEC = {
    "slug": "dominoes", "number": "24", "title": "Dominoes",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "canvas", "dominoes", "draw game", "boneyard", "layout",
                 "computer players", "responsive canvas", "turns"],
    "intro": [
        "Dominoes, the draw game: add dominoes to the ends of a line, matching the dots, and be the first to play all of yours. When you can't play, you draw from the boneyard, the dominoes nobody has, until you can.",
        "The rules are simple, so most of this tutorial is about the line: how a domino is turned so its matching half touches the line, and how a line that grows at both ends is laid out on the table, turning onto a new row when it reaches the edge.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>dominoes.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The line goes on a canvas, and your dominoes are buttons below it, each with a small canvas of its own:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: A set of dominoes", """
            <p>A double-six set has every pair of the numbers 0 to 6 once: 28 dominoes. Two loops make them, the second starting at the first's number, so 2-5 isn't made again as 5-2:</p>
            <pre><code class="language-javascript">{{fn:newSet}}</code></pre>
        """),
        ("Step 3: The line", """
            <p>The line is a list from its left end to its right, each domino written <code>{ a, b }</code> with <code>a</code> on the left. So the open numbers are the first domino's <code>a</code> and the last one's <code>b</code>. A domino fits at an end if either of its numbers matches it:</p>
            <pre><code class="language-javascript">{{fn:fitsAt}}</code></pre>
            <p>When it's put down, it is turned so the matching number touches the line:</p>
            <pre><code class="language-javascript">{{fn:place}}</code></pre>
        """),
        ("Step 4: Drawing a domino", """
            <p>A domino is an ivory rectangle with a line across the middle and the dots of each half. The dots come from a small table of places in a square from -1 to 1. Lying down, a six turns, so its two rows of three run along the domino:</p>
            <pre><code class="language-javascript">{{fn:drawDomino}}</code></pre>
        """),
        ("Step 5: Laying out the line", """
            <p>The first domino goes in the middle. The line grows right from it, and left. When a side reaches the edge of the table, it turns onto the next row and comes back, like a snake. Doubles lie across the line:</p>
            <pre><code class="language-javascript">{{fn:layOut}}</code></pre>
            <p><code>flip</code> says whether to draw the domino the other way round: on a row going back, the number that touches the line is on the other side.</p>
            <p>On a phone, a 640-pixel table shrunk to fit would make the dominoes tiny. So on a narrow screen the canvas is made 400 by 420 instead: the rows are shorter, and there are more of them.</p>
            <pre><code class="language-javascript">{{fn:fitTable}}</code></pre>
        """),
        ("Step 6: Turns and the boneyard", """
            <p>The player with the highest double starts with it. A player who can't play draws until they can:</p>
            <pre><code class="language-javascript">{{fn:drawUntilPlayable}}</code></pre>
            <p>When the boneyard is empty, a player who can't play passes. If every player passes in a row, nobody can move, and the player with the fewest dots wins:</p>
            <pre><code class="language-javascript">{{fn:blocked}}</code></pre>
        """),
        ("Step 7: The computer players", """
            <p>The computer tries every domino at every end. It gets rid of dominoes with many dots first, as those count against it at the end, plays doubles a little earlier, and likes to leave an end that it has more dominoes for:</p>
            <pre><code class="language-javascript">{{fn:computerTurn}}</code></pre>
            <p>A test played 30 games, with one to three computers: every game ended, all 28 dominoes were always somewhere, and every two dominoes side by side in the line matched.</p>
        """),
    ],
    "test": [
        "Play a domino that fits only one end: it should go there at once.",
        "Play one that fits both ends: the ends should light up, and go where you tap.",
        "Have nothing to play: you should draw from the boneyard until you can.",
        "Play long enough for the line to reach the edge: it should turn onto the next row.",
        "Open the page on a phone: the table should be narrower and taller.",
    ],
    "try": [
        "Add the scoring game All Fives: a point for every time the ends add up to a multiple of five.",
        "Play with a double-nine set, 55 dominoes, for more players.",
        "Let you drag a domino to the end you want.",
    ],
    "app": "Dominoes is played by tapping, and the table changes shape on a phone, so it works well as an app.",
}
