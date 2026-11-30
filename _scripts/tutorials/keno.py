"""The tutorial for keno. Build it with: python3 _scripts/make-tutorial.py keno"""

SPEC = {
    "slug": "keno", "number": "11", "title": "Keno",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "keno", "lottery", "random numbers without repeats", "Fisher-Yates", "slice", "includes", "filter", "setInterval", "tables", "odds", "localStorage"],
    "intro": [
        "Keno is a lottery game. You pick 1 to 10 of the numbers 1 to 80, and the game draws 20 of them. Every number you picked that is drawn is a hit, and what you win depends on how many numbers you picked and how many hits you got.",
        "It is built from simple parts: a board of 80 buttons, a list of picks, and a pay table as data. The new ideas are drawing random numbers that never repeat, and showing them one at a time.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>keno.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The board is a grid of 10 columns. <code>aspect-ratio: 1</code> makes every button square, however wide the screen is:</p>
            <pre><code class="language-css">{{css:.board}}

            {{css:.board button}}</code></pre>
            <p>A number you picked is gold, a number that was drawn is a white ball, and a hit, picked and drawn, is a red ball with a gold ring:</p>
            <pre><code class="language-css">{{css:.board button.drawn.picked}}</code></pre>
        """),
        ("Step 2: The pay table as data", """
            <pre><code class="language-javascript">{{js:const PAYTAB|=};}}</code></pre>
            <p>For each number of picks, a list of how many hits pay what, for a bet of 1. <code>PAYTABLE[8][6]</code> is what 6 hits pay when you picked 8 numbers: 100.</p>
            <p>How were these numbers chosen? For every number of picks, we can work out how likely each number of hits is, and from that how much the table pays back on average. Real keno pays back only 70 to 85 percent. This table pays back about 90 percent for 2 to 10 picks, so the game is more fun but still loses in the long run. One pick pays 3 for a hit, which gives back 75 percent: a hit comes 1 time in 4.</p>
        """),
        ("Step 3: Picking numbers", """
            <pre><code class="language-javascript">{{fn:togglePick}}</code></pre>
            <p><code>picks.includes(n)</code> tells if a number is picked. To take a number away, <code>filter</code> makes a new list with every pick except that one.</p>
        """),
        ("Step 4: Twenty different numbers", """
            <p>The game must draw 20 different numbers. Picking random numbers one at a time could give the same number twice. Instead, we shuffle all 80 numbers, like a deck of cards, and take the first 20:</p>
            <pre><code class="language-javascript">{{fn:randomNumbers}}</code></pre>
            <p><code>slice(0, count)</code> gives the first <code>count</code> items of a list. Quick pick uses the same function to pick 10 numbers for you.</p>
        """),
        ("Step 5: Drawing one at a time", """
            <p>All 20 numbers are drawn at once, but shown one at a time, so you can follow them:</p>
            <pre><code class="language-javascript">// Draw the numbers one at a time, so you can follow them.
            {{js:const result|}, DRAW_TIME);}}</code></pre>
            <p>Every 120 milliseconds, the next number moves from <code>result</code> to <code>drawn</code>, and the board is drawn again. When all 20 are out, <code>clearInterval</code> stops the timer.</p>
        """),
        ("Step 6: Hits and pay", """
            <pre><code class="language-javascript">{{fn:hits}}

            {{fn:pays}}

            {{fn:finish}}</code></pre>
            <p>A hit is a pick that is in <code>drawn</code>, so <code>filter</code> and <code>length</code> count them.</p>
        """),
        ("Step 7: The pay table on the page", """
            <p>The pay table under the board changes with the number of picks, most hits first. The row that just paid lights up:</p>
            <pre><code class="language-javascript">{{fn:showPaytable}}</code></pre>
            <p><code>Object.keys</code> gives the keys of an object as text, so <code>map(Number)</code> turns them into numbers before sorting them.</p>
        """),
    ],
    "test": [
        "Pick 11 numbers. The 11th should not be picked.",
        "Press Quick pick, then Play. 20 different numbers should be drawn, one at a time.",
        "Count your hits on the board, and check the status text and the pay table.",
        "Check that a draw never has the same number twice: in the console, draw 10,000 times with <code>randomNumbers(20)</code> and check that <code>new Set(result).size</code> is always 20.",
        "Reload the page. Your picks and coins should still be there.",
    ],
    "try": [
        "Show how likely each row of the pay table is, as a percentage. It takes a little maths: look up the hypergeometric distribution.",
        "Add a \"Play 10\" button that plays ten games in a row with the same numbers.",
        "Draw the numbers as balls rolling out of a machine, on a canvas.",
    ],
    "app": "Keno needs no keyboard, so it works well on a phone.",
}
