"""The tutorial for kvarn. Build it with: python3 _scripts/make-tutorial.py kvarn"""

SPEC = {
    "slug": "kvarn", "number": "06", "title": "Kvarn",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "\"nine men's morris\"", "canvas", "computer player", "ai", "minimax", "undo", "rules", "click on canvas"],
    "keep_finished": True,
    "intro": [
        "Kvarn, or Nine Men's Morris, is a very old board game. Each player has nine pieces. First you take turns placing them on the 24 points of the board. Three of your pieces on one line is a <strong>mill</strong>, and lets you remove one of the other player's pieces. When all the pieces are placed, you take turns moving a piece along a line to a free point next to it. With only three pieces left, you may jump to any free point. You lose when you have fewer than three pieces, or can't move at all.",
        "The game has more rules than <a href=\"/tutorials/web/four-in-a-row/\">Four in a Row</a>, but it is built the same way: a list that holds the board, functions that know the rules, and a computer that uses <a href=\"/tutorials/web/four-in-a-row-ai/\">minimax</a> to look ahead. The new parts are drawing a board on a canvas and clicking on it, and turns that are more than one step.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>kvarn.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is a canvas, and the rest is like Four in a Row vs computer:</p>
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
            <p>The board is three squares inside each other, with lines joining the middles of their sides. That fits on a 7 by 7 grid, so we write every point as <code>[column, row]</code> on that grid:</p>
            <pre><code class="language-javascript">const POINTS = [
                [0, 0], [3, 0], [6, 0],
                [1, 1], [3, 1], [5, 1],
                [2, 2], [3, 2], [4, 2],
                [0, 3], [1, 3], [2, 3], [4, 3], [5, 3], [6, 3],
                [2, 4], [3, 4], [4, 4],
                [1, 5], [3, 5], [5, 5],
                [0, 6], [3, 6], [6, 6]
            ];</code></pre>
            <p>Laid out like that, the code looks like the board. Point 0 is the top left corner, point 4 the middle of the top side of the middle square, and point 23 the bottom right corner. The rest of the code only uses the numbers 0 to 23.</p>
            <p>Then every line of three points on the board. These are the mills:</p>
            <pre><code class="language-javascript">const MILLS = [
                [0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11],
                [12, 13, 14], [15, 16, 17], [18, 19, 20], [21, 22, 23],
                [0, 9, 21], [3, 10, 18], [6, 11, 15], [1, 4, 7],
                [16, 19, 22], [8, 12, 17], [5, 13, 20], [2, 14, 23]
            ];</code></pre>
            <p>The first eight go across, the last eight go down. We don't need a third list for which points are next to each other. Along a mill, the middle point is next to both ends, so we can work it out:</p>
            <pre><code class="language-javascript">const NEIGHBORS = POINTS.map(function () {
                return [];
            });
            MILLS.forEach(function ([a, b, c]) {
                NEIGHBORS[a].push(b);
                NEIGHBORS[b].push(a, c);
                NEIGHBORS[c].push(b);
            });</code></pre>
            <p>Now <code>NEIGHBORS[4]</code> is <code>[3, 5, 1, 7]</code>. The first version of this game had a list of all 32 connections typed in by hand next to the mills, which is twice as many numbers to get right.</p>
        """),
        ("Step 3: The state", """
            <pre><code class="language-javascript">let board = [];        // board[point]: null, "red" or "blue"
            let toPlace = {};      // pieces each player has left to place
            let player = "red";    // whose turn it is
            let selected = null;   // the point of the piece picked up to move
            let removing = false;  // true after a mill, until a piece is removed
            let winner = null;</code></pre>
            <p>The first version kept the game in CSS classes on 24 <code>&lt;div&gt;</code>s, and asked <code>classList.contains("player1")</code> to find out what was on a point. Keeping the game in a plain list and only drawing it makes everything else simpler, most of all the computer player, which tries thousands of boards that are never shown.</p>
        """),
        ("Step 4: The rules", """
            <p>Small functions that each answer one question about the board:</p>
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
                <li><code>removable</code>: which pieces may be taken? Pieces in a mill are safe, unless every piece is in a mill. Then any of them can be taken.</li>
                <li><code>piecesOf(who)</code> gives the points that have a piece of that color.</li>
              </ul>
            <p>Then the most important one, every move a player can make right now:</p>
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
            <p>A move is an object: where the piece comes <code>from</code> (<code>null</code> for a new piece), where it goes <code>to</code>, and which piece to <code>remove</code> if it makes a mill. While you still have pieces to place, you can place one on any free point. After that, each piece can go to a free neighbor, or with three pieces left, to any free point. <code>POINTS.map(function (p, i) { return i; })</code> is the list 0, 1, 2 ... 23.</p>
            <p>With <code>moves</code>, losing is easy to check:</p>
            <pre><code class="language-javascript">function hasLost(who) {
                return toPlace[who] === 0 &amp;&amp; (piecesOf(who).length &lt; 3 || moves(who).length === 0);
            }</code></pre>
            <p><code>toPlace[who] === 0</code> comes first, because while you are still placing, having two pieces on the board is fine.</p>
        """),
        ("Step 5: Doing and undoing a turn", """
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
            <p><code>undoTurn</code> does exactly the opposite of <code>doTurn</code>, step by step, in the opposite order. A removed piece always belonged to the other player, so we know what to put back. The computer uses these two to try turns and take them back, like <code>winsIn</code> did in Four in a Row.</p>
            <p>When a turn is over, <code>endTurn</code> switches player and checks if the new player has lost:</p>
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
            <p>We switch player <strong>first</strong>, then check the player who is about to move. Can they still move? The first version did it the other way round. When a player had no moves left, it named <em>that</em> player the winner. It also started the computer's move before checking, so the computer could move after the game was over.</p>
        """),
        ("Step 6: Drawing the board", """
            <p>The board is 600 pixels wide. With a margin of 60 on each side, the 7 grid places are 80 pixels apart:</p>
            <pre><code class="language-javascript">const MARGIN = 60;
            const SPACING = (canvas.width - 2 * MARGIN) / 6;

            function pixel(point) {
                return {
                    x: MARGIN + POINTS[point][0] * SPACING,
                    y: MARGIN + POINTS[point][1] * SPACING
                };
            }</code></pre>
            <p><code>draw()</code> fills the background, then draws one line from the first to the last point of every mill. Those 16 lines are the whole board. Then each point: a big colored circle for a piece, a small dark dot for an empty point. When a piece is picked up, the free points it can go to get a bigger green dot, so you can see the moves. A gold ring goes around the picked-up piece, or after a mill, around every piece you may remove.</p>
            <p>Unlike the <a href="/tutorials/web/paddle/">Classic arcade</a> games, there is no game loop here. Nothing moves by itself, so <code>show()</code> sets the status text and calls <code>draw()</code> after every click and every computer move, and that is enough.</p>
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
            <p>A click gives the mouse position on the screen. We turn that into a position on the canvas, like in <a href="/tutorials/web/tux-shooter/">Tux Shooter</a>: on a small phone the canvas is shown smaller than 600 pixels, so we scale it. Then we look for a point less than 30 pixels from the click. <code>Math.hypot</code> gives the distance, like in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>.</p>
            <p><code>clickPoint</code> does what the click means right now:</p>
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
                <li>After a mill, only a click on a piece that may be removed does anything.</li>
                <li>When moving, a click on one of your own pieces picks it up. Clicking another of your pieces picks that one up instead.</li>
                <li>Otherwise, is there a move from the picked-up piece (or from <code>null</code>, when placing) to this point? We don't check the rules again here. If <code>moves</code> has it, it is allowed. If the move makes a mill, the turn isn't over yet: we wait for the next click to remove a piece.</li>
              </ol>
        """),
        ("Step 8: All the turns for the computer", """
            <p>For a person, a turn with a mill is two clicks. For the computer it is easier to see the whole turn at once: the move <strong>and</strong> the piece it removes. A move that makes a mill becomes one turn for every piece that could be removed:</p>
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
            <p>This is the same minimax as in <a href="/tutorials/web/four-in-a-row-ai/">Four in a Row vs computer</a>. Here <code>who</code> is the player about to move:</p>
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
            <p>When nobody has lost yet, <code>scoreBoard</code> guesses. Every piece, on the board or still to place, is worth 10. Two pieces on a mill with the third point free is worth 1, because it can become a mill next turn. The human's pieces count the same, but negative.</p>
            <p>The easy computer looks 1 turn ahead: it sees its own mills, and which piece hurts most to remove, but not your mills coming. The hard computer looks 3 turns ahead: its turn, your answer, and its answer to that. Kvarn has more turns to choose from than Four in a Row, up to about 50 when pieces can jump, so 3 is as deep as it can go without making you wait.</p>
            <p>Before choosing, the computer shuffles its turns:</p>
            <pre><code class="language-javascript">const turns = allTurns(COMPUTER).sort(function () {
                return Math.random() - 0.5;
            });</code></pre>
            <p><code>sort</code> normally uses the function to compare two items. Answering at random mixes up the list. It isn't a perfectly fair shuffle, but it is good enough here. With lots of turns that score the same, like the very first move, the computer would otherwise always pick the first one, and play every game the same way.</p>
        """),
    ],
    "test": [
        "Make a mill. You should have to remove a piece before it is the other player's turn, and you shouldn't be able to remove a piece that is in a mill.",
        "Pick up a piece. Only free neighbors should get a green dot. Pick up another piece instead.",
        "Get a player down to three pieces. The message should say it can jump, and it should be able to.",
        "Box in all the pieces of one player so none can move. The <strong>other</strong> player should win.",
        "Play against both computers. Leave a mill open and see that the hard one blocks it.",
    ],
    "try": [
        "Show how many pieces each player has left to place, as small circles beside the board.",
        "Add an Undo button. You already have <code>undoTurn</code>, so keep a list of the turns played.",
        "Many rules say the game is a draw if nobody has made a mill in 50 moves. Add that.",
    ],
}
