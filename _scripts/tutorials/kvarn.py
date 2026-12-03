"""The tutorial for kvarn. Build it with: python3 _scripts/make-tutorial.py kvarn"""

SPEC = {
    "slug": "kvarn", "number": "06", "title": "Kvarn",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "\"nine men's morris\"", "canvas", "computer player", "ai", "minimax", "undo", "rules", "click on canvas"],
    "keep_finished": True,
    "intro": [
        "Kvarn, or Nine Men's Morris, is a very old board game. Each player has nine pieces. First, the players put them in turn on the 24 points of the board. Three of your pieces on one line are a <strong>mill</strong>. Then you remove one piece of the other player.",
        "When all the pieces are on the board, the players in turn move a piece along a line to an empty point next to it. With only three pieces, you can jump to any empty point. You lose when you have fewer than three pieces, or when you cannot move.",
        "The game has more rules than <a href=\"/tutorials/web/four-in-a-row/\">Four in a Row</a>, but the code has the same parts. These are a list that holds the board, functions for the rules, and a computer that uses <a href=\"/tutorials/web/four-in-a-row-ai/\">minimax</a> to look ahead. The new parts are a board on a canvas with clicks, and turns of more than one step.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>kvarn.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is a canvas, and the other parts are the same as in Four in a Row vs computer. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;h1&gt;Kvarn&lt;/h1&gt;
            &lt;canvas id="gameCanvas" width="600" height="600"&gt;&lt;/canvas&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;
            &lt;p&gt;
              &lt;label for="mode"&gt;Play against:&lt;/label&gt;
              &lt;select id="mode"&gt;
                &lt;option value="pvp"&gt;A friend&lt;/option&gt;
                &lt;option value="easy" selected&gt;The computer (easy)&lt;/option&gt;
                &lt;option value="hard"&gt;The computer (hard)&lt;/option&gt;
              &lt;/select&gt;
            &lt;/p&gt;</code></pre>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            canvas {
                display: block;
                max-width: 100%;
                height: auto;
                margin: 0 auto;
                cursor: pointer;
            }

            #status {
                font-size: 18px;
                min-height: 1.5em;
            }</code></pre>
        """),
        ("Step 2: The board as data", """
            <p>The board is three squares, one in the other, with lines that join the middles of their sides. This fits on a 7 by 7 grid. For this reason, the code writes each point as <code>[column, row]</code> on that grid:</p>
            <pre><code class="language-javascript">const POINTS = [
                [0, 0], [3, 0], [6, 0],
                [1, 1], [3, 1], [5, 1],
                [2, 2], [3, 2], [4, 2],
                [0, 3], [1, 3], [2, 3], [4, 3], [5, 3], [6, 3],
                [2, 4], [3, 4], [4, 4],
                [1, 5], [3, 5], [5, 5],
                [0, 6], [3, 6], [6, 6]
            ];</code></pre>
            <p>In this form, the code looks like the board. Point 0 is the top left corner. Point 4 is the middle of the top side of the middle square. Point 23 is the bottom right corner. The other code uses only the numbers 0 to 23.</p>
            <p>Then the code lists each line of three points on the board. These are the mills:</p>
            <pre><code class="language-javascript">const MILLS = [
                [0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11],
                [12, 13, 14], [15, 16, 17], [18, 19, 20], [21, 22, 23],
                [0, 9, 21], [3, 10, 18], [6, 11, 15], [1, 4, 7],
                [16, 19, 22], [8, 12, 17], [5, 13, 20], [2, 14, 23]
            ];</code></pre>
            <p>The first eight lines go across, and the last eight go down. A third list for the points that are next to each other is not necessary. Along a mill, the middle point is next to the two ends. For this reason, the code can calculate the neighbors:</p>
            <pre><code class="language-javascript">const NEIGHBORS = POINTS.map(function () {
                return [];
            });
            MILLS.forEach(function ([a, b, c]) {
                NEIGHBORS[a].push(b);
                NEIGHBORS[b].push(a, c);
                NEIGHBORS[c].push(b);
            });</code></pre>
            <p>Now <code>NEIGHBORS[4]</code> is <code>[3, 5, 1, 7]</code>. The first version of this game had a list of all 32 connections, typed by hand, next to the mills. That is two times as many numbers that must be correct.</p>
        """),
        ("Step 3: The state", """
            <p>This is the state:</p>
            <pre><code class="language-javascript">let board = [];        // board[point]: null, "red" or "blue"
            let toPlace = {};      // pieces each player has left to place
            let player = "red";    // whose turn it is
            let selected = null;   // the point of the piece picked up to move
            let removing = false;  // true after a mill, until a piece is removed
            let winner = null;</code></pre>
            <p>The first version kept the game in CSS classes on 24 <code>&lt;div&gt;</code> elements. It used <code>classList.contains("player1")</code> to find the content of a point. When the game is in a plain list, and the code only draws it, all the other code is simpler. This is most important for the computer player, which examines thousands of boards that never show.</p>
        """),
        ("Step 4: The rules", """
            <p>Each of these small functions answers one question about the board:</p>
            <pre><code class="language-javascript">function inMill(point, who) {
                return MILLS.some(function (mill) {
                    return mill.includes(point) &amp;&amp; mill.every(function (p) {
                        return board[p] === who;
                    });
                });
            }

            function removable(who) {
                const pieces = piecesOf(who);
                const free = pieces.filter(function (point) {
                    return !inMill(point, who);
                });
                return free.length &gt; 0 ? free : pieces;
            }</code></pre>
            <ul>
                <li><code>inMill</code>: is there <code>some</code> mill with this point in it, where <code>every</code> point has a piece of this color?</li>
                <li><code>removable</code>: which pieces can a player take? Pieces in a mill are safe, if not all the pieces are in a mill. Then a player can take any of them.</li>
                <li><code>piecesOf(who)</code> gives the points that have a piece of that color.</li>
              </ul>
            <p>Then comes the most important function. It gives all the moves that a player can make now:</p>
            <pre><code class="language-javascript">function moves(who) {
                const list = [];
                if (toPlace[who] &gt; 0) {
                    board.forEach(function (piece, point) {
                        if (piece === null) {
                            list.push({ from: null, to: point, remove: null });
                        }
                    });
                    return list;
                }

                const pieces = piecesOf(who);
                const flying = pieces.length === 3;
                pieces.forEach(function (from) {
                    const targets = flying ? POINTS.map(function (p, i) { return i; }) : NEIGHBORS[from];
                    targets.forEach(function (to) {
                        if (board[to] === null) {
                            list.push({ from: from, to: to, remove: null });
                        }
                    });
                });
                return list;
            }</code></pre>
            <p>A move is an object. It has the start point of the piece in <code>from</code> (<code>null</code> for a new piece), and its end point in <code>to</code>. If the move makes a mill, <code>remove</code> is the piece to remove.</p>
            <p>While you have pieces to put on the board, you can put one on any empty point. After that, each piece can go to an empty neighbor. With three pieces, it can go to any empty point. <code>POINTS.map(function (p, i) { return i; })</code> is the list 0, 1, 2 ... 23.</p>
            <p>With <code>moves</code>, it is easy to find a loss:</p>
            <pre><code class="language-javascript">function hasLost(who) {
                return toPlace[who] === 0 &amp;&amp; (piecesOf(who).length &lt; 3 || moves(who).length === 0);
            }</code></pre>
            <p><code>toPlace[who] === 0</code> comes first. While you put pieces on the board, the rules permit two pieces on the board.</p>
        """),
        ("Step 5: Do and undo a turn", """
            <p>These functions do and undo a turn:</p>
            <pre><code class="language-javascript">function doTurn(turn, who) {
                if (turn.from === null) {
                    toPlace[who]--;
                } else {
                    board[turn.from] = null;
                }
                board[turn.to] = who;
                if (turn.remove !== null) {
                    board[turn.remove] = null;
                }
            }

            function undoTurn(turn, who) {
                if (turn.remove !== null) {
                    board[turn.remove] = other(who);
                }
                board[turn.to] = null;
                if (turn.from === null) {
                    toPlace[who]++;
                } else {
                    board[turn.from] = who;
                }
            }</code></pre>
            <p><code>undoTurn</code> does exactly the opposite of <code>doTurn</code>, step by step, in the opposite sequence. A piece that the turn removed was always a piece of the other player. For this reason, the code can find the piece to put back. The computer uses these two functions to do turns and undo them, as <code>winsIn</code> did in Four in a Row.</p>
            <p>When a turn ends, <code>endTurn</code> changes the player, and finds if the new player lost:</p>
            <pre><code class="language-javascript">function endTurn() {
                selected = null;
                removing = false;
                player = other(player);
                if (hasLost(player)) {
                    winner = other(player);
                }
                show();
                if (!winner &amp;&amp; isComputersTurn()) {
                    computerTimer = setTimeout(computerTurn, COMPUTER_DELAY);
                }
            }</code></pre>
            <p>The code changes the player <strong>first</strong>. Then it examines the player who moves next. Can that player move?</p>
            <p>The first version did this in the opposite sequence. When a player had no moves, it gave the win to <em>that</em> player. It also started the move of the computer before the test. For this reason, the computer can move after the end of the game.</p>
        """),
        ("Step 6: Drawing the board", """
            <p>The board is 600 pixels wide. With a margin of 60 on each side, the distance between the 7 grid places is 80 pixels:</p>
            <pre><code class="language-javascript">const MARGIN = 60;
            const SPACING = (canvas.width - 2 * MARGIN) / 6;

            function pixel(point) {
                return {
                    x: MARGIN + POINTS[point][0] * SPACING,
                    y: MARGIN + POINTS[point][1] * SPACING
                };
            }</code></pre>
            <p><code>draw()</code> fills the background. Then it draws one line from the first point to the last point of each mill. These 16 lines are all the board. Then it draws each point. A piece is a large colored circle, and an empty point is a small dark dot.</p>
            <p>When you lift a piece, the empty points where it can go have a larger green dot. For this reason, you can see the moves. A gold ring goes around the lifted piece. After a mill, a gold ring goes around each piece that you can remove.</p>
            <p>The <a href="/tutorials/web/paddle/">Classic arcade</a> games have a game loop, but this game does not. Nothing moves automatically. For this reason, <code>show()</code> sets the status text and uses <code>draw()</code> after each click and each computer move. That is sufficient.</p>
        """),
        ("Step 7: Clicking on the board", """
            <pre><code class="language-javascript">canvas.addEventListener("click", function (event) {
                const box = canvas.getBoundingClientRect();
                const x = (event.clientX - box.left) * (canvas.width / box.width);
                const y = (event.clientY - box.top) * (canvas.height / box.height);

                POINTS.forEach(function (p, point) {
                    const center = pixel(point);
                    if (Math.hypot(x - center.x, y - center.y) &lt; 30) {
                        clickPoint(point);
                    }
                });
            });</code></pre>
            <p>A click gives the position of the mouse on the screen. The code changes that into a position on the canvas, as in <a href="/tutorials/web/tux-shooter/">Tux Shooter</a>. On a small phone, the canvas is smaller than 600 pixels, so the code scales the position. Then it looks for a point less than 30 pixels from the click. <code>Math.hypot</code> gives the distance, as in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>.</p>
            <p><code>clickPoint</code> does the action of the click in the current condition:</p>
            <pre><code class="language-javascript">function clickPoint(point) {
                if (winner || isComputersTurn()) {
                    return;
                }

                if (removing) {
                    if (board[point] === other(player) &amp;&amp; removable(other(player)).includes(point)) {
                        board[point] = null;
                        endTurn();
                    }
                    return;
                }

                if (board[point] === player &amp;&amp; toPlace[player] === 0) {
                    selected = point;
                    show();
                    return;
                }

                const from = toPlace[player] &gt; 0 ? null : selected;
                const move = moves(player).find(function (m) {
                    return m.from === from &amp;&amp; m.to === point;
                });
                if (!move) {
                    return;
                }
                doTurn(move, player);
                if (inMill(point, player) &amp;&amp; piecesOf(other(player)).length &gt; 0) {
                    removing = true;
                    selected = null;
                    show();
                } else {
                    endTurn();
                }
            }</code></pre>
              <ol>
                <li>After a mill, only a click on a piece that you can remove does something.</li>
                <li>When you move, a click on one of your pieces lifts it. A click on a different piece of yours lifts that piece.</li>
                <li>If not, is there a move from the lifted piece (or from <code>null</code>, for a new piece) to this point? The code does not examine the rules again here. If <code>moves</code> has the move, the rules permit it. If the move makes a mill, the turn continues. The code waits for the next click, which removes a piece.</li>
              </ol>
        """),
        ("Step 8: All the turns for the computer", """
            <p>For a person, a turn with a mill is two clicks. For the computer, it is easier to see all the turn at the same time. The turn is the move <strong>and</strong> the piece that it removes. A move that makes a mill becomes one turn for each piece that it can remove:</p>
            <pre><code class="language-javascript">function allTurns(who) {
                const turns = [];
                moves(who).forEach(function (move) {
                    doTurn(move, who);
                    const mill = inMill(move.to, who);
                    const targets = mill ? removable(other(who)) : [];
                    undoTurn(move, who);

                    if (targets.length === 0) {
                        turns.push(move);
                    }
                    targets.forEach(function (target) {
                        turns.push({ from: move.from, to: move.to, remove: target });
                    });
                });
                return turns;
            }</code></pre>
        """),
        ("Step 9: The computer looks ahead", """
            <p>This is the same minimax as in <a href="/tutorials/web/four-in-a-row-ai/">Four in a Row vs computer</a>. Here, <code>who</code> is the player who moves next:</p>
            <pre><code class="language-javascript">function minimax(who, depth) {
                if (hasLost(who)) {
                    return who === COMPUTER ? -1000 - depth : 1000 + depth;
                }
                if (depth === 0) {
                    return scoreBoard();
                }
                let best = who === COMPUTER ? -Infinity : Infinity;
                allTurns(who).forEach(function (turn) {
                    doTurn(turn, who);
                    const score = minimax(other(who), depth - 1);
                    undoTurn(turn, who);
                    best = who === COMPUTER ? Math.max(best, score) : Math.min(best, score);
                });
                return best;
            }</code></pre>
            <p>When no player has lost, <code>scoreBoard</code> estimates the score. Each piece, on the board or not on the board, has the value 10. Two pieces on a mill, with the third point empty, have the value 1, because they can become a mill in the next turn. The pieces of the human count the same, but negative.</p>
            <p>The easy computer looks 1 turn ahead. It sees its own mills, and the piece that is most important to remove. It does not see your next mills.</p>
            <p>The hard computer looks 3 turns ahead. These are its turn, your answer, and its answer to that. Kvarn has more possible turns than Four in a Row, up to approximately 50 when pieces can jump. For this reason, 3 is the maximum depth, if you must not wait.</p>
            <p>Before it selects, the computer shuffles its turns:</p>
            <pre><code class="language-javascript">const turns = allTurns(COMPUTER).sort(function () {
                return Math.random() - 0.5;
            });</code></pre>
            <p>Usually, <code>sort</code> uses the function to compare two items. A random answer mixes the list. It is not a perfectly fair shuffle, but it is sufficient here. Many turns have the same score, for example the first move. Without the shuffle, the computer always selects the first turn, and plays each game in the same way.</p>
        """),
    ],
    "test": [
        "Make a mill. Make sure that you must remove a piece before the turn of the other player. Make sure that you cannot remove a piece that is in a mill.",
        "Lift a piece. Make sure that only empty neighbors have a green dot. Then lift a different piece.",
        "Make a player have only three pieces. Make sure that the message shows that the player can jump, and that the player can jump.",
        "Block all the pieces of one player, so that no piece can move. Make sure that the <strong>other</strong> player wins.",
        "Play against the two computers. Leave a mill open. Make sure that the hard computer blocks it.",
    ],
    "try": [
        "Next to the board, show the pieces that each player has not put on the board, as small circles.",
        "Add an Undo button. You have <code>undoTurn</code>, so keep a list of the turns.",
        "In many rules, the game is a draw if no player makes a mill in 50 moves. Add that rule.",
    ],
}
