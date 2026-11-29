"""The tutorial for curling. Build it with: python3 _scripts/make-tutorial.py curling"""

SPEC = {
    "slug": "curling", "number": "07", "title": "Curling",
    "chapter": "10", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "curling", "physics", "friction", "curl", "sweeping",
                 "collisions", "pointer events", "keyboard", "slingshot", "computer player", "simulation", "web audio"],
    "intro": [
        "Curling: slide granite stones along the ice to the house, the rings at the far end. The stones closest to the middle score. A stone turns slowly as it slides, and curls the way it turns, so you can get round a stone in the way. And while it slides, you sweep the ice in front of it, to make it go further and curl less.",
        "This builds on <a href=\"/tutorials/web/shuffle/\">Shuffle</a>, with the same steady slowing and the same slingshot. The new parts are the curl, sweeping by holding the screen, and a computer that refines its best shots, because with curl, aiming can't be worked out with a formula.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>curling.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Besides the sheet of ice, there is a button that chooses which way your next stone turns:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: A stone", """
            <p>A stone has a <code>spin</code>: 1 for clockwise, -1 for counterclockwise. It is always thrown from the middle, at the bottom, so only the way and the speed are chosen:</p>
            <pre><code class="language-javascript">{{fn:newStone}}</code></pre>
        """),
        ("Step 3: Curl and sweeping", """
            <p>Every update, a turning stone is pushed sideways, at right angles to the way it goes. The push grows as the stone slows down, so it curls most at the end, as a real stone does:</p>
            <pre><code class="language-javascript">{{fn:physicsStep}}</code></pre>
            <p>To turn an arrow <code>(vx, vy)</code> a right angle, swap its parts and change one sign: <code>(-vy, vx)</code>. On the screen, where y goes down, that points to the stone's right.</p>
            <p>The push is never more than half of the slowing. With more, a very slow stone would be pushed round and round, and never stop: the first version did just that.</p>
            <p>Sweeping makes the ice smoother: the thrown stone slows down less, and curls half as much. A stone thrown to the middle of the house curls about 50 pixels, and swept all the way it goes 70 pixels further.</p>
        """),
        ("Step 4: Throwing and sweeping", """
            <p>The pull sets how far the stone goes, not its speed, since distance is what you judge. The distance grows with the speed squared, so the speed comes from the square root of the pull:</p>
            <pre><code class="language-javascript">{{fn:pullSpeed}}</code></pre>
            <p>That spreads out the marks on the power bar for the hog line, the middle and the back of the house, and gives finer control for gentle throws. While your stone slides, holding anywhere on the ice, or the space bar, sweeps:</p>
            <pre><code class="language-javascript">{{fn:startSweeping}}

{{fn:stopSweeping}}</code></pre>
            <p>The swish is a second of random numbers, played in a loop through a filter that keeps the high middle sounds: noise, shaped to sound like brooms.</p>
            <pre><code class="language-javascript">{{fn:startSwish}}</code></pre>
        """),
        ("Step 5: Scoring an end", """
            <p>The stones in the house are sorted by their distance to the button. The side with the closest one scores a point for every stone of theirs before the first of the other side's:</p>
            <pre><code class="language-javascript">{{fn:endScore}}</code></pre>
        """),
        ("Step 6: The computer refines its shots", """
            <p>The computer can't work out the curl with a formula, so it tries throws on a copy of the ice. First spread out: any way, any weight, either turn. Then small changes to the five best so far, to find a better one close by:</p>
            <pre><code class="language-javascript">{{fn:computerShot}}</code></pre>
            <p>Each try is scored by what the end would give now, plus a little for every stone in the house, more the closer it is to the button:</p>
            <pre><code class="language-javascript">{{fn:evaluate}}</code></pre>
            <p>When the computers played each other, hard beat easy in 6 games of 6, and medium in 5 of 6.</p>
        """),
    ],
    "test": [
        "Throw the same weight clockwise and counterclockwise: the stone should curl right, then left.",
        "Throw to the middle of the house, then the same again while sweeping all the way: the swept stone should go further, and curl less.",
        "Throw gently, short of the red hog line: the stone should be taken off when it stops.",
        "Knock one of the computer's stones out of the house.",
        "Play six ends: the score should go to the player closest to the button, and a blank end should keep the hammer.",
    ],
    "try": [
        "Add the free guard zone rule: stones in front of the house may not be knocked out before the fifth stone of the end.",
        "Let the computer sweep its own stones, when its stone is going to stop short.",
        "Show the line score: a table with the points of each end.",
    ],
    "app": "Curling is played with a finger or the mouse, and sweeping by holding the screen, so it works well on a phone.",
}
