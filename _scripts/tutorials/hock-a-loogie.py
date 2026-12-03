"""The tutorial for hock-a-loogie. Build it with: python3 _scripts/make-tutorial.py hock-a-loogie"""

SPEC = {
    "slug": "hock-a-loogie", "number": "11", "title": "Hock-A-Loogie",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "game loop", "images", "animation", "sprites", "mouse", "mousedown", "mouseup", "shiftKey", "timer", "levels"],
    "open": "<a href=\"/assets/hock-a-loogie/standalone.html\">Open the complete game</a>",
    "finished": "assets/hock-a-loogie/standalone.html",
    "keep_finished": True,
    "intro": [
        "You stand in front of the school and spit at the items that go by. These are cars on the roof, a bike, paper planes from the windows, the principal and a squirrel. To aim, hold the mouse button. An arrow at the side of the screen goes up and falls back. When you release the button, you spit as high as the arrow. Make the score for each level before the time ends.",
        "This game uses the canvas, the game loop and the screens from <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a> and <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a>. The new parts are items that move in different ways, with an animation of many pictures. You also aim when you hold the mouse button.",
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
            <p>Download these pictures into <code>images</code>. To download a picture, right-click its link and save it.</p>
            <p><a href="/assets/hock-a-loogie/images/arrow.png">arrow.png</a>, <a href="/assets/hock-a-loogie/images/background-flag-1.png">background-flag-1.png</a>, <a href="/assets/hock-a-loogie/images/background-flag-2.png">background-flag-2.png</a>, <a href="/assets/hock-a-loogie/images/background-flag-3.png">background-flag-3.png</a>, <a href="/assets/hock-a-loogie/images/background.png">background.png</a>, <a href="/assets/hock-a-loogie/images/bike-1.png">bike-1.png</a>, <a href="/assets/hock-a-loogie/images/bike-2.png">bike-2.png</a>, <a href="/assets/hock-a-loogie/images/bike-3.png">bike-3.png</a>, <a href="/assets/hock-a-loogie/images/car-1.png">car-1.png</a>, <a href="/assets/hock-a-loogie/images/car-2.png">car-2.png</a>, <a href="/assets/hock-a-loogie/images/car-3.png">car-3.png</a>, <a href="/assets/hock-a-loogie/images/loogie.png">loogie.png</a>, <a href="/assets/hock-a-loogie/images/mr-hit-1.png">mr-hit-1.png</a>, <a href="/assets/hock-a-loogie/images/mr-hit-2.png">mr-hit-2.png</a>, <a href="/assets/hock-a-loogie/images/mr-look-1.png">mr-look-1.png</a>, <a href="/assets/hock-a-loogie/images/mr-look-2.png">mr-look-2.png</a>, <a href="/assets/hock-a-loogie/images/mr-walk-1.png">mr-walk-1.png</a>, <a href="/assets/hock-a-loogie/images/mr-walk-2.png">mr-walk-2.png</a>, <a href="/assets/hock-a-loogie/images/plain-left.png">plain-left.png</a>, <a href="/assets/hock-a-loogie/images/plain.png">plain.png</a>, <a href="/assets/hock-a-loogie/images/plain-right.png">plain-right.png</a>, <a href="/assets/hock-a-loogie/images/player1-1.png">player1-1.png</a>, <a href="/assets/hock-a-loogie/images/player1-2.png">player1-2.png</a>, <a href="/assets/hock-a-loogie/images/player1-3.png">player1-3.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-hit-01.png">squirrel-hit-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-hit-02.png">squirrel-hit-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-jump-01.png">squirrel-jump-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-jump-02.png">squirrel-jump-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-jump-03.png">squirrel-jump-03.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-left-jump-01.png">squirrel-left-jump-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-left-jump-02.png">squirrel-left-jump-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-stop-01.png">squirrel-stop-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-stop-02.png">squirrel-stop-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-stop-03.png">squirrel-stop-03.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-walk-01.png">squirrel-walk-01.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-walk-02.png">squirrel-walk-02.png</a>, <a href="/assets/hock-a-loogie/images/squirrel-walk-03.png">squirrel-walk-03.png</a></p>
            <p>The game also works without the pictures. If the picture of a target is not there, the game draws a colored box.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>hock-a-loogie.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. All the game is one canvas. This is the HTML and the CSS:</p>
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
        ("Step 2: The types of targets", """
            <p>There are five types of items to hit. Their differences are in one object. For this reason, the other code can use them all in the same way:</p>
            <pre><code class="language-javascript">const KINDS = {
                car:       { points: 10, width: 160, height: 60, color: "orange",
                             frames: ["car-1.png", "car-2.png"], hit: ["car-3.png"] },
                bike:      { points: 5, width: 120, height: 90, color: "green",
                             frames: ["bike-1.png", "bike-2.png"], hit: ["bike-3.png"] },
                ...
            };</code></pre>
            <p><code>frames</code> are the pictures that the target changes between when it moves. <code>hit</code> are the pictures after a hit. When a picture is not there, the box has the color <code>color</code>. To find the points for a bike, the code uses <code>KINDS["bike"].points</code>.</p>
        """),
        ("Step 3: Load the pictures", """
            <p>The first time that the game asks for a picture, <code>loadImage</code> starts to load it. It keeps the picture by name. When the picture is in memory, <code>drawImage</code> draws it. If not, it draws a box in the fallback color:</p>
            <pre><code class="language-javascript">function drawImage(name, x, y, width, height, fallbackColor) {
                const image = loadImage(name);
                if (isLoaded(image)) {
                    ctx.drawImage(image, x, y, width, height);
                } else if (fallbackColor) {
                    ctx.fillStyle = fallbackColor;
                    ctx.fillRect(x, y, width, height);
                }
            }</code></pre>
            <p>The game draws the flag over all the canvas, and the flag has no fallback color. Without its picture, the game does not draw it. A large box is not good, because it hides all the other items.</p>
            <p>The first version of this game kept each type of target, the player, the arrow and the flag in its own file. Those were eleven JavaScript files, and the page had to load them in the correct sequence. Here they are one page. The code that is the same for all targets is there only one time.</p>
        """),
        ("Step 4: A target", """
            <p>Each target on the screen is a plain object in the list <code>targets</code>:</p>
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
            <p><code>dx</code> and <code>dy</code> are the distance that it moves in each step, as the ball in Brick Breaker. A car starts immediately off the right edge, and moves left with <code>dx = -1</code>. A plane starts at a window, and floats up with <code>dy = -0.5</code>.</p>
            <p>Each two seconds, <code>spawn()</code> rolls a random number, and possibly adds a new item. A roll below 0.1 is a principal, below 0.2 a bike, and so on. There is never more than one of each type on the screen. A roll between 0.45 and 0.5 gives you a green loogie, up to three. The game counts the two seconds in game steps, not with <code>setInterval</code>. For this reason, no new item comes during a pause:</p>
            <pre><code class="language-javascript">spawnTimer -= STEP;
            if (spawnTimer &lt;= 0) {
                spawn();
                spawnTimer = SPAWN_TIME;
            }</code></pre>
            <p>The game counts the time to the end in the same way, with <code>timeLeft -= STEP / 1000</code> in each step. The first version used three <code>setInterval</code> timers. The code had to stop them and start them again at each pause, menu and level. It is easy to make an error there. After a level, when you went to the menu and back, a second time bonus timer started. The first timer did not stop.</p>
        """),
        ("Step 5: Animation", """
            <p>When the principal walks, the game changes between two pictures. The <code>age</code> of the target selects the picture:</p>
            <pre><code class="language-javascript">function pictureOf(t) {
                const frames = t.hitTime &gt; 0 ? t.hitFrames : t.frames;
                return frames[Math.floor(t.age / 20) % frames.length];
            }</code></pre>
            <p><code>age / 20</code> increases by one each 20 steps, which is a third of a second. <code>% frames.length</code> makes it go round. With two pictures, it is 0, 1, 0, 1... With one picture, it is always 0. After a hit, a target shows its hit pictures for a short time.</p>
        """),
        ("Step 6: Different movements", """
            <p>Cars, bikes and planes only move by <code>dx</code> and <code>dy</code>. Sometimes the principal stops and looks around:</p>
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
            <p>A chance of 0.005 in each step is approximately one time in 3 seconds. Then the principal stands still for 60 steps (one second), with the "look" pictures. After a hit, the principal also stands still.</p>
            <p>The squirrel does the most. It looks out for a second, and jumps onto the planter on the roof. Then it runs along the planter. Each second, it selects at random to walk, jump or stop:</p>
            <pre><code class="language-javascript">const SQUIRREL_MOVES = [
                { dx: 1.5, frames: ["squirrel-walk-01.png", "squirrel-walk-02.png", "squirrel-walk-03.png"] },
                { dx: 2.5, frames: ["squirrel-jump-01.png", "squirrel-jump-02.png", "squirrel-jump-03.png"] },
                { dx: 0, frames: ["squirrel-stop-01.png", "squirrel-stop-02.png", "squirrel-stop-03.png"] }
            ];</code></pre>
            <p>Each choice is a speed with its own pictures. For this reason, a change of movement is two lines, <code>t.dx = move.dx</code> and <code>t.frames = move.frames</code>. At the end of the planter, the squirrel goes away.</p>
            <p>When a target is off the screen, the game removes it:</p>
            <pre><code class="language-javascript">function isGone(t) {
                return t.x &lt; -200 || t.x &gt; WIDTH + 100 || t.y &lt; -100 ||
                    (t.kind === "squirrel" &amp;&amp; t.x &gt; 470);
            }</code></pre>
            <p>In the first version, the game removed a plane when it was below the bottom of the screen. But planes fly <strong>up</strong>, so the game never removed the first plane. It continued to fly up off the screen, and did not stop. Only one plane can be on the screen at a time. For this reason, no new plane came.</p>
        """),
        ("Step 7: Aim with the mouse", """
            <p>When you push the button and hold it, the arrow starts at the bottom. In each step, it moves. It turns around at the top and the bottom:</p>
            <pre><code class="language-javascript">if (aiming) {
                arrowY += arrowDirection * ARROW_SPEED;
                if (arrowY &lt;= ARROW_TOP) {
                    arrowDirection = 1;
                } else if (arrowY &gt;= ARROW_BOTTOM) {
                    arrowDirection = -1;
                }
            }</code></pre>
            <p>When you release the button, you spit. The code listens for <code>mouseup</code> on all the <strong>window</strong>, not only the canvas. You can hold the button and move the mouse off the canvas. When you release it, you spit, and the player does not stay in the aim pose:</p>
            <pre><code class="language-javascript">window.addEventListener("mouseup", function (event) {
                if (aiming &amp;&amp; screen === "playing") {
                    spit(event.shiftKey &amp;&amp; loogies &gt; 0);
                }
                aiming = false;
            });</code></pre>
            <p><code>event.shiftKey</code> is true if you hold Shift down at that time. Each mouse and key event has it. For this reason, the code does not have to record the keydown and keyup of the Shift key.</p>
        """),
        ("Step 8: Where the spit lands", """
            <p>A spit flies up from the mouth of the player, 6 pixels in each step, to the height of the arrow. It can hit an item only there, where it lands:</p>
            <pre><code class="language-javascript">spits = spits.filter(function (s) {
                s.y -= SPIT_SPEED;
                if (s.y &lt;= s.targetY) {
                    land(s.x, s.targetY, s.isLoogie);
                    return false;
                }
                return true;
            });</code></pre>
            <p>In the first version, a spit hit the first item on its way up. For this reason, the best method was to always spit as high as possible, and the arrow was not important. Now you must aim. The bike is a third of the way up, and the cars are at the top.</p>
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
                <li>Is the point where the spit lands in the box of the target? This is the same test as a hit on a target in Tux Shooter.</li>
                <li><code>t.hitTime === 0</code>. After a hit, you cannot hit a target again for a second. In the first version, the bike and the car used a <code>hit</code> property that the code never set. For this reason, you hit them again and again.</li>
                <li>A loogie gives two times the points.</li>
                <li><code>return</code> after the first hit. One spit hits one target.</li>
              </ul>
            <p>After a hit, a plane flies away to one side, and does not return. Its <code>hitTime</code> becomes <code>Infinity</code>. <code>Infinity - 1</code> is also <code>Infinity</code>. For this reason, you can never hit it again.</p>
        """),
        ("Step 9: Levels and time", """
            <pre><code class="language-javascript">const GOALS = [20, 72, 167, 307, 514];</code></pre>
            <p>The score increases through all the game, and each level has a goal. At the goal, the time to the end of the level is your bonus. The game adds it two times. If you use your time well on the first level, you have more for the next level:</p>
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
            <p>The score shows as "Score: 20 / 20". For this reason, the goal must be sufficient. The first version used <code>&gt;</code>, and you had to make 21.</p>
        """),
        ("Step 10: Draw in the correct sequence", """
            <p>The items that the game draws last are on top. The cars move on the roof, behind the flag. For this reason, they come first:</p>
            <pre><code class="language-javascript">drawImage("background.png", 0, 0, WIDTH, HEIGHT, "#4f5b69");
            targets.filter(function (t) { return t.kind === "car"; }).forEach(drawTarget);
            drawImage(FLAGS[Math.floor(steps / 20) % FLAGS.length], 0, 0, WIDTH, HEIGHT);
            targets.filter(function (t) { return t.kind !== "car"; }).forEach(drawTarget);</code></pre>
            <p>Then come the spits, and the player on top of all the items. Last come the score, the time, the arrow and the loogies. The flag moves with the same method as the targets. <code>steps / 20</code> goes round the three flag pictures.</p>
            <p>The player has three pictures. These are "stand", "aim" (when <code>aiming</code> is true) and "spit" (for 10 steps after a spit).</p>
        """),
    ],
    "test": [
        "Hold the button. Make sure that the arrow goes to the top and falls back, and that the player looks up.",
        "Aim above the bike. Make sure that nothing occurs, but the spit flew past the bike.",
        "Hit an item, and hit it again fast. Make sure that the second spit gives no points.",
        "Hold Shift and release the button, with and without a loogie at the bottom left.",
        "Hold the button, move off the canvas and release the button. Make sure that you spit.",
        "Wait until a plane flies off the top. Make sure that a different plane comes later.",
        "Pause, wait, and continue. Make sure that the time did not decrease during the pause.",
    ],
    "try": [
        "Use the pictures <code>squirrel-right-jump-01.png</code> to <code>05</code>. Make the squirrel jump off the end of the planter.",
        "After a hit on a target, show \"+10\" that moves up from the target.",
        "Add a new type of target. Put it in <code>KINDS</code>, and give it a line in <code>spawn()</code>. Look how few other changes are necessary.",
    ],
}
