"""The tutorial for bowling. Build it with: python3 _scripts/make-tutorial.py bowling"""

SPEC = {
    "slug": "bowling", "number": "05", "title": "Bowling",
    "chapter": "10", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "bowling", "ten-pin", "physics", "collisions", "mass",
                 "pointer events", "swipe", "hook", "scoring", "strike", "spare", "computer player", "grid"],
    "intro": [
        "Ten-pin bowling, seen from above: roll the ball down the lane and knock down the 10 pins. Swipe up from the ball to roll it, and curve the swipe at the end to make it hook near the pins, the way good bowlers throw.",
        "The collisions come from <a href=\"/tutorials/web/novuss/\">Novuss</a>: a heavy ball and light pins that knock each other over. The new parts are reading a swipe, a ball that hooks when it leaves the oil, and bowling's scoring, where a strike or a spare waits for the next balls before it knows its score.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>bowling.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The score sheets go in a box above the lane, which is a tall canvas:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>touch-action: none</code> stops a swipe from scrolling the page:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: Scoring", """
            <p>Bowling's scoring is the trickiest part, so it comes first, and can be tested on its own. A game is a list of rolls: how many pins each ball knocked down. <code>frames</code> splits it into frames, and adds up the score:</p>
            <pre><code class="language-javascript">{{fn:frames}}

{{fn:tenthDone}}</code></pre>
            <p>A strike is worth 10 plus the next two balls, a spare 10 plus the next one. Until those balls are rolled, the frame's total is <code>null</code>, and so is every total after it: the score sheet leaves them empty. Twelve strikes give 300, and 21 balls of 5, all spares, give 150.</p>
            <p>On the sheet, a strike is shown as X and a spare as /. In the 10th frame the pins are set up again after a strike or spare, so the marks count the pins still standing:</p>
            <pre><code class="language-javascript">{{fn:marks}}</code></pre>
        """),
        ("Step 3: The ball and the pins", """
            <p>The ball and pins hit each other like the pieces in Novuss, but the ball weighs 4.5 times as much as a pin, so it plows on through them:</p>
            <pre><code class="language-javascript">{{fn:collide}}</code></pre>
            <p>One update moves everything in four small steps, so the ball can't jump past a pin. A pin pushed more than 6 pixels from its spot has fallen over:</p>
            <pre><code class="language-javascript">{{fn:physicsStep}}</code></pre>
            <p>A ball that leaves the lane drops into the gutter and rolls on, past the pins. Pins that fly into the side boards bounce back in, and can knock down more pins: the pin action that makes a strike possible.</p>
        """),
        ("Step 4: The hook", """
            <p>A real lane is oiled for the first two thirds, and dry at the end. A spinning ball slides on the oil, and when it reaches the dry wood, it grips and turns. In the game, <code>spin</code> pushes the ball sideways a little on the oil, and much more past <code>HOOK_Y</code>. That's how to strike: a ball that comes in at an angle, into the pocket between the front pin and the one behind it, scatters the pins much better than a straight one.</p>
            <pre><code class="language-javascript">{{fn:launch}}</code></pre>
        """),
        ("Step 5: Reading a swipe", """
            <p>While you swipe, every point of the pointer is saved with its time. When you let go, the swipe becomes a throw:</p>
            <pre><code class="language-javascript">{{fn:readSwipe}}</code></pre>
            <p>The speed comes from the last tenth of a second: how far the finger moved, divided by the time. The way comes from the first half of the swipe, and the spin from how much the swipe turned at the end. So a swipe that curves right at the end rolls the ball off straight, and it hooks right near the pins.</p>
        """),
        ("Step 6: After each ball", """
            <p>When everything has stopped, the fallen pins are counted and the roll is added to the player's list. Then the game works out what comes next: a second ball, with the fallen pins swept away and the rest left where they are, a fresh rack, or the next player:</p>
            <pre><code class="language-javascript">{{fn:afterRoll}}</code></pre>
        """),
        ("Step 7: The computer bowls", """
            <p>The computer tries throws on a copy of the lane, plays each one out with the same physics, and counts the pins:</p>
            <pre><code class="language-javascript">{{fn:tryThrow}}

{{fn:computerThrow}}</code></pre>
            <p>It aims at the middle of the pins still standing, allowing for the hook. Then its real throw is a little off from the one it chose: 18 pixels at most on easy, 3 on hard. In games of the computer on its own, easy averaged 128, medium 164 and hard 218.</p>
        """),
    ],
    "test": [
        "In the console, check the scoring: <code>finalScore(new Array(12).fill(10))</code> should be 300, and <code>finalScore(new Array(21).fill(5))</code> 150.",
        "Swipe straight up, fast and slow. Then curve the end of your swipe, and watch the ball hook near the pins.",
        "Roll into a gutter: the ball should go past the pins without touching them.",
        "Leave a pin standing, and pick it up with the second ball for a spare: the sheet should show / and add the next ball.",
        "Play two players: the turns should change after each frame, and the 10th frame should give extra balls after a strike or spare.",
    ],
    "try": [
        "Show the ball's path as a faint line after each roll, to learn how much it hooks.",
        "Let the player choose a ball weight: a heavier ball knocks pins harder, but is slower.",
        "Add bumpers in the gutters for small children, that bounce the ball back onto the lane.",
        "Save the best game in <code>localStorage</code>.",
    ],
    "app": "Bowling is played with a swipe, so it works best on a phone.",
}
