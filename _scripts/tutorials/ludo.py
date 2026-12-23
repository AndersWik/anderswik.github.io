"""The tutorial for ludo. Build it with: python3 _scripts/make-tutorial.py ludo"""

SPEC = {
    "slug": "ludo", "number": "09", "title": "Ludo",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "ludo", "fia", "dice", "computer player", "ai", "random", "score", "rotation", "css grid", "setTimeout"],
    "keep_finished": True,
    "intro": [
        "Two or four players each have four pieces in their base, in a corner of the board. Roll the die. Move a piece that number of squares clockwise around the board. Then move it up your own colored lane into the middle. You must have a 6 to bring a piece out.",
        "If you land on a piece of a different player, that piece goes back to its base. A 6 gives you one more roll. You must have the exact number to go into the middle. The first player with all four pieces in the middle wins. In Sweden, the name of the game is Fia, or Fia med knuff.",
        "The board is a grid of squares, as in <a href=\"/tutorials/web/reversi/\">Reversi</a>. The computer takes turns as in <a href=\"/tutorials/web/reversi-ai/\">Reversi vs computer</a>. The new parts are:",
        "<ul><li>A board from one quarter that the code turns.</li><li>One number for the position of a piece.</li><li>A computer for a game with dice.</li></ul>",
        "Minimax cannot look ahead when the dice are unknown. For this reason, the hard computer gives points to each move.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>ludo.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Ludo&lt;/h1&gt;
            &lt;div id="board"&gt;&lt;/div&gt;
            &lt;div class="dice-row"&gt;
              &lt;span id="die" aria-hidden="true"&gt;&lt;/span&gt;
              &lt;button type="button" id="roll"&gt;Roll&lt;/button&gt;
            &lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;p id="message"&gt;&lt;/p&gt;
            &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;
            &lt;p&gt;
              &lt;label for="mode"&gt;Play against:&lt;/label&gt;
              &lt;select id="mode"&gt;
                &lt;option value="easy" selected&gt;Three computers (easy)&lt;/option&gt;
                &lt;option value="hard"&gt;Three computers (hard)&lt;/option&gt;
                &lt;option value="pvp"&gt;A friend&lt;/option&gt;
                &lt;option value="pvp4"&gt;Three friends&lt;/option&gt;
              &lt;/select&gt;
            &lt;/p&gt;</code></pre>
            <p>The die is a single character. Unicode has one character for each side of a die, ⚀ ⚁ ⚂ ⚃ ⚄ ⚅. <code>aria-hidden</code> hides it from screen readers, because the status text shows the roll.</p>
        """),
        ("Step 2: One quarter of the board", """
            <p>The board is 15 by 15 squares. Each color has a 6 by 6 base in a corner, and the track goes around the cross in the middle. It is slow to write all 52 track squares by hand, and errors are easy. But the board looks the same from each side. Turn it a quarter, and the part of red goes exactly on the part of green. For this reason, the code contains only the part of red:</p>
            <pre><code class="language-javascript">const RED_TRACK = [
                [6, 1], [6, 2], [6, 3], [6, 4], [6, 5],           // out from the start
                [5, 6], [4, 6], [3, 6], [2, 6], [1, 6], [0, 6],   // up
                [0, 7], [0, 8]                                    // across the top
            ];
            const RED_LANE = [[7, 1], [7, 2], [7, 3], [7, 4], [7, 5], [7, 6]];
            const RED_BASE = [[1, 1], [1, 4], [4, 1], [4, 4]];</code></pre>
            <p>Each square is <code>[row, col]</code>. Red starts at row 6, column 1, and goes right and then up. <code>RED_LANE</code> is the own lane of red into the middle. <code>RED_BASE</code> is the four places in the base where the pieces wait.</p>
            <p>One line turns a square a quarter clockwise around the middle of the board:</p>
            <pre><code class="language-javascript">function turn([row, col], times) {
                for (let i = 0; i &lt; times; i++) {
                    [row, col] = [col, SIZE - 1 - row];
                }
                return [row, col];
            }</code></pre>
            <p>Use it on the start square of red. <code>turn([6, 1], 1)</code> is <code>[1, 8]</code>, which is the start of green at the top. The column becomes the row. The row, counted from the other side, becomes the column. Now the full track is the 13 squares of red, turned 0, 1, 2 and 3 times:</p>
            <pre><code class="language-javascript">const TRACK_SQUARES = [];
            for (let quarter = 0; quarter &lt; 4; quarter++) {
                RED_TRACK.forEach(function (square) {
                    TRACK_SQUARES.push(turn(square, quarter));
                });
            }</code></pre>
            <p>The list has the colors in clockwise sequence, <code>const COLORS = ["red", "green", "yellow", "blue"]</code>. For this reason, the position of a color in that list is also the number of quarter turns for its part of the board. It is 0 for red, 1 for green, and so on.</p>
        """),
        ("Step 3: Drawing the board", """
            <p>As in Reversi, the board is a CSS grid of <code>&lt;div&gt;</code> squares. Here it has 15 columns with a thin gap:</p>
            <pre><code class="language-css">#board {
                display: grid;
                grid-template-columns: repeat(15, 1fr);
                gap: 1px;
                width: 450px;
                max-width: 100%;
                margin: 0 auto;
                padding: 1px;
                background-color: #555555;
                box-sizing: border-box;
            }</code></pre>
            <p>Each square has class names that identify it, for example <code>"base red"</code>, <code>"track"</code> or <code>"lane green"</code>. <code>squareClasses()</code> starts with each square as <code>"middle"</code>. Then it paints the base, track, lane and start square of each color on top, turned to the quarter of that color:</p>
            <pre><code class="language-javascript">COLORS.forEach(function (color, quarter) {
                for (let row = 0; row &lt; 6; row++) {
                    for (let col = 0; col &lt; 6; col++) {
                        const [r, c] = turn([row, col], quarter);
                        classes[r][c] = "base " + color;
                    }
                }
                // ...the same for RED_BASE, RED_TRACK and RED_LANE
            });</code></pre>
            <p>The squares that stay <code>"middle"</code> are the squares in the center. The CSS gives the colors. They are light for the bases and lanes, and strong for the start squares:</p>
            <pre><code class="language-css">.base.red, .lane.red { background-color: #f4b4b4; }
            .start.red { background-color: #d93a3a; }
            .middle { background-color: #444444; }</code></pre>
            <p>The places in the base have a white circle. A <code>radial-gradient</code> that goes from white to transparent draws a circle without more elements:</p>
            <pre><code class="language-css">.slot {
                background-image: radial-gradient(circle, #ffffff 60%, transparent 62%);
            }</code></pre>
        """),
        ("Step 4: A piece is only a number", """
            <p>This is the state:</p>
            <pre><code class="language-javascript">const TRACK = 52;             // squares in the track around the board
            const LAST_ON_TRACK = 50;     // a piece goes 50 steps on the track,
            const HOME = 56;              // then 6 more up its lane, into the middle
            const BASE = -1;              // a piece that hasn't come out yet

            let pieces = {};      // pieces.red = [BASE, BASE, BASE, BASE]: steps gone</code></pre>
            <p>The code does not keep the position of a piece on the board. It keeps the number of steps from the start square of the piece. This is -1 in the base, 0 on the start square, 50 on the last track square before its lane, and 56 in the middle. This makes the rules simple. To move, add the die. A piece is home when it is at 56.</p>
            <p>Only <code>squareOf</code> finds the square on the board:</p>
            <pre><code class="language-javascript">function trackIndex(color, steps) {
                return (quarterOf(color) * RED_TRACK.length + steps) % TRACK;
            }

            function squareOf(color, index) {
                const steps = pieces[color][index];
                if (steps === BASE) {
                    return turn(RED_BASE[index], quarterOf(color));
                }
                if (steps &lt;= LAST_ON_TRACK) {
                    return TRACK_SQUARES[trackIndex(color, steps)];
                }
                return turn(RED_LANE[steps - LAST_ON_TRACK - 1], quarterOf(color));
            }</code></pre>
            <p><code>trackIndex</code> changes the steps of a color into a square on the shared track. Green starts 13 squares after red, so step 0 of green is track square 13. The <code>% TRACK</code> goes back to 0 after square 51. Two pieces of different colors are on the same square when their <code>trackIndex</code> is the same. With this, the code finds a piece to knock out.</p>
        """),
        ("Step 5: Which pieces can move?", """
            <p>This function finds the pieces that can move:</p>
            <pre><code class="language-javascript">function canMove(color, index, number) {
                const steps = pieces[color][index];
                if (steps === BASE) {
                    return number === 6;
                }
                return steps + number &lt;= HOME;   // you need the exact number to get home
            }

            function movablePieces(color, number) {
                return [0, 1, 2, 3].filter(function (index) {
                    return canMove(color, index, number);
                });
            }</code></pre>
            <p>A piece in the base must have a 6. All other pieces can move if they do not go past the middle. A piece that is home, at 56, can never move again, because 56 plus any number is more than 56.</p>
        """),
        ("Step 6: Roll the die", """
            <p>This function rolls the die:</p>
            <pre><code class="language-javascript">function roll() {
                if (winner || dice !== null) {
                    return;
                }
                const color = current();
                const number = Math.floor(Math.random() * 6) + 1;
                dieElement.textContent = DIE_FACES[number - 1];
                dieElement.className = color;
                triesLeft--;
                messageText.textContent = "";
                if (movablePieces(color, number).length &gt; 0) {
                    dice = number;
                    update();
                } else if (triesLeft &gt; 0) {
                    messageText.textContent = NAMES[color] + " rolled " + number + ". Try again!";
                    update();
                } else {
                    messageText.textContent = NAMES[color] + " rolled " + number + " and can't move.";
                    nextPlayer();
                }
            }</code></pre>
            <p><code>dice</code> is the number that waits for a move. It is <code>null</code> when it is time to roll. For this reason, you cannot roll two times. If no piece can move, the turn ends. But at the start, with all your pieces in the base, it takes a long time to roll a 6. For this reason, a player with nothing on the board can roll three times:</p>
            <pre><code class="language-javascript">function startTurn() {
                dice = null;
                triesLeft = onlyInBase(current()) ? 3 : 1;
                update();
            }</code></pre>
        """),
        ("Step 7: Move and knock out", """
            <p>This function moves a piece:</p>
            <pre><code class="language-javascript">function move(index) {
                const color = current();
                if (winner || dice === null || !canMove(color, index, dice)) {
                    return;
                }
                const steps = pieces[color][index];
                const to = steps === BASE ? 0 : steps + dice;
                pieces[color][index] = to;
                messageText.textContent = "";

                // Knock out the other players' pieces on the square.
                if (to &lt;= LAST_ON_TRACK) {
                    piecesOn(trackIndex(color, to), color).forEach(function ([other, otherIndex]) {
                        pieces[other][otherIndex] = BASE;
                        messageText.textContent = NAMES[color] + " knocks " + NAMES[other] + " back to base!";
                    });
                }

                if (pieces[color].every(function (s) { return s === HOME; })) {
                    winner = color;
                    dice = null;
                    update();
                } else if (dice === 6) {
                    messageText.textContent += " " + NAMES[color] + " rolled a 6 and goes again.";
                    messageText.textContent = messageText.textContent.trim();
                    startTurn();
                } else {
                    nextPlayer();
                }
            }</code></pre>
            <p>A piece from the base goes to step 0, its start square. All other pieces add the die. <code>piecesOn</code> finds the pieces of the other players with the same <code>trackIndex</code>, and they go back to <code>BASE</code>. Pieces in a lane are never knocked out, because only one color can go there. After a 6, <code>startTurn()</code> without <code>nextPlayer()</code> gives the same player a new roll.</p>
            <p>To move, you click a square. <code>clickSquare</code> looks for one of your pieces that can move, and is on that square:</p>
            <pre><code class="language-javascript">const index = movablePieces(color, dice).find(function (i) {
                const [r, c] = squareOf(color, i);
                return r === row &amp;&amp; c === col;
            });</code></pre>
        """),
        ("Step 8: Show the pieces", """
            <p><code>show()</code> makes each square empty, and puts a <code>&lt;div class="piece red"&gt;</code> on the square of each piece. The pieces that you can move also have the class <code>movable</code>, which makes them blink:</p>
            <pre><code class="language-css">.piece.movable {
                cursor: pointer;
                box-shadow: 0 0 0 3px #ffffff, 0 0 0 5px #222222;
                animation: blink 0.8s ease-in-out infinite alternate;
            }

            @keyframes blink {
                to { box-shadow: 0 0 0 1px #ffffff, 0 0 0 2px #222222; }
            }</code></pre>
            <p>Two of your pieces can be on the same square. Then the square has the class <code>many</code>, which makes the pieces smaller. With <code>flex-wrap</code> on the square, up to four pieces fit as two rows of two.</p>
        """),
        ("Step 9: The players of the colors", """
            <p>This list gives the players for each choice:</p>
            <pre><code class="language-javascript">const MODES = {
                easy: { red: "human", green: "easy", yellow: "easy", blue: "easy" },
                hard: { red: "human", green: "hard", yellow: "hard", blue: "hard" },
                pvp: { red: "human", yellow: "human" },
                pvp4: { red: "human", green: "human", yellow: "human", blue: "human" }
            };</code></pre>
            <p>Each choice in the drop-down list gives the player of each color. A color that is not in the list is not in the game. Two friends play red and yellow, which are opposite each other. <code>newGame</code> selects the players from the list:</p>
            <pre><code class="language-javascript">players = COLORS.filter(function (color) {
                return MODES[modeSelect.value][color];
            });</code></pre>
            <p>You can add a different type of game, for example two humans against two computers. Add one more line here, and one more option in the list.</p>
        """),
        ("Step 10: The turn of the computer", """
            <p>This function changes the page, and starts the next step of the computer:</p>
            <pre><code class="language-javascript">function update() {
                show();
                if (isComputersTurn()) {
                    computerTimer = setTimeout(computerStep, COMPUTER_DELAY);
                }
            }

            function computerStep() {
                if (dice === null) {
                    roll();
                    return;
                }
                // ...pick a piece and move it
            }</code></pre>
            <p>In Reversi, the computer did all its turn at the same time. In Ludo, a turn has two steps, roll and then move. After a 6, there is one more roll.</p>
            <p>For this reason, the computer does one step at a time. All the code that changes the game ends with <code>update()</code>. While it is the turn of the computer, <code>update()</code> sets a timer for the next step. For this reason, you can see each roll and each move. As before, <code>newGame</code> starts with <code>clearTimeout(computerTimer)</code>.</p>
            <p>The easy computer moves a random piece:</p>
            <pre><code class="language-javascript">const choices = movablePieces(color, dice);
            let best = choices[Math.floor(Math.random() * choices.length)];</code></pre>
        """),
        ("Step 11: The hard computer", """
            <p>In Reversi, the hard computer looked ahead with minimax. That does not work well here. The next move comes from a die that is unknown. For this reason, the hard computer looks at each move that it can make now, and gives it points:</p>
            <pre><code class="language-javascript">function scoreMove(color, index) {
                const from = pieces[color][index];
                const to = from === BASE ? 0 : from + dice;
                let score = to;                       // further along is better
                if (from === BASE) {
                    score += 40;                      // a new piece out
                }
                if (to === HOME) {
                    score += 50;                      // a piece home
                }
                if (from &lt;= LAST_ON_TRACK &amp;&amp; to &gt; LAST_ON_TRACK) {
                    score += 30;                      // into the lane, nobody can hit it there
                }
                if (to &lt;= LAST_ON_TRACK) {
                    score += 60 * piecesOn(trackIndex(color, to), color).length;   // knock out
                    if (canBeHit(color, to)) {
                        score -= 40;                  // don't stop where you can be hit
                    }
                }
                if (from !== BASE &amp;&amp; from &lt;= LAST_ON_TRACK &amp;&amp; canBeHit(color, from)) {
                    score += 20;                      // run away
                }
                return score;
            }</code></pre>
            <p>The move with the most points wins. The numbers are an estimate of the important things. You can change them to make the computer play differently.</p>
            <p><code>canBeHit</code> finds if a different player can land on a square with one roll. For each of their pieces on the track, it counts the squares between the piece and the square:</p>
            <pre><code class="language-javascript">const distance = (where - trackIndex(other, otherSteps) + TRACK) % TRACK;
            return distance &gt;= 1 &amp;&amp; distance &lt;= 6 &amp;&amp; otherSteps + distance &lt;= LAST_ON_TRACK;</code></pre>
            <p>If there are 1 to 6 squares between them, one roll can go to the square. The code adds <code>TRACK</code> before <code>%</code>. This keeps the number positive when the track goes from square 51 to 0. The last part makes sure that the piece does not go into its own lane before the square. A piece in the base can hit its own start square with a 6, so that also counts.</p>
            <p>To test it, make red move a random piece against three hard computers. Then red wins approximately 1 game in 25, not 1 in 4.</p>
        """),
    ],
    "test": [
        "Roll until you have a 6. Make sure that a piece comes out, and that you roll again.",
        "With all pieces in the base, make sure that you can roll three times.",
        "Land on a piece of a computer. Make sure that it goes back to its base.",
        "Move a piece near the middle, and roll too much. Make sure that it cannot move.",
        "Select A friend. Make sure that only red and yellow play.",
        "While a computer plays, push New game.",
    ],
    "try": [
        "Many rules have safe squares, frequently with a star, where other pieces cannot knock out a piece. Add a list of safe track squares, and use it in <code>move</code> and <code>canBeHit</code>.",
        "In some rules, three 6s in a row send your piece back to base. Count the 6s in <code>move</code>.",
        "Make the hard computer not leave a piece alone directly in front of the base of a different player.",
        "Add a mode with two humans against two computers.",
    ],
    "app": "Ludo does not use a keyboard, so it works well on a phone.",
    "app_more": "On this site, one line in each list makes the game into an app and an extension.",
}
