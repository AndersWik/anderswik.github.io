"""The tutorial for shut-the-box. Build it with: python3 _scripts/make-tutorial.py shut-the-box"""

SPEC = {
    "slug": "shut-the-box", "number": "23", "title": "Shut the Box",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "shut the box", "dice", "bits", "bitmask", "probability",
                 "expected value", "dynamic programming", "memo", "computer player", "hint", "localStorage"],
    "intro": [
        "Shut the Box is an old pub game. It has a wooden box with tiles from 1 to 9, and two dice. Roll, and turn down tiles with a sum that is equal to the roll. When no tiles give the sum, the open tiles are your score, and lower is better. When you shut all of them, you shut the box.",
        "The game is very small, but it has a clever subject. The open tiles fit in one number, a bit for each tile. For this reason, there are only 512 positions. The computer can calculate the best play for each of them, and give you a hint.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>shut-the-box.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The tiles and the dice go in a box with green felt. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>A 3D rotation turns down a shut tile. <code>transform-origin</code> puts the hinge at its bottom edge. The <code>perspective</code> on the row of tiles makes it look deep:</p>
            <pre><code class="language-css">{{css:.tile.shut}}</code></pre>
        """),
        ("Step 2: Tiles as bits", """
            <p>The open tiles are one number. Bit 0 is for tile 1, bit 1 is for tile 2, and so on. 511, which is nine ones in binary, is all tiles open. To shut tiles, set their bits to 0, <code>open &amp; ~mask</code>. At the start, the code calculates the sum of the tiles of each possible number one time:</p>
            <pre><code class="language-javascript">{{js:const SUMS = [];|=}}</code></pre>
            <p>The ways to make a roll are the parts of the open tiles with a sum that is equal to it. <code>(c - 1) &amp; mask</code> is a classic method that goes through each part of a mask, from the full mask down to a single tile:</p>
            <pre><code class="language-javascript">{{fn:choices}}</code></pre>
            <p>With all tiles open, there are 8 ways to make 9:</p>
            <ul><li>9</li><li>8 and 1</li><li>7 and 2</li><li>6 and 3</li><li>5 and 4</li><li>6, 2 and 1</li><li>5, 3 and 1</li><li>4, 3 and 2</li></ul>
        """),
        ("Step 3: Playing a turn", """
            <p>Roll. If no tiles give the sum of the roll, the turn ends. If tiles give the sum, you click tiles. When the sum of the tiles that you selected is equal to the roll, they turn down:</p>
            <pre><code class="language-javascript">{{fn:rollDice}}

{{fn:clickTile}}</code></pre>
            <p><code>picked ^= bit</code> sets a bit to 1, or back to 0 if it was 1. For this reason, a click selects a tile, and a second click cancels the selection.</p>
        """),
        ("Step 4: The best play", """
            <p>Which tiles must you shut for a 9? The answer comes from the rolls that are possible later. The computer calculates it for each set of open tiles. It calculates the score to expect, with the best play. For each roll, it takes the best choice, and multiplies it by the probability of that roll:</p>
            <pre><code class="language-javascript">{{js:const TWO_DICE|=}}

{{fn:expected}}

{{fn:rollValue}}</code></pre>
            <p><code>expected</code> uses itself for the open tiles after each choice. It keeps each answer in a <code>Map</code>. For this reason, the code calculates each of the 512 positions only one time. The name of this method is dynamic programming. From the start, the best play expects a score of 11.0. This function gives the best choice:</p>
            <pre><code class="language-javascript">{{fn:bestChoice}}</code></pre>
        """),
        ("Step 5: The computer and the hint", """
            <p>The hard computer plays <code>bestChoice</code>, and rolls one die when that is better. Medium uses a simple rule of thumb, which shuts the largest possible tiles. Easy selects any choice:</p>
            <pre><code class="language-javascript">{{fn:computerChoice}}</code></pre>
            <p>In 20,000 turns each, the average of the hard computer was 11.1, near the 11.0 that it expects. It shut the box 9.3% of the times. The rule of thumb was almost as good, 11.2, but random choices gave an average of 20.4. The Hint button shows you the same best choice. It makes the tiles glow.</p>
        """),
        ("Step 6: The end of a turn", """
            <p>When the turn ends, the code adds the open tiles. When you play alone, the code saves the best score in <code>localStorage</code>. Against a different player, the lower score wins:</p>
            <pre><code class="language-javascript">{{fn:endTurn}}</code></pre>
        """),
    ],
    "test": [
        "Roll, select tiles with a sum that is too large, and cancel one selection with a second click.",
        "Shut the 7, 8 and 9. Make sure that the one-die button becomes active.",
        "After a roll, push Hint. Make sure that the sum of the tiles that glow is equal to the roll.",
        "In the console, make sure that <code>expected(ALL)</code> is approximately 11.",
        "Play against the computer. Make sure that it plays its turn after your turn, and that the lower score wins.",
    ],
    "try": [
        "Play with 12 tiles and the same two dice. <code>TILES = 12</code> works with the same code, with 4096 positions.",
        "Change the goal from the lowest score to the best chance to shut the box. Only <code>expected</code> changes.",
        "Next to the tiles, show the expected score for each possible choice, as a lesson in probability.",
    ],
    "app": "In Shut the Box, you touch the tiles to play, so the game works well on a phone.",
}
