"""The tutorial for mines. Build it with: python3 _scripts/make-tutorial.py mines"""

SPEC = {
    "slug": "mines", "number": "15", "title": "Mines",
    "keywords": ["javascript", "game", "mines", "minesweeper", "probability", "fair odds", "house edge",
                 "random without repeats", "Fisher-Yates", "includes", "buttons", "keyframes", "localStorage"],
    "intro": [
        "Mines is a casino version of <a href=\"/tutorials/web/minesweeper/\">Minesweeper</a>. There are bombs below some of 25 tiles. Turn over one tile at a time. Each gem makes your win larger, and a bomb loses your bet. You can cash out at all times. For this reason, the important decision is when to stop.",
        "The code is short. The important part is the mathematics. What is the correct value of a gem, so that the game is fair, but for the small part that the casino keeps? The answer comes from chances that you multiply. The tutorial does a test of 100,000 rounds.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>mines.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the 25 tiles. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The other CSS is the casino style from the other casino games. A tile is a button that looks raised. It has a gradient with light from the top left, and a light line on its top edge. A dark shadow below it looks like the side of a block:</p>
            <pre><code class="language-css">{{css:.tile}}</code></pre>
            <p>A tile that you turned is down, with the shadow on the inner side, and it turns over:</p>
            <pre><code class="language-css">{{css:.tile.open}}</code></pre>
        """),
        ("Step 2: Hide the bombs first", """
            <p>The code hides the bombs when the round starts, before you turn a tile. After this, the game never moves them, so it cannot cheat. To select different tiles, the code shuffles all 25 and takes the first tiles, as <a href="/tutorials/web/keno/">Keno</a> draws its numbers:</p>
            <pre><code class="language-javascript">{{fn:randomTiles}}

{{fn:start}}</code></pre>
        """),
        ("Step 3: What a gem is worth", """
            <p>With 3 bombs, the first tile is a gem 22 times in 25. If that tile was a gem, the second tile is a gem 21 times in the other 24. The chance of the two gems is the product of the two chances, 22/25 × 21/24 = 0.77. A fair game pays one divided by the chance, 1 / 0.77 = 1.3 times the bet for 2 gems:</p>
            <pre><code class="language-javascript">{{fn:multiplier}}</code></pre>
            <p><code>HOUSE</code> is 0.97, so the casino keeps 3 percent. The value of the first gem changes very much with the number of bombs:</p>
            <table class="table table-sm w-auto">
              <tr><th>Bombs</th><th>First gem</th><th>Five gems</th></tr>
              <tr><td>1</td><td>1.01x</td><td>1.21x</td></tr>
              <tr><td>3</td><td>1.10x</td><td>1.96x</td></tr>
              <tr><td>5</td><td>1.21x</td><td>3.32x</td></tr>
              <tr><td>10</td><td>1.62x</td><td>17.2x</td></tr>
              <tr><td>20</td><td>4.85x</td><td>51,500x</td></tr>
            </table>
            <p>With 20 bombs, the chance to find all five gems is 1 in 53,130, so it pays very much. When you cash out, you receive the bet times the multiplier, rounded down:</p>
            <pre><code class="language-javascript">{{fn:cashValue}}</code></pre>
        """),
        ("Step 4: Turn a tile", """
            <p>This function turns a tile:</p>
            <pre><code class="language-javascript">{{fn:openTile}}</code></pre>
            <p>A bomb ends the round. A gem goes in the list <code>opened</code>, and the win increases. When you find all the gems, there is nothing more to win. Then the game cashes out for you.</p>
        """),
        ("Step 5: Cash out", """
            <p>This function cashes out:</p>
            <pre><code class="language-javascript">{{fn:cashOut}}</code></pre>
        """),
        ("Step 6: Show the tiles", """
            <p>This function shows the tiles:</p>
            <pre><code class="language-javascript">{{fn:showGrid}}</code></pre>
            <p>During a round, only the tiles that you turned show their content. When the round ends, the other tiles also show, but pale. For this reason, you can see the positions of the bombs. The bomb that you hit flashes red.</p>
        """),
        ("Step 7: One button, two tasks", """
            <p>The large button is Start between rounds, and Cash out during a round, with the win on it. It becomes green, so that you see the change:</p>
            <pre><code class="language-javascript">{{fn:showNumbers}}</code></pre>
            <pre><code class="language-javascript">{{js:playButton.addEventListener|});}}</code></pre>
            <p>You cannot cash out before the first gem. There is nothing to win then, and you can only lose the 3 percent of the casino.</p>
        """),
    ],
    "test": [
        "Start a round, turn some tiles, and cash out. Make sure that the coins increase by the number on the button.",
        "Hit a bomb. Make sure that all the tiles show, and that the bomb that you hit flashes.",
        "Test <code>multiplier</code> in the console. <code>multiplier(1, 1)</code> must be 1.01, and <code>multiplier(1, 20)</code> must be 4.85, as in the rules.",
        "Play many rounds without the page. In the console, start 100,000 rounds with a plan, for example \"3 bombs, cash out after 3 gems\". Add the payments. They must be near 97% of your bets, for all plans. This game gave 96.8%. Also make sure that <code>bombs</code> never changes during a round.",
        "Find all the gems with 20 bombs. In the console, set <code>bombs</code> to the tiles that you do not click. Make sure that the game cashes out automatically.",
    ],
    "try": [
        "Add a \"Random tile\" button, for when you cannot decide.",
        "Make it possible to select 1 to 24 bombs with a slider, not a list.",
        "Show a small table of the value of each gem for the selected number of bombs. Use the pay table in Video Poker as an example.",
    ],
    "app": "Mines does not use a keyboard, so it works well on a phone.",
}
