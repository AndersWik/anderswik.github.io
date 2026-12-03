"""The tutorial for keno. Build it with: python3 _scripts/make-tutorial.py keno"""

SPEC = {
    "slug": "keno", "number": "11", "title": "Keno",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "keno", "lottery", "random numbers without repeats", "Fisher-Yates", "slice", "includes", "filter", "setInterval", "tables", "odds", "localStorage"],
    "intro": [
        "Keno is a lottery game. You select 1 to 10 of the numbers 1 to 80, and the game draws 20 of them. Each number that you selected and that the game draws is a hit. Your win comes from the number of numbers that you selected, and the number of hits.",
        "The game has simple parts. These are a board of 80 buttons, a list of selected numbers, and a pay table as data. The new subjects are random numbers that never repeat, and numbers that show one at a time.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>keno.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The board is a grid of 10 columns. <code>aspect-ratio: 1</code> makes each button square, for all widths of the screen:</p>
            <pre><code class="language-css">{{css:.board}}

            {{css:.board button}}</code></pre>
            <p>A number that you selected is gold, and a number that the game drew is a white ball. A hit, which you selected and the game drew, is a red ball with a gold ring:</p>
            <pre><code class="language-css">{{css:.board button.drawn.picked}}</code></pre>
        """),
        ("Step 2: The pay table as data", """
            <pre><code class="language-javascript">{{js:const PAYTAB|=};}}</code></pre>
            <p>For each number of selected numbers, there is a list of the payments for the numbers of hits, for a bet of 1. <code>PAYTABLE[8][6]</code> is the payment for 6 hits when you selected 8 numbers, which is 100.</p>
            <p>How did these numbers come? For each number of selected numbers, you can calculate the probability of each number of hits. From that, you can calculate the average payment of the table. Real keno pays back only 70 to 85 percent.</p>
            <p>This table pays back approximately 90 percent for 2 to 10 selected numbers. For this reason, the game is more fun, but you lose over a long time. One selected number pays 3 for a hit, which gives back 75 percent. A hit comes 1 time in 4.</p>
        """),
        ("Step 3: Select numbers", """
            <p>This function selects a number:</p>
            <pre><code class="language-javascript">{{fn:togglePick}}</code></pre>
            <p><code>picks.includes(n)</code> shows if you selected a number. To remove a number, <code>filter</code> makes a new list with all the selected numbers but that one.</p>
        """),
        ("Step 4: Twenty different numbers", """
            <p>The game must draw 20 different numbers. If the code selects random numbers one at a time, it can select the same number two times. For this reason, the code shuffles all 80 numbers, as a deck of cards, and takes the first 20:</p>
            <pre><code class="language-javascript">{{fn:randomNumbers}}</code></pre>
            <p><code>slice(0, count)</code> gives the first <code>count</code> items of a list. The "Quick pick" button uses the same function to select 10 numbers for you.</p>
        """),
        ("Step 5: One number at a time", """
            <p>The code draws all 20 numbers immediately, but shows them one at a time. For this reason, you can follow them:</p>
            <pre><code class="language-javascript">// Draw the numbers one at a time, so you can follow them.
            {{js:const result|}, DRAW_TIME);}}</code></pre>
            <p>Each 120 milliseconds, the next number moves from <code>result</code> to <code>drawn</code>, and the code draws the board again. When all 20 numbers show, <code>clearInterval</code> stops the timer.</p>
        """),
        ("Step 6: Hits and payment", """
            <p>This code counts the hits and pays:</p>
            <pre><code class="language-javascript">{{fn:hits}}

            {{fn:pays}}

            {{fn:finish}}</code></pre>
            <p>A hit is a selected number that is in <code>drawn</code>. For this reason, <code>filter</code> and <code>length</code> count the hits.</p>
        """),
        ("Step 7: The pay table on the page", """
            <p>The pay table below the board changes with the number of selected numbers, with the most hits first. The row that paid lights:</p>
            <pre><code class="language-javascript">{{fn:showPaytable}}</code></pre>
            <p><code>Object.keys</code> gives the keys of an object as text. For this reason, <code>map(Number)</code> changes them into numbers before the sort.</p>
        """),
    ],
    "test": [
        "Select 11 numbers. Make sure that the game does not accept the 11th number.",
        "Push \"Quick pick\", and then Play. Make sure that the game draws 20 different numbers, one at a time.",
        "Count your hits on the board. Compare them with the status text and the pay table.",
        "Make sure that a draw never has the same number two times. In the console, draw 10,000 times with <code>randomNumbers(20)</code>. Make sure that <code>new Set(result).size</code> is always 20.",
        "Load the page again. Make sure that your numbers and coins are there.",
    ],
    "try": [
        "Show the probability of each row of the pay table, as a percentage. This is a little mathematics. Find information about the hypergeometric distribution.",
        "Add a \"Play 10\" button that plays ten games, one after the other, with the same numbers.",
        "On a canvas, draw the numbers as balls that roll out of a machine.",
    ],
    "app": "Keno does not use a keyboard, so it works well on a phone.",
}
