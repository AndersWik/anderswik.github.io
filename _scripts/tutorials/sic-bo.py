"""The tutorial for sic-bo. Build it with: python3 _scripts/make-tutorial.py sic-bo"""

SPEC = {
    "slug": "sic-bo", "number": "09", "title": "Sic Bo",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "dice", "sic bo", "CSS grid", "grid-row", "grid-column", "setInterval", "clearInterval", "functions as data", "closures", "filter", "keyframes", "localStorage"],
    "intro": [
        "Sic Bo is an old Chinese dice game. The dealer shakes three dice below a glass dome. You bet on the result. You can bet on <strong>Small</strong> or <strong>Big</strong>, an exact <strong>total</strong>, or <strong>three of the same</strong>. You can also bet on a <strong>number</strong>, which pays one time for each die that shows it.",
        "HTML and CSS make the dice, as a 3 x 3 grid of pips. The table has 23 different bets. The new subject is a small function for each bet, which gives its payment.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>sic-bo.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The glass dome is an oval with two round gradients. One is a shine at the top left. The other is an edge that is lighter than the middle, as glass that you see from the side:</p>
            <pre><code class="language-css">{{css:.shaker}}</code></pre>
        """),
        ("Step 2: A die made of a grid", """
            <p>A die is a 3 x 3 grid. Each face puts its pips in some of the nine places. This is the list of places, and the CSS:</p>
            <pre><code class="language-javascript">{{js:const PIPS =|=};}}</code></pre>
            <pre><code class="language-css">{{css:.die}}</code></pre>
            <p>For each place, the code puts a pip in its row and column of the grid. Place 6 is row 2 (6 / 3, rounded up) and column 3. This function shows a die:</p>
            <pre><code class="language-javascript">{{fn:showDie}}</code></pre>
            <p>On a real Sic Bo table, the 1 and the 4 are red. For this reason, those dice have the class <code>red</code>.</p>
        """),
        ("Step 3: Shake the dome", """
            <p>While the dealer shakes the dome, it has the class <code>rolling</code>. The dome moves fast from side to side, and the dice jump and turn:</p>
            <pre><code class="language-css">{{css:.shaker.rolling .die}}</code></pre>
            <p>At the same time, the dice show a new random face each 80 milliseconds. After <code>ROLL_TIME</code>, they stop on the result:</p>
            <pre><code class="language-javascript">// Shake the dome: the dice show new faces every 80 ms, then stop.
            {{js:shaker.class|}, ROLL_TIME);}}</code></pre>
            <p><code>setInterval</code> runs a function again and again, until <code>clearInterval</code> stops it.</p>
        """),
        ("Step 4: Bets that find their own wins", """
            <p>Each bet on the table is an object with a label and a function, <code>wins</code>. The function receives the three dice. It gives the payment as a number of times the bet, or 0 if the bet loses:</p>
            <pre><code class="language-javascript">{{fn:addBet}}

            {{fn:buildBets}}</code></pre>
            <p>A loop makes the functions for the totals. Each function keeps its own <code>total</code>. Because of <code>let</code>, each turn of the loop has a new <code>total</code>, and the function from that turn keeps it. A function that keeps variables from the location where the code made it is a <strong>closure</strong>.</p>
            <p>Now the other parts of the game do not use the rules of a bet. To pay, the game only asks the bet, <code>choice.wins(dice)</code>.</p>
        """),
        ("Step 5: The table", """
            <p>The table has rows of 3 boxes (Small, Any triple, Big), 7 boxes (the totals) and 6 boxes (the numbers). You can divide 42 by 3, 6 and 7. For this reason, the grid has 42 narrow columns, and each box spans the necessary number of columns:</p>
            <pre><code class="language-css">{{css:.board}}

            {{css:.board .wide}}

            {{css:.board .number-bet}}</code></pre>
            <p>A total box spans 6 columns, so 7 of them fill a row.</p>
        """),
        ("Step 6: Pay", """
            <p>This function pays the bet:</p>
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
            <p>After a roll, each box that wins lights, not only your box. This shows the result of a roll. With 3 + 3 + 5, Big, 11, 3 and 5 all win.</p>
        """),
    ],
    "test": [
        "Bet on Small, and roll until there is a triple. Make sure that Small loses, also if the total is small.",
        "Bet on a number. Make sure that it pays one time for each die that shows it.",
        "Test the bets with all possible rolls. There are 6 x 6 x 6 = 216 rolls. In the console, go through all of them, and add the payments of each bet. Small and Big must give back 97.2%, Any triple 86.1%, and a number 92.1%. These are the real Sic Bo odds, and this game gives these values.",
        "Lose all your coins, and load the page again.",
    ],
    "try": [
        "Add Odd and Even, which pay 1 to 1, and lose on a triple, as Small and Big do.",
        "Add a bet on a specified triple, for example three 5s, which pays 180 times the bet.",
        "Make it possible to put chips on many boxes at the same time.",
    ],
    "app": "Sic Bo does not use a keyboard, so it works well on a phone.",
}
