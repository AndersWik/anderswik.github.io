"""The tutorial for puffin. Build it with: python3 _scripts/make-tutorial.py puffin"""

SPEC = {
    "slug": "puffin", "number": "14", "title": "Puffin",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "one button", "gravity", "game loop", "parallax",
                 "random levels", "circle and rectangle collision", "pointer events", "Web Audio", "localStorage"],
    "intro": [
        "This is a game with one button. Tap, click or push Space, and the puffin flaps its wings and flies up a little. Between the flaps, it falls. Fly through the gaps between the rock stacks, and catch the fish. Do not touch the rocks or the sea. The game is easy to learn, and difficult to stop.",
        "It uses the game loop from <a href=\"/tutorials/web/paddle/\">Paddle</a> and the gravity from <a href=\"/tutorials/web/artillery/\">Artillery</a>. These are the new parts:",
        "<ul><li>A world that moves, while the player only goes up and down.</li><li>Background layers that move at different speeds, so the world looks deep.</li><li>Gaps at random positions, but never impossible.</li><li>A collision of a circle and a rectangle.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>puffin.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. All the canvas is the button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>On a phone, <code>touch-action: none</code> stops the zoom or the scroll of the page when you tap fast:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: One button", """
            <p>The same button starts the game, flaps, and plays again after a crash:</p>
            <pre><code class="language-javascript">{{fn:flap}}</code></pre>
            <p>A flap does not add to the speed. It sets the speed, to the same speed up each time. For this reason, a flap always does the same, at all the speeds of the fall. This makes it easy to learn.</p>
            <p>After a crash, the game waits a short time before a tap starts a new game. For this reason, a flap for the puffin does not start a new game by accident. This is the listener:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerdown"|});}}</code></pre>
        """),
        ("Step 3: The world moves, not the puffin", """
            <p>The puffin stays at the same position across the screen, and only goes up and down. All the other items slide to the left:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>Gravity adds to the speed down in each step, as in Artillery. When the last stack is sufficiently far to the left, the code makes a new stack at the right. It removes the stacks that are off the screen. Each stack that you pass is a point, and makes the world a little faster.</p>
        """),
        ("Step 4: Gaps that are never impossible", """
            <p>Each new stack has its gap at a random position. But the puffin has a maximum speed up. With the fastest flaps, it goes up approximately 300 pixels each second. If one gap is at the bottom and the next gap at the top, no player can fly through. For this reason, a new gap is never more than 150 pixels higher or lower than the last gap:</p>
            <pre><code class="language-javascript">{{fn:addStack}}</code></pre>
            <p>The gap becomes 2 pixels narrower with each point, down to 125. An autopilot played 40 games, to make sure that you can fly through each gap. Its average score was 132, and its best score was 445.</p>
        """),
        ("Step 5: A hit on a rock", """
            <p>The puffin is a circle, and a stack is two rectangles. One rectangle goes from the sky down to the gap, and one from the gap down to the sea. To find if a circle touches a rectangle, find the point of the rectangle nearest to the middle of the circle. If the distance to that point is less than the radius, they touch:</p>
            <pre><code class="language-javascript">{{fn:hitsStack}}</code></pre>
            <p><code>Math.max(left, Math.min(x, right))</code> moves x into the rectangle. If x is in the rectangle, it stays x. If it is outside, it becomes the nearest edge. The code makes the radius a little smaller. For this reason, a feather that touches the rock does not count. A game feels fairer when it helps the player a little.</p>
        """),
        ("Step 6: Parallax", """
            <p>When you move past items far away, they seem to move slower. The game copies that. The clouds move at a fifth of the speed of the stacks, and the cliffs behind them at a third. The waves move at the same speed as the stacks. This makes the flat canvas look deep. This function draws the cliffs:</p>
            <pre><code class="language-javascript">{{fn:drawCliffs}}</code></pre>
            <p>The cliffs are the sum of some sine waves. Each wave repeats, but with different lengths, the sum makes hills that do not look repeated.</p>
        """),
        ("Step 7: Draw the puffin", """
            <p>The code draws the puffin round its middle, and turns it with <code>rotate</code>. By its speed, its nose points up when it goes up, and down when it falls. The wing beats hard immediately after a flap, and glides between the flaps:</p>
            <pre><code class="language-javascript">{{js:// The wing: it beats hard|ctx.restore();}}</code></pre>
        """),
        ("Step 8: Rough rocks", """
            <p>A stack has rough sides. When the code makes a stack, the stack receives ten random numbers. The sides move in and out by these numbers. For this reason, each stack looks different, but stays the same while it moves:</p>
            <pre><code class="language-javascript">{{fn:drawRock}}</code></pre>
        """),
    ],
    "test": [
        "Flap through some gaps, catch a fish, and fly into a rock. Make sure that the game stops, and that a tap immediately after does not start a new game.",
        "Do not flap, and fall into the sea. Make sure that the puffin splashes.",
        "Make an autopilot play many games, without the drawing. It flaps when the puffin is below the middle of the next gap. If it cannot go through a gap, MAX_STEP is too large.",
        "Play on a phone, with fast taps. Make sure that the page does not zoom.",
        "Make a new best score, and reload the page. Make sure that the best score stays.",
    ],
    "try": [
        "Add night. When the score increases, the sky slowly becomes dark blue, with stars.",
        "Make some stacks move slowly up and down.",
        "Add a second bird with a different key, for two players on one keyboard.",
    ],
    "app": "You play Puffin with one finger, so it works well on a phone.",
}
