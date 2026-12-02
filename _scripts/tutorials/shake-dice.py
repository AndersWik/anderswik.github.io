"""The tutorial for shake-dice. Build it with: python3 _scripts/make-tutorial.py shake-dice"""

SPEC = {
    "slug": "shake-dice", "number": "04", "title": "Shake Dice",
    "chapter": "14", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "canvas", "devicemotion", "accelerometer", "accelerationIncludingGravity", "gravity", "shake detection", "crypto.getRandomValues", "fair random numbers", "modulo bias", "friction", "collision", "polygon", "roundRect", "vibrate", "localStorage"],
    "open": "<a href=\"/assets/tutorials/shake-dice.html\">Open the finished game</a> (on a phone, to shake it)",
    "intro": [
        "Shake your phone to roll the dice. Choose D4, D6, D8, D10, D12 or D20, and 1 to 4 dice. The harder you shake, the harder the dice are thrown: they fly faster, bounce off the walls more, and roll longer. A bar shows how hard you shake, with a line at your hardest shake ever. On a computer, you press Roll.",
        "The <a href=\"/tutorials/web/dice/\">Dice roller</a> rolls dice with a click. Here the phone's <strong>accelerometer</strong> feels the shake, and the dice roll round a felt tray and bump into each other, like the balls in <a href=\"/tutorials/web/pool/\">Pool</a>. Two new ideas: telling a real shake from a bump, and random numbers that are truly fair.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>shake-dice.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Two rows of buttons choose the dice, and the tray is a canvas:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>data-sides</code> and <code>data-count</code> keep a number on each button, which the script reads as <code>button.dataset.sides</code>. <code>aria-pressed="true"</code> marks the chosen button, both for screen readers and for the CSS, which colors it gold. It is all in the complete page below.</p>
        """),
        ("Step 2: Feeling a shake", """
            <p><a href="/tutorials/web/steady-hand/">Steady Hand</a> read the gyroscope from the <code>devicemotion</code> event. The same event has the accelerometer, as <code>event.accelerationIncludingGravity</code>: how hard the phone is pushed, in m/s², along its three lines <code>x</code>, <code>y</code> and <code>z</code>.</p>
            <p>A phone lying still is pushed by just one thing: gravity, 9.81 m/s². Shake it, and your hand pushes it too, back and forth. So how far the length of the push is from 9.81 tells how hard you shake:</p>
            <pre><code class="language-javascript">{{fn:onMotion}}</code></pre>
            <ul>
                <li><code>Math.hypot(a.x, a.y, a.z)</code> is the length of the push, all three lines together. It doesn't matter how you hold the phone, or which way you shake it.</li>
                <li>A shake pushes both ways: the phone feels more than gravity one moment and less the next. <code>Math.abs</code> counts both.</li>
                <li><code>meter</code> is the shake bar under the tray. It jumps up with every reading, and falls back slowly in <code>update</code>, so you can read it.</li>
              </ul>
            <p>Android phones send <code>devicemotion</code> to any page, so the game starts listening at once. iPhones ask first, as in Steady Hand, so there the first tap on a button asks for permission.</p>
        """),
        ("Step 3: A shake, not a bump", """
            <p>Putting the phone down on a table is a bump: one or two strong readings. A shake is many. So a shake only counts after 3 strong readings, and only then do the dice start to rattle. When no strong reading has come for a quarter of a second, the shake is over, and the dice are thrown, as hard as the hardest moment of the shake:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>While you shake, every strong reading kicks the dice a little in a random direction, so they rattle round the tray in your hand:</p>
            <pre><code class="language-javascript">{{fn:rattle}}</code></pre>
        """),
        ("Step 4: Fair numbers", """
            <p>A D20 should give each number one time in 20. The usual way to roll one is <code>Math.floor(Math.random() * 20) + 1</code>, and for a game that is fine. But there is a trap worth knowing about, called <strong>modulo bias</strong>.</p>
            <p>Say you have a random number from 0 to 255, like one byte, and take <code>% 20</code> to get 0 to 19. 256 is 12 times 20, with 16 left over. So 0 to 15 can each come from 13 different bytes, but 16 to 19 only from 12. The low numbers come up a little more often.</p>
            <p>The fix: throw away the left-over part and draw again. Here with the browser's best randomness, <code>crypto.getRandomValues</code>, which fills a list with random 32-bit numbers:</p>
            <pre><code class="language-javascript">{{fn:randomInt}}</code></pre>
            <p><code>limit</code> is the biggest multiple of n that fits in 32 bits. Numbers from <code>limit</code> up are drawn again, so every result has exactly the same number of ways to come up. With 32 bits that happens very rarely, so it costs nothing.</p>
            <p>The numbers are picked when the dice are thrown, not from the shake. How hard you shake changes how the dice fly, but not the odds. Otherwise some numbers would be easier to shake than others, and the dice would not be fair.</p>
        """),
        ("Step 5: The throw", """
            <pre><code class="language-javascript">{{fn:throwDice}}</code></pre>
            <p><code>power</code> is the shake as a number from 0 to 1: 40 m/s² or more is 1. Even the gentlest shake is 8 m/s², so a gentle throw starts at about 6 pixels a step, a wild one at about 22. Each die gets a random direction and a little random speed, so they don't fly the same way. The message says how hard it was:</p>
            <pre><code class="language-javascript">{{fn:strengthName}}</code></pre>
        """),
        ("Step 6: Rolling to a stop", """
            <p>Each step, the dice move, bounce off the walls, and slow down. How they slow down decides how much the throw matters. With friction that takes a part of the speed every step, like 2.5 percent, a die thrown twice as hard only rolls a little longer. The felt rolls the other way: it takes a fixed amount every step. Then a die thrown twice as hard rolls about twice as long. The game uses a little of both:</p>
            <pre><code class="language-javascript">{{fn:slowDown}}</code></pre>
            <p>A test that threw the dice 40 times at each strength: a gentle throw rolled for about 1.7 seconds, and a wild one for about 2.7 seconds, with many more bounces. With only the 2.5 percent part, it was 2.6 against 3 seconds, too little to feel.</p>
            <p>A die that hits a wall bounces back with 80 percent of its speed, and a hard hit gives a short buzz:</p>
            <pre><code class="language-javascript">{{fn:bounceOffWalls}}</code></pre>
            <p>Dice that touch push each other apart, and swap the part of their speed along the line between them, the same as two pool balls:</p>
            <pre><code class="language-javascript">{{fn:collide}}</code></pre>
            <p>While a die rolls fast, its top face keeps changing to a random number. When it slows down, it shows the number it was given at the throw. When all dice lie still, <code>finish</code> shows the numbers and the total.</p>
        """),
        ("Step 7: Drawing the dice", """
            <p>Seen from above, each kind of die has its own outline: a triangle for the D4, a square for the D6, a diamond for the D8, a kite for the D10, a pentagon for the D12 and a hexagon for the D20. All but the D6 and D10 are <strong>regular polygons</strong>, with corners spread evenly round a circle:</p>
            <pre><code class="language-javascript">{{fn:polygon}}</code></pre>
            <pre><code class="language-javascript">{{fn:shape}}</code></pre>
            <p>The D6 is a <code>roundRect</code>, a rectangle with round corners, with dots instead of a number. Each dot is a place on a 3 by 3 grid:</p>
            <pre><code class="language-javascript">{{js:const PIPS =|=};}}</code></pre>
            <p>The whole die is drawn turned by its <code>angle</code>, so the numbers turn with it, like on a real die. On a D10, D12 or D20, a 6 upside down looks like a 9, so 6 and 9 get a line under them, as on real dice.</p>
        """),
    ],
    "test": [
        "Shake gently, then wildly. A wild shake should throw the dice further, with more bounces.",
        "Put the phone down on the table. It should not roll.",
        "Choose 4 dice and shake. They should bump into each other, not lie on top of each other.",
        "Reload the page. The dice you chose and the line for your hardest shake should still be there.",
    ],
    "test_intro": """
            <p>Some things are easier to test with made-up readings in the browser's console than by shaking:</p>
            <ul>
                <li><strong>Fair:</strong> 120,000 rolls of a D20 should give each number about 6,000 times. They came out from 5,853 to 6,112, a normal spread for random numbers. The D6 too: 19,782 to 20,205 for an expected 20,000.</li>
                <li><strong>A bump:</strong> two readings of 15 m/s² should not throw the dice. They didn't.</li>
                <li><strong>A shake:</strong> twelve readings up to 30 m/s² should rattle the dice, then throw them as "A hard shake!", and save 30 as the hardest shake. They did, and every die stopped inside the tray.</li>
              </ul>
            <p>Then with a phone:</p>
        """,
    "try": [
        "Add a D100: two D10s, one for the tens.",
        "Keep the last 10 rolls in a list, to settle arguments.",
        "Make a mix: 2 D6 and a D20 in the same throw.",
    ],
    "app": "Shake Dice is made for phones.",
}
