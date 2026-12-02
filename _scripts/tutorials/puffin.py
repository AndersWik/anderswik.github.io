"""The tutorial for puffin. Build it with: python3 _scripts/make-tutorial.py puffin"""

SPEC = {
    "slug": "puffin", "number": "14", "title": "Puffin",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "one button", "gravity", "game loop", "parallax",
                 "random levels", "circle and rectangle collision", "pointer events", "Web Audio", "localStorage"],
    "intro": [
        "A one-button game: tap, click or press Space, and the puffin flaps its wings and flies up a little. In between, it falls. Fly through the gaps between the rock stacks, catch the fish, and don't touch the rocks or the sea. Easy to learn, hard to stop.",
        "It uses the game loop from <a href=\"/tutorials/web/paddle/\">Paddle</a> and the gravity from <a href=\"/tutorials/web/artillery/\">Artillery</a>. The new parts: a world that moves while the player only goes up and down, background layers that move at different speeds so the world looks deep, gaps placed at random but never impossible, and a circle hitting a rectangle.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>puffin.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The whole canvas is the button:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>touch-action: none</code> stops quick taps from zooming or scrolling the page on a phone:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: One button", """
            <p>The same button starts the game, flaps, and plays again after a crash:</p>
            <pre><code class="language-javascript">{{fn:flap}}</code></pre>
            <p>A flap doesn't add to the speed: it sets it, to the same speed up every time. So a flap always does the same, however fast the puffin was falling, and that makes it easy to learn. After a crash, the game waits a moment before a tap starts a new game, so a flap you meant for the puffin doesn't start one by mistake.</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerdown"|});}}</code></pre>
        """),
        ("Step 3: The world moves, not the puffin", """
            <p>The puffin stays at the same place across the screen and only goes up and down. Everything else slides to the left:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>Gravity adds to the speed down every step, as in Artillery. When the last stack has moved far enough left, a new one is made at the right, and stacks that have left the screen are thrown away. Every stack passed is a point, and makes the world a little faster.</p>
        """),
        ("Step 4: Gaps that are never impossible", """
            <p>Each new stack has its gap somewhere at random. But a puffin can only climb so fast: flapping as fast as it can, it climbs about 300 pixels a second. If one gap were at the bottom and the next at the top, nobody could make it. So a new gap is never more than 150 pixels higher or lower than the last:</p>
            <pre><code class="language-javascript">{{fn:addStack}}</code></pre>
            <p>The gap gets 2 pixels narrower with every point, down to 125. An autopilot played 40 games to check that every gap can be flown through: it scored 132 on average, and 445 at best.</p>
        """),
        ("Step 5: Hitting a rock", """
            <p>The puffin is a circle, and a stack is two rectangles: one from the sky down to the gap, and one from the gap down to the sea. To see if a circle touches a rectangle, find the point of the rectangle closest to the circle's middle. If that point is closer than the radius, they touch:</p>
            <pre><code class="language-javascript">{{fn:hitsStack}}</code></pre>
            <p><code>Math.max(left, Math.min(x, right))</code> squeezes x into the rectangle: if x is inside, it stays x; if it is outside, it becomes the nearest edge. The radius is made a little smaller, so a feather brushing the rock doesn't count: games feel fairer when they are a little kind.</p>
        """),
        ("Step 6: Parallax", """
            <p>Things far away seem to move slower when you pass them. The game copies that: the clouds move at a fifth of the speed of the stacks, the cliffs behind at a third, and the waves at the same speed. That makes the flat canvas look deep:</p>
            <pre><code class="language-javascript">{{fn:drawCliffs}}</code></pre>
            <p>The cliffs are a few sine waves added together. Each one alone repeats, but together, with different lengths, they make hills that don't look like they repeat.</p>
        """),
        ("Step 7: Drawing the puffin", """
            <p>The puffin is drawn round its middle, turned with <code>rotate</code>: it tips up when it climbs and down when it dives, by its speed. The wing beats hard just after a flap, and glides in between:</p>
            <pre><code class="language-javascript">{{js:// The wing: it beats hard|ctx.restore();}}</code></pre>
        """),
        ("Step 8: Rough rocks", """
            <p>A stack is drawn with rough sides. Each stack gets ten random numbers when it is made, and the sides move in and out by them, so every stack looks different, but stays the same while it moves:</p>
            <pre><code class="language-javascript">{{fn:drawRock}}</code></pre>
        """),
    ],
    "test": [
        "Play: flap through a few gaps, catch a fish, then fly into a rock. The game should stop, and a tap right away should not start a new one.",
        "Fall into the sea without flapping. The puffin should splash.",
        "Let an autopilot play many games, without drawing: flap whenever the puffin is below the middle of the next gap. If it ever meets a gap it can't reach, MAX_STEP is too big.",
        "Try it on a phone, with quick taps. The page should not zoom.",
        "Beat your best, and reload the page.",
    ],
    "try": [
        "Add night: the sky slowly turns dark blue as the score goes up, with stars.",
        "Make some stacks move slowly up and down.",
        "Add a second bird that you control with another key, for two players on one keyboard.",
    ],
    "app": "Puffin is played with one finger, so it works well on a phone.",
}
