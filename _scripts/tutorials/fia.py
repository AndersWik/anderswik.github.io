"""The tutorial for fia. Build it with: python3 _scripts/make-tutorial.py fia"""

SPEC = {
    "slug": "fia", "number": "11", "title": "Fia",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "fia", "dice", "computer player", "ai", "css grid", "empty grid cells", "rotation", "querySelectorAll"],
    "keep_finished": True,
    "intro": [
        "Fia is the Swedish race game on a board in the shape of a plus sign. Each player has four pieces in a corner. They go one time around the 40 circles of the track. Then they go down the middle of their own arm to the four home circles, next to the black circle in the middle.",
        "Roll a 6 to come out, and a 6 gives you one more roll. Land on a piece of a different player to knock it back to its base. Each circle holds one piece, so you can never land on your own piece. The first player with all four pieces home wins.",
        "This is the third game in the family, and almost all the code is ready. The board is a grid that the code turns four times, as in <a href=\"/tutorials/web/ludo/\">Ludo</a>. The rules are the same as in <a href=\"/tutorials/web/pop-and-bump/\">Pop and Bump</a>. There is one piece in each circle, and steps 40 to 43 are home. For this reason, start from your Ludo page. This tutorial is mostly about the plus sign.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>The page is the same as the page of Ludo, with Fia in the title. The colors are in their sequence on a Fia board, clockwise from the top left:</p>
            <pre><code class="language-javascript">const COLORS = ["red", "blue", "green", "yellow"];   // in turn order
            const NAMES = { red: "Red", blue: "Blue", green: "Green", yellow: "Yellow" };</code></pre>
            <p>In <code>MODES</code>, two friends receive red and green, which are opposite each other.</p>
        """),
        ("Step 2: A quarter of the plus sign", """
            <p>The board is 11 by 11 squares. Each arm is 3 squares wide and 4 squares long, and the middle is 3 by 3. Again, the code contains only the part of red, as <code>[row, col]</code>:</p>
            <pre><code class="language-javascript">const SIZE = 11;              // the board is 11 by 11 squares

            const RED_TRACK = [
                [4, 0], [4, 1], [4, 2], [4, 3], [4, 4],   // in along the left arm
                [3, 4], [2, 4], [1, 4], [0, 4],           // up the top arm
                [0, 5]                                    // across its end
            ];
            const RED_HOME = [[5, 1], [5, 2], [5, 3], [5, 4]];
            const RED_BASE = [[0, 0], [0, 1], [1, 0], [1, 1]];
            const MIDDLE = [5, 5];</code></pre>
            <p>Red starts at the end of the left arm, on its upper side. It goes in toward the middle, and up the top arm. After 10 circles, it is across the end of the top arm, at <code>[0, 5]</code>. One more step, <code>[0, 6]</code>, is the start of blue. That is exactly the start of red, turned a quarter. For this reason, the same <code>turn</code> as in Ludo, with <code>SIZE</code> 11, gives the full track:</p>
            <pre><code class="language-javascript">const TRACK_SQUARES = [];
            for (let quarter = 0; quarter &lt; 4; quarter++) {
                RED_TRACK.forEach(function (square) {
                    TRACK_SQUARES.push(turn(square, quarter));
                });
            }</code></pre>
            <p>4 times 10 is the 40 circles of the track. The last circle, <code>[5, 0]</code>, is the end of the left arm. From there, red goes into its home circles down the middle of the arm, <code>RED_HOME</code>.</p>
        """),
        ("Step 3: Squares that are not there", """
            <p>A plus sign does not fill all the grid. Each corner has space for 16 squares, but the board uses only the four squares in the base. <code>squareClasses()</code> starts with each square as <code>""</code>, nothing, and only the circles receive a class:</p>
            <pre><code class="language-javascript">COLORS.forEach(function (color, quarter) {
                RED_TRACK.forEach(function (square) {
                    const [r, c] = turn(square, quarter);
                    classes[r][c] = "circle";
                });
                RED_HOME.forEach(function (square) {
                    const [r, c] = turn(square, quarter);
                    classes[r][c] = "circle home-circle " + color;
                });
                // ...the same for RED_BASE, and the start circle
            });
            classes[MIDDLE[0]][MIDDLE[1]] = "circle middle";</code></pre>
            <p>The empty squares are also <code>&lt;div&gt;</code> elements in the grid. For this reason, all the other elements keep their position. They have no background or border, so you see the board through them. Only <code>.circle</code> draws something:</p>
            <pre><code class="language-css">#board {
                display: grid;
                grid-template-columns: repeat(11, 1fr);
                gap: 3px;
                width: 450px;
                max-width: 100%;
                margin: 0 auto;
                padding: 10px;
                background-color: #f3dfa8;
                border-radius: 12px;
                box-sizing: border-box;
            }

            .circle {
                border-radius: 50%;
                background-color: #ffffff;
                border: 2px solid #5a4a2a;
                box-sizing: border-box;
            }

            .circle.red { background-color: #d93a3a; }
            .circle.middle { background-color: #222222; }</code></pre>
            <p>Bases, home circles and start circles all receive the color of the player in the same way, with the color as a class. The name of the home circles is <code>home-circle</code>, not <code>home</code>. The stylesheet of this site uses <code>.home</code> for a different purpose, and a game page loads the two stylesheets.</p>
        """),
        ("Step 4: The rules from Pop and Bump", """
            <p>These are the numbers of the track:</p>
            <pre><code class="language-javascript">const TRACK = 40;             // circles in the track
            const LAST_ON_TRACK = 39;     // a piece goes 39 steps around the track,
            const LAST = 43;              // then into its home circles: steps 40 to 43</code></pre>
            <p>Copy <code>stepsAfter</code>, <code>canMove</code>, <code>isHome</code>, <code>onlyInBase</code> and <code>scoreMove</code> of the hard computer from Pop and Bump. They use only the number of steps, not the shape of the board. In <code>squareOf</code>, home is now <code>RED_HOME</code>:</p>
            <pre><code class="language-javascript">return turn(RED_HOME[steps - LAST_ON_TRACK - 1], quarterOf(color));</code></pre>
        """),
        ("Step 5: Showing the pieces", """
            <p>Ludo made each square empty with <code>innerHTML = ""</code>. With one piece in each circle, the <code>many</code> class is not necessary. For this reason, the code can find all the pieces and remove them:</p>
            <pre><code class="language-javascript">boardElement.querySelectorAll(".piece").forEach(function (piece) {
                piece.remove();
            });</code></pre>
            <p>A piece on a circle of its own color, for example in its base, is difficult to see. A white border and a small shadow make it easy to see:</p>
            <pre><code class="language-css">.piece {
                width: 75%;
                aspect-ratio: 1;
                border-radius: 50%;
                border: 2px solid #ffffff;
                box-sizing: border-box;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.6);
                background-image: radial-gradient(circle at 35% 35%, rgba(255, 255, 255, 0.6), transparent 45%);
            }</code></pre>
            <p>The rolls, the moves, the knock outs, the turns and the two computers are the same as before. If red moves a random piece against three hard computers, red wins approximately 1 game in 10, not 1 in 4.</p>
        """),
    ],
    "test": [
        "Count the circles. There must be 12 in each arm, the 40 of the track, and the black circle in the middle.",
        "Follow a red piece all the way around. Make sure that it goes into the middle of the left arm. It must not continue to the start of blue.",
        "Select A friend. Make sure that only red and green play.",
        "With a piece on your start circle, roll a 6. Make sure that no new piece can come out.",
        "Make the window narrow. Make sure that the plus sign becomes smaller.",
    ],
    "try": [
        "Fia med knuff has the die in a bubble that you push. Put the bubble from Pop and Bump on the black circle in the middle.",
        "In some rules, a piece can also come out with a 1. Change <code>canMove</code>.",
        "In some rules, you cannot jump over your own pieces in the home circles. Add that to <code>canMove</code>.",
        "Make it possible for the human to select a color.",
    ],
    "app": "Fia does not use a keyboard, so it works well on a phone.",
}
