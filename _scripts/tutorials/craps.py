"""The tutorial for craps. Build it with: python3 _scripts/make-tutorial.py craps"""

SPEC = {
    "slug": "craps", "number": "10", "title": "Craps",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "dice", "craps", "point", "several bets", "objects", "includes", "restart a CSS animation", "offsetWidth", "keyframes", "localStorage"],
    "intro": [
        "Craps is the casino game with two dice. The main bet is the <strong>Pass line</strong>. On the first roll, 7 or 11 wins, and 2, 3 or 12 loses. All other totals become the <strong>point</strong>.",
        "Then you roll until the point comes again, and you win, or until a 7 comes, and you lose. <strong>Don't pass</strong> is the opposite. The <strong>Field</strong> is a bet on only the next roll.",
        "The dice are the same as in <a href=\"/tutorials/web/sic-bo/\">Sic Bo</a>. The new parts are a round of many rolls, and many bets on the table at the same time.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>craps.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>A throw is two animations at the same time. The pair of dice flies in from the right and becomes slower, and each die turns while it moves:</p>
            <pre><code class="language-css">{{css:.dice.rolling}}

            {{css:.dice.rolling .die}}</code></pre>
            <p>The second die is a little faster, so the two dice do not turn exactly together.</p>
        """),
        ("Step 2: Many bets at the same time", """
            <p>In Roulette and Sic Bo, there is one bet at a time. In Craps, you can have a chip on the Pass line and on the Field at the same time. For this reason, the bets are an object, with the coins on each box:</p>
            <pre><code class="language-javascript">{{js:let bets = {|=let point = null;             // the point, or null before the first roll}}</code></pre>
            <p><code>coins</code> are the coins in your hand. Coins on the table are not in <code>coins</code>, so you cannot use them two times. <code>point</code> is <code>null</code> before the first roll of a round, the "come-out roll".</p>
        """),
        ("Step 3: Chips on, chips off", """
            <p>To put a chip on a box, click the box. To take the chip back, click the box again:</p>
            <pre><code class="language-javascript">{{fn:clickArea}}</code></pre>
            <p>When there is a point, the game locks Pass line and Don't pass bets. You cannot add them or take them back until the point has a result. If not, you can wait and bet only when the odds are good for you.</p>
        """),
        ("Step 4: Throw the dice", """
            <p>This function throws the dice:</p>
            <pre><code class="language-javascript">{{fn:roll}}</code></pre>
            <p>A CSS animation plays only when the code adds the class. To play it again, the code removes the class and adds it again. But the browser sees no change between the two steps. For this reason, between them, the code reads <code>offsetWidth</code>. To give the answer, the browser must calculate the page, and then it sees that the class was not there. <code>void</code> shows that the code does not use the answer.</p>
        """),
        ("Step 5: The rules", """
            <p>All the rules are in one function, which runs when the dice land. The Field has a result on each roll. The other bets have different rules before and after the point:</p>
            <pre><code class="language-javascript">{{fn:settle}}</code></pre>
            <p>The game pays a bet that wins, and the bet stays on the table, as in a real casino. The game removes a bet that loses:</p>
            <pre><code class="language-javascript">{{fn:win}}

            {{fn:lose}}</code></pre>
        """),
        ("Step 6: The puck", """
            <p>On a real table, a puck shows the point. It is white with ON, on the point number. When there is no point, it is black with OFF:</p>
            <pre><code class="language-javascript">{{fn:showPoints}}</code></pre>
        """),
        ("Step 7: Save the round", """
            <p>The code saves the bets on the table and the point with the coins. Without them, if you load the page again in the middle of a round, you lose the coins on the table:</p>
            <pre><code class="language-javascript">{{fn:save}}</code></pre>
        """),
    ],
    "test": [
        "Bet on the Pass line, and roll until there is a point. Make sure that the ON puck moves to it. Click the Pass line chip. Make sure that you cannot move it.",
        "Roll until the point or a 7 comes. Make sure that the puck goes back to OFF.",
        "Bet on the Field and roll. Make sure that it has a result after one roll.",
        "While there is a point, load the page again. Make sure that the point and the chips are there.",
        "Test the rules with many rolls. In the console, play 400,000 rolls with only a Pass line bet, and count the payments. They must be approximately 98.6% of your bets, the real odds of craps. Don't pass must also be approximately 98.6%, and the Field 94.4%. This game gave 98.4%, 98.8% and 94.5%.",
    ],
    "try": [
        "Add odds bets. When there is a point, you can bet more on it, and that bet pays the true odds. These are 2 to 1 on 4 and 10, and 3 to 2 on 5 and 9. On 6 and 8, they are 6 to 5.",
        "Add place bets on the point numbers, for example a bet that 6 comes before 7.",
        "Add Come and Don't come, which work as Pass and Don't pass, but start on any roll.",
    ],
    "app": "Craps does not use a keyboard, so it works well on a phone.",
}
