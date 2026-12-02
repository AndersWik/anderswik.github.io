"""The tutorial for invasion. Build it with: python3 _scripts/make-tutorial.py invasion"""

SPEC = {
    "slug": "invasion", "number": "05", "title": "Invasion",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "formation", "rectangles", "collision", "shields", "power-ups", "shadowBlur", "sprites", "pixel art", "animation frames", "levels", "Web Audio"],
    "intro": [
        "A formation of 40 aliens moves from side to side, and one row down every time it reaches an edge. Shoot them all before they get down to you. They shoot back. Hide behind the four shields, which crumble bit by bit, and catch the power-ups that some aliens drop. Five levels, each one faster. It is inspired by the arcade games of the late 1970s: aliens in pixels that move their legs as they march, to a beat of four low notes.",
        "It uses the game loop, screens, held keys and power-ups from <a href=\"/tutorials/web/brick-breaker/\">Brick Breaker</a>. The new parts are many things that move as one group, and shields that break one small block at a time.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>invasion.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in the same TV frame as <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, with the keys under it:</p>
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
        ("Step 2: Everything is a rectangle", """
            <p>The ship, the aliens, the bullets, the shield blocks and the power-ups are all objects with <code>x</code>, <code>y</code>, <code>width</code> and <code>height</code>. Then one function can tell if any two of them touch:</p>
            <pre><code class="language-javascript">{{fn:overlaps}}</code></pre>
            <p>Two rectangles overlap if each one starts before the other one ends, both across and down.</p>
        """),
        ("Step 3: Moving as a formation", """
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
            <p>All aliens share one speed, <code>alienSpeed</code>. Before moving, we ask: would <strong>any</strong> of them go past an edge? If so, they <strong>all</strong> move down a row, and the speed turns around. Otherwise they all move sideways.</p>
            <p>This is the most important fix from the first version. There each alien had its own speed and turned around on its own when it reached the edge. The aliens at the side turned first, and soon the formation was a mess of aliens going different ways.</p>
            <p>Every alien shot makes the rest a little faster (<code>alienSpeed *= 1.03</code>), so the last few aliens fly fast, like in the arcade game.</p>
        """),
        ("Step 4: Shields that crumble", """
            <pre><code class="language-javascript">// Four shields, each 10 x 5 blocks of 8 x 8 pixels, shaped like an
            // arch, as in the arcade game: no blocks in the top corners, and a
            // notch at the bottom in the middle.
            {{js:shields = []|});}}</code></pre>
            <p>Each shield is made of little blocks of 8 by 8 pixels: a grid of 10 by 5, but without the two top corners and a notch of 4 by 2 at the bottom, so it is shaped like an arch, as in the arcade game. That leaves 40 blocks. A bullet that hits a block removes just that block and stops:</p>
            <pre><code class="language-javascript">{{fn:hitShield}}</code></pre>
            <p>So the shields get holes where they are hit, and a shield shot at the same place again and again breaks through. Aliens that fly into a shield crush it too.</p>
        """),
        ("Step 5: Bullets", """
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
            <p>As in the other games, <code>filter</code> moves each bullet and drops it when it is used up. The first version removed bullets and aliens with <code>splice</code> in the middle of a <code>forEach</code> over the same list. Removing an item moves all the items after it one place forward, so the loop skipped the next one, and now and then a bullet flew straight through an alien.</p>
            <p>Hold Space to shoot. <code>shotTimer</code> counts down the steps until you may shoot again: 20, or 7 with rapid fire.</p>
        """),
        ("Step 6: Getting hit", """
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
            <p>After a hit you can't be hit again for two seconds (<code>SAFE_TIME</code> = 120 steps), and the ship blinks to show it. The edges of the screen glow red for a moment, as in Rock Blaster, and it bursts into green sparks with a boom. The blinking is worked out from the same counter: <code>Math.floor(safeTime / 6) % 2</code> changes between 0 and 1 every 6 steps.</p>
        """),
        ("Step 7: Power-ups", """
            <p>One alien in ten drops a power-up: a faster ship, rapid fire, or an extra life. The timed ones each have their own counter of steps, <code>speedTime</code> and <code>rapidTime</code>, so they don't cancel each other, and they stop during the pause. In the first version, most aliens dropped a power-up with no type and no color: invisible, and it did nothing when caught.</p>
        """),
        ("Step 8: Aliens in pixels", """
            <p>The aliens of old arcade games were tiny pictures made of pixels, called <strong>sprites</strong>. We can write one as text: a list of rows, where 1 is a lit pixel and 0 a dark one. Every alien has two pictures, with its legs one way and the other:</p>
            <pre><code class="language-javascript">{{js:eye: [|],}}</code></pre>
            <p>Squint at it: a big round eye with its pupil in the middle, and two little feet at the bottom that step in and out. There are three kinds, one for each part of the formation: eyes at the top, beetles with a split shell in the middle, and jellyfish whose tentacles wave at the bottom:</p>
            <pre><code class="language-javascript">{{js:const ROW_KI|}}</code></pre>
            <p>To draw a sprite, we stretch it over the thing's box, and draw a small rectangle for every 1. The glow is the same as in Rock Blaster, a shadow with only blur:</p>
            <pre><code class="language-javascript">{{fn:drawSprite}}</code></pre>
            <p>The <code>+ 0.3</code> makes each pixel a hair bigger, so no thin dark lines show between them. An alien is 3 pixels wide for every column of its picture, so the eye, with 9 columns, is narrower than the jellyfish, with 12. The cannon, the burst of a dead alien and the little cannons that show your lives are sprites too.</p>
        """),
        ("Step 9: The march", """
            <p>The aliens of the old arcade games didn't glide: they stepped, swapping their legs at every step, to a beat of four low notes, over and over, faster and faster as there were fewer of them. That beat is what made those games scary. Ours do the same:</p>
            <pre><code class="language-javascript">{{js:const MARCH_|}}

            {{fn:march}}</code></pre>
            <p>The time between two beats is 1.2 steps for every alien left, but at least 6: 48 steps with all 40 aliens, under a second, and 6 steps, a tenth of a second, with the last few. At every beat, <code>frame</code> swaps between 0 and 1, so all aliens show their other picture, and the next note plays.</p>
            <p>The aliens' bullets wiggle as they fall, like in the arcade game: a zigzag of four short lines, which flips every 6 pixels it falls:</p>
            <pre><code class="language-javascript">{{fn:drawAlienBullet}}</code></pre>
            <p>A shot alien shows a burst for a quarter of a second, throws sparks, and makes a short bang, with the sounds from Rock Blaster:</p>
            <pre><code class="language-javascript">{{fn:killAlien}}</code></pre>
            <p>As in all the arcade games, the sound starts at the first key press, and <strong>M</strong> turns it off and on. The power-ups are pulsing rings with a letter, as in Rock Blaster, and the text is in capitals in the typewriter font from <a href="/tutorials/web/paddle/">Paddle</a>.</p>
        """),
    ],
    "test": [
        "Watch the formation reach an edge: all aliens should move down together, and turn.",
        "Shoot the same place of a shield a few times. It should get a hole, block by block.",
        "Shoot aliens and listen to the march: it should get faster, and the aliens should step faster.",
        "Get hit. The ship should blink, and not be hit again for two seconds.",
        "Catch a power-up of each kind.",
        "Press M on the menu. It should say the sound is off.",
    ],
    "test_more": """
            <p>A test with an autopilot that stood under the lowest alien and kept shooting won all five levels: 200 aliens, each with one bang, and the legs swapped at every beat of the march.</p>
        """,
    "try": [
        "Let only the bottom alien in each column shoot, like in the arcade game.",
        "Send a mystery ship across the top now and then, worth 100 points.",
        "Give the aliens two pictures and switch between them every time they move.",
    ],
}
