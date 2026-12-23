"""The tutorial for snake. Build it with: python3 _scripts/make-tutorial.py snake"""

SPEC = {
    "slug": "snake", "number": "13", "title": "Snake",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "snake", "grid", "queue", "unshift", "pop", "shift", "slice", "keyboard", "swipe", "pointer events", "touch", "localStorage", "pixel font", "shadowBlur"],
    "intro": [
        "This is the classic game. Steer a snake to the food. Each piece of food makes it one square longer and a little faster. If it hits a wall or itself, the game is over. It works with the keyboard, and with swipes on a phone.",
        "Snake does not move smoothly, as the other arcade games do. It jumps one square at a time, on a grid. For this reason, the code is short, and it is a good game to build early. It uses the screens and the pause from <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>, and the pointer events from <a href=\"/tutorials/web/mini-golf/\">Mini Golf</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>snake.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is a square canvas. 20 squares of 24 pixels is 480 pixels. The canvas is in a dark, round frame, as an old TV, the same as in <a href="/tutorials/web/paddle/">Paddle</a>. This is the HTML and the CSS:</p>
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
            <p><code>touch-action: none</code> stops the page scroll when you swipe on the canvas. For this reason, the swipe can turn the snake. The faint lines over the screen are a <code>::after</code> box, with <code>pointer-events: none</code>. For this reason, taps and swipes continue to go to the canvas.</p>
        """),
        ("Step 2: A snake is a list of squares", """
            <p>The snake is a list of squares on the grid, with the head first. A square is only <code>{ x, y }</code>, in squares, not pixels:</p>
            <pre><code class="language-javascript">{{fn:newGame}}</code></pre>
        """),
        ("Step 3: The movement", """
            <p>It is easy to move all the snake. Add a new head in front, and remove the last square of the tail. All the squares between them stay at their positions. When the snake eats, the code does not remove the tail. For this reason, the snake becomes one square longer:</p>
            <pre><code class="language-javascript">{{fn:step}}</code></pre>
            <ul>
                <li><code>unshift</code> adds an item to the start of a list, and <code>pop</code> removes the last item.</li>
                <li>The wall is easy. A square outside 0 to 19 is outside the board.</li>
                <li><strong>The tail also moves.</strong> In the same step as the head, the tail moves away. For this reason, the head can go to the square of the tail, round in a small loop. <code>snake.slice(0, -1)</code> is the snake without its last square. This is the body after the move. The tail stays only when the snake eats.</li>
              </ul>
        """),
        ("Step 4: Food", """
            <pre><code class="language-javascript">{{fn:placeFood}}

            {{fn:onSnake}}</code></pre>
            <p>An easy method is to select a random square, and to select again if the snake is on it. But when the snake fills most of the board, this can take many attempts. This code makes a list of the free squares first, and selects one of them. This always works immediately. When there is no free square, you filled the board.</p>
        """),
        ("Step 5: Turns, with a queue", """
            <p>A snake cannot turn straight back. When it goes right, it cannot go left, because the head goes into its neck. That is easy to examine.</p>
            <p>But there is a trap. When the snake goes right, push up and then left very fast, before the snake moves. Up is correct. Then left is also correct, because the direction is now up.</p>
            <p>But the snake did not move up. It turns from right to left, straight into itself, and the game is over.</p>
            <p>The solution is a <strong>queue</strong> of turns. The code compares each key push with the turn before it, and adds it to the queue. Each move takes one turn from the front of the queue:</p>
            <pre><code class="language-javascript">{{fn:turn}}</code></pre>
            <p><code>step()</code> starts with <code>direction = turns.shift()</code>. <code>shift</code> removes the first item from the list. Now, when you push up and left fast, the snake goes up one square and then left. The queue holds a maximum of three turns. For this reason, a key that you hold down does not fill it.</p>
        """),
        ("Step 6: The loop, faster and faster", """
            <p>The snake moves one time each <code>delay</code> milliseconds. The delay becomes 4 ms shorter for each piece of food, down to 60 ms. The loop adds the time between frames. When the delay is complete, the snake moves:</p>
            <pre><code class="language-javascript">{{fn:gameLoop}}</code></pre>
            <p>The <code>while</code>, not an <code>if</code>, keeps the speed of the snake when a frame is late. Then it moves two times in that frame.</p>
        """),
        ("Step 7: Swipes", """
            <p>On a phone, you swipe in the direction to go. The code keeps the position where the finger went down. After the finger moves 30 pixels, the longer movement is the direction. This is sideways, or up and down:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerm|=});}}</code></pre>
            <p>A swipe goes through <code>turn()</code> as a key does, so it uses the same queue. A tap starts the game, and continues it after a pause. For this reason, the game does not use a keyboard. For this reason, you can install Snake as an app on a phone.</p>
        """),
        ("Step 8: Draw the game", """
            <pre><code class="language-javascript">{{fn:drawSquare}}

            {{fn:drawSnake}}</code></pre>
            <ul>
                <li>The code draws each square 2 pixels smaller than the grid. For this reason, the snake shows as separate blocks.</li>
                <li>The colors are <code>hsl()</code>, with hue, saturation and lightness. Hue 120 is green. The code changes only the lightness. The head is brightest, and the body becomes a little darker toward the tail.</li>
                <li>The eyes are a little forward in the direction of the snake, and to its two sides. When the snake goes right (<code>x: 1, y: 0</code>), the sides are up and down. This is the direction with x and y interchanged.</li>
              </ul>
            <p>The start screen has the title in large green blocks, as the scores in Paddle. Each letter is five rows of 1s and 0s, where 1 is a block:</p>
            <pre><code class="language-javascript">{{js:const BLOCK_|=};}}

            {{fn:drawBlocks}}</code></pre>
            <p>The code draws each block 1 pixel smaller than its position. For this reason, the letters look as pixels, with the same method as the squares of the snake. A green <code>shadowBlur</code> makes the title glow.</p>
            <p>Below the title, a small snake moves to an apple. It uses the same <code>drawSquare</code> and colors as the real snake. "Press Enter or tap to start" blinks. The code draws it only when <code>Math.floor(performance.now() / 500)</code> is even.</p>
        """),
    ],
    "test": [
        "When the snake goes right, push up and left very fast. Make sure that the snake goes up and then left, and does not die.",
        "When the snake goes right, push left. Make sure that nothing occurs.",
        "Steer into a wall, and into the snake.",
        "Make the snake long, and follow its tail round in a small square. Make sure that the game permits this.",
        "On a phone, swipe to turn. Make sure that the page does not scroll.",
        "On the start screen, make sure that \"Press Enter or tap to start\" blinks, and that your best score shows at the bottom.",
    ],
    "try": [
        "Make the snake go through the walls and come out on the other side, as in <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>.",
        "Add a golden food that shows for some seconds and gives 5 points.",
        "Add walls inside the board, as levels.",
    ],
    "app": "Snake does not use a keyboard, so it works well on a phone.",
}
