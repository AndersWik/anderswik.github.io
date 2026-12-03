"""The tutorial for city-defense. Build it with: python3 _scripts/make-tutorial.py city-defense"""

SPEC = {
    "slug": "city-defense", "number": "03", "title": "City Defense",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "game loop", "mouse", "click", "straight line", "direction", "distance", "explosions", "filter", "levels", "shadowBlur", "vector graphics", "particles", "Web Audio", "noise", "cursor"],
    "intro": [
        "Enemy missiles fall from the sky toward your six cities. Click at any point to fire a rocket from the launcher in the middle. It flies to the point of the click and explodes there. The explosion destroys each enemy missile that flies into it. Each level has more and faster missiles. When you lose all your cities, the game ends.",
        "The game uses the game loop and screens from <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a>, and the mouse from <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>. The new part is an item that flies in a straight line from one point to a different point, at a speed that you select.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>city-defense.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The game is one canvas, in the same TV frame as <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, with the keys below it. The code draws the score and the level on the canvas, as on an arcade screen. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;div class="screen"&gt;
              &lt;canvas id="gameCanvas" width="800" height="500"&gt;&lt;/canvas&gt;
            &lt;/div&gt;
            &lt;p class="keys"&gt;Click fire &amp;nbsp;·&amp;nbsp; P pause &amp;nbsp;·&amp;nbsp; Esc menu &amp;nbsp;·&amp;nbsp; M sound&lt;/p&gt;</code></pre>
            <pre><code class="language-css">{{css:body}}

            /* The screen: a dark, rounded frame round the canvas, like an old TV. */
            {{css:.screen}}

            {{css:canvas}}

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets clicks through to the canvas. */
            {{css:.screen::after}}

            {{css:.keys}}</code></pre>
            <p><code>cursor: none</code> hides the mouse pointer over the canvas, because the game draws its own crosshair there (step 8).</p>
        """),
        ("Step 2: Flying from A to B", """
            <p>Your rockets and the enemy missiles are the same. They start at one point, and fly straight to a different point. One function makes all of them:</p>
            <pre><code class="language-javascript">{{fn:newMissile}}</code></pre>
            <p>This is the main subject of the game, so read it slowly. For example, the missile starts at (400, 430), and the target is (700, 30):</p>
            <ul>
                <li>The way there is 300 across and -400 up. <code>Math.hypot(300, -400)</code> is the length of that line, 500.</li>
                <li>Divide the two parts by the length. 300 / 500 = 0.6 and -400 / 500 = -0.8. That is the <strong>direction</strong>, as a step that is exactly 1 pixel long.</li>
                <li>Multiply by <code>speed</code>. With speed 6, each step moves 3.6 across and -4.8 up, which is 6 pixels along the line.</li>
              </ul>
            <p>For this reason, the code calculates <code>dx</code> and <code>dy</code> one time, when it makes the missile. After that, to fly, it only adds them at each step:</p>
            <pre><code class="language-javascript">{{fn:fly}}</code></pre>
            <p><code>fly</code> gives true when the missile is at the target. The code cannot examine if <code>x</code> is exactly <code>targetX</code>. With steps of 3.6, it almost never lands on it. For this reason, it examines if the distance to the target is shorter than one step. Then the next step goes past it, so the missile counts as there.</p>
            <p>The code also keeps the start point, because it draws a missile as a line from its start point to its current position. That is the trail that you see behind it.</p>
        """),
        ("Step 3: Enemy missiles", """
            <pre><code class="language-javascript">{{fn:spawnEnemy}}</code></pre>
            <p>Each second (<code>SPAWN_TIME</code> = 60 steps), a new missile starts at a random position at the top. It flies toward a city that is not destroyed. On level 1, it moves 0.55 pixels each step, and on level 5, 1.15. A level has <code>15 + level * 5</code> missiles, 20 on the first and 40 on the last.</p>
            <p>The first version used <code>setInterval</code> to make a missile each second. It started a new interval each time that a game started, and did not stop the old interval. For this reason, each new game made missiles come faster, two each second, then three... A count of steps in <code>update</code> cannot have this error, and stops automatically during a pause.</p>
        """),
        ("Step 4: Fire", """
            <p>This code fires a rocket:</p>
            <pre><code class="language-javascript">function fire(x, y) {
                y = Math.min(y, GROUND - 30);
                rockets.push(newMissile(LAUNCHER_X, GROUND - 20, x, y, ROCKET_SPEED));
            }</code></pre>
            <p>A click fires a rocket from the top of the launcher to the point of the click. You cannot aim lower than immediately above the cities. If not, you can destroy them yourself. The code changes the position of the click into canvas pixels, as in Tux Shooter. For this reason, it also works on a small phone, where the canvas is smaller.</p>
            <p>The first version used <code>event.offsetX</code>, which is in screen pixels. For this reason, on a phone, the rockets went to the incorrect point.</p>
        """),
        ("Step 5: Explosions", """
            <p>This code moves the rockets and the explosions:</p>
            <pre><code class="language-javascript">rockets = rockets.filter(function (rocket) {
                if (fly(rocket)) {
                    explosions.push({ x: rocket.targetX, y: rocket.targetY, radius: 1, growing: true });
                    return false;
                }
                return true;
            });

            explosions = explosions.filter(function (explosion) {
                explosion.radius += explosion.growing ? 1.5 : -1;
                if (explosion.radius &gt;= EXPLOSION_SIZE) {
                    explosion.growing = false;
                }
                return explosion.radius &gt; 0;
            });</code></pre>
            <p>The code uses <code>filter</code> again to move items and remove them in one step. When the function gives <code>false</code>, the item goes out of the list. The code removes a rocket at its target, and adds an explosion. An explosion grows to a radius of 40, then becomes smaller until it is gone. That takes a little more than a second. During all that time, it can catch missiles.</p>
        """),
        ("Step 6: Hits and lost cities", """
            <p>This code moves the enemy missiles:</p>
            <pre><code class="language-javascript">enemies = enemies.filter(function (enemy) {
                // Inside an explosion: destroyed.
                const hit = explosions.some(function (explosion) {
                    return Math.hypot(enemy.x - explosion.x, enemy.y - explosion.y) &lt; explosion.radius;
                });
                if (hit) {
                    score += 25;
                    return false;
                }
                // At the ground: the city there is destroyed.
                if (fly(enemy)) {
                    cities.forEach(function (city) {
                        if (city.x === enemy.targetX &amp;&amp; city.alive) {
                            city.alive = false;
                            cityHit(city);
                        }
                    });
                    return false;
                }
                return true;
            });</code></pre>
            <p>The tip of an enemy missile can be in an explosion (nearer to its center than its radius). Then the explosion destroys the missile, and you receive points. A missile that arrives at the ground destroys its target city, with a boom and sparks (step 9). <code>&amp;&amp; city.alive</code> makes sure that a city that is gone is not destroyed a second time.</p>
            <p>In the first version, enemy missiles also exploded when they hit the ground. Their explosions destroyed other enemy missiles, which gave you points. For this reason, a lost city can give you points! Here, only your rockets make explosions.</p>
        """),
        ("Step 7: Levels", """
            <p>This code ends a level:</p>
            <pre><code class="language-javascript">if (citiesLeft === 0) {
                screen = "gameOver";
            } else if (enemiesLeft === 0 &amp;&amp; enemies.length === 0) {
                bonus = citiesLeft * 100;
                score += bonus;
                screen = level === LAST_LEVEL ? "won" : "levelDone";
                // Three notes going up: well done!
                [523, 659, 784].forEach(function (note, i) {
                    tone(note, note, 0.15, "square", 0.05, i * 0.12);
                });
            }</code></pre>
            <p>A level ends when all its missiles came, and no missiles are in the air. Each city that is not destroyed gives 100 points. The next level starts with all the cities again. Three notes that go up, C, E and G, say well done.</p>
        """),
        ("Step 8: Drawing", """
            <p>The arcade game is from 1980. Here it looks like <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, with thin lines that glow on a night with stars. The glow is the same method, a shadow with no offset, only blur, in the color of the line:</p>
            <pre><code class="language-javascript">{{fn:glow}}</code></pre>
            <p>A missile is a line from its start point to its current position, which is its trail, with a bright dot at its head. Enemies are red, and your rockets are light blue. Each rocket has an X where it explodes, as in the arcade game:</p>
            <pre><code class="language-javascript">{{fn:drawMissile}}

            {{fn:drawTarget}}</code></pre>
            <p>A city is three buildings, which are outlines that glow, with some yellow windows with light. A destroyed city is a dim red line of rubble:</p>
            <pre><code class="language-javascript">{{fn:drawCity}}</code></pre>
            <p>The explosions of the arcade game flicker through colors. Each 60 milliseconds, each explosion takes the next color from a list. The code adds <code>index</code>. For this reason, two explosions do not flicker at the same time, which looks more real:</p>
            <pre><code class="language-javascript">// An explosion flickers through these colors, as in the arcade game.
            {{js:const FLASH |}}

            {{fn:drawExplosion}}</code></pre>
            <p>The CSS hides the mouse pointer, and the game draws a crosshair that glows at its position. <code>mousemove</code> records the position, and <code>mouseleave</code> removes it when the mouse goes off the canvas:</p>
            <pre><code class="language-javascript">{{js:canvas.addEv|=});}}

            {{js:canvas.addEventListener("mousel|=});}}

            {{fn:drawCrosshair}}</code></pre>
            <p>The stars twinkle as in Rock Blaster, but only in the sky, above the cities. The text is in capitals, in the typewriter font from <a href="/tutorials/web/paddle/">Paddle</a>. The score, the level and the number of missiles that will come are at the top of the canvas.</p>
        """),
        ("Step 9: Sounds and sparks", """
            <p>The sounds are the same as in Rock Blaster. <code>tone</code> is for a tone that slides, and <code>bang</code> is for noise through a filter. A shot is a tone that goes up fast, a whoosh. A rocket that explodes is a short boom. A city that falls is a long, deep boom, with sparks that fly up out of it and fall back:</p>
            <pre><code class="language-javascript">{{fn:cityHit}}</code></pre>
            <pre><code class="language-javascript">{{js:sparks.forEa|});}}</code></pre>
            <p>The code adds a little to <code>dy</code> at each step, which is gravity. The sparks become slower on the way up, and fall back. Each spark fades out while its <code>life</code> goes to 0.</p>
            <p>Browsers permit sound only after the player does something. In this game, that is frequently a click, not a key. For this reason, the two use <code>startAudio</code>:</p>
            <pre><code class="language-javascript">{{fn:startAudio}}</code></pre>
            <p><strong>M</strong> turns the sound off and on, as in the other arcade games.</p>
        """),
    ],
    "test": [
        "Fire at an enemy missile. Aim a little below it, so that it flies into the explosion.",
        "Do not stop a missile. Make sure that its city falls, with a deep boom and sparks, and that your score does not increase.",
        "Click below the cities. Make sure that the rocket explodes immediately above them.",
        "Push Enter for a new game many times. Make sure that missiles come at the same speed each time.",
        "Complete a level, and examine the bonus. It must be 100 for each city that is not destroyed.",
        "Move the mouse over the game. Make sure that the crosshair follows it, on each screen.",
    ],
    "test_more": """
            <p>Two tests played automatically. An autopilot fired at the lowest missile, a little ahead of it. It won all five levels, and lost no city. It fired 150 rockets, each with a whoosh and a boom. In the second test, no player fired. The six cities fell one at a time, each with one deep boom, and the game ended.</p>
        """,
    "try": [
        "Give the launcher a limited number of rockets for each level, and show the number.",
        "Make some enemy missiles divide into three at half of the distance down.",
        "Add two more launchers at the sides. Fire from the launcher nearest to the click.",
    ],
}
