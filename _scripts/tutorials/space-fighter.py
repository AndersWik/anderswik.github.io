"""The tutorial for space-fighter. Build it with: python3 _scripts/make-tutorial.py space-fighter"""

SPEC = {
    "slug": "space-fighter", "number": "04", "title": "Space fighter",
    "chapter": "09", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "circles", "collision", "enemy types", "power-ups", "stars", "sin", "cos", "health bar", "levels", "shadowBlur", "vector graphics", "particles", "Web Audio"],
    "intro": [
        "Fly your ship through five levels of enemies. Shoot them, dodge them and their bullets, and catch power-ups. Each level brings a new kind of enemy or power-up, and the stars rush past between levels. If your health runs out, the game is over. It looks and sounds like an old arcade game, the same as <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>: thin glowing lines, sparks, and blips and booms.",
        "This is the last tutorial, and it puts many things from the others together: the game loop and screens, held keys, circles that touch, power-ups with timers, and enemies of different kinds described as data. If you have followed the tutorials this far, very little here is new.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>space-fighter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in the same TV frame as Rock Blaster, with the keys under it:</p>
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
            <pre><code class="language-javascript">{{js:const ENEMIE|=};}}</code></pre>
            <p>Each kind of enemy is a line of numbers: the first level it comes on, its size, speed, how often it shoots, and what it is worth. Saucers are slow and shoot now and then. Rockets are fast and don't shoot. Cruisers are big and slow, weave from side to side, and shoot a lot. The power-ups have a table like it.</p>
            <pre><code class="language-javascript">{{fn:unlocked}}</code></pre>
            <p><code>Object.keys</code> gives the names in a table: <code>["saucer", "rocket", "cruiser"]</code>. <code>unlocked(ENEMIES)</code> keeps the ones whose level has been reached, and a new enemy is a random one of those. To add a fourth kind of enemy, you add one line to the table, and the drawing.</p>
        """),
        ("Step 3: Everything is a circle", """
            <p>The ship, enemies, bullets and power-ups all have <code>x</code>, <code>y</code> and <code>radius</code>, with <code>x, y</code> in the middle. Then one test works for all of them, like the rocks in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>:</p>
            <pre><code class="language-javascript">{{fn:touches}}</code></pre>
            <p>The first version tested everything as if it were a bullet: a rectangle of 5 by 10 pixels at the top left of the thing. The ship was drawn around its middle, but tested at a corner, so bullets that clearly hit it went through, and some that missed hurt it.</p>
        """),
        ("Step 4: Shooting in a fan", """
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
            <p>Each bullet has an angle away from straight up. sin gives the sideways part and cos the up part, as in <a href="/tutorials/web/brick-breaker/">Brick Breaker</a>'s paddle. With angle 0 that is 0 sideways and the full speed up. The power-ups only change the list of angles.</p>
        """),
        ("Step 5: Power-ups on their own clocks", """
            <pre><code class="language-javascript">{{fn:pickUp}}</code></pre>
            <p>Speed and the multi-shots each have their own counter, so you can have both at once. In the first version they shared one <code>setTimeout</code>: catching a speed power-up cancelled the timer of your triple shot, which then lasted for ever. And the speed power-up set a <code>speedMultiplier</code> that nothing ever read, so it did nothing at all.</p>
        """),
        ("Step 6: Health", """
            <p>A bullet takes 10 health and flying into an enemy 20 (and destroys it). A low thud tells you, and for 15 steps the edges of the screen glow red, the same as in Rock Blaster:</p>
            <pre><code class="language-javascript">{{fn:hurt}}</code></pre>
            <p>The health bar's color goes from green to red:</p>
            <pre><code class="language-javascript">{{js:ctx.fillStyle = "r|}}</code></pre>
            <p>At 100 health that is <code>rgb(0, 255, 60)</code>, green. At 50 it is a yellowish orange, and near 0 it is red. <code>Math.round</code> makes the numbers whole, which is what <code>rgb()</code> expects.</p>
        """),
        ("Step 7: Stars and levels", """
            <p>A hundred stars drift down the screen. A star that leaves the bottom comes back at the top. They move on every screen, even the menu, so <code>moveStars()</code> runs in the game loop outside the <code>if (screen === "playing")</code>. On the "Level done" screen they move 30 times as fast, which looks like the ship jumps to the next part of space.</p>
            <p>A level has <code>20 + level * 10</code> enemies, and they come faster on each level. When all have come and none are left, the level is done. After level 5 you win. The first version had no last level, and no way to win.</p>
        """),
        ("Step 8: The vector look", """
            <p>Everything is drawn as thin lines that glow, with the <code>glow</code> function from <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>: a shadow with no offset, only blur. Each kind of enemy is an outline in its own color: a saucer with a dome, a rocket with two fins, and a cruiser with wings:</p>
            <pre><code class="language-javascript">{{fn:drawEnemy}}</code></pre>
            <p>The shapes are drawn round the enemy's middle, as parts of its radius, so a bigger enemy is simply a bigger shape. <code>ellipse</code> draws an oval, and the dome is half a circle: <code>arc</code> from 0 to π, the top half, because <code>true</code> goes the other way round.</p>
            <p>Your bullets are short streaks: a line from where the bullet is back one step. A bullet that goes up and to the left gets a streak that leans the same way. The enemies' bullets are red dots:</p>
            <pre><code class="language-javascript">{{fn:drawBullets}}</code></pre>
            <p>Power-ups are rings in their color, with a letter inside, that slowly pulse. The letter is in the table with the rest:</p>
            <pre><code class="language-javascript">{{js:const POWER_UPS|=};}}

            {{fn:drawPowerUp}}</code></pre>
            <p>A destroyed enemy bursts into sparks in its own color, and a big one booms deeper:</p>
            <pre><code class="language-javascript">{{fn:explode}}

            {{fn:burst}}</code></pre>
            <p>Sparks should keep flying on the "Level done" screen too, so they move in the game loop, outside <code>update</code>, the same way as the stars:</p>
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
            <p><code>steps</code> counts every step since the page opened. The power-ups use it to pulse, so they pulse on the Power-ups screen too.</p>
        """),
        ("Step 9: Sounds", """
            <p>The sounds are the ones from Rock Blaster: <code>tone</code> slides from one pitch to another, for a "pew" when you shoot, a happy rising blip for a power-up and a low thud when you are hit, and <code>bang</code> plays noise through a filter for the explosions. Between levels, <code>tone</code> plays three notes, C, E and G, one after the other with its <code>delay</code>. As in all the arcade games, the sound starts at the first key press, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Shoot each kind of enemy. Each should burst into sparks of its own color. Fly into one, and get hit by a bullet, and watch the health bar and the red edges.",
        "Catch a triple shot and then a speed power-up. Both should work, and both should end after 10 seconds.",
        "Pause with a power-up running. It should not run out during the pause.",
        "Play to the end of level 1 and watch the stars, and listen for the tune.",
        "Press M on the menu. It should say the sound is off.",
    ],
    "test_more": """
            <p>A test with an autopilot, which flew under the lowest enemy and kept shooting, with its health kept full, won all five levels: every shot had its "pew", every enemy its explosion, and every level its tune.</p>
        """,
    "try": [
        "Add a boss at the end of level 5: a big enemy that takes 50 hits.",
        "Let the cruisers aim their bullets at the ship, using the direction trick from <a href=\"/tutorials/web/city-defense/\">City Defense</a>.",
        "Add a shield power-up that takes the next three hits for you.",
    ],
}
