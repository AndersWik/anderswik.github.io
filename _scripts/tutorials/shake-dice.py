"""The tutorial for shake-dice. Build it with: python3 _scripts/make-tutorial.py shake-dice"""

SPEC = {
    "slug": "shake-dice", "number": "04", "title": "Shake Dice",
    "chapter": "14", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "canvas", "devicemotion", "accelerometer", "accelerationIncludingGravity", "gravity", "shake detection", "crypto.getRandomValues", "fair random numbers", "modulo bias", "friction", "collision", "polygon", "roundRect", "vibrate", "localStorage"],
    "open": "<a href=\"/assets/tutorials/shake-dice.html\">Open the complete game</a> (on a phone, to shake it)",
    "intro": [
        "Shake your phone to roll the dice. Select D4, D6, D8, D10, D12 or D20, and 1 to 4 dice. A harder shake gives a harder throw. The dice fly faster, bounce off the walls more, and roll longer. A bar shows the force of your shake, with a line at your hardest shake. On a computer, you push Roll.",
        "The <a href=\"/tutorials/web/dice/\">Dice roller</a> rolls dice with a click. Here the <strong>accelerometer</strong> of the phone feels the shake. The dice roll round a felt tray and hit each other, as the balls in <a href=\"/tutorials/web/pool/\">Pool</a>. There are two new ideas. The code finds the difference between a real shake and a bump, and it makes random numbers that are fully fair.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>shake-dice.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Two rows of buttons select the dice, and the tray is a canvas. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>data-sides</code> and <code>data-count</code> keep a number on each button. The script reads it as <code>button.dataset.sides</code>. <code>aria-pressed="true"</code> marks the selected button, for screen readers and for the CSS, which makes it gold. All the CSS is in the complete page below.</p>
        """),
        ("Step 2: Feel a shake", """
            <p><a href="/tutorials/web/steady-hand/">Steady Hand</a> read the gyroscope from the <code>devicemotion</code> event. The same event has the accelerometer, as <code>event.accelerationIncludingGravity</code>. This is the push on the phone, in m/s², along its three lines <code>x</code>, <code>y</code> and <code>z</code>.</p>
            <p>When a phone is still, only gravity pushes it, with 9.81 m/s². When you shake it, your hand also pushes it, back and forward. For this reason, the difference between the length of the push and 9.81 shows the force of your shake:</p>
            <pre><code class="language-javascript">{{fn:onMotion}}</code></pre>
            <ul>
                <li><code>Math.hypot(a.x, a.y, a.z)</code> is the length of the push, with all three lines together. The way that you hold or shake the phone is not important.</li>
                <li>A shake pushes in the two directions. The phone feels more than gravity at one moment, and less at the next. <code>Math.abs</code> counts the two.</li>
                <li><code>meter</code> is the shake bar below the tray. It jumps up with each value, and falls back slowly in <code>update</code>. For this reason, you can read it.</li>
              </ul>
            <p>Android phones send <code>devicemotion</code> to all pages, so the game starts to listen immediately. iPhones ask first, as in Steady Hand. There, the first tap on a button asks for permission.</p>
        """),
        ("Step 3: A shake, not a bump", """
            <p>When you put the phone down on a table, that is a bump, with one or two strong values. A shake has many. For this reason, a shake counts only after 3 strong values, and only then do the dice start to rattle. When no strong value comes for a quarter of a second, the shake is over. Then the code throws the dice, as hard as the hardest moment of the shake:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>While you shake, each strong value kicks the dice a little in a random direction. For this reason, they rattle round the tray in your hand:</p>
            <pre><code class="language-javascript">{{fn:rattle}}</code></pre>
        """),
        ("Step 4: Fair numbers", """
            <p>A D20 must give each number one time in 20. The usual method is <code>Math.floor(Math.random() * 20) + 1</code>, and for a game that is correct. But there is a trap that is important to learn, <strong>modulo bias</strong>.</p>
            <p>For example, you have a random number from 0 to 255, as one byte. Use <code>% 20</code> to make 0 to 19. 256 is 12 times 20, with a remainder of 16. For this reason, each number from 0 to 15 can come from 13 different bytes, but 16 to 19 only from 12. The low numbers come up a little more often.</p>
            <p>The solution is to ignore the remainder part, and draw again. Here the code uses the best random numbers of the browser, <code>crypto.getRandomValues</code>. It fills a list with random 32-bit numbers:</p>
            <pre><code class="language-javascript">{{fn:randomInt}}</code></pre>
            <p><code>limit</code> is the largest multiple of n that fits in 32 bits. The code draws numbers from <code>limit</code> up again. For this reason, each result has exactly the same number of ways to come up. With 32 bits, that occurs very rarely, so it costs nothing.</p>
            <p>The code selects the numbers when it throws the dice, not from the shake. The force of the shake changes how the dice fly, but not the chances. If not, some numbers are easier to shake than others, and the dice are not fair.</p>
        """),
        ("Step 5: The throw", """
            <pre><code class="language-javascript">{{fn:throwDice}}</code></pre>
            <p><code>power</code> is the shake as a number from 0 to 1. 40 m/s² or more is 1. The gentlest shake is 8 m/s². For this reason, a gentle throw starts at approximately 6 pixels each step, and a wild throw at approximately 22. </p>
            <p>Each die receives a random direction and a little random speed. For this reason, they do not fly in the same direction. The message gives the force of the throw:</p>
            <pre><code class="language-javascript">{{fn:strengthName}}</code></pre>
        """),
        ("Step 6: Roll to a stop", """
            <p>In each step, the dice move, bounce off the walls, and slow down. The type of slowdown sets the effect of the throw. Friction can remove a part of the speed in each step, for example 2.5 percent. Then a die with a throw two times as hard rolls only a little longer.</p>
            <p>Felt works in a different way. It removes a fixed speed in each step. Then a die with a throw two times as hard rolls approximately two times as long. The game uses a little of the two:</p>
            <pre><code class="language-javascript">{{fn:slowDown}}</code></pre>
            <p>A test threw the dice 40 times at each force. A gentle throw rolled for approximately 1.7 seconds, and a wild throw for approximately 2.7 seconds, with many more bounces. With only the 2.5 percent part, it was 2.6 against 3 seconds. That difference is too small to feel.</p>
            <p>A die that hits a wall bounces back with 80 percent of its speed. A hard hit gives a short buzz:</p>
            <pre><code class="language-javascript">{{fn:bounceOffWalls}}</code></pre>
            <p>Dice that touch push each other apart. They interchange the part of their speed along the line between them, the same as two pool balls:</p>
            <pre><code class="language-javascript">{{fn:collide}}</code></pre>
            <p>While a die rolls fast, its top face changes to random numbers. When it slows down, it shows the number that it received at the throw. When all the dice are still, <code>finish</code> shows the numbers and the total.</p>
        """),
        ("Step 7: Draw the dice", """
            <p>From above, each type of die has its own outline:</p>
            <ul>
                <li>D4: a triangle.</li>
                <li>D6: a square.</li>
                <li>D8: a diamond.</li>
                <li>D10: a kite.</li>
                <li>D12: a pentagon.</li>
                <li>D20: a hexagon.</li>
              </ul>
            <p>All of them, but not the D6 and D10, are <strong>regular polygons</strong>, with corners at equal distances round a circle:</p>
            <pre><code class="language-javascript">{{fn:polygon}}</code></pre>
            <pre><code class="language-javascript">{{fn:shape}}</code></pre>
            <p>The D6 is a <code>roundRect</code>, a rectangle with round corners. It has dots, not a number. Each dot is a position on a 3 by 3 grid:</p>
            <pre><code class="language-javascript">{{js:const PIPS =|=};}}</code></pre>
            <p>The code turns all the die by its <code>angle</code>. For this reason, the numbers turn with it, as on a real die. On a D10, D12 or D20, a 6 upside down looks as a 9. For this reason, 6 and 9 have a line below them, as on real dice.</p>
        """),
    ],
    "test": [
        "Shake gently, and then wildly. Make sure that a wild shake throws the dice further, with more bounces.",
        "Put the phone down on the table. Make sure that the dice do not roll.",
        "Select 4 dice and shake. Make sure that they hit each other, and do not overlap.",
        "Reload the page. Make sure that the selected dice and the line for your hardest shake are there.",
    ],
    "test_intro": """
            <p>For some tests, test values in the console of the browser are easier than a shake:</p>
            <ul>
                <li><strong>Fair.</strong> 120,000 rolls of a D20 must give each number approximately 6,000 times. The results were from 5,853 to 6,112, a normal spread for random numbers. For the D6, they were 19,782 to 20,205 for an expected 20,000.</li>
                <li><strong>A bump.</strong> Two values of 15 m/s² must not throw the dice. They did not.</li>
                <li><strong>A shake.</strong> Twelve values up to 30 m/s² must rattle the dice, and then throw them as "A hard shake!". The code must save 30 as the hardest shake. It did, and each die stopped in the tray.</li>
              </ul>
            <p>Then do these tests with a phone:</p>
        """,
    "try": [
        "Add a D100. It is two D10s, one for the tens.",
        "Keep the last 10 rolls in a list, to stop arguments.",
        "Make a mix of 2 D6 and a D20 in the same throw.",
    ],
    "app": "Shake Dice is for phones.",
}
