"""The tutorial for fia. Build it with: python3 _scripts/make-tutorial.py fia"""

SPEC = {
    "slug": "fia", "number": "11", "title": "Fia",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "fia", "dice", "computer player", "ai", "css grid", "empty grid cells", "rotation", "querySelectorAll"],
    "keep_finished": True,
    "intro": [
        "Fia is the Swedish race game on a board shaped like a plus sign. Each player has four pieces in a corner. They go once around the 40 circles of the track, and then down the middle of their own arm to the four home circles next to the black circle in the middle. Roll a 6 to come out, and a 6 gives you another roll. Land on another player's piece to knock it back to its base. Every circle holds one piece, so you can never land on your own. The first player with all four pieces home wins.",
        "This is the third game in the family, and almost everything is already done. The board is a grid turned four times, like in <a href=\"/tutorials/web/ludo/\">Ludo</a>. The rules are the ones from <a href=\"/tutorials/web/pop-and-bump/\">Pop and Bump</a>: one piece per circle, and steps 40 to 43 are home. So start from your Ludo page, and this tutorial is mostly about drawing the plus sign.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>The page is the same as Ludo's, with Fia in the title. The colors are in the order they come on a Fia board, going clockwise from the top left:</p>
            <pre><code class="language-javascript">const COLORS = ["red", "blue", "green", "yellow"];   // in turn order
            const NAMES = { red: "Red", blue: "Blue", green: "Green", yellow: "Yellow" };</code></pre>
            <p>In <code>MODES</code>, two friends get red and green, which sit across from each other.</p>
        """),
        ("Step 2: A quarter of the plus sign", """
            <p>The board is 11 by 11 squares. Each arm is 3 squares wide and 4 long, and the middle is 3 by 3. Again, we only write down red's part, as <code>[row, col]</code>:</p>
            <pre><code class="language-javascript">const SIZE = 11;              // the board is 11 by 11 squares

            const RED_TRACK = [
                [4, 0], [4, 1], [4, 2], [4, 3], [4, 4],   // in along the left arm
                [3, 4], [2, 4], [1, 4], [0, 4],           // up the top arm
                [0, 5]                                    // across its end
            ];
            const RED_HOME = [[5, 1], [5, 2], [5, 3], [5, 4]];
            const RED_BASE = [[0, 0], [0, 1], [1, 0], [1, 1]];
            const MIDDLE = [5, 5];</code></pre>
            <p>Red starts at the end of the left arm, on its upper side, and walks in towards the middle and up the top arm. After 10 circles it is across the end of the top arm, at <code>[0, 5]</code>. One more step, <code>[0, 6]</code>, is blue's start: exactly red's start turned a quarter. So the same <code>turn</code> as in Ludo, with <code>SIZE</code> 11, gives the whole track:</p>
            <pre><code class="language-javascript">const TRACK_SQUARES = [];
            for (let quarter = 0; quarter &lt; 4; quarter++) {
                RED_TRACK.forEach(function (square) {
                    TRACK_SQUARES.push(turn(square, quarter));
                });
            }</code></pre>
            <p>4 times 10 is the 40 circles of the track. The last one, <code>[5, 0]</code>, is the end of the left arm, and from there red goes into its home circles down the middle of the arm, <code>RED_HOME</code>.</p>
        """),
        ("Step 3: Squares that are not there", """
            <p>A plus sign doesn't fill the whole grid. The corners have room for 16 squares each, but only the four in the base are used. <code>squareClasses()</code> starts with every square as <code>""</code>, nothing, and only the circles get a class:</p>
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
            <p>The empty squares are still <code>&lt;div&gt;</code>s in the grid, so everything else keeps its place. They just have no background or border, so you see the board through them. Only <code>.circle</code> draws something:</p>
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
            <p>Bases, home circles and start circles all get the player's color the same way, with the color as a class. The home circles are called <code>home-circle</code>, not <code>home</code>: this site's own stylesheet already uses <code>.home</code> for something else, and a game page loads both.</p>
        """),
        ("Step 4: The rules from Pop and Bump", """
            <pre><code class="language-javascript">const TRACK = 40;             // circles in the track
            const LAST_ON_TRACK = 39;     // a piece goes 39 steps around the track,
            const LAST = 43;              // then into its home circles: steps 40 to 43</code></pre>
            <p>Copy <code>stepsAfter</code>, <code>canMove</code>, <code>isHome</code>, <code>onlyInBase</code> and the hard computer's <code>scoreMove</code> from Pop and Bump. They don't know if the board is round or a plus sign, only how many steps there are. In <code>squareOf</code>, home is now <code>RED_HOME</code>:</p>
            <pre><code class="language-javascript">return turn(RED_HOME[steps - LAST_ON_TRACK - 1], quarterOf(color));</code></pre>
        """),
        ("Step 5: Showing the pieces", """
            <p>Ludo emptied every square with <code>innerHTML = ""</code>. With one piece per circle, we never need the <code>many</code> class, so we can simply find all the pieces and take them away:</p>
            <pre><code class="language-javascript">boardElement.querySelectorAll(".piece").forEach(function (piece) {
                piece.remove();
            });</code></pre>
            <p>A piece on a circle of its own color, like in its base, would be hard to see. A white border and a small shadow make it stand out:</p>
            <pre><code class="language-css">.piece {
                width: 75%;
                aspect-ratio: 1;
                border-radius: 50%;
                border: 2px solid #ffffff;
                box-sizing: border-box;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.6);
                background-image: radial-gradient(circle at 35% 35%, rgba(255, 255, 255, 0.6), transparent 45%);
            }</code></pre>
            <p>Rolling, moving, knocking out, taking turns and both computers are the same as before. If red moves a random piece against three hard computers, red wins about 1 game in 10, instead of 1 in 4.</p>
        """),
    ],
    "test": [
        "Count the circles: 12 in each arm, the 40 of the track, and the black one in the middle.",
        "Follow a red piece all the way around. It should turn into the middle of the left arm, not go on to blue's start.",
        "Choose A friend: only red and green play.",
        "With a piece on your start circle, roll a 6: no new piece can come out.",
        "Make the window narrow, and see the plus sign get smaller.",
    ],
    "try": [
        "Fia med knuff has the die in a bubble you press. Put the bubble from Pop and Bump on the black circle in the middle.",
        "Some play that a 1 also lets a piece come out. Change <code>canMove</code>.",
        "Some play that you may not jump over your own pieces in the home circles. Add that to <code>canMove</code>.",
        "Let the human choose which color to play.",
    ],
    "app": "Fia needs no keyboard, so it works well on a phone.",
}
