"""The tutorial for tux-shooter. Build it with: python3 _scripts/make-tutorial.py tux-shooter"""

SPEC = {
    "slug": "tux-shooter", "number": "10", "title": "Tux Shooter",
    "chapter": "09", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "game loop", "requestAnimationFrame", "drawing with code", "bezierCurveTo", "gradients", "clip", "offscreen canvas", "Map", "mouse", "screens", "state machine", "levels", "Web Audio"],
    "open": "<a href=\"/assets/tux-shooter/standalone.html\">Open the finished game</a>",
    "finished": "assets/tux-shooter/standalone.html",
    "keep_finished": True,
    "intro": [
        "Penguins pop up in doors and windows. Shoot the bad guys before they hide again, but don't shoot the civilians. You have six bullets, and Space reloads. There are three levels: angry penguins with snowballs on an iceberg, pirates on a pirate ship, and gangsters in a club in gangster town.",
        "This is the first game drawn on a <code>&lt;canvas&gt;</code>, and it introduces the parts every canvas game here is built from: a game loop, screens (menu, playing, paused...), and drawing with shapes and text. Everything, the penguins too, is drawn with code, in a modern cartoon style: soft gradients for light and shade. Enemies glare with red eyes, hold a weapon and glow red; civilians hold their flippers up in the air. So you can tell at a glance who to shoot. The next two games reuse all of it.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>tux-shooter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The whole game is one canvas, with the title over it and the keys under it:</p>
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
            <p><code>width="800" height="600"</code> is the size of the drawing in pixels. The CSS may show it smaller on a phone, but the code always draws on 800 x 600. <code>&lt;kbd&gt;</code> is the HTML element for a key on the keyboard.</p>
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
            <p><code>cursor: none</code> hides the mouse pointer over the canvas: the game draws a crosshair there instead. The key caps get a thicker bottom border, so they look pressed into the page.</p>
        """),
        ("Step 2: Drawing on a canvas", """
            <p>The canvas is a picture you draw on with code. <code>getContext("2d")</code> gives the drawing tools. Position (0, 0) is the <strong>top left</strong> corner, x grows to the right and y grows <strong>down</strong>.</p>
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
            <p>Nothing on a canvas moves by itself. To animate, you draw the whole picture again, about 60 times a second, with things in slightly new places.</p>
        """),
        ("Step 3: The level data", """
            <p>The levels are data, kept apart from the code. Adding a level means adding an object, not changing the game:</p>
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
            <p><code>scene</code> says which background to draw. The penguins are described by what they look like: their face, a hat, a scarf, a suit, what they hold. The same drawing code makes all of them, so a new kind of penguin is just a new line of data. The civilians are the same on every level:</p>
            <pre><code class="language-javascript">// Everyday penguins, the same on every level: don't shoot them!
            const CIVILIANS = [
                { face: "scared", scarf: "#4a8be0" },
                { face: "scared", hat: "bow", hatColor: "#ff6f9c" }
            ];</code></pre>
            <p>Enemies are always <code>"angry"</code> and hold something, civilians are always <code>"scared"</code> and hold nothing. The drawing code turns that into a pose you can see from far away, so the player never has to guess.</p>
            <p>A <code>spot</code> is the top left of the 80 x 120 box a penguin pops up in. In a door the whole penguin shows. In a window it is drawn bigger, so only its top half shows above the sill. Each scene draws its doors and windows exactly round these spots.</p>
        """),
        ("Step 4: Drawing a penguin", """
            <p>A penguin is drawn in its own 80 x 120 box, with (0, 0) at the top left, and the code moves it into place later. Every part is lit from above, like in modern cartoon games. One small function does that for any shape: fill it with its color, lay a gradient over it that goes from a white shine at the top to a little shade at the bottom, and draw a dark outline:</p>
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
            <p>The head and body are one shape, made of curves. <code>bezierCurveTo</code> draws a curve that bends towards two points on its way, which gives smoother, rounder shapes than circles and ellipses:</p>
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
            <p>The body gets a round gradient, light at the top left, dark at the bottom. Then a trick for a cool light along its right edge: the same outline again, moved 3 pixels to the left, drawn with a thick light line, but only inside the body (<code>clip</code>). On the left side, that line falls outside the body and is cut off:</p>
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
            <p>The flippers make enemies and civilians easy to tell apart. A civilian holds both flippers up in the air. An enemy has one down, and holds a snowball up high or a weapon pointing forward:</p>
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
            <p>The faces help too. An enemy has red eyes looking in towards the middle, with a lid over the top and a thick brow sloping down. A civilian has big eyes with small pupils, raised brows, pink cheeks, an open beak and a drop of sweat. Then come the scarf, the hat and what the penguin holds, each drawn from a few curves with <code>paint</code>.</p>
            <h3>Drawing each penguin only once</h3>
            <p>That is a lot of shapes, and up to eight penguins are on the screen, drawn 60 times a second. But a penguin looks the same every time. So each look is drawn once, on a canvas of its own that is never shown, and after that the game only copies that picture with <code>drawImage</code>, which is fast:</p>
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
            <p>A <code>Map</code> remembers the pictures, with the look as the key. <code>JSON.stringify</code> turns the look into text, so two looks with the same contents share a picture. To draw on the hidden canvas with the same drawing code, <code>ctx</code> is swapped for that canvas's context for a moment, and swapped back. That is why the game makes <code>ctx</code> with <code>let</code> instead of <code>const</code>. The picture is drawn three times as big, so it stays sharp when it is shown bigger in a window.</p>
            <p>Only the stars that go round a hit penguin's head move, so they are drawn on top every time.</p>
        """),
        ("Step 5: Screens", """
            <p>A game is in one of several <strong>screens</strong> at a time: the menu, the controls, the card before a level, playing, paused, level done, won or game over. One variable keeps track:</p>
            <pre><code class="language-javascript">let screen = "menu";   // menu, controls, briefing, playing, paused, levelDone, won, gameOver</code></pre>
            <p>Each screen draws different things and reacts to different keys. Keeping it in one variable makes it impossible to be in two screens at once, for example paused and game over. A list of states like this, with rules for moving between them, is called a <strong>state machine</strong>.</p>
        """),
        ("Step 6: The game loop", """
            <p><code>requestAnimationFrame(gameLoop)</code> asks the browser to call <code>gameLoop</code> just before the next screen refresh. <code>gameLoop</code> asks again at the end, so it runs all the time.</p>
            <p>Screens refresh 60 times a second on most computers, but 120 or 144 on some. If the game moved things once per frame, it would run twice as fast on those screens. So we <strong>update</strong> the game in fixed steps of 1/60 second, as many as have passed, and <strong>draw</strong> once per frame:</p>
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
            <p><code>now</code> is the time in milliseconds. <code>Math.min(..., 250)</code> stops the game from running hundreds of steps at once after you come back from another tab, where the browser pauses the loop.</p>
            <p><code>update()</code> only runs while playing. That is how pause works: nothing changes, but the picture is still drawn.</p>
        """),
        ("Step 7: Game time", """
            <p>Targets hide again after 2 seconds. If we used the clock on the wall (<code>Date.now()</code>), the time would keep running while the game is paused, and every target would be gone when you come back. So the game keeps its own clock, which only moves in <code>update()</code>:</p>
            <pre><code class="language-javascript">function update() {
                gameTime += STEP;

                if (spawned &lt; level().targets &amp;&amp; gameTime &gt;= nextSpawnTime) {
                    spawnTarget();
                }
                ...
            }</code></pre>
            <p>Every time in the game is a <code>gameTime</code>. A target gets <code>hideTime: gameTime + TARGET_TIME</code>, and in <code>update()</code> we remove the targets whose time has passed. Enemies that get away cost a life, with a sad tone and a "-1 ♥" floating up where they were:</p>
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
            <p><code>filter</code> keeps the items where the function returns <code>true</code>, so this removes hidden targets and checks them in one go.</p>
        """),
        ("Step 8: Popping up targets", """
            <p>A spot is free if no target is in it. We don't store that as a flag on the spot, because flags like that are easy to forget to reset. We work it out when we need it:</p>
            <pre><code class="language-javascript">const freeSpots = level().spots.filter(function (spot) {
                return !targets.some(function (target) {
                    return target.spot === spot;
                });
            });
            if (freeSpots.length === 0) {
                return; // try again next step
            }</code></pre>
            <p><code>some</code> is true if at least one item matches. If all spots are taken, we don't count the target. It pops up a moment later instead. Then we pick a random spot, decide enemy or civilian (70% enemies), and pick a look for the penguin:</p>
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
            <p><code>showTime</code> is when it came up, for popping up (step 11).</p>
        """),
        ("Step 9: Mouse and shooting", """
            <p>Mouse positions come in screen pixels. If the canvas is shown smaller than 800 pixels wide, we have to scale them up to canvas pixels:</p>
            <pre><code class="language-javascript">function canvasPosition(event) {
                const box = canvas.getBoundingClientRect();
                return {
                    x: (event.clientX - box.left - canvas.clientLeft) * (WIDTH / canvas.clientWidth),
                    y: (event.clientY - box.top - canvas.clientTop) * (HEIGHT / canvas.clientHeight)
                };
            }</code></pre>
            <p><code>getBoundingClientRect()</code> gives where the canvas is on the screen. <code>clientLeft</code> is the width of the border, and <code>clientWidth</code> the width inside it.</p>
            <p>A click only shoots while playing. We check the targets from last to first, because the last one is drawn on top, and remove the first one that was hit:</p>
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
            <p><code>isHit</code> checks if the point is inside the target's rectangle: x between left and right, and y between top and bottom. A hit penguin goes into <code>hits</code>, to be knocked down, and the points float up from where you hit it (step 11).</p>
        """),
        ("Step 10: Keys and clicks for each screen", """
            <p>One <code>keydown</code> listener checks the screen first, then the key. For example, on the card before a level, Enter starts playing and Esc goes back to the menu:</p>
            <pre><code class="language-javascript">} else if (screen === "briefing") {
                if (key === "Enter") {
                    screen = "playing";
                } else if (key === "Escape") {
                    screen = "menu";
                }
            }</code></pre>
            <p>A click shoots while playing. On the other screens it does what Enter does, so the game can be played with the mouse alone:</p>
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
            <p><code>startGame()</code> resets everything for a new game, and <code>startLevel()</code> resets what belongs to one level and shows the card. Keeping all the resetting in those functions means a new game always starts clean, however the last one ended.</p>
        """),
        ("Step 11: Drawing", """
            <p><code>draw()</code> always draws the world (the scene and the penguins), then what belongs to the screen on top: the menu, the card before a level, the score and bullets, or a message, and last the crosshair.</p>
            <p>Each scene is drawn with shapes and gradients: an iceberg in the sea with caves and falling snow, a pirate ship at sunset with a waving flag and lanterns, or a brick club at night with street lamps and a neon sign that flickers. Things far away are paler, and things that glow get a round gradient that fades out. The doors and windows are drawn round the spots. Caves in the ice and doors have a round top:</p>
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
            <p>A penguin pops up into its opening and sinks back again. It rises a little too far and settles back, which makes it pop. The curve for that is a formula that goes from 0 to just over 1 and back to 1:</p>
            <pre><code class="language-javascript">function popHeight(target) {
                const t = Math.min(1, (gameTime - target.showTime) / POP_TIME);
                const k = t - 1;
                const up = 1 + 2.6 * k * k * k + 1.6 * k * k;
                const down = (target.hideTime - gameTime) / POP_TIME;
                return Math.max(0, Math.min(up, down));
            }</code></pre>
            <p>Everything outside the opening is cut off with <code>clip</code>, so the penguin really comes out of the door or window:</p>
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
            <p>In a window, <code>scale(1.5, 1.5)</code> draws the penguin half as big again, so its top half fills the window. The order matters: first the inside of the opening, then the penguin, then a soft shadow at the top and the frame round it, so they are in front:</p>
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
            <p>Behind an enemy, the opening glows red, and the glow pulses a little. Together with the red eyes and the weapon, that makes the bad guys stand out:</p>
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
            <p>A hit enemy gets X eyes and stars round its head, feathers fly off, and "+100" floats up. A civilian costs a life: "-1 ♥" floats up and the edges of the screen glow red. The score, the level and the lives are on dark see-through pills at the top, and the bullets stand in a row at the bottom.</p>
            <p>Before each level a card shows the penguins to shoot and the ones to leave alone, drawn with the same pictures as in the game:</p>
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
            <p>The messages, like "Level complete!" and "Game over", are on the same kind of card, as high as their lines need:</p>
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
            <p>A shot is a bang: a short burst of noise, played through a filter. A hit enemy is a bonk and a ding, a penguin popping up a little pop, and losing a life a sad falling tone. An empty gun just clicks, and reloading is a click-clack:</p>
            <pre><code class="language-javascript">function reload() {
                bullets = MAX_BULLETS;
                tone(900, 700, 0.04, "square", 0.08);         // click
                tone(600, 500, 0.06, "square", 0.08, 0.12);   // clack
            }</code></pre>
            <p><code>tone</code> plays a tone that slides from one pitch to another, as in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. Browsers only allow sound after a click or a key press, so the sound starts then, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Start the game. The card should show who to shoot and who not. Click to start.",
        "Shoot an enemy and a civilian, and let an enemy get away. Score and lives should change, with \"+100\" or \"-1 ♥\" floating up.",
        "Pause with P while a penguin is up, wait 5 seconds, and go on. It should still be there.",
        "Empty the gun, and reload with Space.",
        "Lose all lives, press Enter, and check that you start on level 1 with 3 lives and a score of 0.",
        "Make the browser window narrow so the canvas shrinks. The crosshair should still be where the mouse is.",
        "Play all three levels: angry penguins on the iceberg, pirates on the ship, gangsters in town.",
    ],
    "test_more": """
            <p>A test let an autopilot play: 29 penguins popped up, every one of the 25 shots banged, the 22 enemies it hit bonked, and the 3 civilians it hit by mistake cost its three lives on the last level.</p>
        """,
    "try": [
        "Add a fourth level: a new background and a new list of spots.",
        "Make targets show for a shorter time on each level.",
        "Give a bonus for a level with no civilians hit.",
    ],
}
