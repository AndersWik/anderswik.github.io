"""The tutorial for snake. Build it with: python3 _scripts/make-tutorial.py snake"""

SPEC = {
    "slug": "snake", "number": "13", "title": "Snake",
    "chapter": "09", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "snake", "grid", "queue", "unshift", "pop", "shift", "slice", "keyboard", "swipe", "pointer events", "touch", "localStorage", "pixel font", "shadowBlur"],
    "intro": [
        "The classic: steer a snake to the food. Every piece of food makes it one square longer and a little faster. If it hits a wall or itself, the game is over. It works with the keyboard, and with swipes on a phone.",
        "Unlike the other arcade games, Snake doesn't move smoothly: it jumps one square at a time, on a grid. That makes the code short, and a good game to build early. It uses the screens and the pause from <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>, and the pointer events from <a href=\"/tutorials/web/mini-golf/\">Mini Golf</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>snake.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is a square canvas: 20 squares of 24 pixels is 480 pixels. It sits in a dark, rounded frame like an old TV, the same as in <a href="/tutorials/web/paddle/">Paddle</a>:</p>
            <pre><code class="language-html">&lt;div class="screen"&gt;
              &lt;canvas id="gameCanvas" width="480" height="480"&gt;&lt;/canvas&gt;
            &lt;/div&gt;</code></pre>
            <pre><code class="language-css">body {
                text-align: center;
                background: #222;
                color: white;
                padding: 20px 0;
            }

            /* The screen: a dark, rounded frame round the canvas, like an old TV, the
               same as in Paddle. */
            .screen {
                position: relative;
                width: 480px;
                max-width: calc(100% - 52px);
                margin: 0 auto;
                padding: 12px;
                background: #1a1a1a;
                border-radius: 18px;
                box-shadow: 0 0 0 2px #333333, 0 10px 30px rgba(0, 0, 0, 0.6);
            }

            canvas {
                display: block;
                width: 100%;
                height: auto;
                background: #111;
                border-radius: 6px;
                /* Swiping on a phone turns the snake instead of scrolling the page. */
                touch-action: none;
            }

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets taps and swipes through to the canvas. */
            .screen::after {
                content: "";
                position: absolute;
                inset: 12px;
                border-radius: 6px;
                pointer-events: none;
                background:
                    repeating-linear-gradient(to bottom, transparent 0 2px, rgba(0, 0, 0, 0.15) 2px 3px),
                    radial-gradient(ellipse at center, transparent 60%, rgba(0, 0, 0, 0.4) 100%);
            }</code></pre>
            <p><code>touch-action: none</code> stops a swipe on the canvas from scrolling the page, so it can turn the snake instead. The faint lines over the screen are a <code>::after</code> box, with <code>pointer-events: none</code> so taps and swipes still reach the canvas.</p>
        """),
        ("Step 2: A snake is a list of squares", """
            <p>The snake is a list of squares on the grid, with the head first. A square is just <code>{ x, y }</code>, counted in squares, not pixels:</p>
            <pre><code class="language-javascript">{{fn:newGame}}</code></pre>
        """),
        ("Step 3: Moving", """
            <p>Moving a whole snake sounds like a lot of work, but it isn't: add a new head in front, and take the last square of the tail away. Everything in between stays where it is. When the snake eats, we don't take the tail away, and it is one square longer:</p>
            <pre><code class="language-javascript">{{fn:step}}</code></pre>
            <ul>
                <li><code>unshift</code> adds to the start of a list, and <code>pop</code> takes the last one away.</li>
                <li>The wall is easy: a square outside 0 to 19 is outside the board.</li>
                <li><strong>The tail moves too.</strong> In the same step that the head moves, the tail moves away. So the head may go to the square where the tail is now, chasing its own tail round in a small loop. <code>snake.slice(0, -1)</code> is the snake without its last square, the body as it will be after the move. Only when it eats does the tail stay.</li>
              </ul>
        """),
        ("Step 4: Food", """
            <pre><code class="language-javascript">{{fn:placeFood}}

            {{fn:onSnake}}</code></pre>
            <p>An easy way is to pick a random square, and try again if the snake is on it. But when the snake fills most of the board, that can take many tries. Listing the free squares first and picking one of them always works at once. When there is no free square left, you have filled the board.</p>
        """),
        ("Step 5: Turning, with a queue", """
            <p>A snake may not turn straight back: going right, it can't go left, or the head would go into its neck. That is easy to check. But there is a trap. Going right, press up and then left very fast, before the snake has moved. Up is fine, and then left is fine too, because now we are going up... but the snake never moved up. It turns from right to left, straight into itself, and the game is over.</p>
            <p>The answer is a <strong>queue</strong> of turns. Each key press is checked against the turn before it, and added to the queue. Each move takes one turn from the front of the queue:</p>
            <pre><code class="language-javascript">{{fn:turn}}</code></pre>
            <p><code>step()</code> starts with <code>direction = turns.shift()</code>: <code>shift</code> takes the first one out of the list. Now up and left, pressed fast, make the snake go up one square and then left, as you meant. The queue holds at most three turns, so a key held down doesn't fill it up.</p>
        """),
        ("Step 6: The loop, faster and faster", """
            <p>The snake moves once every <code>delay</code> milliseconds, and the delay gets 4 ms shorter for every piece of food, down to 60 ms. The loop adds up the time between frames, and moves when enough has passed:</p>
            <pre><code class="language-javascript">{{fn:gameLoop}}</code></pre>
            <p>The <code>while</code>, not an <code>if</code>, makes the snake keep its speed even if a frame comes late: then it moves twice in that frame.</p>
        """),
        ("Step 7: Swipes", """
            <p>On a phone, you swipe the way to go. We remember where the finger went down, and when it has moved 30 pixels, the longer way, sideways or up and down, is the direction:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerm|=});}}</code></pre>
            <p>A swipe goes through <code>turn()</code> like a key, so it uses the same queue. A tap starts the game, and goes on after a pause, so the game needs no keyboard at all. That is why Snake can be installed as an app on a phone.</p>
        """),
        ("Step 8: Drawing", """
            <pre><code class="language-javascript">{{fn:drawSquare}}

            {{fn:drawSnake}}</code></pre>
            <ul>
                <li>Each square is drawn 2 pixels smaller than the grid, so the snake shows as separate blocks.</li>
                <li>The colors are <code>hsl()</code>: hue, saturation and lightness. Hue 120 is green, and we only change the lightness: the head is brightest, and the body gets a little darker towards the tail.</li>
                <li>The eyes sit a little forward in the way the snake goes, and to its two sides. For a snake going right (<code>x: 1, y: 0</code>), the sides are up and down, which is the direction with x and y swapped.</li>
              </ul>
            <p>The start screen has the title in big green blocks, like the scores in Paddle. Each letter is five rows of 1s and 0s, where 1 is a block:</p>
            <pre><code class="language-javascript">{{js:const BLOCK_|=};}}

            {{fn:drawBlocks}}</code></pre>
            <p>Each block is drawn 1 pixel smaller than its place, so the letters look like they are made of pixels, the same trick as the snake's squares. A green <code>shadowBlur</code> makes the title glow. Under it, a little snake heads for an apple, drawn with the same <code>drawSquare</code> and colors as the real one, and "Press Enter or tap to start" blinks: it is only drawn when <code>Math.floor(performance.now() / 500)</code> is even.</p>
        """),
    ],
    "test": [
        "Going right, press up and left very fast. The snake should go up and then left, not die.",
        "Going right, press left. Nothing should happen.",
        "Drive into a wall, and into yourself.",
        "Get long, and chase your own tail round in a small square. It should be allowed.",
        "On a phone, swipe to turn. The page should not scroll.",
        "On the start screen, \"Press Enter or tap to start\" should blink, and your best score show at the bottom.",
    ],
    "try": [
        "Let the snake go through the walls and come out on the other side, as in <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>.",
        "Add a golden food that shows for a few seconds and is worth 5.",
        "Add walls inside the board, as levels.",
    ],
    "app": "Snake works with swipes, so it works well on a phone.",
}
