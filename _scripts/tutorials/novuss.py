"""The tutorial for novuss. Build it with: python3 _scripts/make-tutorial.py novuss"""

SPEC = {
    "slug": "novuss", "number": "03", "title": "Novuss",
    "chapter": "11", "chapter_title": "Table sport",
    "keywords": ["javascript", "game", "canvas", "novuss", "koroona", "couronne", "physics", "collisions",
                 "mass", "momentum", "friction", "pointer events", "drag to shoot", "simulation", "computer player"],
    "intro": [
        "Novuss is a board game from Estonia. People also play it in the Nordic countries, as Koroona or Couronne. Each player has 8 pucks. With a cue, the player shoots a larger red striker, and hits the pucks into the four corner pockets. When you pocket one of your own pucks, you shoot again. The first player who pockets all 8 pucks wins.",
        "The roll and the bounce come from <a href=\"/tutorials/web/pool/\">Pool</a>, with one new part. The striker is heavier than the pucks, so the collisions must use the weight. To shoot, pull back from the striker, as a slingshot. This also works with a finger.",
        "The computer plays in a new way. Before each shot, it tests hundreds of shots on a copy of the board. It plays each shot to the end with the same physics, and selects the best shot.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>novuss.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is one square canvas. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>When you pull the cue back with a finger, <code>touch-action: none</code> stops the scroll of the page:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: The pieces", """
            <p>All the pieces, the 16 pucks and the striker, are the same type of object, with a size and a weight:</p>
            <pre><code class="language-javascript">{{fn:newPiece}}

{{fn:setUp}}</code></pre>
            <p>The pucks start in a ring, a crown, in the middle. There are 16 pucks of 22 pixels round a ring of radius 58. Each puck is 22.6 pixels from the next puck, so they do not touch.</p>
        """),
        ("Step 3: Move and slow down", """
            <p>This is one half step of the physics, for a list of pieces:</p>
            <pre><code class="language-javascript">{{fn:physicsStep}}</code></pre>
            <p>Each piece moves by its speed, bounces off the frame, and slows down a little because of friction. Very slow pieces stop, so the shot ends. Over a pocket, a piece drops in, and <code>events</code> counts the pieces that went in. The function changes only the list that it receives. For this reason, the computer can test shots on a copy.</p>
        """),
        ("Step 4: Heavy and light", """
            <p>In Pool, all balls have the same weight. When two balls hit, they interchange their speeds along the line between them. Here, the striker has two times the weight of a puck. The same push moves a heavy piece less. For this reason, the change in speed is the push divided by the weight:</p>
            <pre><code class="language-javascript">{{fn:collide}}</code></pre>
            <p>The code calculates the push so that the total <strong>momentum</strong>, weight times speed, is the same before and after, as in real life. A striker at speed 10 hits a puck that stands still, head-on. The striker continues at 3.5, and the puck moves off at 13. 2 × 10 = 2 × 3.5 + 13.</p>
        """),
        ("Step 5: Pull back the cue", """
            <p>Push on the striker and pull back, as a slingshot. The shot goes in the opposite direction. A longer pull gives a harder shot. To move the striker along your line first, push on the line:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointermove"|});}}</code></pre>
            <p>While you pull, a dotted line shows the path of the striker, up to the first piece that it touches. The cue is behind the striker. The distance that it moves back is the power.</p>
        """),
        ("Step 6: The rules after each shot", """
            <p>When all the pieces stop, the game looks at the pieces that went in:</p>
            <pre><code class="language-javascript">{{fn:afterShot}}</code></pre>
            <p>The code examines the foul before the winner. Your last puck can go in together with the striker. Then the foul brings a puck back, and you did not win.</p>
        """),
        ("Step 7: The computer tests shots", """
            <p>How must the computer aim? It is difficult to calculate bounces and collisions with mathematics. But the game can play a shot to the end with the physics. For this reason, the computer tests a shot on a copy of the board, and looks at the result:</p>
            <pre><code class="language-javascript">{{fn:tryShot}}</code></pre>
            <p><code>Object.assign({}, p)</code> copies a piece, so the real pieces do not move. Each shot receives a score. Its own pucks in a pocket are good. The pucks of the other player and the striker in a pocket are bad.</p>
            <p>Then it tests hundreds of shots and keeps the best shot. Half of the shots aim at one of its pucks, to send it to a pocket. The striker must touch the puck on the side away from the pocket, at the "ghost" position. The other half are random, and sometimes find a lucky bounce:</p>
            <pre><code class="language-javascript">{{fn:computerPlays}}</code></pre>
            <p>The hard computer tests 400 shots. The easy computer tests 60, and its aim is less accurate. When the computers played against each other, the hard computer won all four games, in 14 to 27 shots.</p>
        """),
    ],
    "test": [
        "Examine the collision in the console. A striker at speed 10 hits a puck that stands still. Make sure that the total momentum stays 20.",
        "Pull back a little and much. Make sure that the shots are soft and hard.",
        "Push on your line to move the striker, and put it on a puck. Make sure that it does not go there.",
        "After you pocket a puck, shoot the striker into a pocket. Make sure that the puck returns to the middle.",
        "Make the computer play against itself, without the pauses. Make sure that games end, and that the hard computer wins against the easy computer.",
        "Play with a friend. The dark player shoots from the top line.",
    ],
    "try": [
        "Use the rules of a real Novuss club. For example, the pucks start in rows along the sides. Or the striker must touch one of your own pucks first.",
        "Add four players, one on each side, two against two.",
        "On the easy level, show the best shot of the computer as a help for you.",
    ],
    "app": "You play Novuss with a finger or the mouse, so it works on a phone. But it is best on a larger screen.",
}
