"""The tutorial for air-hockey. Build it with: python3 _scripts/make-tutorial.py air-hockey"""

SPEC = {
    "slug": "air-hockey", "number": "04", "title": "Air Hockey",
    "chapter": "11", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "air hockey", "physics", "collisions", "relative speed",
                 "pointer events", "multi-touch", "two players", "fixed time step", "substeps", "computer player",
                 "bank shot", "web audio"],
    "intro": [
        "The table for air hockey blows air through very small holes. For this reason, the puck floats and glides with almost no friction. Each player has a mallet, and hits the puck into the goal of the other player. The first player with 7 goals wins.",
        "The bounce comes from <a href=\"/tutorials/web/pool/\">Pool</a> and <a href=\"/tutorials/web/novuss/\">Novuss</a>. But here your hand moves the mallets, not the physics. This gives two new problems. A mallet that moves fast must send the puck off fast. It also must not jump over the puck between two frames.",
        "You play against the computer, or against a friend on the same phone. Each player has a finger in their own half.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>air-hockey.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The table is one tall canvas, with the score above it. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>touch-action: none</code> stops the scroll of the page when a finger is on the table. <code>cursor: none</code> hides the mouse pointer, because your mallet is the pointer. This is the CSS:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: The mallets follow your hand", """
            <p>Each mallet has a <code>target</code>, the position for it from its player. The mouse or a finger sets the target, but a mallet must stay in its own half:</p>
            <pre><code class="language-javascript">{{fn:keepInHalf}}</code></pre>
            <p>In each update, the mallet moves toward its target, but never more than a set distance. The distance that it moved is its speed. The puck uses it in Step 4:</p>
            <pre><code class="language-javascript">{{fn:moveMallet}}</code></pre>
            <p>With a friend, two fingers move at the same time. Each finger has its own <code>pointerId</code>. For this reason, the game keeps the mallet for each finger. This is the mallet in the half that the finger touched first. A finger that slides over the middle line continues to move the same mallet. The mallet stays at the line:</p>
            <pre><code class="language-javascript">{{fn:malletFor}}</code></pre>
        """),
        ("Step 3: The puck and the rails", """
            <p>The puck moves by its speed and bounces off the rails. At each bounce, it loses a little speed. The end rails have an opening, the goal, where the puck goes through:</p>
            <pre><code class="language-javascript">{{fn:rails}}</code></pre>
            <p>The puck bounces only off a rail that it moves <em>into</em>. The code does not change a puck that moves away. If it did, a puck that you push against a rail bounces back and forward there.</p>
        """),
        ("Step 4: A hit from a mallet that moves", """
            <p>In Pool, two balls push each other. Here, the puck cannot push a mallet, because the player holds it. For this reason, for the puck, a mallet is a wall that moves. The method is to look at the hit from the mallet, as if you ride on it. From there, the puck comes at a wall that stands still, and bounces. Back on the table, the code adds the speed of the mallet again:</p>
            <pre><code class="language-javascript">{{fn:hitRound}}</code></pre>
            <p><code>closing</code> is the speed of the puck toward the mallet, as seen from the mallet. A mallet at speed 10 hits a puck that stands still. Seen from the mallet, the puck comes at 10 and bounces off at 9. On the table, this is 9 + 10 = 19. For this reason, a fast swing makes a hard shot. The same function does the goal posts, as a "mallet" of size 0 that never moves.</p>
        """),
        ("Step 5: Small steps", """
            <p>A mallet can move 26 pixels in one update, and the puck 22. But they touch only when they are less than 44 pixels apart. In one large step, they can go through each other. For this reason, the puck moves in 4 small steps in each update. At each small step, the code puts the mallets part of the distance along their movement:</p>
            <pre><code class="language-javascript">{{js:// Where the mallets were, then move them.|=    }}}</code></pre>
            <p>There is one more case. You push the puck into a corner with your mallet. The puck cannot move, so the mallet must stop. After each update, the code pushes a mallet that overlaps the puck back out:</p>
            <pre><code class="language-javascript">{{js:// A puck trapped against a rail stops a mallet|=    });}}</code></pre>
        """),
        ("Step 6: The computer", """
            <p>The computer moves its mallet as you do, with its target, but slower. This is 5, 9 or 14 pixels in each update for easy, medium and hard. On hard, it calculates a new target in each update. On easy, it does this only in each 12th update, so it reacts late. The puck sets its target:</p>
            <pre><code class="language-javascript">{{fn:computerTarget}}</code></pre>
            <p>To shoot, it first goes behind the puck, on the line from its aim, and then hits through the puck. It blocks a puck that moves fast toward its goal, and does not follow it. It calculates where the puck crosses in front of the goal. Where the puck bounces off a side rail, it folds the line back:</p>
            <pre><code class="language-javascript">{{fn:guardPoint}}</code></pre>
            <p>It is easy to block a shot straight at the goal. For this reason, the computer selects one of three shots. It aims at the side of your goal away from your mallet, or off one of the side rails. For a bank shot, it aims at the goal as seen in the rail, as in a mirror. The puck bounces off the rail and continues to the real goal. The easier levels miss by up to 35 or 70 pixels:</p>
            <pre><code class="language-javascript">{{fn:pickAim}}</code></pre>
            <p>After each hit, it moves to the side for a short time. For this reason, a puck that bounces back off the rail does not stay between the mallet and the rail. When the computers played against each other, the hard computer won against the easy computer 7–0 and 7–1.</p>
        """),
        ("Step 7: Goals", """
            <p>When the puck goes through an opening, the other player scores. The puck goes to the player who did not stop the goal, as in a real game:</p>
            <pre><code class="language-javascript">{{fn:goal}}

{{fn:serve}}</code></pre>
            <p>The phase <code>"goal"</code> stops the game for a short time, while "GOAL!" shows on the table.</p>
        """),
    ],
    "test": [
        "Hold the mallet still, and wait until the puck hits it. Make sure that the puck bounces off.",
        "Swing at a puck that stands still. Make sure that a faster swing gives a harder shot.",
        "Swing at the puck as fast as possible. Make sure that it never goes through the mallet.",
        "Push the puck into a corner with your mallet. Make sure that they do not overlap, and stay on the table.",
        "Move your mallet over the middle line. Make sure that it stops there.",
        "Play against the hard computer, and then the easy computer. Make sure that easy reacts slower, and misses more.",
        "On a phone, select a friend. Play with two fingers at the same time, one in each half.",
    ],
    "try": [
        "Make the puck spin. A puck that you hit on its side curves a little, as in real air hockey.",
        "Add a power-up that sometimes comes on the table. This is a wider goal for the other player, or two pucks at the same time.",
        "Make the hard computer learn. Count which of the three shots scores best against you, and select that shot more often.",
    ],
    "app": "You play Air Hockey with a finger or the mouse. For this reason, it works well on a phone, and with a friend on a tablet.",
}
