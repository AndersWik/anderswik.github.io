"""The tutorial for bowling. Build it with: python3 _scripts/make-tutorial.py bowling"""

SPEC = {
    "slug": "bowling", "number": "05", "title": "Bowling",
    "chapter": "11", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "bowling", "ten-pin", "physics", "collisions", "mass",
                 "pointer events", "swipe", "hook", "scoring", "strike", "spare", "computer player", "grid"],
    "intro": [
        "This is ten-pin bowling, seen from above. Roll the ball down the lane, and knock down the 10 pins. To roll the ball, swipe up from it. Curve the end of the swipe to make the ball hook near the pins, as good bowlers throw.",
        "The collisions come from <a href=\"/tutorials/web/novuss/\">Novuss</a>. A heavy ball and light pins knock each other over. These are the new parts:",
        "<ul><li>The code reads a swipe.</li><li>A ball hooks when it leaves the oil.</li><li>The bowling score. A strike or a spare waits for the next balls before it has its score.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>bowling.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The score sheets go in a box above the lane. The lane is a tall canvas. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>When you swipe, <code>touch-action: none</code> stops the scroll of the page:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: Scoring", """
            <p>The score is the most difficult part of bowling. For this reason, it comes first, and you can test it alone. A game is a list of rolls, with the number of pins that each ball knocked down. <code>frames</code> divides it into frames, and adds the score:</p>
            <pre><code class="language-javascript">{{fn:frames}}

{{fn:tenthDone}}</code></pre>
            <p>A strike gives 10 plus the next two balls. A spare gives 10 plus the next ball. Before you roll those balls, the total of the frame is <code>null</code>. All the totals after it are also <code>null</code>, and the score sheet shows them empty. Twelve strikes give 300. 21 balls of 5, all spares, give 150.</p>
            <p>On the sheet, a strike shows as X and a spare as /. In the 10th frame, after a strike or a spare, all the pins stand up again. For this reason, the marks count the pins that stand:</p>
            <pre><code class="language-javascript">{{fn:marks}}</code></pre>
        """),
        ("Step 3: The ball and the pins", """
            <p>The ball and the pins hit each other as the pieces in Novuss. But the weight of the ball is 4.5 times the weight of a pin. For this reason, it continues through them:</p>
            <pre><code class="language-javascript">{{fn:collide}}</code></pre>
            <p>One update moves all the items in four small steps. For this reason, the ball cannot jump past a pin. A pin that moves more than 6 pixels from its spot fell over:</p>
            <pre><code class="language-javascript">{{fn:physicsStep}}</code></pre>
            <p>A ball that goes off the lane drops into the gutter, and continues past the pins. Pins that fly into the side boards bounce back in, and can knock down more pins. This pin action makes a strike possible.</p>
        """),
        ("Step 4: The hook", """
            <p>A real lane has oil on the first two thirds, and is dry at the end. A ball with spin slides on the oil. On the dry wood, it grips and turns. In the game, <code>spin</code> pushes the ball sideways a little on the oil, and much more after <code>HOOK_Y</code>.</p>
            <p>This is how to make a strike. The ball comes in at an angle, into the pocket between the front pin and the pin behind it. This moves the pins much better than a straight ball. This is the throw:</p>
            <pre><code class="language-javascript">{{fn:launch}}</code></pre>
        """),
        ("Step 5: Read a swipe", """
            <p>While you swipe, the code keeps each point of the pointer with its time. When you release, the swipe becomes a throw:</p>
            <pre><code class="language-javascript">{{fn:readSwipe}}</code></pre>
            <p>The speed comes from the last tenth of a second. It is the distance of the finger, divided by the time. The direction comes from the first half of the swipe. The spin comes from the turn of the swipe at the end. For this reason, a swipe that curves right at the end rolls the ball straight, and it hooks right near the pins.</p>
        """),
        ("Step 6: After each ball", """
            <p>When all the items stop, the code counts the fallen pins, and adds the roll to the list of the player. Then the game calculates the next part. This is one of the items that follow:</p>
            <ul>
                <li>A second ball. The fallen pins go away, and the other pins stay at their positions.</li>
                <li>A new rack.</li>
                <li>The next player.</li>
              </ul>
            <pre><code class="language-javascript">{{fn:afterRoll}}</code></pre>
        """),
        ("Step 7: The computer bowls", """
            <p>The computer tests throws on a copy of the lane. It plays each throw to the end with the same physics, and counts the pins:</p>
            <pre><code class="language-javascript">{{fn:tryThrow}}

{{fn:computerThrow}}</code></pre>
            <p>It aims at the middle of the pins that stand, and it uses the hook in the aim. Then its real throw is a little different from the selected throw. This is a maximum of 18 pixels on easy, and 3 on hard. In games of the computer alone, the average score was 128 for easy, 164 for medium and 218 for hard.</p>
        """),
    ],
    "test": [
        "In the console, examine the score. Make sure that <code>finalScore(new Array(12).fill(10))</code> is 300, and <code>finalScore(new Array(21).fill(5))</code> is 150.",
        "Swipe straight up, fast and slow. Then curve the end of your swipe. Make sure that the ball hooks near the pins.",
        "Roll into a gutter. Make sure that the ball goes past the pins, and does not touch them.",
        "Leave one pin, and knock it down with the second ball for a spare. Make sure that the sheet shows / and adds the next ball.",
        "Play with two players. Make sure that the turns change after each frame.",
        "In the 10th frame, make a strike or a spare. Make sure that you receive extra balls.",
    ],
    "try": [
        "After each roll, show the path of the ball as a faint line. For this reason, you learn how much it hooks.",
        "Make it possible to select a ball weight. A heavier ball hits pins harder, but is slower.",
        "Add bumpers in the gutters for small children. They bounce the ball back onto the lane.",
        "Save the best game in <code>localStorage</code>.",
    ],
    "app": "You play Bowling with a swipe, so it works best on a phone.",
}
