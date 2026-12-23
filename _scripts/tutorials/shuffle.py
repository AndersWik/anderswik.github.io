"""The tutorial for shuffle. Build it with: python3 _scripts/make-tutorial.py shuffle"""

SPEC = {
    "slug": "shuffle", "number": "06", "title": "Shuffle",
    "chapter": "11", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "shuffleboard", "physics", "friction", "collisions",
                 "pointer events", "slingshot", "scoring", "computer player", "simulation"],
    "intro": [
        "This is table shuffleboard. Slide your weights along a long table, as near to the far end as possible. If a weight goes too far, it falls off. Only the player with the weight that is furthest up scores. This player scores for each weight that is further than all the weights of the other player. For this reason, it is important to knock the weights of the other player off.",
        "The collisions come from <a href=\"/tutorials/web/novuss/\">Novuss</a>. But a weight on a table with sand slows down in a new way. It loses the same speed at each moment, at all speeds. For this reason, it is easy to calculate the force of a throw that stops at a spot. The computer uses this to aim.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>shuffle.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The table is one tall canvas, with the score above it. This is the HTML and the CSS:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: Slide to a stop", """
            <p>In Novuss, each piece kept a part of its speed in each step. For this reason, it slowed down fast at first, and then slowly. A weight on sand is different. It loses the same speed in each update, <code>DECEL</code>, until it stops:</p>
            <pre><code class="language-javascript">{{fn:physicsStep}}</code></pre>
            <p>A weight that goes past the side of the table falls into the gutter. A weight that goes past the far end falls off. The two are out of the round.</p>
            <p>When the weight slows down steadily, its distance is its speed squared, divided by two times the slowdown. The opposite calculation gives the speed for a distance:</p>
            <pre><code class="language-javascript">{{fn:speedFor}}</code></pre>
            <p>A weight with the speed <code>speedFor(490)</code> stops less than a few pixels from 490 pixels away.</p>
        """),
        ("Step 3: Weights that hit", """
            <p>All weights have the same weight. For this reason, when two weights hit, they share the push equally. A weight that hits a different weight head on almost stops. The other weight continues with almost all its speed. This is how a knock-off works:</p>
            <pre><code class="language-javascript">{{fn:collide}}</code></pre>
        """),
        ("Step 4: The score", """
            <p>The value of a weight is the zone that it is fully in. Its back edge must be past the line. A weight that hangs over the end gives 4:</p>
            <pre><code class="language-javascript">{{fn:value}}</code></pre>
            <p>At the end of a round, only the side with the weight furthest up scores. It scores for each weight further than all the weights of the other side:</p>
            <pre><code class="language-javascript">{{fn:roundScore}}</code></pre>
            <p><code>Math.min.apply(null, list)</code> finds the smallest number in a list. The <code>Infinity</code> at the end is for a round where the other side has no weights on the table. Then all the weights count.</p>
        """),
        ("Step 5: The slingshot", """
            <p>Push on the weight and pull back. The weight goes in the opposite direction of the pull. A longer pull gives a harder throw. While you pull, a dotted line shows the direction, and a bar shows the power. To move the weight sideways first, push at a different position at the bottom. This is the code:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerup"|});}}</code></pre>
        """),
        ("Step 6: The computer tests shots", """
            <p>As the computer in Novuss, this computer plays shots to the end on a copy of the table, and looks at the result:</p>
            <pre><code class="language-javascript">{{fn:tryShot}}

{{fn:evaluate}}</code></pre>
            <p>Half of its tests slide to a random spot in the zones. They use <code>speedFor</code> to stop there. The other half aim harder at one of your weights, to knock it off:</p>
            <pre><code class="language-javascript">{{fn:computerShot}}</code></pre>
            <p>The easy computer tests 12 shots, and the power of its real shot has an error of up to 12%. The hard computer tests 120, and has a maximum error of 1.5%. When the computers played against each other, hard won against easy 6 games to 2. Medium won against easy by the same result.</p>
        """),
        ("Step 7: Rounds and the hammer", """
            <p>After the eighth weight, the round ends and the game adds the score. The player who throws last in a round has the <em>hammer</em>. This is an advantage, because nobody can answer the last shot. For this reason, the player who scored throws first in the next round:</p>
            <pre><code class="language-javascript">{{fn:endRound}}</code></pre>
        """),
    ],
    "test": [
        "In the console, slide one weight with <code>speedFor</code>. Make sure that it stops at the correct position.",
        "Throw a weight that stops before the dotted line. Make sure that it goes away when it stops.",
        "Throw too hard. Make sure that the weight falls off the end, and gives no score.",
        "Knock one of the weights of the computer off the table.",
        "Stop a weight that hangs over the end. Make sure that it gives 4.",
    ],
    "try": [
        "On the easy level, show the stop position of a weight as a faint ring.",
        "Play to 21, not 15, as in many clubs.",
        "Add two against two. There are four players, with two weights each, and the teams take turns.",
    ],
    "app": "You play Shuffle with a finger or the mouse, so it works well on a phone.",
}
