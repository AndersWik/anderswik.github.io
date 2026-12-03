"""The tutorial for invasion. Build it with: python3 _scripts/make-tutorial.py invasion"""

SPEC = {
    "slug": "invasion", "number": "05", "title": "Invasion",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "formation", "rectangles", "collision", "shields", "power-ups", "shadowBlur", "sprites", "pixel art", "animation frames", "levels", "Web Audio"],
    "intro": [
        "A formation of 40 aliens moves from side to side, and one row down each time that it touches an edge. Shoot all of them before they come down to you. They shoot back. Hide behind the four shields, which break a little at a time. Catch the power-ups that some aliens drop. There are five levels, each faster than the level before.",
        "The arcade games of the late 1970s gave the ideas for this game. The aliens are pixels that move their legs while they march, to a beat of four low notes.",
        "It uses the game loop, screens, held keys and power-ups from <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a>. The new parts are many items that move as one group, and shields that break one small block at a time.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>invasion.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in the same TV frame as <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, with the keys below it. This is the HTML and the CSS:</p>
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
        ("Step 2: All the items are rectangles", """
            <p>The ship, the aliens, the bullets, the shield blocks and the power-ups are all objects with <code>x</code>, <code>y</code>, <code>width</code> and <code>height</code>. Then one function can find if two of them touch:</p>
            <pre><code class="language-javascript">{{fn:overlaps}}</code></pre>
            <p>Two rectangles overlap if each rectangle starts before the other rectangle ends, across and down.</p>
        """),
        ("Step 3: Move as a formation", """
            <p>This code moves the aliens:</p>
            <pre><code class="language-javascript">function moveAliens() {
                const atEdge = aliens.some(function (alien) {
                    const x = alien.x + alienSpeed;
                    return x &lt; 0 || x + alien.width &gt; WIDTH;
                });
                aliens.forEach(function (alien) {
                    if (atEdge) {
                        alien.y += DROP;
                    } else {
                        alien.x += alienSpeed;
                    }
                    hitShield(alien);
                });
                if (atEdge) {
                    alienSpeed = -alienSpeed;
                }
                ...
            }</code></pre>
            <p>All aliens share one speed, <code>alienSpeed</code>. Before the move, the code asks if <strong>one</strong> of them goes past an edge. If so, they <strong>all</strong> move down a row, and the speed changes direction. If not, they all move to the side.</p>
            <p>This is the most important correction from the first version. There, each alien had its own speed, and changed direction separately at the edge. The aliens at the side turned first, and soon the formation was a disorder of aliens in different directions.</p>
            <p>Each alien that you shoot makes the other aliens a little faster (<code>alienSpeed *= 1.03</code>). For this reason, the last aliens fly fast, as in the arcade game.</p>
        """),
        ("Step 4: Shields that crumble", """
            <pre><code class="language-javascript">// Four shields, each 10 x 5 blocks of 8 x 8 pixels, shaped like an
            // arch, as in the arcade game: no blocks in the top corners, and a
            // notch at the bottom in the middle.
            {{js:shields = []|});}}</code></pre>
            <p>Each shield is small blocks of 8 by 8 pixels. It is a grid of 10 by 5, without the two top corners, and with a notch of 4 by 2 at the bottom. For this reason, it has the shape of an arch, as in the arcade game. That gives 40 blocks. A bullet that hits a block removes only that block, and stops:</p>
            <pre><code class="language-javascript">{{fn:hitShield}}</code></pre>
            <p>For this reason, the shields have holes where bullets hit them. Many shots at the same point of a shield make a hole through it. Aliens that fly into a shield also break it.</p>
        """),
        ("Step 5: Bullets", """
            <p>This code moves the bullets:</p>
            <pre><code class="language-javascript">bullets = bullets.filter(function (bullet) {
                bullet.y -= BULLET_SPEED;
                if (bullet.y + bullet.height &lt; 0 || hitShield(bullet)) {
                    return false;
                }
                const alien = aliens.find(function (a) {
                    return overlaps(bullet, a);
                });
                if (alien) {
                    killAlien(alien);
                    return false;
                }
                return true;
            });</code></pre>
            <p>As in the other games, <code>filter</code> moves each bullet, and removes it after a hit. The first version removed bullets and aliens with <code>splice</code> in the middle of a <code>forEach</code> over the same list. When the code removes an item, all the items after it move one place forward. For this reason, the loop skipped the next item, and sometimes a bullet flew directly through an alien.</p>
            <p>Hold Space to shoot. <code>shotTimer</code> counts down the steps until you can shoot again, 20, or 7 with rapid fire.</p>
        """),
        ("Step 6: Hits on the ship", """
            <p>This code is for a hit on the ship:</p>
            <pre><code class="language-javascript">if (overlaps(bullet, player)) {
                if (safeTime &lt;= 0) {
                    lives--;
                    safeTime = SAFE_TIME;
                    hurtTime = 15;
                    burst(player.x + player.width / 2, player.y + player.height / 2, 20, GREEN);
                    bang(400, 0.8);
                }
                return false;
            }</code></pre>
            <p>After a hit, no bullet can hit you for two seconds (<code>SAFE_TIME</code> = 120 steps), and the ship blinks to show it. The edges of the screen glow red for a short time, as in Rock Blaster. The ship bursts into green sparks with a boom. The blink uses the same counter. <code>Math.floor(safeTime / 6) % 2</code> changes between 0 and 1 each 6 steps.</p>
        """),
        ("Step 7: Power-ups", """
            <p>One alien in ten drops a power-up. It can be a faster ship, rapid fire, or one more life. The power-ups with a time each have their own counter of steps, <code>speedTime</code> and <code>rapidTime</code>. For this reason, they do not cancel each other, and they stop during the pause. In the first version, most aliens dropped a power-up with no type and no color. It was not visible, and it did nothing when you caught it.</p>
        """),
        ("Step 8: Aliens in pixels", """
            <p>The aliens of old arcade games were very small pictures of pixels, with the name <strong>sprites</strong>. You can write one as text. It is a list of rows, where 1 is a pixel with light and 0 is a dark pixel. Each alien has two pictures, with its legs in two different positions:</p>
            <pre><code class="language-javascript">{{js:eye: [|],}}</code></pre>
            <p>Look at it with your eyes almost closed. It is a large round eye with its pupil in the middle, and two small feet at the bottom that step in and out. There are three types, one for each part of the formation. Eyes are at the top, beetles with a split shell in the middle, and jellyfish that move their tentacles at the bottom:</p>
            <pre><code class="language-javascript">{{js:const ROW_KI|}}</code></pre>
            <p>To draw a sprite, the code makes it fill the box of the item. It draws a small rectangle for each 1. The glow is the same as in Rock Blaster, a shadow with only blur:</p>
            <pre><code class="language-javascript">{{fn:drawSprite}}</code></pre>
            <p>The <code>+ 0.3</code> makes each pixel a very little larger, so that no thin dark lines show between them. An alien is 3 pixels wide for each column of its picture. For this reason, the eye, with 9 columns, is narrower than the jellyfish, with 12. The cannon, the burst of a destroyed alien, and the small cannons that show your lives are also sprites.</p>
        """),
        ("Step 9: The march", """
            <p>The aliens of the old arcade games did not slide. They stepped, and changed their legs at each step, to a beat of four low notes, again and again. When there were fewer aliens, the beat became faster. That beat made those games scary. The aliens of this game do the same:</p>
            <pre><code class="language-javascript">{{js:const MARCH_|}}

            {{fn:march}}</code></pre>
            <p>The time between two beats is 1.2 steps for each alien on the screen, but a minimum of 6. That is 48 steps with all 40 aliens, less than a second. With the last aliens, it is 6 steps, a tenth of a second. At each beat, <code>frame</code> changes between 0 and 1. For this reason, all aliens show their other picture, and the next note plays.</p>
            <p>The bullets of the aliens move from side to side while they fall, as in the arcade game. Each bullet is a zigzag of four short lines, which turns over each 6 pixels that it falls:</p>
            <pre><code class="language-javascript">{{fn:drawAlienBullet}}</code></pre>
            <p>An alien that you shoot shows a burst for a quarter of a second, and throws sparks. It makes a short bang, with the sounds from Rock Blaster:</p>
            <pre><code class="language-javascript">{{fn:killAlien}}</code></pre>
            <p>As in all the arcade games, the sound starts at the first key push, and <strong>M</strong> turns it off and on. The power-ups are rings that pulse, with a letter, as in Rock Blaster. The text is in capitals, in the typewriter font from <a href="/tutorials/web/paddle/">Paddle</a>.</p>
        """),
    ],
    "test": [
        "Look at the formation at an edge. Make sure that all aliens move down together, and change direction.",
        "Shoot the same point of a shield some times. Make sure that it has a hole, one block at a time.",
        "Shoot aliens, and listen to the march. Make sure that it becomes faster, and that the aliens step faster.",
        "Fly into a bullet. Make sure that the ship blinks, and that no bullet hits it again for two seconds.",
        "Catch a power-up of each type.",
        "On the menu, push M. Make sure that the menu shows that the sound is off.",
    ],
    "test_more": """
            <p>A test used an autopilot that stood below the lowest alien and shot continuously. It won all five levels, 200 aliens, each with one bang. The legs changed at each beat of the march.</p>
        """,
    "try": [
        "Make only the bottom alien in each column shoot, as in the arcade game.",
        "Sometimes, send a mystery ship across the top, with a value of 100 points.",
        "Give the aliens a third picture, and use the three pictures in turn.",
    ],
}
