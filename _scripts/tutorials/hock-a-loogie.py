"""The tutorial for hock-a-loogie. Build it with: python3 _scripts/make-tutorial.py hock-a-loogie"""

SPEC = {
    "slug": "hock-a-loogie", "number": "11", "title": "Hock-A-Loogie",
    "chapter": "09", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "game loop", "images", "animation", "sprites", "mouse", "mousedown", "mouseup", "shiftKey", "timer", "levels"],
    "open": "<a href=\"/assets/hock-a-loogie/standalone.html\">Open the finished game</a>",
    "finished": "assets/hock-a-loogie/standalone.html",
    "keep_finished": True,
    "intro": [
        "You stand in front of the school and spit at whatever goes by: cars on the roof, a bike, paper planes from the windows, the principal and a squirrel. Hold the mouse button to aim. An arrow climbs up and falls back at the side of the screen, and when you let go, you spit as high as the arrow. Reach the score for each level before the time runs out.",
        "This game uses the canvas, the game loop and the screens from <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a> and <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a>. The new parts are things that move in different ways and are animated with several pictures, and aiming by holding the mouse button.",
    ],
    "steps": [
        ("The pictures", """
            <p>Make a folder for the game, with the page and a folder called <code>images</code>:</p>
            <pre><code class="language-plaintext">hock-a-loogie/
                hock-a-loogie.html
                images/
                    background.png
                    car-1.png
                    ...</code></pre>
            <p>Download these into <code>images</code> (right-click a link and save it):</p>
            <p><a href="/assets/hock-a-loogie/images/arrow.png">arrow.png</a>, <a href="/assets/hock-a-loogie/images/background-flag-1.png">background-flag-1.png</a>, <a href="/assets/hock-a-loogie/images/background-flag-2.png">background-flag-2.png</a>, <a href="/assets/hock-a-loogie/images/background-flag-3.png">background-flag-3.png</a>, <a href="/assets/hock-a-loogie/images/background.png">background.png</a>, <a href="/assets/hock-a-loogie/images/bike-1.png">bike-1.png</a>, <a href="/assets/hock-a-loogie/images/bike-2.png">bike-2.png</a>, <a href="/assets/hock-a-loogie/images/bike-3.png">bike-3.png</a>, <a href="/assets/hock-a-loogie/images/car-1.png">car-1.png</a>, <a href="/assets/hock-a-loogie/images/car-2.png">car-2.png</a>, <a href="/assets/hock-a-loogie/images/car-3.png">car-3.png</a>, <a href="/assets/hock-a-loogie/images/loogie.png">loogie.png</a>, <a href="/assets/hock-a-loogie/images/mr-hit-1.png">mr-hit-1.png</a>, <a href="/assets/hock-a-loogie/images/mr-hit-2.png">mr-hit-2.png</a>, <a href="/assets/hock-a-loogie/images/mr-look-1.png">mr-look-1.png</a>, <a href="/assets/hock-a-loogie/images/mr-look-2.png">mr-look-2.png</a>, <a href="/assets/hock-a-loogie/images/mr-walk-1.png">mr-walk-1.png</a>, <a href="/assets/hock-a-loogie/images/mr-walk-2.png">mr-walk-2.png</a>, <a href="/assets/hock-a-loogie/images/plain-left.png">plain-left.png</a>, <a href="/assets/hock-a-loogie/images/plain.png">plain.png</a>, <a href="/assets/hock-a-loogie/images/plain-right.png">plain-right.png</a>, <a href="/assets/hock-a-loogie/images/player1-1.png">player1-1.png</a>, <a href="/assets/hock-a-loogie/images/player1-2.png">player1-2.png</a>, <a href="/assets/hock-a-loogie/images/player1-3.png">player1-3.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-hit-01.png">squirrel-hit-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-hit-02.png">squirrel-hit-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-jump-01.png">squirrel-jump-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-jump-02.png">squirrel-jump-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-jump-03.png">squirrel-jump-03.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-left-jump-01.png">squirrel-left-jump-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-left-jump-02.png">squirrel-left-jump-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-stop-01.png">squirrel-stop-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-stop-02.png">squirrel-stop-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-stop-03.png">squirrel-stop-03.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-walk-01.png">squirrel-walk-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-walk-02.png">squirrel-walk-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-walk-03.png">squirrel-walk-03.png</a></p>
            <p>The game also works without them. Every target whose picture is missing is drawn as a colored box.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>hock-a-loogie.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The whole game is one canvas:</p>
            <pre><code class="language-html">&lt;canvas id="gameCanvas" width="800" height="600"&gt;&lt;/canvas&gt;</code></pre>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                background-color: black;
            }

            canvas {
                display: block;
                max-width: 100%;
                height: auto;
                margin: 0 auto;
                cursor: crosshair;
            }</code></pre>
        """),
        ("Step 2: The kinds of targets", """
            <p>There are five kinds of things to hit. What is different about them goes in one object, so the rest of the code can treat them all the same:</p>
            <pre><code class="language-javascript">const KINDS = {
                car:       { points: 10, width: 160, height: 60, color: "orange",
                             frames: ["car-1.png", "car-2.png"], hit: ["car-3.png"] },
                bike:      { points: 5, width: 120, height: 90, color: "green",
                             frames: ["bike-1.png", "bike-2.png"], hit: ["bike-3.png"] },
                ...
            };</code></pre>
            <p><code>frames</code> are the pictures it switches between when it moves, and <code>hit</code> the pictures for when it has been hit. <code>color</code> is used for the box when a picture is missing. To find out how many points a bike is worth, the code asks <code>KINDS["bike"].points</code>.</p>
        """),
        ("Step 3: Loading the pictures", """
            <p><code>loadImage</code> starts loading a picture the first time it is asked for, and remembers it by name. <code>drawImage</code> draws it if it has loaded, and a box in the fallback color if not:</p>
            <pre><code class="language-javascript">function drawImage(name, x, y, width, height, fallbackColor) {
                const image = loadImage(name);
                if (isLoaded(image)) {
                    ctx.drawImage(image, x, y, width, height);
                } else if (fallbackColor) {
                    ctx.fillStyle = fallbackColor;
                    ctx.fillRect(x, y, width, height);
                }
            }</code></pre>
            <p>The flag is drawn over the whole canvas, and has no fallback color. Without its picture, it just isn't drawn, instead of a big box hiding everything.</p>
            <p>The first version of this game kept each kind of target, the player, the arrow and the flag in its own file: eleven JavaScript files, which all had to be loaded in the right order. Here they are one page, and everything that is the same for all targets is written only once.</p>
        """),
        ("Step 4: A target", """
            <p>Every target on the screen is a plain object in the list <code>targets</code>:</p>
            <pre><code class="language-javascript">function addTarget(kind, x, y, dx, dy) {
                targets.push({
                    kind: kind,
                    x: x,
                    y: y,
                    dx: dx,
                    dy: dy,
                    age: 0,                     // steps since it showed up
                    hitTime: 0,                 // steps left of being hit
                    lookTime: 0,                // steps left of looking around
                    frames: KINDS[kind].frames, // the pictures it shows now
                    hitFrames: KINDS[kind].hit  // the pictures when it is hit
                });
            }</code></pre>
            <p><code>dx</code> and <code>dy</code> are how far it moves each step, like the ball in Brick Breaker. A car starts just off the right edge and drives left with <code>dx = -1</code>. A plane starts at a window and floats up with <code>dy = -0.5</code>.</p>
            <p>Every two seconds, <code>spawn()</code> rolls a random number to maybe add something new. A roll below 0.1 is a principal, below 0.2 a bike, and so on. There is never more than one of each kind on the screen. A roll between 0.45 and 0.5 gives you a green loogie instead, up to three. The two seconds are counted in game steps, not with <code>setInterval</code>, so nothing new shows up while the game is paused:</p>
            <pre><code class="language-javascript">spawnTimer -= STEP;
            if (spawnTimer &lt;= 0) {
                spawn();
                spawnTimer = SPAWN_TIME;
            }</code></pre>
            <p>The time left is counted the same way, with <code>timeLeft -= STEP / 1000</code> every step. The first version used three <code>setInterval</code> timers, which had to be stopped and started again at every pause, menu and level. That is easy to get wrong: going to the menu and back after finishing a level started the time bonus timer a second time, without stopping the first.</p>
        """),
        ("Step 5: Animation", """
            <p>A walking principal switches between two pictures. Which one to show comes from the target's <code>age</code>:</p>
            <pre><code class="language-javascript">function pictureOf(t) {
                const frames = t.hitTime &gt; 0 ? t.hitFrames : t.frames;
                return frames[Math.floor(t.age / 20) % frames.length];
            }</code></pre>
            <p><code>age / 20</code> goes up by one every 20 steps, a third of a second. <code>% frames.length</code> makes it go round: with two pictures it is 0, 1, 0, 1... With one picture it is always 0. While a target has been hit, it shows its hit pictures instead.</p>
        """),
        ("Step 6: Different ways of moving", """
            <p>Cars, bikes and planes just move by <code>dx</code> and <code>dy</code>. The principal stops now and then to look around:</p>
            <pre><code class="language-javascript">} else if (t.kind === "principal") {
                if (t.lookTime &gt; 0) {
                    t.lookTime--;
                    t.frames = t.lookTime &gt; 0 ? PRINCIPAL_LOOK : KINDS.principal.frames;
                } else if (Math.random() &lt; 0.005) {
                    t.lookTime = 60;
                } else if (t.hitTime === 0) {
                    t.x += t.dx;
                }
            }</code></pre>
            <p>A chance of 0.005 every step is about once every 3 seconds. Then he stands still for 60 steps (one second) with the looking pictures. When he is hit, he stands still too.</p>
            <p>The squirrel has the most to do. It peeks out for a second, jumps onto the planter on the roof, then runs along it. Every second it picks at random to walk, jump or stop:</p>
            <pre><code class="language-javascript">const SQUIRREL_MOVES = [
                { dx: 1.5, frames: ["squirrel-walk-01.png", "squirrel-walk-02.png", "squirrel-walk-03.png"] },
                { dx: 2.5, frames: ["squirrel-jump-01.png", "squirrel-jump-02.png", "squirrel-jump-03.png"] },
                { dx: 0, frames: ["squirrel-stop-01.png", "squirrel-stop-02.png", "squirrel-stop-03.png"] }
            ];</code></pre>
            <p>Each choice is a speed with its own pictures, so changing what it does is two lines: <code>t.dx = move.dx</code> and <code>t.frames = move.frames</code>. When it gets to the end of the planter, it is gone.</p>
            <p>A target is removed when it has left the screen:</p>
            <pre><code class="language-javascript">function isGone(t) {
                return t.x &lt; -200 || t.x &gt; WIDTH + 100 || t.y &lt; -100 ||
                    (t.kind === "squirrel" &amp;&amp; t.x &gt; 470);
            }</code></pre>
            <p>In the first version, a plane was removed when it was below the bottom of the screen. But planes fly <strong>up</strong>, so the first plane was never removed. It went on flying up forever, off the screen, and since there can only be one plane at a time, no new plane ever came.</p>
        """),
        ("Step 7: Aiming with the mouse", """
            <p>Holding the button down starts the arrow at the bottom. Each step it moves, and turns around at the top and the bottom:</p>
            <pre><code class="language-javascript">if (aiming) {
                arrowY += arrowDirection * ARROW_SPEED;
                if (arrowY &lt;= ARROW_TOP) {
                    arrowDirection = 1;
                } else if (arrowY &gt;= ARROW_BOTTOM) {
                    arrowDirection = -1;
                }
            }</code></pre>
            <p>Letting go spits. We listen for <code>mouseup</code> on the whole <strong>window</strong>, not just the canvas. If you move the mouse off the canvas while holding the button, you still spit when you let go, and the player doesn't get stuck aiming:</p>
            <pre><code class="language-javascript">window.addEventListener("mouseup", function (event) {
                if (aiming &amp;&amp; screen === "playing") {
                    spit(event.shiftKey &amp;&amp; loogies &gt; 0);
                }
                aiming = false;
            });</code></pre>
            <p><code>event.shiftKey</code> is true if Shift is held down at that moment. Every mouse and key event has it, so we don't need to follow the Shift key's own keydown and keyup.</p>
        """),
        ("Step 8: Where the spit lands", """
            <p>A spit flies up from the player's mouth, 6 pixels a step, until it gets to the height of the arrow. Only there, where it lands, can it hit something:</p>
            <pre><code class="language-javascript">spits = spits.filter(function (s) {
                s.y -= SPIT_SPEED;
                if (s.y &lt;= s.targetY) {
                    land(s.x, s.targetY, s.isLoogie);
                    return false;
                }
                return true;
            });</code></pre>
            <p>In the first version, a spit hit the first thing it passed on the way up. Then the best way to play was to always spit as high as you could, and the arrow didn't matter. Now you have to aim: the bike is a third of the way up, the cars are at the very top.</p>
            <pre><code class="language-javascript">function land(x, y, isLoogie) {
                for (let i = targets.length - 1; i &gt;= 0; i--) {
                    const t = targets[i];
                    const kind = KINDS[t.kind];
                    const inside = x &gt; t.x &amp;&amp; x &lt; t.x + kind.width &amp;&amp; y &gt; t.y &amp;&amp; y &lt; t.y + kind.height;
                    const peeking = t.kind === "squirrel" &amp;&amp; t.age &lt; 60;
                    if (inside &amp;&amp; t.hitTime === 0 &amp;&amp; !peeking) {
                        score += isLoogie ? kind.points * 2 : kind.points;
                        t.hitTime = 60;
                        ...
                        return;
                    }
                }
            }</code></pre>
            <ul>
                <li>Is the landing point inside the target's box? This is the same test as hitting a target in Tux Shooter.</li>
                <li><code>t.hitTime === 0</code>: a target that was just hit can't be hit again for a second. In the first version, the bike and the car checked a <code>hit</code> property that was never set, so they could be hit again and again.</li>
                <li>A loogie is worth double.</li>
                <li><code>return</code> after the first hit: one spit hits one target.</li>
              </ul>
            <p>A plane that is hit flies away to one side for good. Its <code>hitTime</code> is set to <code>Infinity</code>. <code>Infinity - 1</code> is still <code>Infinity</code>, so it can never be hit again.</p>
        """),
        ("Step 9: Levels and time", """
            <pre><code class="language-javascript">const GOALS = [20, 72, 167, 307, 514];</code></pre>
            <p>The score keeps growing through the game, and each level has a goal. When you reach it, the time you have left is your bonus, and it is added again, so it counts twice. Use your time well on the first level and you have more for the next:</p>
            <pre><code class="language-javascript">if (score &gt;= GOALS[level]) {
                if (level === GOALS.length - 1) {
                    screen = "won";
                } else {
                    bonus = Math.ceil(timeLeft);
                    aiming = false;
                    screen = "levelDone";
                }
            } else if (timeLeft &lt;= 0) {
                timeLeft = 0;
                screen = "gameOver";
            }</code></pre>
            <p>The score shows as "Score: 20 / 20", so reaching the goal should be enough. The first version used <code>&gt;</code>, and you needed 21.</p>
        """),
        ("Step 10: Drawing in the right order", """
            <p>Things drawn later are drawn on top. The cars drive on the roof, behind the flag, so they come first:</p>
            <pre><code class="language-javascript">drawImage("background.png", 0, 0, WIDTH, HEIGHT, "#4f5b69");
            targets.filter(function (t) { return t.kind === "car"; }).forEach(drawTarget);
            drawImage(FLAGS[Math.floor(steps / 20) % FLAGS.length], 0, 0, WIDTH, HEIGHT);
            targets.filter(function (t) { return t.kind !== "car"; }).forEach(drawTarget);</code></pre>
            <p>Then the spits, then the player on top of everything, and last the score, time, arrow and loogies. The flag waves with the same trick as the targets: <code>steps / 20</code>, going round the three flag pictures.</p>
            <p>The player has three pictures: standing, aiming (while <code>aiming</code> is true) and spitting (for 10 steps after a spit).</p>
        """),
    ],
    "test": [
        "Hold the button. The arrow should climb to the top, then fall back, and the player should look up.",
        "Aim at the bike and miss high. Nothing should happen, even though the spit flew past it.",
        "Hit something, and quickly hit it again. The second spit shouldn't score.",
        "Hold Shift and let go, with and without a loogie at the bottom left.",
        "Hold the button, move off the canvas and let go. You should still spit.",
        "Wait for a plane to fly off the top. Another plane should come later.",
        "Pause, wait, and go on. The time should not have run while paused.",
    ],
    "try": [
        "Use the pictures <code>squirrel-right-jump-01.png</code> to <code>05</code> to make the squirrel jump off the end of the planter, instead of just being gone.",
        "Show \"+10\" floating up from a target when it is hit.",
        "Add a new kind of target: put it in <code>KINDS</code>, give it a line in <code>spawn()</code>, and see how little else you need to change.",
    ],
}
