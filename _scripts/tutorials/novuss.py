"""The tutorial for novuss. Build it with: python3 _scripts/make-tutorial.py novuss"""

SPEC = {
    "slug": "novuss", "number": "17", "title": "Novuss",
    "chapter": "06", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "novuss", "koroona", "couronne", "physics", "collisions",
                 "mass", "momentum", "friction", "pointer events", "drag to shoot", "simulation", "computer player"],
    "intro": [
        "Novuss is a board game from Estonia, played in the Nordic countries too, as Koroona or Couronne. Each player has 8 pucks, and shoots a bigger red striker with a cue to knock them into the four corner pockets. Pocket one of your own, and you shoot again. The first to pocket all 8 wins.",
        "The rolling and bouncing come from <a href=\"/tutorials/web/pool/\">Pool</a>, with one new thing: the striker is heavier than the pucks, so the collisions must take weight into account. You shoot by pulling back from the striker, like a slingshot, which works with a finger too. And the computer plays in a new way: before each shot, it tries hundreds of shots on a copy of the board, plays each one out with the same physics, and picks the best.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>novuss.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is one square canvas:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>touch-action: none</code> makes sure pulling the cue back with a finger doesn't scroll the page:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: The pieces", """
            <p>Every piece, the 16 pucks and the striker, is the same kind of object, with a size and a weight:</p>
            <pre><code class="language-javascript">{{fn:newPiece}}

{{fn:setUp}}</code></pre>
            <p>The pucks start in a ring, a crown, in the middle. 16 pucks of 22 pixels round a ring of radius 58: each is 22.6 pixels from the next, so they just don't touch.</p>
        """),
        ("Step 3: Moving and slowing down", """
            <p>One half step of the physics, for any list of pieces:</p>
            <pre><code class="language-javascript">{{fn:physicsStep}}</code></pre>
            <p>Each piece moves by its speed, bounces off the frame, and slows down a little: friction. Very slow pieces stop, so the shot ends. Over a pocket, a piece drops in, and <code>events</code> counts what went in. The function changes only the list it gets: that is what lets the computer try shots on a copy.</p>
        """),
        ("Step 4: Heavy and light", """
            <p>In Pool all balls weigh the same, and two that hit simply swap their speeds along the line between them. Here the striker weighs twice as much as a puck. A heavy piece is pushed less by the same push, so the change in speed is the push divided by the weight:</p>
            <pre><code class="language-javascript">{{fn:collide}}</code></pre>
            <p>The push is worked out so that the total <strong>momentum</strong>, weight times speed, is the same before and after, as in real life. A striker at speed 10 that hits a still puck head-on goes on at 3.5, and the puck shoots off at 13: 2 × 10 = 2 × 3.5 + 13.</p>
        """),
        ("Step 5: Pulling back the cue", """
            <p>Press on the striker and pull back, like a slingshot: the shot goes the other way, and harder the further you pull. Press on your line to move the striker along it first:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointermove"|});}}</code></pre>
            <p>While you pull, a dotted line shows where the striker will go, up to the first piece it will touch, and the cue is drawn behind it, pulled back as far as the power.</p>
        """),
        ("Step 6: The rules after each shot", """
            <p>When everything has stopped, the game looks at what went in:</p>
            <pre><code class="language-javascript">{{fn:afterShot}}</code></pre>
            <p>The foul is checked before the winner: if your last puck goes in together with the striker, the foul brings a puck back, and you haven't won yet.</p>
        """),
        ("Step 7: The computer tries shots", """
            <p>How should the computer aim? Working out bounces and collisions with maths is hard. But the game already knows how to play a shot out: the physics. So the computer simply tries a shot on a copy of the board, and sees what happens:</p>
            <pre><code class="language-javascript">{{fn:tryShot}}</code></pre>
            <p><code>Object.assign({}, p)</code> copies a piece, so the real pieces don't move. Each shot gets a score: its own pucks in are good, the other player's pucks and the striker in are bad.</p>
            <p>Then it tries hundreds of shots and keeps the best. Half are aimed at one of its pucks so it would go to a pocket: the striker must touch the puck on the far side from the pocket, at the "ghost" position. The other half are random, which sometimes finds a lucky bounce:</p>
            <pre><code class="language-javascript">{{fn:computerPlays}}</code></pre>
            <p>The hard computer tries 400 shots, the easy one 60, and wobbles more when it shoots. When the computers played each other, the hard one won all four games, in 14 to 27 shots.</p>
        """),
    ],
    "test": [
        "Check the collision in the console: a striker at speed 10 hitting a still puck head-on should leave the total momentum at 20.",
        "Pull back a little and a lot: the shot should be soft and hard. Press on your line to move the striker, and try to put it on top of a puck: it shouldn't go there.",
        "Shoot the striker into a pocket after you have pocketed a puck: the puck should come back to the middle.",
        "Let the computer play itself, without the pauses: games should end, and the hard computer should beat the easy one.",
        "Play with a friend: the dark player shoots from the top line.",
    ],
    "try": [
        "Try the rules of a real Novuss club, for example pucks that start in rows along the sides instead of a ring, or a rule that the striker must touch one of your own pucks first.",
        "Add four players, one on each side, playing two against two.",
        "Show the computer's best shot as a hint for you, on the easy level.",
    ],
    "app": "Novuss is played with a finger or the mouse, so it works on a phone, but it is best on a bigger screen.",
}
