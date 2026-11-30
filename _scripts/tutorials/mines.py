"""The tutorial for mines. Build it with: python3 _scripts/make-tutorial.py mines"""

SPEC = {
    "slug": "mines", "number": "15", "title": "Mines",
    "keywords": ["javascript", "game", "mines", "minesweeper", "probability", "fair odds", "house edge",
                 "random without repeats", "Fisher-Yates", "includes", "buttons", "keyframes", "localStorage"],
    "intro": [
        "Mines is a gambling twist on <a href=\"/tutorials/web/minesweeper/\">Minesweeper</a>. Bombs are hidden among 25 tiles. Turn tiles over one at a time: every gem makes your win bigger, and a bomb loses your bet. You can cash out whenever you like, so the game is all about knowing when to stop.",
        "The code is short. The interesting part is the maths: how much should a gem be worth, so the game is fair, apart from the small part the casino keeps? The answer comes from multiplying chances, and the tutorial checks it by playing 100,000 rounds.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>mines.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The 25 tiles are made by JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The rest of the CSS is the casino style from the other casino games. A tile is a button that looks raised: a gradient lit from the top left, a light line on its top edge, and a dark shadow under it, like the side of a block:</p>
            <pre><code class="language-css">{{css:.tile}}</code></pre>
            <p>A turned tile is pressed down, with the shadow on the inside, and flips over:</p>
            <pre><code class="language-css">{{css:.tile.open}}</code></pre>
        """),
        ("Step 2: Hide the bombs first", """
            <p>The bombs are hidden when the round starts, before you turn any tile. The game never moves them afterwards, so it can't cheat. To pick different tiles, shuffle all 25 and take the first ones, as the numbers are drawn in <a href="/tutorials/web/keno/">Keno</a>:</p>
            <pre><code class="language-javascript">{{fn:randomTiles}}

{{fn:start}}</code></pre>
        """),
        ("Step 3: What a gem is worth", """
            <p>With 3 bombs, the first tile is a gem 22 times out of 25. If that one was a gem, the second tile is a gem 21 times out of the 24 that are left. The chance of both is the two chances multiplied: 22/25 × 21/24 = 0.77. A fair game pays the chance turned around: 1 / 0.77 = 1.3 times the bet for 2 gems.</p>
            <pre><code class="language-javascript">{{fn:multiplier}}</code></pre>
            <p><code>HOUSE</code> is 0.97, so the casino keeps 3 percent. What the first gem is worth depends a lot on the number of bombs:</p>
            <table class="table table-sm w-auto">
              <tr><th>Bombs</th><th>First gem</th><th>Five gems</th></tr>
              <tr><td>1</td><td>1.01x</td><td>1.21x</td></tr>
              <tr><td>3</td><td>1.10x</td><td>1.96x</td></tr>
              <tr><td>5</td><td>1.21x</td><td>3.32x</td></tr>
              <tr><td>10</td><td>1.62x</td><td>17.2x</td></tr>
              <tr><td>20</td><td>4.85x</td><td>51,500x</td></tr>
            </table>
            <p>With 20 bombs, finding all five gems is a 1 in 53,130 chance, so it pays a fortune. What you get when you cash out is the bet times the multiplier, rounded down:</p>
            <pre><code class="language-javascript">{{fn:cashValue}}</code></pre>
        """),
        ("Step 4: Turning a tile", """
            <pre><code class="language-javascript">{{fn:openTile}}</code></pre>
            <p>A bomb ends the round. A gem goes in the list <code>opened</code>, and the win grows. If every gem has been found, there is nothing left to win, so the game cashes out for you.</p>
        """),
        ("Step 5: Cashing out", """
            <pre><code class="language-javascript">{{fn:cashOut}}</code></pre>
        """),
        ("Step 6: Showing the tiles", """
            <pre><code class="language-javascript">{{fn:showGrid}}</code></pre>
            <p>During a round, only the tiles you turned show what they are. When the round is over, the rest are shown too, faded, so you can see where the bombs were. The bomb you hit flashes red.</p>
        """),
        ("Step 7: One button, two jobs", """
            <p>The big button is Start between rounds, and Cash out during a round, with the win on it. It turns green, so you notice it has changed:</p>
            <pre><code class="language-javascript">{{fn:showNumbers}}</code></pre>
            <pre><code class="language-javascript">{{js:playButton.addEventListener|});}}</code></pre>
            <p>You can't cash out before the first gem: there would be nothing to win, only the casino's 3 percent to lose.</p>
        """),
    ],
    "test": [
        "Start a round, turn a few tiles and cash out. The coins should go up by the number on the button.",
        "Hit a bomb. All the tiles should be shown, and the bomb you hit should flash.",
        "Check <code>multiplier</code> in the console: <code>multiplier(1, 1)</code> should be 1.01, and <code>multiplier(1, 20)</code> 4.85, as the rules say.",
        "Play many rounds without the page: in the console, start 100,000 rounds with a plan, like \"3 bombs, cash out after 3 gems\", and add up what comes back. It should be close to 97% of what you bet, whatever the plan. This game gave 96.8%. Check at the same time that <code>bombs</code> never changes during a round.",
        "Find every gem with 20 bombs (in the console, set <code>bombs</code> to the tiles you won't click). The game should cash out by itself.",
    ],
    "try": [
        "Add a \"Random tile\" button for when you can't decide.",
        "Let the player pick 1 to 24 bombs with a slider instead of a list.",
        "Show a small table of what each gem is worth, for the number of bombs chosen, like the pay table in Video Poker.",
    ],
    "app": "Mines needs no keyboard, so it works well on a phone.",
}
