"""The tutorial for shut-the-box. Build it with: python3 _scripts/make-tutorial.py shut-the-box"""

SPEC = {
    "slug": "shut-the-box", "number": "23", "title": "Shut the Box",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "shut the box", "dice", "bits", "bitmask", "probability",
                 "expected value", "dynamic programming", "memo", "computer player", "hint", "localStorage"],
    "intro": [
        "Shut the Box is an old pub game: a wooden box with tiles numbered 1 to 9, and two dice. Roll, and flip down tiles that add up to the roll. When nothing adds up, the open tiles are your score, and lower is better. Shutting all of them is shutting the box.",
        "The game is tiny, but it hides a neat idea. The open tiles fit in one number, a bit for each tile, so there are only 512 positions. That's few enough for the computer to work out the best play for every one of them, and to give you a hint.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>shut-the-box.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The tiles and the dice go in a box with green felt:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>A shut tile is turned down with a 3D rotation. <code>transform-origin</code> puts the hinge at its bottom edge, and the <code>perspective</code> on the row of tiles makes it look deep:</p>
            <pre><code class="language-css">{{css:.tile.shut}}</code></pre>
        """),
        ("Step 2: Tiles as bits", """
            <p>The open tiles are one number: bit 0 for tile 1, bit 1 for tile 2, and so on. 511, nine ones in binary, is every tile open. Shutting tiles is clearing their bits, <code>open &amp; ~mask</code>. Adding up the tiles of every possible number is done once, at the start:</p>
            <pre><code class="language-javascript">{{js:const SUMS = [];|=}}</code></pre>
            <p>The ways to make a roll are the parts of the open tiles that add up to it. <code>(c - 1) &amp; mask</code> is a classic trick that steps through every part of a mask, from the whole of it down to a single tile:</p>
            <pre><code class="language-javascript">{{fn:choices}}</code></pre>
            <p>With every tile open, there are 8 ways to make 9: 9, 8 and 1, 7 and 2, 6 and 3, 5 and 4, 6, 2 and 1, 5, 3 and 1, and 4, 3 and 2.</p>
        """),
        ("Step 3: Playing a turn", """
            <p>Roll, and if no tiles add up to the roll, the turn is over. Otherwise you click tiles, and when the ones you picked add up to the roll, they flip down:</p>
            <pre><code class="language-javascript">{{fn:rollDice}}

{{fn:clickTile}}</code></pre>
            <p><code>picked ^= bit</code> turns a bit on, or off again if it was on: a click picks a tile, and a second click puts it back.</p>
        """),
        ("Step 4: The best play", """
            <p>Which tiles should you shut for a 9? It depends on what you can still roll later. The computer works it out for every set of open tiles: the score to expect, playing as well as possible. For each roll, it takes the best choice, and weighs it by how likely that roll is:</p>
            <pre><code class="language-javascript">{{js:const TWO_DICE|=}}

{{fn:expected}}

{{fn:rollValue}}</code></pre>
            <p><code>expected</code> calls itself for the tiles that are left after each choice, and remembers every answer in a <code>Map</code>, so each of the 512 positions is worked out just once. This is called dynamic programming. From the start, the best play expects a score of 11.0.</p>
            <pre><code class="language-javascript">{{fn:bestChoice}}</code></pre>
        """),
        ("Step 5: The computer and the hint", """
            <p>The hard computer plays <code>bestChoice</code>, and rolls one die when that's better. Medium uses a simple rule of thumb, shutting the biggest tiles it can, and easy picks any choice:</p>
            <pre><code class="language-javascript">{{fn:computerChoice}}</code></pre>
            <p>In 20,000 turns each, the hard computer averaged 11.1, close to the 11.0 it expects, and shut the box 9.3% of the times. The rule of thumb was nearly as good, 11.2, but picking at random averaged 20.4. The Hint button shows you the same best choice, by making the tiles glow.</p>
        """),
        ("Step 6: The end of a turn", """
            <p>When the turn is over, the open tiles are added up. On your own, the best score is saved in <code>localStorage</code>; against someone, the lower score wins:</p>
            <pre><code class="language-javascript">{{fn:endTurn}}</code></pre>
        """),
    ],
    "test": [
        "Roll, pick tiles that add up to too much, and put one back with a second click.",
        "Shut the 7, 8 and 9: the one-die button should become active.",
        "Press Hint after a roll: the glowing tiles should add up to the roll.",
        "In the console, <code>expected(ALL)</code> should be about 11.",
        "Play against the computer: it should play its turn after yours, and the lower score win.",
    ],
    "try": [
        "Play with 12 tiles and the same two dice: <code>TILES = 12</code> works with the same code, with 4096 positions.",
        "Change the goal: instead of the lowest score, the best chance of shutting the box. Only <code>expected</code> changes.",
        "Show the expected score for every possible choice, next to the tiles, as a lesson in probability.",
    ],
    "app": "Shut the Box is played by tapping, so it works well on a phone.",
}
