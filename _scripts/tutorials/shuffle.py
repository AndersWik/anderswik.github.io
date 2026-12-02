"""The tutorial for shuffle. Build it with: python3 _scripts/make-tutorial.py shuffle"""

SPEC = {
    "slug": "shuffle", "number": "06", "title": "Shuffle",
    "chapter": "11", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "shuffleboard", "physics", "friction", "collisions",
                 "pointer events", "slingshot", "scoring", "computer player", "simulation"],
    "intro": [
        "Table shuffleboard: slide your weights along a long table, as close to the far end as you dare. Go too far and the weight falls off. Only the player whose weight is furthest up scores, for each of their weights further than all of the other player's, so knocking the other player's weights off is half the game.",
        "The collisions come from <a href=\"/tutorials/web/novuss/\">Novuss</a>, but a weight on a sanded table slows down in a new way: by the same amount every moment, whatever its speed. That makes it easy to work out how hard to throw to stop at a spot, which the computer uses to aim.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>shuffle.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The table is one tall canvas, with the score above it:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: Sliding to a stop", """
            <p>In Novuss, every piece kept a share of its speed each step, so it slowed down quickly at first and then slowly. A weight on sand is different: it loses the same amount of speed every update, <code>DECEL</code>, until it stops:</p>
            <pre><code class="language-javascript">{{fn:physicsStep}}</code></pre>
            <p>A weight that goes past the side of the table falls into the gutter, and one past the far end falls off. Both are out of the round.</p>
            <p>With a steady slowing, how far a weight slides is its speed squared, divided by twice the slowing. Turned around, that gives the speed to slide a distance:</p>
            <pre><code class="language-javascript">{{fn:speedFor}}</code></pre>
            <p>A weight thrown with <code>speedFor(490)</code> stops within a few pixels of 490 pixels away.</p>
        """),
        ("Step 3: Weights that hit", """
            <p>All weights weigh the same, so when two hit, they share the push equally. A weight that hits another one head on nearly stops, and the other one goes on with almost all its speed: that's how a knock-off works:</p>
            <pre><code class="language-javascript">{{fn:collide}}</code></pre>
        """),
        ("Step 4: Scoring", """
            <p>A weight is worth the zone it is completely inside: its back edge must be past the line. One that hangs over the end is worth 4:</p>
            <pre><code class="language-javascript">{{fn:value}}</code></pre>
            <p>At the end of a round, only the side with the weight furthest up scores, for each weight further than all of the other side's:</p>
            <pre><code class="language-javascript">{{fn:roundScore}}</code></pre>
            <p><code>Math.min.apply(null, list)</code> finds the smallest number in a list. The <code>Infinity</code> at the end is there for when the other side has no weights left: then every weight counts.</p>
        """),
        ("Step 5: The slingshot", """
            <p>Press on the weight and pull back: the way you pull is the way it doesn't go, and the further you pull, the harder the throw. While you pull, a dotted line shows the way, and a bar shows the power. Press anywhere else at the bottom to move the weight sideways first.</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerup"|});}}</code></pre>
        """),
        ("Step 6: The computer tries shots", """
            <p>Like the computer in Novuss, this one plays shots out on a copy of the table and looks at the result:</p>
            <pre><code class="language-javascript">{{fn:tryShot}}

{{fn:evaluate}}</code></pre>
            <p>Half of its tries slide to a random spot in the zones, using <code>speedFor</code> to stop there. The other half go for one of your weights, harder, to knock it off:</p>
            <pre><code class="language-javascript">{{fn:computerShot}}</code></pre>
            <p>The easy computer tries 12 shots, and its real shot is up to 12% off in power. The hard one tries 120, and is at most 1.5% off. When the computers played each other, hard beat easy 6 games to 2, and medium beat easy by the same.</p>
        """),
        ("Step 7: Rounds and the hammer", """
            <p>When all eight weights are thrown, the round is scored. The player who throws last in a round, with the <em>hammer</em>, has an advantage: nobody can answer their last shot. So the player who scored throws first next round:</p>
            <pre><code class="language-javascript">{{fn:endRound}}</code></pre>
        """),
    ],
    "test": [
        "In the console, slide one weight with <code>speedFor</code>, and check where it stops.",
        "Throw a weight short of the dotted line: it should disappear when it stops.",
        "Throw too hard: the weight should fall off the end, and score nothing.",
        "Knock one of the computer's weights off the table.",
        "Leave a weight hanging over the end: it should be worth 4.",
    ],
    "try": [
        "Show where a weight would stop, as a faint ring, on the easy level.",
        "Play to 21 instead of 15, as in many clubs.",
        "Add two-against-two: four players, two weights each, with the teams taking turns.",
    ],
    "app": "Shuffle is played with a finger or the mouse, so it works well on a phone.",
}
