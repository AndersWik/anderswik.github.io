"""The tutorial for craps. Build it with: python3 _scripts/make-tutorial.py craps"""

SPEC = {
    "slug": "craps", "number": "10", "title": "Craps",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "dice", "craps", "point", "several bets", "objects", "includes", "restart a CSS animation", "offsetWidth", "keyframes", "localStorage"],
    "intro": [
        "Craps is the casino game with two dice. The main bet is the <strong>Pass line</strong>: on the first roll, 7 or 11 wins and 2, 3 or 12 loses. Any other total becomes the <strong>point</strong>, and then you roll until the point comes again, and win, or a 7 comes first, and lose. <strong>Don't pass</strong> is the other way round, and the <strong>Field</strong> is a bet on just the next roll.",
        "The dice are made like the ones in <a href=\"/tutorials/web/sic-bo/\">Sic Bo</a>. The new parts are a round that goes on over several rolls, and several bets on the table at once.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>craps.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>A throw is two animations at once: the pair of dice flies in from the right and slows down, and each die turns as it goes:</p>
            <pre><code class="language-css">{{css:.dice.rolling}}

            {{css:.dice.rolling .die}}</code></pre>
            <p>The second die is a little faster, so the two don't turn exactly together.</p>
        """),
        ("Step 2: Several bets at once", """
            <p>In Roulette and Sic Bo there is one bet at a time. In Craps, you can have a chip on the Pass line and on the Field at the same time. So the bets are an object, with the coins on each box:</p>
            <pre><code class="language-javascript">{{js:let bets = {|=let point = null;             // the point, or null before the first roll}}</code></pre>
            <p><code>coins</code> are the coins in your hand. Coins on the table are not in <code>coins</code> any more, so they can't be spent twice. <code>point</code> is <code>null</code> before the first roll of a round, the "come-out roll".</p>
        """),
        ("Step 3: Chips on, chips off", """
            <p>Click a box to put a chip on it, and click it again to take the chip back:</p>
            <pre><code class="language-javascript">{{fn:clickArea}}</code></pre>
            <p>Once there is a point, Pass line and Don't pass bets are locked: you can't put them on or take them back until the point is decided. Otherwise you could wait and only bet when the odds are on your side.</p>
        """),
        ("Step 4: Throwing the dice", """
            <pre><code class="language-javascript">{{fn:roll}}</code></pre>
            <p>A CSS animation only plays when the class is added. To play it again, we take the class off and put it back. But the browser would see no change between the two, so in between we read <code>offsetWidth</code>: to answer, the browser has to work out the page, and then it notices the class was gone. <code>void</code> just says we don't need the answer.</p>
        """),
        ("Step 5: The rules", """
            <p>All the rules are in one function, called when the dice land. The Field is decided on every roll. Then it depends on whether there is a point:</p>
            <pre><code class="language-javascript">{{fn:settle}}</code></pre>
            <p>A bet that wins is paid, and stays on the table, as in a real casino. A bet that loses is taken away:</p>
            <pre><code class="language-javascript">{{fn:win}}

            {{fn:lose}}</code></pre>
        """),
        ("Step 6: The puck", """
            <p>On a real table, a puck shows the point: white with ON, on the point number, or black with OFF when there is no point:</p>
            <pre><code class="language-javascript">{{fn:showPoints}}</code></pre>
        """),
        ("Step 7: Saving the round", """
            <p>The bets on the table and the point are saved with the coins. Without them, reloading the page in the middle of a round would lose the coins on the table:</p>
            <pre><code class="language-javascript">{{fn:save}}</code></pre>
        """),
    ],
    "test": [
        "Bet on the Pass line, and roll until a point is set. The ON puck should move to it. Try to take the Pass line chip back: it should be locked.",
        "Keep rolling until the point or a 7 comes. The puck should go back to OFF.",
        "Bet on the Field and roll. It should be decided after one roll.",
        "Reload the page while there is a point. The point and the chips should still be there.",
        "Check the rules with many rolls: in the console, play 400,000 rolls with only a Pass line bet, and count what comes back. It should be about 98.6% of what you bet, the real odds of craps. Don't pass should be about 98.6% too, and the Field 94.4%. This game gave 98.4%, 98.8% and 94.5%.",
    ],
    "try": [
        "Add odds bets: once there is a point, you can bet more on it, and that bet pays the true odds, 2 to 1 on 4 and 10, 3 to 2 on 5 and 9, and 6 to 5 on 6 and 8.",
        "Add place bets on the point numbers: a bet that 6 comes before 7, for example.",
        "Add Come and Don't come, which work like Pass and Don't pass, but start on any roll.",
    ],
    "app": "Craps needs no keyboard, so it works well on a phone.",
}
