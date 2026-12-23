"""The tutorial for curling. Build it with: python3 _scripts/make-tutorial.py curling"""

SPEC = {
    "slug": "curling", "number": "07", "title": "Curling",
    "chapter": "11", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "curling", "physics", "friction", "curl", "sweeping",
                 "collisions", "pointer events", "keyboard", "slingshot", "computer player", "simulation", "web audio"],
    "intro": [
        "In curling, you slide granite stones along the ice to the house, the rings at the far end. The stones nearest to the middle score. A stone turns slowly while it slides, and curls in the direction of the turn. For this reason, you can go round a stone that is in the way. While the stone slides, you sweep the ice in front of it. Then it goes further and curls less.",
        "This uses parts of <a href=\"/tutorials/web/shuffle/\">Shuffle</a>, with the same steady slowdown and the same slingshot. The new parts are the curl, and the sweep when you hold the screen. There is also a computer that makes its best shots better. With curl, a formula cannot calculate the aim.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>curling.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Next to the sheet of ice, there is a button. It selects the direction of the turn of your next stone. This is the HTML and the CSS:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: A stone", """
            <p>A stone has a <code>spin</code>, 1 for clockwise and -1 for counterclockwise. All throws start from the middle, at the bottom. For this reason, you select only the direction and the speed:</p>
            <pre><code class="language-javascript">{{fn:newStone}}</code></pre>
        """),
        ("Step 3: The curl and the sweep", """
            <p>In each update, the code pushes a stone that turns sideways, at a right angle to its direction. The push increases while the stone slows down. For this reason, it curls most at the end, as a real stone does:</p>
            <pre><code class="language-javascript">{{fn:physicsStep}}</code></pre>
            <p>To turn an arrow <code>(vx, vy)</code> by a right angle, interchange its parts and change one sign, <code>(-vy, vx)</code>. On the screen, y goes down, so that points to the right of the stone.</p>
            <p>The push is never more than half of the slowdown. With more push, a very slow stone goes round and round, and never stops. The first version did that.</p>
            <p>The sweep makes the ice smoother. The stone slows down less, and curls half as much. A stone to the middle of the house curls approximately 50 pixels. With a sweep for all the distance, it goes 70 pixels further.</p>
        """),
        ("Step 4: Throw and sweep", """
            <p>The pull sets the distance of the stone, not its speed, because you estimate the distance. The distance increases with the speed squared. For this reason, the speed comes from the square root of the pull:</p>
            <pre><code class="language-javascript">{{fn:pullSpeed}}</code></pre>
            <p>This puts the marks on the power bar for the hog line, the middle and the back of the house further apart. It also gives more accurate control for gentle throws. While your stone slides, hold the ice at any position, or hold the space bar, to sweep:</p>
            <pre><code class="language-javascript">{{fn:startSweeping}}

{{fn:stopSweeping}}</code></pre>
            <p>The swish is a second of random numbers in a loop, through a filter that keeps the high middle sounds. It is noise that sounds as brooms. This function starts it:</p>
            <pre><code class="language-javascript">{{fn:startSwish}}</code></pre>
        """),
        ("Step 5: The score of an end", """
            <p>The code sorts the stones in the house by their distance to the button. The side with the nearest stone scores. It receives a point for each of its stones before the first stone of the other side:</p>
            <pre><code class="language-javascript">{{fn:endScore}}</code></pre>
        """),
        ("Step 6: The computer makes its shots better", """
            <p>The computer cannot calculate the curl with a formula. For this reason, it tests throws on a copy of the ice. First it tests many different throws, with all directions, weights and turns. Then it makes small changes to the five best throws, to find a better throw near them:</p>
            <pre><code class="language-javascript">{{fn:computerShot}}</code></pre>
            <p>The score of each test is the score of the end now, plus a little for each stone in the house. A stone nearer to the button gives more:</p>
            <pre><code class="language-javascript">{{fn:evaluate}}</code></pre>
            <p>When the computers played against each other, hard won against easy in 6 games of 6, and against medium in 5 of 6.</p>
        """),
    ],
    "test": [
        "Throw the same weight clockwise and counterclockwise. Make sure that the stone curls right, and then left.",
        "Throw to the middle of the house. Then do the same throw again, and sweep for all the distance. Make sure that the second stone goes further, and curls less.",
        "Throw gently, so that the stone stops before the red hog line. Make sure that the game removes the stone.",
        "Knock one of the stones of the computer out of the house.",
        "Play six ends. Make sure that the player nearest to the button scores, and that a blank end keeps the hammer.",
    ],
    "try": [
        "Add the free guard zone rule. Before the fifth stone of the end, you cannot knock out stones in front of the house.",
        "Make the computer sweep its own stones, when a stone will stop too early.",
        "Show the line score, a table with the points of each end.",
    ],
    "app": "You play Curling with a finger or the mouse, and you hold the screen to sweep. For this reason, it works well on a phone.",
}
