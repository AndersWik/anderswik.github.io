"""The tutorial for city-defense. Build it with: python3 _scripts/make-tutorial.py city-defense"""

SPEC = {
    "slug": "city-defense", "number": "03", "title": "City Defense",
    "chapter": "09", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "game loop", "mouse", "click", "straight line", "direction", "distance", "explosions", "filter", "levels", "shadowBlur", "vector graphics", "particles", "Web Audio", "noise", "cursor"],
    "intro": [
        "Enemy missiles fall from the sky towards your six cities. Click anywhere to fire a rocket from the launcher in the middle. It flies to where you clicked and explodes there, and every enemy missile that flies into the explosion is destroyed. Each level has more and faster missiles. Lose all your cities and the game is over.",
        "The game uses the game loop and screens from <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a>, and the mouse from <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>. The new part is making something fly in a straight line from one point to another, at a speed you choose.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>city-defense.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The game is one canvas, in the same TV frame as <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, with the keys under it. The score and the level are drawn on the canvas, like on an arcade screen:</p>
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
            <p>Your rockets and the enemy missiles are the same thing: something that starts at one point and flies straight to another. One function makes them all:</p>
            <pre><code class="language-javascript">{{fn:newMissile}}</code></pre>
            <p>This is the main idea of the game, so let's take it slowly. Say the missile starts at (400, 430) and the target is (700, 30):</p>
            <ul>
                <li>The way there is 300 across and -400 up. <code>Math.hypot(300, -400)</code> is the length of that line: 500.</li>
                <li>Divide both parts by the length: 300 / 500 = 0.6 and -400 / 500 = -0.8. That is the <strong>direction</strong>, as a step that is exactly 1 pixel long.</li>
                <li>Times <code>speed</code>: with speed 6, every step moves 3.6 across and -4.8 up, which is 6 pixels along the line.</li>
              </ul>
            <p>So <code>dx</code> and <code>dy</code> are worked out once, when the missile is made. After that, flying is just adding them on each step:</p>
            <pre><code class="language-javascript">{{fn:fly}}</code></pre>
            <p><code>fly</code> returns true when the missile has got there. We can't check if <code>x</code> is exactly <code>targetX</code>: with steps of 3.6 it will almost never land on it. Instead: is the distance left shorter than one step? Then the next step would go past it, so it counts as there.</p>
            <p>The start point is kept too, because a missile is drawn as a line from where it started to where it is now. That is the trail you see behind it.</p>
        """),
        ("Step 3: Enemy missiles", """
            <pre><code class="language-javascript">{{fn:spawnEnemy}}</code></pre>
            <p>Every second (<code>SPAWN_TIME</code> = 60 steps) a new missile starts at a random place at the top and flies towards a city that is still standing. On level 1 it moves 0.55 pixels a step, on level 5 1.15. A level has <code>15 + level * 5</code> missiles: 20 on the first, 40 on the last.</p>
            <p>The first version used <code>setInterval</code> to make a missile every second, and started a new interval every time a game started, without stopping the old one. Every new game made missiles come faster: two a second, then three... Counting steps in <code>update</code> can't go wrong like that, and stops by itself during a pause.</p>
        """),
        ("Step 4: Firing", """
            <pre><code class="language-javascript">function fire(x, y) {
                y = Math.min(y, GROUND - 30);
                rockets.push(newMissile(LAUNCHER_X, GROUND - 20, x, y, ROCKET_SPEED));
            }</code></pre>
            <p>A click fires a rocket from the top of the launcher to where you clicked. You can't aim lower than just above the cities, or you could blow them up yourself. The position of the click is turned into canvas pixels like in Tux Shooter, so it also works on a small phone where the canvas is shown smaller. The first version used <code>event.offsetX</code>, which is in screen pixels, so on a phone the rockets went to the wrong place.</p>
        """),
        ("Step 5: Explosions", """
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
            <p>We use <code>filter</code> again to move things and remove them in one go: return <code>false</code> to drop an item from the list. A rocket that has arrived is removed and leaves an explosion. An explosion grows to a radius of 40, then shrinks until it is gone. That takes a bit over a second, and all that time it can catch missiles.</p>
        """),
        ("Step 6: Hits and lost cities", """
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
            <p>An enemy missile whose tip is inside any explosion (closer to its center than its radius) is destroyed, and you get points. One that reaches the ground destroys the city it was aimed at, with a boom and sparks (step 9). <code>&amp;&amp; city.alive</code> makes sure a city that is already gone isn't destroyed a second time.</p>
            <p>In the first version, enemy missiles exploded too when they hit the ground, and their explosions destroyed other enemy missiles, which gave you points. Losing a city could win you points! Here only your rockets make explosions.</p>
        """),
        ("Step 7: Levels", """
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
            <p>A level is over when all its missiles have come and none are left in the air. Every city still standing is worth 100 points. The next level starts with all the cities built again. Three notes going up, C, E and G, say well done.</p>
        """),
        ("Step 8: Drawing", """
            <p>The arcade game is from 1980. It looks like <a href="/tutorials/web/rock-blaster/">Rock Blaster</a> here: thin glowing lines on a starry night. The glow is the same trick, a shadow with no offset, only blur, in the color of the line:</p>
            <pre><code class="language-javascript">{{fn:glow}}</code></pre>
            <p>A missile is a line from where it started to where it is now, its trail, with a bright dot at its head. Enemies are red, your rockets light blue, and each rocket has an X where it will explode, as in the arcade game:</p>
            <pre><code class="language-javascript">{{fn:drawMissile}}

            {{fn:drawTarget}}</code></pre>
            <p>A city is three buildings: glowing outlines with a few yellow lit windows. A destroyed city is a dim red line of rubble:</p>
            <pre><code class="language-javascript">{{fn:drawCity}}</code></pre>
            <p>The explosions of the arcade game flicker through colors. Every 60 milliseconds, each explosion takes the next color from a list. Adding <code>index</code> makes two explosions flicker out of step, which looks more alive:</p>
            <pre><code class="language-javascript">// An explosion flickers through these colors, as in the arcade game.
            {{js:const FLASH |}}

            {{fn:drawExplosion}}</code></pre>
            <p>The mouse pointer is hidden by the CSS, and the game draws a glowing crosshair where it is instead. <code>mousemove</code> keeps track of it, and <code>mouseleave</code> forgets it when the mouse leaves the canvas:</p>
            <pre><code class="language-javascript">{{js:canvas.addEv|=});}}

            {{js:canvas.addEventListener("mousel|=});}}

            {{fn:drawCrosshair}}</code></pre>
            <p>The stars twinkle as in Rock Blaster, but only in the sky, above the cities. The text is in capitals, in the typewriter font from <a href="/tutorials/web/paddle/">Paddle</a>. The score, the level and the missiles still to come are drawn at the top of the canvas.</p>
        """),
        ("Step 9: Sounds and sparks", """
            <p>The sounds are made as in Rock Blaster: <code>tone</code> for a tone that slides, and <code>bang</code> for noise through a filter. Firing is a tone that rises fast, a whoosh. A rocket that explodes is a short boom, and a city that falls a long, deep one, with sparks that fly up out of it and fall back:</p>
            <pre><code class="language-javascript">{{fn:cityHit}}</code></pre>
            <pre><code class="language-javascript">{{js:sparks.forEa|});}}</code></pre>
            <p>Adding a little to <code>dy</code> every step is gravity: the sparks slow down on the way up, and fall back. Each spark fades out as its <code>life</code> goes to 0.</p>
            <p>Browsers only allow sound after the player has done something. In this game that is often a click, not a key, so both call <code>startAudio</code>:</p>
            <pre><code class="language-javascript">{{fn:startAudio}}</code></pre>
            <p><strong>M</strong> turns the sound off and on, as in the other arcade games.</p>
        """),
    ],
    "test": [
        "Fire at an enemy missile. Aim a little below it, so it flies into the explosion.",
        "Let a missile through. Its city should fall, with a deep boom and sparks, and your score should not go up.",
        "Click below the cities. The rocket should explode just above them.",
        "Press Enter for a new game several times. Missiles should come at the same pace every time.",
        "Finish a level and check the bonus: 100 for each city left.",
        "Move the mouse over the game. The crosshair should follow it, on every screen.",
    ],
    "test_more": """
            <p>Two tests played by themselves. An autopilot that fired at the lowest missile, a little ahead of it, won all five levels without losing a city: 150 rockets, each with a whoosh and a boom. With nobody firing, the six cities fell one by one, each with one deep boom, and the game ended.</p>
        """,
    "try": [
        "Give the launcher a limited number of rockets per level, and show how many are left.",
        "Let some enemy missiles split into three halfway down.",
        "Add two more launchers at the sides, and fire from the one nearest the click.",
    ],
}
