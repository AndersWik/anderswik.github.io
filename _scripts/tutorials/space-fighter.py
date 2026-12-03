"""The tutorial for space-fighter. Build it with: python3 _scripts/make-tutorial.py space-fighter"""

SPEC = {
    "slug": "space-fighter", "number": "04", "title": "Space fighter",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "circles", "collision", "enemy types", "power-ups", "stars", "sin", "cos", "health bar", "levels", "shadowBlur", "vector graphics", "particles", "Web Audio"],
    "intro": [
        "Fly your ship through five levels of enemies. Shoot them, move away from them and their bullets, and catch power-ups. Each level brings a new type of enemy or power-up. Between levels, the stars go past very fast. If you have no health, the game ends.",
        "The game looks and sounds like an old arcade game, the same as <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>. It has thin lines that glow, sparks, and blips and booms.",
        "This tutorial puts together many parts from the other tutorials. These are the game loop and screens, held keys, circles that touch, power-ups with timers, and different types of enemies as data. If you did the tutorials until here, almost nothing is new.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>space-fighter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in the same TV frame as Rock Blaster, with the keys below it. This is the HTML and the CSS:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:body}}

            /* The screen: a dark, rounded frame round the canvas, like an old TV. */
            {{css:.screen}}

            {{css:canvas}}

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets clicks through to the canvas. */
            {{css:.screen::after}}

            {{css:.keys}}</code></pre>
        """),
        ("Step 2: Enemies and power-ups as data", """
            <p>This is the table of enemies:</p>
            <pre><code class="language-javascript">{{js:const ENEMIE|=};}}</code></pre>
            <p>Each type of enemy is a line of numbers. These are its first level, its size, its speed, how frequently it shoots, and its value. Saucers are slow and shoot sometimes. Rockets are fast and do not shoot. Cruisers are large and slow, move from side to side, and shoot much.</p>
            <p>The power-ups have the same type of table. This function selects the types that you can see now:</p>
            <pre><code class="language-javascript">{{fn:unlocked}}</code></pre>
            <p><code>Object.keys</code> gives the names in a table, <code>["saucer", "rocket", "cruiser"]</code>. <code>unlocked(ENEMIES)</code> keeps the types whose level you have. A new enemy is a random one of those types. To add a fourth type of enemy, add one line to the table, and the drawing.</p>
        """),
        ("Step 3: All the items are circles", """
            <p>The ship, enemies, bullets and power-ups all have <code>x</code>, <code>y</code> and <code>radius</code>, with <code>x, y</code> in the middle. Then one test works for all of them, as for the rocks in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>:</p>
            <pre><code class="language-javascript">{{fn:touches}}</code></pre>
            <p>The first version tested all items as bullets, as a rectangle of 5 by 10 pixels at the top left of the item. The code drew the ship around its middle, but tested it at a corner. For this reason, bullets that clearly hit it went through, and some bullets that missed caused damage.</p>
        """),
        ("Step 4: Shoot in a fan", """
            <p>This code shoots the bullets:</p>
            <pre><code class="language-javascript">let angles = [0];
            if (shotType === "triple") {
                angles = [-SPREAD, 0, SPREAD];
            } else if (shotType === "quintuple") {
                angles = [-2 * SPREAD, -SPREAD, 0, SPREAD, 2 * SPREAD];
            }
            angles.forEach(function (angle) {
                bullets.push({
                    x: ship.x,
                    y: ship.y - SHIP_RADIUS,
                    dx: Math.sin(angle) * BULLET_SPEED,
                    dy: -Math.cos(angle) * BULLET_SPEED,
                    radius: 3
                });
            });</code></pre>
            <p>Each bullet has an angle from straight up. The sine gives the part to the side, and the cosine gives the part up, as for the paddle in <a href="/tutorials/web/brick-breaker/">Brick Breaker</a>. With angle 0, that is 0 to the side and the full speed up. The power-ups change only the list of angles.</p>
        """),
        ("Step 5: Power-ups with their own clocks", """
            <p>This function catches a power-up:</p>
            <pre><code class="language-javascript">{{fn:pickUp}}</code></pre>
            <p>Speed and the multi-shots each have their own counter. For this reason, you can have the two at the same time. In the first version, they shared one <code>setTimeout</code>. When you caught a speed power-up, it cancelled the timer of your triple shot, which then continued with no end. Also, the speed power-up set a <code>speedMultiplier</code> that no code read. For this reason, it did nothing.</p>
        """),
        ("Step 6: Health", """
            <p>A bullet removes 10 health. When you fly into an enemy, it removes 20, and destroys the enemy. A low thud shows the damage. For 15 steps, the edges of the screen glow red, the same as in Rock Blaster:</p>
            <pre><code class="language-javascript">{{fn:hurt}}</code></pre>
            <p>The color of the health bar goes from green to red:</p>
            <pre><code class="language-javascript">{{js:ctx.fillStyle = "r|}}</code></pre>
            <p>At 100 health, that is <code>rgb(0, 255, 60)</code>, green. At 50, it is a yellow orange, and near 0, it is red. <code>Math.round</code> makes the numbers integers, which <code>rgb()</code> expects.</p>
        """),
        ("Step 7: Stars and levels", """
            <p>A hundred stars move slowly down the screen. A star that goes off the bottom shows again at the top. They move on each screen, also the menu. For this reason, <code>moveStars()</code> runs in the game loop outside the <code>if (screen === "playing")</code>. On the "Level done" screen, they move 30 times as fast. It looks as if the ship jumps to the next part of space.</p>
            <p>A level has <code>20 + level * 10</code> enemies, and they come faster on each level. When all the enemies came and you destroyed them, the level is complete. After level 5, you win. The first version had no last level, and no way to win.</p>
        """),
        ("Step 8: The vector look", """
            <p>The code draws all the items as thin lines that glow, with the <code>glow</code> function from <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. It is a shadow with no offset, only blur. Each type of enemy is an outline in its own color. There is a saucer with a dome, a rocket with two fins, and a cruiser with wings:</p>
            <pre><code class="language-javascript">{{fn:drawEnemy}}</code></pre>
            <p>The code draws the shapes round the middle of the enemy, as parts of its radius. For this reason, a larger enemy is only a larger shape. <code>ellipse</code> draws an oval. The dome is half of a circle, <code>arc</code> from 0 to π. It is the top half, because <code>true</code> goes in the opposite direction.</p>
            <p>Your bullets are short streaks. A streak is a line from the bullet back one step. A bullet that goes up and to the left has a streak at the same angle. The bullets of the enemies are red dots:</p>
            <pre><code class="language-javascript">{{fn:drawBullets}}</code></pre>
            <p>Power-ups are rings in their color, with a letter in them, that slowly pulse. The letter is in the table with the other data:</p>
            <pre><code class="language-javascript">{{js:const POWER_UPS|=};}}

            {{fn:drawPowerUp}}</code></pre>
            <p>A destroyed enemy bursts into sparks in its own color, and a large enemy booms deeper:</p>
            <pre><code class="language-javascript">{{fn:explode}}

            {{fn:burst}}</code></pre>
            <p>Sparks must also continue to fly on the "Level done" screen. For this reason, they move in the game loop, outside <code>update</code>, in the same way as the stars:</p>
            <pre><code class="language-javascript">while (leftover &gt;= STEP) {
                steps++;
                moveStars();
                if (screen === "playing") {
                    update();
                }
                if (screen !== "paused") {
                    moveSparks();
                }
                leftover -= STEP;
            }</code></pre>
            <p><code>steps</code> counts each step after the page opened. The power-ups use it to pulse. For this reason, they also pulse on the Power-ups screen.</p>
        """),
        ("Step 9: Sounds", """
            <p>The sounds are the same as in Rock Blaster. <code>tone</code> slides from one pitch to a different pitch. It makes a "pew" when you shoot, a happy blip that goes up for a power-up, and a low thud for damage. <code>bang</code> plays noise through a filter for the explosions.</p>
            <p>Between levels, <code>tone</code> plays three notes, C, E and G, one after the other with its <code>delay</code>. As in all the arcade games, the sound starts at the first key push, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Shoot each type of enemy. Make sure that each type bursts into sparks of its own color. Fly into an enemy, and fly into a bullet. Look at the health bar and the red edges.",
        "Catch a triple shot, and then a speed power-up. Make sure that the two work, and that the two end after 10 seconds.",
        "Pause while a power-up is active. Make sure that its time does not decrease during the pause.",
        "Play to the end of level 1. Look at the stars, and listen to the tune.",
        "On the menu, push M. Make sure that the menu shows that the sound is off.",
    ],
    "test_more": """
            <p>A test used an autopilot, which flew below the lowest enemy and shot continuously, with full health. It won all five levels. Each shot had its "pew", each enemy its explosion, and each level its tune.</p>
        """,
    "try": [
        "Add a boss at the end of level 5. It is a large enemy that you must hit 50 times.",
        "Make the cruisers aim their bullets at the ship, with the direction method from <a href=\"/tutorials/web/city-defense/\">City Defense</a>.",
        "Add a shield power-up that stops the next three hits.",
    ],
}
