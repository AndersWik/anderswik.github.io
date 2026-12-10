"""The tutorial for cluster-pop. Build it with: python3 _scripts/make-tutorial.py cluster-pop"""

SPEC = {
    "slug": "cluster-pop", "number": "16", "title": "Cluster Pop",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "puzzle shooter", "hexagon grid", "flood fill", "bounce",
                 "collision", "SVG sprites", "themes", "particles", "pointer events", "localStorage"],
    "intro": [
        "Pieces hang from the ceiling. Shoot pieces from the launcher at the bottom. When three or more of the same type touch, they pop, and the pieces that no longer hang from the ceiling fall. Each shot that pops nothing fills the danger meter. When the meter is full, the ceiling moves down. If a piece goes below the line, the game is over.",
        "The game has two themes, the ocean and space, with the same rules. The game loop comes from <a href=\"/tutorials/web/paddle/\">Paddle</a>, and the backgrounds that move are like the ones in the <a href=\"/tutorials/web/flying-blenders/\">screensavers</a>. These are the new parts:",
        "<ul><li>A grid of hexagons, made from rows that move half a piece to the side.</li><li>A flood fill that finds a group, and one more flood fill that finds the pieces that hang.</li><li>A shot that bounces off the walls and stops in the nearest empty cell.</li><li>SVG pictures on a canvas, and a theme that changes them.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>cluster-pop.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The game is one canvas, with the level and the score above it, and the danger meter below it. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The canvas is 2 units wide for each 3 units high. With a finger on the canvas, <code>touch-action: none</code> stops the scroll of the page:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: A grid of hexagons", """
            <p>Pieces in a grid of squares touch 4 other pieces. Pieces in a grid of hexagons touch 6, and fill the space better. A simple way to make hexagons is rows of circles. Each odd row moves half a piece to the right, and has one piece less. The rows also go closer together, by the square root of 3 times the radius. These functions give the position of a cell:</p>
            <pre><code class="language-javascript">{{fn:colsIn}}

{{fn:cellX}}

{{fn:cellY}}</code></pre>
            <p>The six neighbours are two in the same row, two above and two below. In an odd row, add 1 to the columns of the cells above and below. This function gives the neighbours of a cell:</p>
            <pre><code class="language-javascript">{{fn:neighbours}}</code></pre>
        """),
        ("Step 3: A new level", """
            <p>A level is rows of random pieces. A random board has few groups, so a piece often copies the type of the piece at its left or above it. Each level has more rows and more types. From level 3, some pieces are rocks. This function makes a level:</p>
            <pre><code class="language-javascript">{{fn:makeLevel}}</code></pre>
        """),
        ("Step 4: Shoot", """
            <p>The angle of the launcher gives the speed of the shot in x and in y. In a canvas, y goes down, so the speed up is negative. This function shoots:</p>
            <pre><code class="language-javascript">{{fn:shoot}}</code></pre>
            <p>The shot is fast. In one frame, it can move more than a piece, and go through a piece. For this reason, the code moves it in small steps, a third of the radius each. At each step, the code looks for a wall, the ceiling and the pieces. This function moves a piece:</p>
            <pre><code class="language-javascript">{{fn:step}}</code></pre>
            <p>A wall makes the speed in x the opposite. The distance for a hit is a little less than two radii. For this reason, a shot can go through a narrow gap.</p>
        """),
        ("Step 5: The nearest empty cell", """
            <p>A shot stops between the cells. It must go into an empty cell that hangs from something. That is a cell on the top row, or a cell next to a piece. This function finds the nearest of these cells:</p>
            <pre><code class="language-javascript">{{fn:nearestCell}}</code></pre>
        """),
        ("Step 6: Find a group", """
            <p>A group is all the pieces of the same type that touch, and the pieces that touch them. A flood fill finds them. It starts with one piece, and adds each neighbour of the same type that is not in the list. The loop continues until no new pieces come. This function finds a group:</p>
            <pre><code class="language-javascript">{{fn:sameKind}}</code></pre>
        """),
        ("Step 7: Pieces that fall", """
            <p>After a pop, some pieces do not hang from the ceiling. To find them, do a flood fill from all the pieces in the top row, without a test for the type. Each piece that the flood fill does not find falls. This function drops the loose pieces:</p>
            <pre><code class="language-javascript">{{fn:dropLoose}}</code></pre>
            <p>A piece that falls receives a small speed up, and then gravity pulls it down. The rocks never pop, but this function also drops them.</p>
        """),
        ("Step 8: After the shot", """
            <p>When the shot stops, the code puts it in the grid and looks for a group. If the group has 3 or more pieces, they pop, and the loose pieces fall. If not, the danger meter fills. When the meter is full, the ceiling moves down one row. This function does all of this:</p>
            <pre><code class="language-javascript">{{fn:land}}</code></pre>
            <p>A wildcard takes the type of the piece that it hits. If it hits the ceiling, it takes the most common type next to it. When no piece that can pop is on the board, the level is complete.</p>
        """),
        ("Step 9: Two themes", """
            <p>Each theme has 8 SVG pictures, in the order of the types. Type 0 is red in both themes, type 1 orange, and so on. For this reason, the game stays fair when you change the theme. This is the list of the themes:</p>
            <pre><code class="language-javascript">{{js:const THEMES|};}}</code></pre>
            <p>A canvas can draw an SVG picture with <code>drawImage</code>, but that is slow in each frame. For this reason, the code draws each picture once on a small canvas, and then draws the small canvas. This function loads the pictures:</p>
            <pre><code class="language-javascript">{{fn:loadSprites}}</code></pre>
            <p>A disc in the color of the type goes behind each picture. Some pictures are small or thin, and the disc makes the types easy to see:</p>
            <pre><code class="language-javascript">{{fn:drawPiece}}</code></pre>
        """),
        ("Step 10: The backgrounds", """
            <p>Each theme has a background that moves. In the ocean, bubbles rise and move from side to side. A sine wave gives the side movement, and a second, faster sine wave changes the shape a little. This function draws a bubble:</p>
            <pre><code class="language-javascript">{{js:function drawBubble|}}}</code></pre>
            <p>In space, four-pointed stars fall at an angle. Near stars are larger and faster, so the sky looks deep. A star is four curves:</p>
            <pre><code class="language-javascript">{{js:function sparkle|}}}</code></pre>
            <p>The background is the first thing that the game draws in each frame. Then the game draws the pieces on top of it.</p>
        """),
        ("Step 11: Aim with a finger", """
            <p>The canvas can have a different size on the screen than in the code. This function changes the position of the pointer to units of the board, and finds the angle to the launcher:</p>
            <pre><code class="language-javascript">{{fn:aimAt}}</code></pre>
            <p>A mouse aims when it moves, and shoots when you click. A finger aims while it is on the screen, and shoots when you lift it. For this reason, you can move your finger until the aim is correct.</p>
        """),
    ],
    "test": [
        "Shoot a piece at two pieces of the same type. Make sure that the three pop.",
        "Pop a group that holds other pieces. Make sure that those pieces fall, and give more points.",
        "Shoot at a wall. Make sure that the shot bounces, and that the dotted guide shows the same path.",
        "Shoot many pieces that do not pop. Make sure that the danger meter fills, and that the ceiling moves down.",
        "Click the theme button during a game. Make sure that the pictures and the background change, but the types stay the same.",
        "Play on a phone. Make sure that you can aim with your finger, and that the page does not scroll.",
    ],
    "try": [
        "Add sounds for a shot, a pop and a fall, with Web Audio.",
        "Add a button that changes the piece in the launcher with the next piece.",
        "Add a third theme with your own SVG pictures.",
        "Give more points for a long fall, or for many pieces in one fall.",
    ],
    "app": "You aim and shoot with one finger, so Cluster Pop works on a phone. The app keeps the pictures of the two themes, so it also works offline.",
}
