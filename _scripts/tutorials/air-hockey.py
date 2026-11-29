"""The tutorial for air-hockey. Build it with: python3 _scripts/make-tutorial.py air-hockey"""

SPEC = {
    "slug": "air-hockey", "number": "18", "title": "Air Hockey",
    "chapter": "06", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "air hockey", "physics", "collisions", "relative speed",
                 "pointer events", "multi-touch", "two players", "fixed time step", "substeps", "computer player",
                 "bank shot", "web audio"],
    "intro": [
        "Air hockey is played on a table that blows air through tiny holes, so the puck floats and glides with almost no friction. Each player has a mallet, and tries to hit the puck into the other player's goal. The first to 7 goals wins.",
        "The bouncing comes from <a href=\"/tutorials/web/pool/\">Pool</a> and <a href=\"/tutorials/web/novuss/\">Novuss</a>, but here the things that hit the puck are moved by your hand, not by the physics. That gives two new problems: a mallet that moves fast must send the puck off fast, and it must not jump over the puck between two frames. You play the computer, or a friend on the same phone, each with a finger in their own half.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>air-hockey.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The table is one tall canvas, with the score above it:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>touch-action: none</code> stops a finger on the table from scrolling the page, and <code>cursor: none</code> hides the mouse pointer: your mallet is the pointer.</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: The mallets follow your hand", """
            <p>Each mallet has a <code>target</code>, where its player wants it. The mouse or a finger sets the target, but a mallet must stay in its own half:</p>
            <pre><code class="language-javascript">{{fn:keepInHalf}}</code></pre>
            <p>Every update the mallet moves towards its target, but never more than a set distance. The distance it moved is its speed, which the puck needs in Step 4:</p>
            <pre><code class="language-javascript">{{fn:moveMallet}}</code></pre>
            <p>With a friend, two fingers move at once. Every finger has its own <code>pointerId</code>, so the game remembers which mallet each finger moves: the one in the half it first touched. A finger that slides over the middle line still moves the same mallet, which stays at the line:</p>
            <pre><code class="language-javascript">{{fn:malletFor}}</code></pre>
        """),
        ("Step 3: The puck and the rails", """
            <p>The puck moves by its speed and bounces off the rails, losing a little speed each time. The end rails have an opening, the goal, where the puck goes through:</p>
            <pre><code class="language-javascript">{{fn:rails}}</code></pre>
            <p>The puck bounces only off a rail it moves <em>into</em>. A puck that is already moving away is left alone, or one pushed against a rail would bounce back and forth there.</p>
        """),
        ("Step 4: A hit from a moving mallet", """
            <p>In Pool, two balls push each other. Here the puck can't push a mallet: the player holds it. So for the puck, a mallet is like a wall that moves. The trick is to look at the hit from the mallet, as if you rode on it. From there, the puck comes at a still wall, and simply bounces. Back at the table, the mallet's own speed is added again:</p>
            <pre><code class="language-javascript">{{fn:hitRound}}</code></pre>
            <p><code>closing</code> is how fast the puck comes at the mallet, seen from the mallet. A still puck, hit by a mallet moving at 10, comes at it at 10 and bounces off at 9, which on the table is 9 + 10 = 19. That's why a fast swing makes a hard shot. The same function does the goal posts: a "mallet" of size 0 that never moves.</p>
        """),
        ("Step 5: Small steps", """
            <p>A mallet can move 26 pixels in one update, and the puck 22, but the two touch only within 44 pixels of each other. In one big step, they could pass right through each other. So the puck moves in 4 small steps per update, and each time the mallets are put part of the way along their move:</p>
            <pre><code class="language-javascript">{{js:// Where the mallets were, then move them.|=    }}}</code></pre>
            <p>One more case: you press the puck into a corner with your mallet. The puck can't move, so the mallet must stop. After each update, a mallet that overlaps the puck is pushed back out:</p>
            <pre><code class="language-javascript">{{js:// A puck trapped against a rail stops a mallet|=    });}}</code></pre>
        """),
        ("Step 6: The computer", """
            <p>The computer moves its mallet like you do, by setting its target, only slower: 5, 9 or 14 pixels an update for easy, medium and hard. It works out a new target every update on hard, but only every 12th on easy, so it reacts late. Where it wants to be depends on the puck:</p>
            <pre><code class="language-javascript">{{fn:computerTarget}}</code></pre>
            <p>To shoot, it first gets behind the puck, on the line from where it aims, and then strikes through it. A puck racing at its goal is blocked, not chased: it works out where the puck will cross in front of the goal, folding the line back where it would bounce off a side rail:</p>
            <pre><code class="language-javascript">{{fn:guardPoint}}</code></pre>
            <p>Aiming straight at the goal is easy to block, so the computer picks one of three shots: at the side of your goal away from your mallet, or off one of the side rails. For a bank shot it aims at the goal as seen in the rail, like in a mirror: the puck bounces off the rail and goes on to the real goal. The easier levels miss by up to 35 or 70 pixels:</p>
            <pre><code class="language-javascript">{{fn:pickAim}}</code></pre>
            <p>After each hit, it steps aside for a moment, so that a puck that bounces back off the rail doesn't get stuck between it and the rail. When the computers played each other, the hard one beat the easy one 7–0 and 7–1.</p>
        """),
        ("Step 7: Goals", """
            <p>When the puck goes through an opening, the other player scores. The puck goes to the player who let the goal in, as in a real game:</p>
            <pre><code class="language-javascript">{{fn:goal}}

{{fn:serve}}</code></pre>
            <p>The phase <code>"goal"</code> stops the game for a moment, while "GOAL!" shows on the table.</p>
        """),
    ],
    "test": [
        "Hold the mallet still and let the puck hit it: it should bounce off. Then swing at a still puck: the faster the swing, the harder the shot.",
        "Swing as fast as you can at the puck: it should never pass through the mallet.",
        "Press the puck into a corner with your mallet: neither should go into the other or out of the table.",
        "Try to move your mallet over the middle line: it should stop there.",
        "Play the hard computer, then the easy one: easy should be slower to react, and miss more.",
        "On a phone, pick a friend and play with two fingers at once, one in each half.",
    ],
    "try": [
        "Let the puck spin: a puck hit on its side could curve a little, like in real air hockey.",
        "Add a power-up that sometimes appears on the table: a wider goal for the other player, or two pucks at once.",
        "Make the hard computer learn: count which of the three shots scores best against you, and pick that one more often.",
    ],
    "app": "Air Hockey is played with a finger or the mouse, so it works well on a phone, and with a friend on a tablet.",
}
