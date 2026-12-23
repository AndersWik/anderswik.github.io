"""The tutorial for tux-shooter. Build it with: python3 _scripts/make-tutorial.py tux-shooter"""

SPEC = {
    "slug": "tux-shooter", "number": "10", "title": "Tux Shooter",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "game loop", "requestAnimationFrame", "drawing with code", "bezierCurveTo", "gradients", "clip", "offscreen canvas", "Map", "mouse", "screens", "state machine", "levels", "Web Audio"],
    "open": "<a href=\"/assets/tux-shooter/standalone.html\">Open the finished game</a>",
    "finished": "assets/tux-shooter/standalone.html",
    "keep_finished": True,
    "intro": [
        "Penguins come up in doors and windows. Shoot the bad penguins before they hide again, but do not shoot the civilians. You have six bullets, and Space reloads. There are three levels. These are angry penguins with snowballs on an iceberg, pirates on a pirate ship, and gangsters in a club in gangster town.",
        "This is the first game on a <code>&lt;canvas&gt;</code>. It shows the parts of all the canvas games here. These are a game loop, screens (menu, game, pause...), and drawings with shapes and text.",
        "The code draws all the items, also the penguins, in a modern cartoon style, with soft gradients for light and shade. Enemies have angry red eyes, hold a weapon and glow red. Civilians hold their flippers up in the air. For this reason, you can see immediately which penguins to shoot. The next two games use all of this again.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>tux-shooter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. All the game is one canvas, with the title above it and the keys below it. This is the HTML:</p>
            <pre><code class="language-html">&lt;div class="shooter"&gt;
              &lt;h1&gt;Tux &lt;span&gt;Shooter&lt;/span&gt;&lt;/h1&gt;
              &lt;canvas id="gameCanvas" width="800" height="600"&gt;&lt;/canvas&gt;
              &lt;ul class="keys"&gt;
                &lt;li&gt;&lt;kbd&gt;Click&lt;/kbd&gt; shoot&lt;/li&gt;
                &lt;li&gt;&lt;kbd&gt;Space&lt;/kbd&gt; reload&lt;/li&gt;
                &lt;li&gt;&lt;kbd&gt;P&lt;/kbd&gt; pause&lt;/li&gt;
                &lt;li&gt;&lt;kbd&gt;Esc&lt;/kbd&gt; menu&lt;/li&gt;
                &lt;li&gt;&lt;kbd&gt;M&lt;/kbd&gt; sound&lt;/li&gt;
              &lt;/ul&gt;
            &lt;/div&gt;</code></pre>
            <p><code>width="800" height="600"</code> is the size of the drawing in pixels. On a phone, the CSS can make it smaller, but the code always draws on 800 x 600. <code>&lt;kbd&gt;</code> is the HTML element for a key on the keyboard. This is the CSS:</p>
            <pre><code class="language-css">/*
             * A modern frame: the game on a dark background, with round corners and a
             * soft shadow, the title above it and the keys under it as little key caps.
             */

            body {
                background: radial-gradient(ellipse at 50% 0%, #2c3b7c 0%, #161c3c 55%, #0d1126 100%);
                color: #e8edff;
                text-align: center;
                font-family: system-ui, "Segoe UI", Roboto, Ubuntu, "Helvetica Neue", Arial, sans-serif;
                padding-block: 28px;
            }

            .shooter {
                width: 800px;
                max-width: calc(100% - 32px);
                margin: 0 auto;
            }

            h1 {
                margin: 0 0 16px;
                font-size: 32px;
                font-weight: 900;
                letter-spacing: 0.01em;
                color: white;
            }

            h1 span {
                color: #ffc531;
            }

            canvas {
                display: block;
                width: 100%;
                height: auto;
                border-radius: 18px;
                box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.1), 0 18px 40px rgba(0, 0, 0, 0.5);
                /* The game draws a crosshair where the mouse is, instead of the pointer. */
                cursor: none;
            }

            .keys {
                display: flex;
                flex-wrap: wrap;
                justify-content: center;
                gap: 8px 20px;
                margin: 18px 0 0;
                padding: 0;
                list-style: none;
                font-size: 14px;
                color: #aab6e0;
            }

            kbd {
                display: inline-block;
                margin-right: 4px;
                padding: 2px 8px;
                font: 700 12px system-ui, "Segoe UI", Roboto, Ubuntu, sans-serif;
                color: white;
                background: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-bottom-width: 3px;
                border-radius: 6px;
            }

            a {
                color: #8fb4ff;
            }</code></pre>
            <p><code>cursor: none</code> hides the mouse pointer over the canvas. The game draws a crosshair there. The key caps have a thicker bottom border, so they look pushed into the page.</p>
        """),
        ("Step 2: Drawing on a canvas", """
            <p>The canvas is a picture that you draw on with code. <code>getContext("2d")</code> gives the drawing tools. Position (0, 0) is the <strong>top left</strong> corner. x increases to the right, and y increases <strong>down</strong>:</p>
            <pre><code class="language-javascript">const canvas = document.getElementById("gameCanvas");
            const ctx = canvas.getContext("2d");
            const WIDTH = canvas.width;
            const HEIGHT = canvas.height;

            ctx.fillStyle = "red";
            ctx.fillRect(10, 10, 100, 50);         // a red box
            ctx.beginPath();
            ctx.arc(200, 100, 40, 0, Math.PI * 2);  // a circle
            ctx.fill();
            ctx.font = "20px Arial";
            ctx.fillText("Score: 100", 120, 30);   // text</code></pre>
            <p>Nothing on a canvas moves automatically. For an animation, draw all the picture again, approximately 60 times each second, with the items at a little different positions.</p>
        """),
        ("Step 3: The level data", """
            <p>The levels are data, separate from the code. To add a level, add an object. Do not change the game:</p>
            <pre><code class="language-javascript">const LEVELS = [
                {
                    name: "The iceberg",
                    scene: "ice",
                    enemies: [
                        { face: "angry", hold: "snowball" },
                        { face: "angry", hold: "snowball", hat: "beanie", hatColor: "#e53935" },
                        { face: "angry", hold: "snowball", scarf: "#5fb34a" },
                        { face: "angry", hold: "snowball", hat: "beanie", hatColor: "#3d7bd9", scarf: "#f2c500" }
                    ],
                    civilians: CIVILIANS,
                    spots: [
                        { x: 220, y: 120, place: "door" },
                        { x: 480, y: 120, place: "door" },
                        { x: 170, y: 250, place: "door" },
                        { x: 500, y: 250, place: "door" },
                        { x: 170, y: 400, place: "door" },
                        { x: 520, y: 400, place: "door" }
                    ],
                    targets: 10,
                    interval: 1000
                },
                ...
            ];</code></pre>
            <p><code>scene</code> sets the background to draw. The data describes the appearance of the penguins. This is their face, a hat, a scarf, a suit, and the item that they hold. The same drawing code makes all of them. For this reason, a new type of penguin is only a new line of data. The civilians are the same on each level:</p>
            <pre><code class="language-javascript">// Everyday penguins, the same on every level: don't shoot them!
            const CIVILIANS = [
                { face: "scared", scarf: "#4a8be0" },
                { face: "scared", hat: "bow", hatColor: "#ff6f9c" }
            ];</code></pre>
            <p>Enemies are always <code>"angry"</code> and hold something. Civilians are always <code>"scared"</code> and hold nothing. The drawing code changes that into a pose that you can see from far away. For this reason, the player never has to guess.</p>
            <p>A <code>spot</code> is the top left of the 80 x 120 box where a penguin comes up. In a door, all the penguin shows. In a window, the code draws it larger, so only its top half shows above the sill. Each scene draws its doors and windows exactly round these spots.</p>
        """),
        ("Step 4: Drawing a penguin", """
            <p>The code draws a penguin in its own 80 x 120 box, with (0, 0) at the top left. Later, it moves it to its position. Each part has light from above, as in modern cartoon games. One small function does that for any shape.</p>
            <p>The function fills the shape with its color. It puts a gradient over it, from a white shine at the top to a little shade at the bottom. Then it draws a dark outline:</p>
            <pre><code class="language-javascript">function paint(color, top, bottom, width) {
                ctx.fillStyle = color;
                ctx.fill();
                const light = ctx.createLinearGradient(0, top, 0, bottom);
                light.addColorStop(0, "rgba(255, 255, 255, 0.4)");
                light.addColorStop(0.45, "rgba(255, 255, 255, 0)");
                light.addColorStop(1, "rgba(0, 0, 0, 0.28)");
                ctx.fillStyle = light;
                ctx.fill();
                ctx.strokeStyle = INK;
                ctx.lineWidth = width || 2;
                ctx.stroke();
            }</code></pre>
            <p>The head and the body are one shape, of curves. <code>bezierCurveTo</code> draws a curve that bends toward two points on its way. This gives smoother, rounder shapes than circles and ellipses:</p>
            <pre><code class="language-javascript">function bodyPath() {
                ctx.beginPath();
                ctx.moveTo(40, 14);
                ctx.bezierCurveTo(58, 14, 68, 26, 68, 42);
                ctx.bezierCurveTo(68, 52, 66, 58, 68, 64);
                ctx.bezierCurveTo(76, 80, 76, 104, 62, 113);
                ctx.quadraticCurveTo(40, 121, 18, 113);
                ctx.bezierCurveTo(4, 104, 4, 80, 12, 64);
                ctx.bezierCurveTo(14, 58, 12, 52, 12, 42);
                ctx.bezierCurveTo(12, 26, 22, 14, 40, 14);
                ctx.closePath();
            }</code></pre>
            <p>The body has a round gradient, light at the top left, and dark at the bottom. A different method gives a cool light along its right edge. The code draws the same outline again, 3 pixels to the left, with a thick light line. It draws it only in the body (<code>clip</code>). On the left side, that line is outside the body, and the clip removes it:</p>
            <pre><code class="language-javascript">// The body, lit from the top left, with a cool light along its right
            // edge: the same path again, moved a little to the left, and drawn
            // only inside the body.
            const body = ctx.createRadialGradient(30, 32, 4, 40, 70, 72);
            body.addColorStop(0, colors[0]);
            body.addColorStop(0.45, colors[1]);
            body.addColorStop(1, colors[2]);
            bodyPath();
            ctx.fillStyle = body;
            ctx.fill();
            ctx.save();
            ctx.clip();
            ctx.translate(-3, 0);
            bodyPath();
            ctx.strokeStyle = "rgba(160, 200, 255, 0.45)";
            ctx.lineWidth = 6;
            ctx.stroke();
            ctx.restore();</code></pre>
            <p>With the flippers, it is easy to see the difference between enemies and civilians. A civilian holds the two flippers up in the air. An enemy has one flipper down. It holds a snowball up high, or a weapon that points forward:</p>
            <pre><code class="language-javascript">// The flippers behind the body: both up in the air when scared, so
            // civilians are easy to tell from enemies. An enemy has one down, and
            // holds a snowball up high or a weapon in front.
            if (scared) {
                drawFlipper(16, 66, -0.5, 34, colors);
                drawFlipper(64, 66, 0.5, 34, colors);
            } else {
                drawFlipper(15, 70, Math.PI + 0.3, 30, colors);
                if (look.hold === "snowball") {
                    drawFlipper(62, 66, 0.45, 32, colors);
                    drawHeld(look);
                } else if (!look.hold) {
                    drawFlipper(65, 70, Math.PI - 0.3, 30, colors);
                }
            }</code></pre>
            <p>The faces also help. An enemy has red eyes that look in toward the middle, with a lid over the top and a thick brow that slopes down. A civilian has large eyes with small pupils, raised brows, pink cheeks, an open beak and a drop of sweat. Then come the scarf, the hat, and the item in the flipper. <code>paint</code> draws each of them from some curves.</p>
            <h3>Drawing each penguin only once</h3>
            <p>That is many shapes. Up to eight penguins are on the screen, and the code draws them 60 times each second. But a penguin always looks the same. For this reason, the code draws each appearance one time, on its own canvas that never shows. After that, the game only copies that picture with <code>drawImage</code>, which is fast:</p>
            <pre><code class="language-javascript">// A penguin is a lot of shapes, and up to eight of them are drawn 60 times
            // a second. So each look is drawn only once, on a hidden canvas of its
            // own, and after that the game just copies that picture. It is drawn three
            // times as big, so it stays sharp in the windows, where it is shown bigger.
            const PICTURE_SCALE = 3;
            const PICTURE_EDGE = 20;   // room round the box, for hats and weapons
            const pictures = new Map();

            function penguinPicture(look, dizzy) {
                const key = JSON.stringify(look) + dizzy;
                if (!pictures.has(key)) {
                    const picture = document.createElement("canvas");
                    picture.width = (TARGET_WIDTH + PICTURE_EDGE * 2) * PICTURE_SCALE;
                    picture.height = (TARGET_HEIGHT + PICTURE_EDGE * 2) * PICTURE_SCALE;
                    const gameContext = ctx;
                    ctx = picture.getContext("2d");
                    ctx.scale(PICTURE_SCALE, PICTURE_SCALE);
                    ctx.translate(PICTURE_EDGE, PICTURE_EDGE);
                    drawPenguin(look, dizzy);
                    ctx = gameContext;
                    pictures.set(key, picture);
                }
                return pictures.get(key);
            }

            // Copy a penguin's picture into its 80 x 120 box at (0, 0).
            function stampPenguin(look, dizzy) {
                ctx.drawImage(penguinPicture(look, dizzy), -PICTURE_EDGE, -PICTURE_EDGE,
                    TARGET_WIDTH + PICTURE_EDGE * 2, TARGET_HEIGHT + PICTURE_EDGE * 2);
                if (dizzy) {
                    drawDizzyStars();
                }
            }</code></pre>
            <p>A <code>Map</code> keeps the pictures, with the appearance as the key. <code>JSON.stringify</code> changes the appearance into text. For this reason, two appearances with the same contents share a picture.</p>
            <p>The same drawing code must draw on the hidden canvas. For this reason, the code replaces <code>ctx</code> with the context of that canvas for a short time, and then puts it back. For this reason, the game makes <code>ctx</code> with <code>let</code>, not <code>const</code>. The code draws the picture three times as large. For this reason, it stays sharp when it is larger in a window.</p>
            <p>Only the stars around the head of a penguin that you hit move. For this reason, the code draws them on top each time.</p>
        """),
        ("Step 5: Screens", """
            <p>A game is on one of many <strong>screens</strong> at a time. These are the menu, the controls, the card before a level, the game, the pause, level done, won or game over. One variable records the screen:</p>
            <pre><code class="language-javascript">let screen = "menu";   // menu, controls, briefing, playing, paused, levelDone, won, gameOver</code></pre>
            <p>Each screen draws different items, and uses different keys. Because the screen is in one variable, the game cannot be on two screens at the same time, for example paused and game over. The name of such a list of states, with rules for the changes between them, is <strong>state machine</strong>.</p>
        """),
        ("Step 6: The game loop", """
            <p><code>requestAnimationFrame(gameLoop)</code> asks the browser to run <code>gameLoop</code> immediately before the next screen refresh. <code>gameLoop</code> asks again at the end, so it runs all the time.</p>
            <p>On most computers, screens refresh 60 times each second, but on some, 120 or 144 times. If the game moves items one time for each frame, it runs two times as fast on those screens. For this reason, the code <strong>updates</strong> the game in fixed steps of 1/60 second, for all the time that went by. It <strong>draws</strong> one time for each frame:</p>
            <pre><code class="language-javascript">const STEP = 1000 / 60;
            let lastTime = performance.now();
            let leftover = 0;

            function gameLoop(now) {
                leftover += Math.min(now - lastTime, 250);
                lastTime = now;

                while (leftover &gt;= STEP) {
                    if (screen === "playing") {
                        update();
                    }
                    leftover -= STEP;
                }

                draw();
                requestAnimationFrame(gameLoop);
            }</code></pre>
            <p><code>now</code> is the time in milliseconds. In a different tab, the browser pauses the loop. When you return, <code>Math.min(..., 250)</code> stops hundreds of steps at the same time.</p>
            <p><code>update()</code> runs only during the game. This is how the pause works. Nothing changes, but the code continues to draw the picture.</p>
        """),
        ("Step 7: Game time", """
            <p>Targets hide again after 2 seconds. With the clock on the wall (<code>Date.now()</code>), the time continues during the pause. Then all the targets are gone when you return. For this reason, the game has its own clock, which moves only in <code>update()</code>:</p>
            <pre><code class="language-javascript">function update() {
                gameTime += STEP;

                if (spawned &lt; level().targets &amp;&amp; gameTime &gt;= nextSpawnTime) {
                    spawnTarget();
                }
                ...
            }</code></pre>
            <p>Each time in the game is a <code>gameTime</code>. A target receives <code>hideTime: gameTime + TARGET_TIME</code>. In <code>update()</code>, the code removes the targets whose time is past. Enemies that escape cost a life, with a sad tone and a "-1 ♥" that moves up from their position:</p>
            <pre><code class="language-javascript">targets = targets.filter(function (target) {
                if (gameTime &lt; target.hideTime) {
                    return true;
                }
                if (target.isEnemy) {
                    loseLife();
                    addFloater(target.x + TARGET_WIDTH / 2, target.y + 10, "-1 ♥", RED);
                    tone(500, 200, 0.4, "triangle", 0.2);
                }
                return false;
            });</code></pre>
            <p><code>filter</code> keeps the items for which the function gives <code>true</code>. For this reason, this code removes hidden targets and examines them in one step.</p>
        """),
        ("Step 8: Targets that come up", """
            <p>A spot is free if no target is in it. The code does not keep that as a flag on the spot, because it is easy to forget to reset such flags. The code calculates it when necessary:</p>
            <pre><code class="language-javascript">const freeSpots = level().spots.filter(function (spot) {
                return !targets.some(function (target) {
                    return target.spot === spot;
                });
            });
            if (freeSpots.length === 0) {
                return; // try again next step
            }</code></pre>
            <p><code>some</code> is true if one or more items agree. If all spots are full, the code does not count the target. It comes up a short time later. Then the code selects a random spot, decides enemy or civilian (70% enemies), and selects an appearance for the penguin:</p>
            <pre><code class="language-javascript">const spot = randomItem(freeSpots);
            const isEnemy = Math.random() &lt; ENEMY_CHANCE;

            targets.push({
                spot: spot,
                x: spot.x,
                y: spot.y,
                isEnemy: isEnemy,
                look: randomItem(isEnemy ? level().enemies : level().civilians),
                showTime: gameTime,
                hideTime: gameTime + TARGET_TIME
            });</code></pre>
            <p><code>showTime</code> is the time when it came up, for the animation (step 11).</p>
        """),
        ("Step 9: Mouse and shooting", """
            <p>Mouse positions are in screen pixels. If the canvas is narrower than 800 pixels on the screen, the code must scale them up to canvas pixels:</p>
            <pre><code class="language-javascript">function canvasPosition(event) {
                const box = canvas.getBoundingClientRect();
                return {
                    x: (event.clientX - box.left - canvas.clientLeft) * (WIDTH / canvas.clientWidth),
                    y: (event.clientY - box.top - canvas.clientTop) * (HEIGHT / canvas.clientHeight)
                };
            }</code></pre>
            <p><code>getBoundingClientRect()</code> gives the position of the canvas on the screen. <code>clientLeft</code> is the width of the border, and <code>clientWidth</code> is the width in it.</p>
            <p>A click shoots only during the game. The code examines the targets from last to first, because the last target is on top. It removes the first target that the shot hit:</p>
            <pre><code class="language-javascript">function shoot(x, y) {
                if (bullets === 0) {
                    tone(1200, 1100, 0.03, "square", 0.08);   // click: empty
                    return;
                }
                bullets--;
                bang();
                shots.push({ x: x, y: y, time: gameTime });

                // Look from the last target, which is drawn on top, to the first.
                for (let i = targets.length - 1; i &gt;= 0; i--) {
                    const target = targets[i];
                    if (isHit(target, x, y)) {
                        if (target.isEnemy) {
                            score += 100;
                            addFloater(x, y - 24, "+100", GOLD);
                            tone(300, 120, 0.15, "square", 0.12);    // bonk
                            tone(1320, 1320, 0.12, "sine", 0.1, 0.1); // and a ding
                        } else {
                            loseLife();
                            addFloater(x, y - 24, "-1 ♥", RED);
                            tone(500, 200, 0.4, "triangle", 0.2);    // oh no
                        }
                        hits.push({ spot: target.spot, look: target.look, isEnemy: target.isEnemy, x: x, y: y, time: gameTime });
                        targets.splice(i, 1);
                        return;
                    }
                }
            }</code></pre>
            <p><code>isHit</code> finds if the point is in the rectangle of the target. x must be between left and right, and y between top and bottom. A penguin that you hit goes into <code>hits</code>, and falls down. The points move up from the point of the hit (step 11).</p>
        """),
        ("Step 10: Keys and clicks for each screen", """
            <p>One <code>keydown</code> listener examines the screen first, and then the key. For example, on the card before a level, Enter starts the game, and Esc goes back to the menu:</p>
            <pre><code class="language-javascript">} else if (screen === "briefing") {
                if (key === "Enter") {
                    screen = "playing";
                } else if (key === "Escape") {
                    screen = "menu";
                }
            }</code></pre>
            <p>During the game, a click shoots. On the other screens, it does the same as Enter. For this reason, you can play the game with only the mouse:</p>
            <pre><code class="language-javascript">// A click shoots while playing. On the other screens it does what Enter
            // does.
            canvas.addEventListener("click", function (event) {
                startAudio();
                const position = canvasPosition(event);
                if (screen === "playing") {
                    shoot(position.x, position.y);
                } else if (screen === "menu") {
                    if (menuItemAt(position.x, position.y) !== -1) {
                        menuIndex = menuItemAt(position.x, position.y);
                        chooseMenuItem();
                    }
                } else if (screen === "controls") {
                    screen = "menu";
                } else if (screen === "briefing" || screen === "paused") {
                    screen = "playing";
                } else if (screen === "levelDone") {
                    nextLevel();
                } else if (screen === "won" || screen === "gameOver") {
                    startGame();
                }
            });</code></pre>
            <p><code>startGame()</code> resets all the state for a new game. <code>startLevel()</code> resets the state of one level, and shows the card. All the resets are in those functions. For this reason, a new game always starts correctly, for all the ways that the last game ended.</p>
        """),
        ("Step 11: Drawing", """
            <p><code>draw()</code> always draws the world (the scene and the penguins). Then it draws the items of the screen on top. These are the menu, the card before a level, the score and the bullets, or a message. Last, it draws the crosshair.</p>
            <p>The code draws each scene with shapes and gradients. Level 1 has an iceberg in the sea, with caves and snow. Level 2 has a pirate ship at sunset, with a flag and lanterns. Level 3 has a brick club at night. The club has street lamps and a neon sign that flickers.</p>
            <p>Items far away are paler. Items that glow have a round gradient that fades out. The code draws the doors and the windows round the spots. Caves in the ice and doors have a round top:</p>
            <pre><code class="language-javascript">function openingPath(spot) {
                const x = spot.x - 8;
                const y = spot.y - 8;
                const width = TARGET_WIDTH + 16;
                const height = TARGET_HEIGHT + 16;
                const scene = level().scene;
                ctx.beginPath();
                if (scene === "ice") {
                    ctx.moveTo(x, y + height);
                    ctx.lineTo(x, y + width / 2);
                    ctx.arc(x + width / 2, y + width / 2, width / 2, Math.PI, 0);
                    ctx.lineTo(x + width, y + height);
                    ctx.closePath();
                } else if (spot.place === "door") {
                    const round = scene === "ship" ? 30 : 12;
                    ctx.roundRect(x, y, width, height, [round, round, 0, 0]);
                } else {
                    ctx.roundRect(x, y, width, height, 6);
                }
            }</code></pre>
            <p>A penguin comes up into its opening, and goes back down again. It goes a little too far up, and then back, which makes a fast movement. The curve for that is a formula that goes from 0 to a little more than 1, and back to 1:</p>
            <pre><code class="language-javascript">function popHeight(target) {
                const t = Math.min(1, (gameTime - target.showTime) / POP_TIME);
                const k = t - 1;
                const up = 1 + 2.6 * k * k * k + 1.6 * k * k;
                const down = (target.hideTime - gameTime) / POP_TIME;
                return Math.max(0, Math.min(up, down));
            }</code></pre>
            <p><code>clip</code> cuts off all the drawing outside the opening. For this reason, the penguin comes out of the door or the window:</p>
            <pre><code class="language-javascript">function drawInOpening(spot, look, up, dizzy) {
                ctx.save();
                openingPath(spot);
                ctx.clip();
                const drop = (1 - up) * (TARGET_HEIGHT + 20);
                if (spot.place === "window") {
                    ctx.translate(spot.x - 20, spot.y + 4 + drop);
                    ctx.scale(1.5, 1.5);
                } else {
                    ctx.translate(spot.x, spot.y + drop);
                }
                stampPenguin(look, dizzy);
                ctx.restore();
            }</code></pre>
            <p>In a window, <code>scale(1.5, 1.5)</code> draws the penguin half again as large. For this reason, its top half fills the window. The sequence is important. First comes the inner part of the opening, then the penguin, and then a soft shadow at the top and the frame round it. For this reason, they are in front:</p>
            <pre><code class="language-javascript">function drawTargets() {
                level().spots.forEach(function (spot) {
                    openingPath(spot);
                    ctx.fillStyle = openingInside(spot);
                    ctx.fill();
                    drawOpeningBack(spot);
                    targets.forEach(function (target) {
                        if (target.spot === spot) {
                            const up = popHeight(target);
                            if (target.isEnemy) {
                                drawDanger(spot, Math.min(1, up));
                            }
                            drawInOpening(spot, target.look, up, false);
                        }
                    });
                    hits.forEach(function (hit) {
                        if (hit.spot === spot) {
                            // Knocked down: it drops out of sight in half a second.
                            const up = Math.max(0, 1 - (gameTime - hit.time) / 500);
                            drawInOpening(spot, hit.look, up, hit.isEnemy);
                        }
                    });
                    drawOpeningShade(spot);
                    drawFrame(spot);
                });
            }</code></pre>
            <p>Behind an enemy, the opening glows red, and the glow pulses a little. With the red eyes and the weapon, the bad penguins are easy to see:</p>
            <pre><code class="language-javascript">function drawDanger(spot, strength) {
                const x = spot.x + TARGET_WIDTH / 2;
                const y = spot.y + (spot.place === "window" ? 40 : 60);
                const pulse = 0.8 + 0.2 * Math.sin(steps / 5);
                const glow = ctx.createRadialGradient(x, y, 10, x, y, 90);
                glow.addColorStop(0, "rgba(255, 50, 70, " + 0.8 * strength * pulse + ")");
                glow.addColorStop(1, "rgba(255, 50, 70, 0)");
                ctx.save();
                openingPath(spot);
                ctx.clip();
                ctx.fillStyle = glow;
                ctx.fillRect(spot.x - 10, spot.y - 10, TARGET_WIDTH + 20, TARGET_HEIGHT + 20);
                ctx.restore();
            }</code></pre>
            <p>An enemy that you hit has X eyes and stars round its head. Feathers fly off, and "+100" moves up. A civilian costs a life. "-1 ♥" moves up, and the edges of the screen glow red. The score, the level and the lives are on dark transparent pills at the top. The bullets stand in a row at the bottom.</p>
            <p>Before each level, a card shows the penguins to shoot, and the penguins to leave. The card uses the same pictures as the game:</p>
            <pre><code class="language-javascript">function drawBriefing() {
                drawDim();
                drawCard(100, 70, 600, 460);
                drawText("Level " + (levelIndex + 1), WIDTH / 2, 116, 18, "#9fb0e0");
                drawTitle(level().name, WIDTH / 2, 168, 46);
                drawLineup(130, 200, 300, 250, "SHOOT", "+100 each", RED, level().enemies);
                drawLineup(450, 200, 220, 250, "DON'T SHOOT", "-1 ♥ if you hit one", GREEN, level().civilians);
                if (Math.floor(steps / 30) % 2 === 0) {
                    drawText("Click or press Enter to start", WIDTH / 2, 498, 18);
                }
            }</code></pre>
            <p>The messages, for example "Level complete!" and "Game over", are on the same type of card. The height of the card is the height of their lines:</p>
            <pre><code class="language-javascript">function drawMessage(title, lines) {
                drawDim();
                // The card is as high as the lines need, in the middle of the screen.
                const height = 130 + lines.length * 36;
                const top = (HEIGHT - height) / 2;
                drawCard(180, top, 440, height);
                drawTitle(title, WIDTH / 2, top + 76, 52);
                lines.forEach(function (line, index) {
                    drawText(line, WIDTH / 2, top + 134 + index * 36, 20, index === 0 ? "white" : "#cdd6f6");
                });
            }</code></pre>
        """),
        ("Step 12: Sounds", """
            <p>A shot is a bang, which is a short burst of noise through a filter. A hit on an enemy is a bonk and a ding. A penguin that comes up is a small pop. A lost life is a sad tone that goes down. An empty gun only clicks, and a reload is a click-clack:</p>
            <pre><code class="language-javascript">function reload() {
                bullets = MAX_BULLETS;
                tone(900, 700, 0.04, "square", 0.08);         // click
                tone(600, 500, 0.06, "square", 0.08, 0.12);   // clack
            }</code></pre>
            <p><code>tone</code> plays a tone that slides from one pitch to another, as in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. Browsers only allow sound after a click or a key press, so the sound starts then, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Start the game. Make sure that the card shows the penguins to shoot and not to shoot. Click to start.",
        "Shoot an enemy and a civilian, and do not shoot an enemy. Make sure that the score and the lives change, with \"+100\" or \"-1 ♥\" that moves up.",
        "While a penguin is up, push P, wait 5 seconds, and continue. Make sure that the penguin is there.",
        "Use all the bullets, and reload with Space.",
        "Lose all the lives, and push Enter. Make sure that you start on level 1 with 3 lives and a score of 0.",
        "Make the browser window narrow, so that the canvas becomes smaller. Make sure that the crosshair stays at the mouse.",
        "Play all three levels, with angry penguins on the iceberg, pirates on the ship, and gangsters in town.",
    ],
    "test_more": """
            <p>In a test, an autopilot played. 29 penguins came up, and each of the 25 shots banged. The 22 enemies that it hit bonked. The 3 civilians that it hit by accident cost its three lives on the last level.</p>
        """,
    "try": [
        "Add a fourth level, with a new background and a new list of spots.",
        "Make targets show for a shorter time on each level.",
        "Give a bonus for a level with no hits on civilians.",
    ],
}
