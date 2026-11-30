"""The tutorial for sic-bo. Build it with: python3 _scripts/make-tutorial.py sic-bo"""

SPEC = {
    "slug": "sic-bo", "number": "09", "title": "Sic Bo",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "dice", "sic bo", "CSS grid", "grid-row", "grid-column", "setInterval", "clearInterval", "functions as data", "closures", "filter", "keyframes", "localStorage"],
    "intro": [
        "Sic Bo is an old Chinese dice game. Three dice are shaken under a glass dome, and you bet on what they will show: <strong>Small</strong> or <strong>Big</strong>, an exact <strong>total</strong>, <strong>three of the same</strong>, or a <strong>number</strong> that pays once for every die that shows it.",
        "The dice are made with HTML and CSS, a 3 x 3 grid of pips. The table has 23 different bets, and the new idea is to give every bet its own small function that says what it pays.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>sic-bo.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The glass dome is an oval with two round gradients: a shine at the top left, and an edge that is lighter than the middle, like glass seen from the side:</p>
            <pre><code class="language-css">{{css:.shaker}}</code></pre>
        """),
        ("Step 2: A die made of a grid", """
            <p>A die is a 3 x 3 grid. Each face puts its pips in some of the nine places:</p>
            <pre><code class="language-javascript">{{js:const PIPS =|=};}}</code></pre>
            <pre><code class="language-css">{{css:.die}}</code></pre>
            <p>For every place, a pip is put in its row and column of the grid. Place 6 is row 2 (6 / 3, rounded up) and column 3:</p>
            <pre><code class="language-javascript">{{fn:showDie}}</code></pre>
            <p>On a real Sic Bo table the 1 and the 4 are red, so those dice get the class <code>red</code>.</p>
        """),
        ("Step 3: Shaking the dome", """
            <p>While the dome is shaken, it gets the class <code>rolling</code>. The dome jiggles from side to side, and the dice jump and turn:</p>
            <pre><code class="language-css">{{css:.shaker.rolling .die}}</code></pre>
            <p>At the same time, the dice show a new random face every 80 milliseconds, and after <code>ROLL_TIME</code> they stop on the result:</p>
            <pre><code class="language-javascript">// Shake the dome: the dice show new faces every 80 ms, then stop.
            {{js:shaker.class|}, ROLL_TIME);}}</code></pre>
            <p><code>setInterval</code> runs a function again and again, until <code>clearInterval</code> stops it.</p>
        """),
        ("Step 4: Bets that know when they win", """
            <p>Every bet on the table is an object with a label and a function, <code>wins</code>. It gets the three dice, and returns how many times the bet it pays, or 0 if it loses:</p>
            <pre><code class="language-javascript">{{fn:addBet}}

            {{fn:buildBets}}</code></pre>
            <p>The functions for the totals are made in a loop. Each one remembers its own <code>total</code>: because of <code>let</code>, every turn of the loop has a new <code>total</code>, and the function made in that turn keeps it. A function that keeps variables from where it was made is called a <strong>closure</strong>.</p>
            <p>Now the rest of the game never needs to know the rules of a bet. To pay out, it just asks the bet: <code>choice.wins(dice)</code>.</p>
        """),
        ("Step 5: The table", """
            <p>The table has rows of 3 boxes (Small, Any triple, Big), 7 boxes (the totals) and 6 boxes (the numbers). 42 can be divided by 3, 6 and 7, so the grid has 42 narrow columns, and each box spans as many as it needs:</p>
            <pre><code class="language-css">{{css:.board}}

            {{css:.board .wide}}

            {{css:.board .number-bet}}</code></pre>
            <p>A total box spans 6 columns, so 7 of them fill a row.</p>
        """),
        ("Step 6: Paying out", """
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
            <p>After a roll, every box that this roll wins lights up, not just yours. That shows what a roll means: with 3 + 3 + 5, Big, 11, 3 and 5 all win.</p>
        """),
    ],
    "test": [
        "Bet on Small and roll until you get a triple. Small should lose, even if the total is small.",
        "Bet on a number, and check that it pays once for every die that shows it.",
        "Check the bets with every possible roll: there are 6 x 6 x 6 = 216. In the console, loop over all of them and add up what each bet pays back. Small and Big should give back 97.2%, Any triple 86.1%, and a number 92.1%. Those are the real Sic Bo odds, and this game gives exactly that.",
        "Lose all your coins, and reload the page.",
    ],
    "try": [
        "Add Odd and Even, which pay 1 to 1 and lose on a triple, like Small and Big.",
        "Add a bet on a specific triple, like three 5s, which pays 180 times the bet.",
        "Let the player put chips on several boxes at once.",
    ],
    "app": "Sic Bo needs no keyboard, so it works well on a phone.",
}
