"""The tutorial for yatzy. Build it with: python3 _scripts/make-tutorial.py yatzy"""

SPEC = {
    "slug": "yatzy", "number": "16", "title": "Yatzy",
    "chapter": "07", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "dice", "yatzy", "score sheet", "functions in objects", "counting", "reduce", "find", "every", "tables", "computer player", "setTimeout", "localStorage"],
    "intro": [
        "Yatzy is the Scandinavian dice game. On your turn you roll five dice up to three times, keeping the ones you like between rolls. Then you put the dice in one of the 15 boxes on the score sheet, and every box can only be used once. After 15 rounds, the highest total wins.",
        "The game is mostly its score sheet: 15 boxes, each with its own rule for what the dice give. Every box gets a small function, as the bets did in <a href=\"/tutorials/web/sic-bo/\">Sic Bo</a>, and the whole sheet is built from that list. The dice are the ones from Sic Bo and <a href=\"/tutorials/web/snakes-and-ladders/\">Snakes and Ladders</a>, and you can play alone, against the computer, or with friends.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>yatzy.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The dice and the score sheet are made by JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>Each die is a button, so it can be kept with a click, a tap or the keyboard. A kept die gets a gold edge and lifts a little, and a free box on the score sheet shows in grey what it would give:</p>
            <pre><code class="language-css">{{css:.die-button.kept .die}}

            {{css:.sheet .pick}}</code></pre>
        """),
        ("Step 2: Counting the dice", """
            <p>Almost every box asks "how many of each number?". So one function counts them:</p>
            <pre><code class="language-javascript">{{fn:countDice}}</code></pre>
            <p><code>counts[6]</code> is how many sixes there are. Place 0 is never used, so the place and the number are the same. With that, "the highest number there are at least 3 of" is a short loop, from 6 down:</p>
            <pre><code class="language-javascript">{{fn:highestGroup}}</code></pre>
            <p>One pair, Three of a kind and Four of a kind all use it, and so does Yatzy: at least 5 of a number.</p>
        """),
        ("Step 3: The boxes as data", """
            <p>Every box on the score sheet is an object with a name and a function, <code>score</code>, that says what the dice give in that box:</p>
            <pre><code class="language-javascript">{{js:const BOXES |=];}}</code></pre>
            <p>A straight is easy to check if the dice are sorted: the small straight is "12345" as text. A full house is three of one number and two of another, so the sizes of the groups are 2 and 3.</p>
            <p>The six upper boxes all work the same way, so their functions are made in a loop. <code>upper</code> is the number the box counts:</p>
            <pre><code class="language-javascript">{{js:BOXES.forEac|=});}}</code></pre>
            <p>Now the rest of the game never needs to know the rules of a box. To show what a box would give, or to fill it, it asks the box: <code>box.score(dice)</code>.</p>
        """),
        ("Step 4: Rolling and keeping", """
            <pre><code class="language-javascript">{{fn:rollDice}}</code></pre>
            <p><code>kept</code> is a list of five true or false: one for each die. A click on a die turns it around:</p>
            <pre><code class="language-javascript">{{js:button.addEv|});}}</code></pre>
            <p>Dice can only be kept between rolls: not before the first roll of a turn, and not after the last.</p>
        """),
        ("Step 5: The score sheet", """
            <p>The sheet is a table with a row for every box and a column for every player. A helper, <code>addRow</code>, makes a row and calls a function for each player's cell. A box is filled with its score, or, if it is free and it is your turn, a button that shows what it would give:</p>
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
            <pre><code class="language-javascript">{{fn:upperSum}}

            {{fn:bonus}}

            {{fn:total}}</code></pre>
            <p>63 is three of every number in the upper boxes: 3 + 6 + 9 + 12 + 15 + 18. Get that, and you get 50 more. <code>player.scores[box.id] || 0</code> counts an empty box as 0.</p>
        """),
        ("Step 7: Filling a box", """
            <pre><code class="language-javascript">{{fn:scoreIn}}</code></pre>
            <p>Every box can only be used once, so the game is over when every player has a score in all 15 boxes. <code>Object.keys(player.scores)</code> lists the boxes a player has filled.</p>
        """),
        ("Step 8: The computer", """
            <p>The computer does three things: decide which dice to keep, when to stop rolling, and which box to fill. For the box, it compares its dice to what each box usually gets, so it doesn't spend a good box on a poor score:</p>
            <pre><code class="language-javascript">{{js:const USUAL |}}

            {{fn:boxValue}}</code></pre>
            <p>A box that would get 0 costs what it usually gets, so when the computer must give up a box, it gives up the one that matters least, like Ones. To keep dice, it goes for a straight when four numbers in a row are there, and otherwise keeps the number there are most of:</p>
            <pre><code class="language-javascript">{{fn:computerKeep}}</code></pre>
            <p>It stops rolling when it has a Yatzy, a straight or a full house that it still has a box for:</p>
            <pre><code class="language-javascript">{{fn:computerHappy}}</code></pre>
            <p>And <code>computerStep</code> does one thing at a time, with a pause in between, so you can see which dice it keeps:</p>
            <pre><code class="language-javascript">{{fn:computerStep}}</code></pre>
        """),
    ],
    "test": [
        "Roll, keep two dice, and roll again. The kept dice must stay the same.",
        "Check the boxes with dice you choose: in the console, try <code>BOXES[7].score([3, 3, 5, 5, 1])</code> for Two pairs (16), and the tricky ones: four of a kind is not two pairs, 2 3 4 5 6 is not a small straight, and five of a kind is not a full house. This game was checked with 14 such hands.",
        "Fill all six upper boxes with three of each number, and check that the bonus is 50.",
        "Play against the computer, and watch it keep dice between its rolls.",
        "Let the computer play 2,000 games alone, without the pauses, and look at the average. This computer gets about 190 points, and the bonus in 3 games out of 10. Change <code>USUAL</code> and see if you can make it better.",
        "Play alone to the end, and reload the page. Your best total should be remembered.",
    ],
    "try": [
        "Add a \"Hint\" button that shows which box the computer would pick for your dice.",
        "Make the computer smarter: before the last roll, try every way of keeping the dice and every possible roll, and keep what gives the best box on average.",
        "Add Maxi Yatzy: six dice, and boxes like Three pairs and Five of a kind.",
    ],
    "app": "Yatzy needs no keyboard, so it works well on a phone.",
}
