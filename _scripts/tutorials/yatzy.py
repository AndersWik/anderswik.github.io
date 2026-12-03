"""The tutorial for yatzy. Build it with: python3 _scripts/make-tutorial.py yatzy"""

SPEC = {
    "slug": "yatzy", "number": "16", "title": "Yatzy",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "dice", "yatzy", "score sheet", "functions in objects", "counting", "reduce", "find", "every", "tables", "computer player", "setTimeout", "localStorage"],
    "intro": [
        "Yatzy is the Scandinavian dice game. On your turn, you roll five dice up to three times. Between the rolls, you keep the dice that you like. Then you put the dice in one of the 15 boxes on the score sheet. You can use each box only one time. After 15 rounds, the highest total wins.",
        "The game is mostly its score sheet. It has 15 boxes, each with its own rule for the score of the dice. Each box has a small function, as the bets had in <a href=\"/tutorials/web/sic-bo/\">Sic Bo</a>. The code makes all the sheet from that list.",
        "The dice are the same as in Sic Bo and <a href=\"/tutorials/web/snakes-and-ladders/\">Snakes and Ladders</a>. You can play alone, against the computer, or with friends.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>yatzy.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the dice and the score sheet. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>Each die is a button. For this reason, you can keep it with a click, a touch or the keyboard. A die that you keep has a gold edge, and moves up a little. An empty box on the score sheet shows its possible score in gray:</p>
            <pre><code class="language-css">{{css:.die-button.kept .die}}

            {{css:.sheet .pick}}</code></pre>
        """),
        ("Step 2: Counting the dice", """
            <p>Almost each box asks "how many of each number?". For this reason, one function counts them:</p>
            <pre><code class="language-javascript">{{fn:countDice}}</code></pre>
            <p><code>counts[6]</code> is the number of sixes. The code never uses place 0, so the place and the number are the same. With that, "the highest number with 3 or more dice" is a short loop, from 6 down:</p>
            <pre><code class="language-javascript">{{fn:highestGroup}}</code></pre>
            <p>One pair, Three of a kind and Four of a kind all use it. Yatzy also uses it, with 5 or more of a number.</p>
        """),
        ("Step 3: The boxes as data", """
            <p>Each box on the score sheet is an object with a name and a function, <code>score</code>. The function gives the score of the dice in that box:</p>
            <pre><code class="language-javascript">{{js:const BOXES |=];}}</code></pre>
            <p>A straight is easy to find if the code sorts the dice. The small straight is "12345" as text. A full house is three of one number and two of a different number. For this reason, the sizes of the groups are 2 and 3.</p>
            <p>The six upper boxes all work in the same way. For this reason, a loop makes their functions. <code>upper</code> is the number that the box counts:</p>
            <pre><code class="language-javascript">{{js:BOXES.forEac|=});}}</code></pre>
            <p>Now the other code of the game does not use the rules of a box. To show the score of a box, or to fill it, the code asks the box, <code>box.score(dice)</code>.</p>
        """),
        ("Step 4: Roll and keep", """
            <p>This function rolls the dice:</p>
            <pre><code class="language-javascript">{{fn:rollDice}}</code></pre>
            <p><code>kept</code> is a list of five values, true or false, one for each die. A click on a die changes its value:</p>
            <pre><code class="language-javascript">{{js:button.addEv|});}}</code></pre>
            <p>You can keep dice only between rolls. You cannot keep them before the first roll of a turn, or after the last roll.</p>
        """),
        ("Step 5: The score sheet", """
            <p>The sheet is a table with a row for each box and a column for each player. A helper, <code>addRow</code>, makes a row, and uses a function for the cell of each player. A box shows its score. If it is empty and it is your turn, it shows a button with the possible score:</p>
            <pre><code class="language-javascript">function addBox(box) {
                addRow(box.name, function (td, player, p) {
                    if (!isFree(player, box.id)) {
                        td.textContent = player.scores[box.id];
                        if (lastBox &amp;&amp; lastBox.player === p &amp;&amp; lastBox.id === box.id) {
                            td.classList.add("just");
                        }
                    } else if (canPick &amp;&amp; p === turn) {
                        // A free box: a button that shows what it would give.
                        const pick = document.createElement("button");
                        pick.type = "button";
                        pick.className = "pick";
                        pick.textContent = box.score(dice);
                        pick.setAttribute("aria-label", box.name + ": " + box.score(dice) + " points");
                        pick.addEventListener("click", function () {
                            scoreIn(box.id);
                            afterScore();
                        });
                        td.appendChild(pick);
                    }
                });
            }</code></pre>
            <p>The rows for Sum, Bonus and Total use the same <code>addRow</code>, with a different function for the cell.</p>
        """),
        ("Step 6: Totals and the bonus", """
            <p>These functions calculate the totals:</p>
            <pre><code class="language-javascript">{{fn:upperSum}}

            {{fn:bonus}}

            {{fn:total}}</code></pre>
            <p>63 is three of each number in the upper boxes, 3 + 6 + 9 + 12 + 15 + 18. With 63 or more, you receive 50 more. <code>player.scores[box.id] || 0</code> counts an empty box as 0.</p>
        """),
        ("Step 7: Fill a box", """
            <p>This function fills a box:</p>
            <pre><code class="language-javascript">{{fn:scoreIn}}</code></pre>
            <p>A player can use each box only one time. For this reason, the game ends when each player has a score in all 15 boxes. <code>Object.keys(player.scores)</code> lists the boxes that a player filled.</p>
        """),
        ("Step 8: The computer", """
            <p>The computer makes three decisions. It selects the dice to keep, the time to stop the rolls, and the box to fill. For the box, it compares its score with the usual score of each box. For this reason, it does not use a good box for a bad score:</p>
            <pre><code class="language-javascript">{{js:const USUAL |}}

            {{fn:boxValue}}</code></pre>
            <p>A box with a score of 0 costs its usual score. For this reason, when the computer must use a box for 0, it uses the least important box, for example Ones. When four numbers in a row are there, the computer keeps them for a straight. If not, it keeps the number that has the most dice:</p>
            <pre><code class="language-javascript">{{fn:computerKeep}}</code></pre>
            <p>It stops the rolls when it has a Yatzy, a straight or a full house, and the box for it is empty:</p>
            <pre><code class="language-javascript">{{fn:computerHappy}}</code></pre>
            <p><code>computerStep</code> does one step at a time, with a pause between the steps. For this reason, you can see the dice that it keeps:</p>
            <pre><code class="language-javascript">{{fn:computerStep}}</code></pre>
        """),
    ],
    "test": [
        "Roll, keep two dice, and roll again. Make sure that the two dice stay the same.",
        "Test the boxes with dice that you select. In the console, use <code>BOXES[7].score([3, 3, 5, 5, 1])</code> for Two pairs (16). Test the difficult hands. Four of a kind is not two pairs. 2 3 4 5 6 is not a small straight. Five of a kind is not a full house. This game had a test with 14 such hands.",
        "Fill all six upper boxes with three of each number. Make sure that the bonus is 50.",
        "Play against the computer. Look at the dice that it keeps between its rolls.",
        "Make the computer play 2,000 games alone, without the pauses. Look at the average. This computer has approximately 190 points, and the bonus in 3 games of 10. Change <code>USUAL</code>, and make it better.",
        "Play alone to the end, and load the page again. Make sure that the page shows your best total.",
    ],
    "try": [
        "Add a \"Hint\" button that shows the box that the computer selects for your dice.",
        "Make the computer smarter. Before the last roll, examine each way to keep the dice, and each possible roll. Keep the dice that give the best box on average.",
        "Add Maxi Yatzy, with six dice, and boxes such as Three pairs and Five of a kind.",
    ],
    "app": "Yatzy does not use a keyboard, so it works well on a phone.",
}
