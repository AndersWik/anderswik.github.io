"""The tutorial for magic-cube. Build it with: python3 _scripts/make-tutorial.py magic-cube"""

SPEC = {
    "slug": "magic-cube", "number": "08", "title": "Magic Cube",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "puzzle", "3D", "CSS 3D transforms", "matrix3d", "preserve-3d", "perspective",
                 "rotation matrix", "cross product", "pointer events", "shuffle", "localStorage"],
    "intro": [
        "A cube of 3 by 3 by 3 small cubes has a colored sticker on each outer side. Turn the layers until each face of the cube has one color. Drag on the background to spin the cube, and drag on a sticker to turn its layer.",
        "The game is in 3D, but it does not use a canvas or WebGL. Each small cube is a <code>div</code> with six sides, and CSS 3D transforms put them in place. The browser draws the 3D. These are the new parts:",
        "<ul><li>CSS 3D: <code>perspective</code>, <code>preserve-3d</code> and <code>matrix3d</code>.</li><li>Rotation matrices that keep the position and the turn of each small cube.</li><li>A drag on a sticker that becomes a turn of the correct layer.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>magic-cube.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The JavaScript adds the small cubes to the empty <code>div</code>. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The scene is the window into 3D. <code>perspective</code> makes the near parts larger than the far parts. All the scene is the place to drag, so <code>touch-action: none</code> stops the scroll of the page on a phone. This is the CSS for the scene:</p>
            <pre><code class="language-css">{{css:.scene}}</code></pre>
            <p>The cube is a point in the middle of the scene. <code>preserve-3d</code> keeps its children in 3D. Without it, the browser makes them flat. This is the CSS for the cube:</p>
            <pre><code class="language-css">{{css:.cube}}</code></pre>
        """),
        ("Step 2: The small cubes", """
            <p>The axes are those of CSS. x goes to the right, y goes down, and z comes towards you. Each small cube has a position, with x, y and z from -1 to 1. There are 26 small cubes, because nobody sees the cube in the middle. Each small cube has six sides. Only a side on the outside of the cube has a sticker. This function makes the cube:</p>
            <pre><code class="language-javascript">{{fn:makeCube}}</code></pre>
            <p>The CSS puts each side in place with a rotation and <code>translateZ</code>. For example, the right side is <code>rotateY(90deg) translateZ(calc(var(--s) / 2))</code>. A side is black, and the sticker is a smaller square on it:</p>
            <pre><code class="language-css">{{css:.face}}

{{css:.sticker}}</code></pre>
        """),
        ("Step 3: Rotation matrices", """
            <p>A rotation matrix is 3 rows of 3 numbers. It turns a point round an axis. These are the usual rotation matrices for the three axes:</p>
            <pre><code class="language-javascript">{{fn:rotation}}</code></pre>
            <p>Each small cube has a rotation matrix and a position. CSS <code>matrix3d</code> takes both together, as 16 numbers. The numbers go column by column, and the position is the last column. This function makes the CSS value:</p>
            <pre><code class="language-javascript">{{fn:matrix3d}}</code></pre>
        """),
        ("Step 4: A turn in the model", """
            <p>A turn moves the 9 small cubes of one layer by a quarter turn round an axis. The layer is all the small cubes with the same x, the same y or the same z. Each small cube in the layer moves to a new position, and turns with the layer. This function makes a turn:</p>
            <pre><code class="language-javascript">{{fn:applyTurn}}</code></pre>
            <p>The sine and cosine of 90 degrees are not exactly 0 and 1 in JavaScript. <code>Math.round</code> makes the numbers exact again. Without it, small errors add up after many turns.</p>
        """),
        ("Step 5: A solved cube", """
            <p>The rotation of a small cube shows where each sticker faces now. The cube is complete when all the stickers that face the same direction have the same color. This function finds if the cube is complete:</p>
            <pre><code class="language-javascript">{{fn:isSolved}}</code></pre>
            <p>This test does not look at the positions. For this reason, it also works when you turn a middle layer, and the centers move.</p>
        """),
        ("Step 6: A cube that you can always solve", """
            <p>As in the <a href="/tutorials/web/fifteen-puzzle/">15 Puzzle</a>, the game does not put the stickers in a random order. It starts with a solved cube, and makes 25 random turns of the outer layers. Each turn can go back, so you can solve each cube. This function shuffles the cube:</p>
            <pre><code class="language-javascript">{{fn:shuffle}}</code></pre>
            <p>Two turns after each other never use the same axis. If they do, they can cancel each other.</p>
        """),
        ("Step 7: Turns that move", """
            <p>A turn takes 0.2 seconds. During the turn, the model does not change. The function <code>render</code> adds an extra rotation to the small cubes of the layer. This function draws the cube:</p>
            <pre><code class="language-javascript">{{fn:render}}</code></pre>
            <p>When the time is complete, <code>applyTurn</code> changes the model, and the extra rotation becomes 0. The turns that you start during a turn wait in a list. This function moves the turn forward each frame:</p>
            <pre><code class="language-javascript">{{fn:animate}}</code></pre>
        """),
        ("Step 8: Spin the cube", """
            <p>The view is one more rotation matrix, for all the cube. A drag to the right turns it round the y axis of the screen. A drag down turns it round the x axis of the screen. The new rotation goes in front of the old view, so the cube always turns as the screen shows it. This function moves the drag:</p>
            <pre><code class="language-javascript">{{fn:onPointerMove}}</code></pre>
            <p>After many small rotations, the numbers of the view are not exact. The function <code>straighten</code> makes the rows of the matrix square to each other, and of length 1 again.</p>
        """),
        ("Step 9: Drag a sticker", """
            <p>When you drag on a sticker, the game must find the correct layer and direction. The code does this in four parts:</p>
            <ol>
            <li>It finds the direction that the sticker faces now.</li>
            <li>It looks at the two axes along the sticker. The view matrix shows where each axis points on the screen. The axis most like the drag is the direction of the move.</li>
            <li>A sticker that moves along this direction turns round a third axis. The cross product of the two directions gives that axis.</li>
            <li>The layer is all the small cubes with the same value on that axis as the sticker.</li>
            </ol>
            <p>This function changes a drag into a turn:</p>
            <pre><code class="language-javascript">{{fn:turnByDrag}}</code></pre>
        """),
        ("Step 10: The keys", """
            <p>Each letter turns one face clockwise, as you see it from the outside of the cube. The list gives the axis, the layer and the direction for each letter:</p>
            <pre><code class="language-javascript">{{js:const KEYS|};}}</code></pre>
            <p>With Shift, the direction changes to the other direction. This listener reads the keys:</p>
            <pre><code class="language-javascript">{{js:document.addEventListener("keydown"|});}}</code></pre>
        """),
    ],
    "test": [
        "Drag on the background in all directions. Make sure that the cube spins as you drag, also when it is upside down.",
        "Drag on a sticker to the left, to the right, up and down. Make sure that the layer turns in the direction of the drag.",
        "Drag on a sticker in the middle of a face. Make sure that the middle layer turns.",
        "Push F four times. Make sure that the cube is the same as before.",
        "Make a test that turns a solved cube 30 times. Then it makes the same turns back, in the opposite order. Make sure that isSolved gives true.",
        "Open the game on a phone. Make sure that a drag spins the cube and does not scroll the page.",
    ],
    "try": [
        "Add a button that solves the cube. Keep a list of all the turns from the shuffle and the player. Make them back in the opposite order.",
        "Add a clock that starts at the first turn.",
        "Make a cube of 2 by 2 by 2. Change the positions to -0.5 and 0.5, and make sure that the layers still work.",
        "Make the layer follow your finger during the drag. When you lift the finger, turn it to the nearest quarter turn.",
    ],
    "app": "You play Magic Cube with drags, so it works on a phone.",
}
