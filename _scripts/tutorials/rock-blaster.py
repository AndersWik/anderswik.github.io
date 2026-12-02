"""The tutorial for rock-blaster. Build it with: python3 _scripts/make-tutorial.py rock-blaster"""

SPEC = {
    "slug": "rock-blaster", "number": "02", "title": "Rock Blaster",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "keys held", "wrap around", "collision", "circles", "rotate", "translate", "power-ups", "levels", "shadowBlur", "particles", "globalAlpha", "Web Audio", "noise", "BiquadFilter", "exponentialRampToValueAtTime"],
    "intro": [
        "Fly a small ship in space and shoot the rocks. Big rocks break into two medium ones, and medium ones into two small ones. Glowing rings are power-ups: fly into them for more bullets, speed or health. It looks and sounds like the arcade game from 1979: thin glowing lines, sparks when a rock breaks, and a booming explosion.",
        "The new ideas are keys that are <strong>held down</strong>, things that <strong>wrap around</strong> the screen, and <strong>collisions between circles</strong>. It uses the same game loop, screens and game time as the <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>rock-blaster.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Again it is just a canvas, in the same TV frame as <a href="/tutorials/web/paddle/">Paddle</a>, with the keys under it:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:body}}

            /* The screen: a dark, rounded frame round the canvas, like an old TV. */
            {{css:.screen}}

            {{css:canvas}}

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets clicks through to the canvas. */
            {{css:.screen::after}}

            {{css:.keys}}</code></pre>
            <p>The faint lines across the screen are a <code>::after</code> box over the canvas, as explained in Paddle.</p>
        """),
        ("Step 2: Everything is a moving circle", """
            <p>The ship, the bullets, the rocks and the power-ups all have the same parts: <code>x</code> and <code>y</code> for the position, <code>dx</code> and <code>dy</code> for the speed per step, and a <code>radius</code>. Because they are alike, one function can move them all:</p>
            <pre><code class="language-javascript">{{fn:move}}

            {{js:move(ship);|powerUps.forEach(move);}}</code></pre>
            <p><code>%</code> gives what is left after dividing, and it makes things <strong>wrap around</strong>. With a width of 800, x = 805 becomes 5, so something leaving on the right comes back on the left. Adding <code>WIDTH</code> first handles the other side: x = -3 becomes 797.</p>
            <p>And one function checks if two of them touch. Two circles touch when the distance between their centers is less than their two radii together. <code>Math.hypot(a, b)</code> is Pythagoras, √(a² + b²):</p>
            <pre><code class="language-javascript">{{fn:touching}}</code></pre>
        """),
        ("Step 3: Keys that are held down", """
            <p>In the earlier games, every key press did one thing. Here you hold the arrow up to fly, and you can turn and shoot at the same time. A <code>keydown</code> event only says that a key went down, so we remember which keys are down right now:</p>
            <pre><code class="language-javascript">const keys = {};

            document.addEventListener("keydown", function (event) {
                keys[event.key] = true;
                ...
            });

            document.addEventListener("keyup", function (event) {
                keys[event.key] = false;
            });

            window.addEventListener("blur", function () {
                for (const key in keys) {
                    keys[key] = false;
                }
            });</code></pre>
            <p><code>update()</code> then asks <code>keys.ArrowUp</code> every step. The <code>blur</code> part matters. If you switch to another window while holding a key, the page never gets the <code>keyup</code>, and the ship would fly on forever.</p>
        """),
        ("Step 4: Flying", """
            <pre><code class="language-javascript">function steerShip() {
                if (keys.ArrowLeft) {
                    ship.angle -= TURN_SPEED;
                }
                if (keys.ArrowRight) {
                    ship.angle += TURN_SPEED;
                }

                const fast = gameTime &lt; ship.speedUntil;
                if (keys.ArrowUp) {
                    const thrust = fast ? THRUST * 2 : THRUST;
                    ship.dx += Math.cos(ship.angle) * thrust;
                    ship.dy += Math.sin(ship.angle) * thrust;
                }

                ship.dx *= FRICTION;
                ship.dy *= FRICTION;

                const maxSpeed = fast ? MAX_SPEED * 1.5 : MAX_SPEED;
                const speed = Math.hypot(ship.dx, ship.dy);
                if (speed &gt; maxSpeed) {
                    ship.dx = ship.dx / speed * maxSpeed;
                    ship.dy = ship.dy / speed * maxSpeed;
                }
            }</code></pre>
            <ul>
                <li>Thrust pushes in the direction the ship points: cos and sin of the angle, like the shot in <a href="/tutorials/web/artillery/">Artillery</a>.</li>
                <li>Thrust <strong>adds</strong> to the speed, so the ship drifts on when you let go, like in space. Friction takes away 1% each step, so it slowly stops. Real space has no friction, but the game is easier to play with it.</li>
                <li>To limit the speed, we work out the total speed with Pythagoras. If it is too high, we scale both parts down by the same amount, so the direction stays the same.</li>
              </ul>
        """),
        ("Step 5: Shooting", """
            <p>Holding Space shoots a bullet every 200 ms. With a power-up, extra bullets fly out at small angles:</p>
            <pre><code class="language-javascript">let angles = [0];
            if (gameTime &lt; ship.shotUntil &amp;&amp; ship.shotType === "triple") {
                angles = [-0.15, 0, 0.15];
            } else if (gameTime &lt; ship.shotUntil &amp;&amp; ship.shotType === "five") {
                angles = [-0.3, -0.15, 0, 0.15, 0.3];
            }

            angles.forEach(function (spread) {
                const angle = ship.angle + spread;
                bullets.push({
                    x: ship.x + Math.cos(angle) * 20,
                    y: ship.y + Math.sin(angle) * 20,
                    dx: Math.cos(angle) * BULLET_SPEED,
                    dy: Math.sin(angle) * BULLET_SPEED,
                    radius: 2,
                    hideTime: gameTime + BULLET_TIME
                });
            });</code></pre>
            <p>Bullets start 20 pixels in front of the ship, at its nose. Power-ups work with game time, like everything else: <code>shotUntil</code> is when the power-up ends. A pause doesn't use it up.</p>
        """),
        ("Step 6: Breaking rocks", """
            <p>Each bullet is checked against the rocks. A bullet that hits is removed, and so is the rock, which breaks into two smaller rocks:</p>
            <pre><code class="language-javascript">bullets = bullets.filter(function (bullet) {
                if (gameTime &gt; bullet.hideTime) {
                    return false;
                }
                const rock = rocks.find(function (r) { return touching(bullet, r); });
                if (rock) {
                    rocks.splice(rocks.indexOf(rock), 1);
                    breakRock(rock);
                    return false;
                }
                ...
                return true;
            });</code></pre>
            <p><code>find</code> gives the first rock the bullet touches, or <code>undefined</code>. We remove the rock from the list <strong>right away</strong>. If we only marked it as broken, a second bullet in the same step could hit the same rock again and break it twice.</p>
            <p>What a rock breaks into is looked up in a table, so no <code>if</code> chain is needed:</p>
            <pre><code class="language-javascript">{{js:const ROCK_S|=const SPLITS_INTO = { large: "medium", medium: "small", small: null };}}</code></pre>
            <p>A rock that comes in from the edge and a rock that breaks off another are made by the same function. Every rock gets its own shape: ten corners, each at a random distance from the middle, between 70% and 110% of its radius. It also gets a random way to turn, so some turn left and some right:</p>
            <pre><code class="language-javascript">{{fn:drawRock}}</code></pre>
            <p>To draw it, we go round the rock: corner number <code>i</code> is at the angle <code>i / 10</code> of a full turn, plus how far the rock has turned. <code>Math.cos</code> and <code>Math.sin</code> give the place at that angle and distance:</p>
            <pre><code class="language-javascript">function drawRock(rock) {
                ctx.beginPath();
                rock.corners.forEach(function (distance, i) {
                    const angle = rock.turn + i / rock.corners.length * Math.PI * 2;
                    const x = rock.x + Math.cos(angle) * distance;
                    const y = rock.y + Math.sin(angle) * distance;
                    if (i === 0) {
                        ctx.moveTo(x, y);
                    } else {
                        ctx.lineTo(x, y);
                    }
                });
                ctx.closePath();
                ctx.strokeStyle = "gray";
                ctx.lineWidth = 2;
                ctx.stroke();
            }</code></pre>
            <p>The rock is drawn in light grey with a glow round its lines, made by <code>glow</code> (step 10).</p>
            <p>Hits are still tested with a circle of the rock's radius, as in step 2. The rock's edge goes a little in and out of that circle, which is close enough, and much simpler than testing a bumpy shape.</p>
        """),
        ("Step 7: Bumping into rocks", """
            <p>When the ship touches a rock, they bounce apart and the ship takes damage:</p>
            <pre><code class="language-javascript">{{fn:crash}}</code></pre>
            <p><code>(nx, ny)</code> points from the ship to the rock, with length 1. Pushing the ship the opposite way and the rock this way makes them bounce apart. The <code>if</code> checks whether they are already moving apart. They stay touching for a few steps after a bounce, and without the check the ship would take damage every one of those steps. <code>|| 1</code> avoids dividing by zero if the centers are exactly on top of each other. The last lines make the edges of the screen glow red for a quarter of a second, and play a low thud (step 11).</p>
        """),
        ("Step 8: Levels and power-ups", """
            <p>Each level sends <code>5 + level</code> large rocks, one at a time from a random edge, a bit faster on each level. The level is done when all of them have come and been destroyed. A new kind of power-up is added on each level: <code>POWER_UPS.slice(0, level)</code> is the list of the ones you can get so far.</p>
            <p>Every level starts its clock, <code>gameTime</code>, at 0 again. Everything that remembers a time must start again too:</p>
            <pre><code class="language-javascript">{{fn:startLevel}}</code></pre>
            <p>The first version of this game forgot that, and after level 1 you couldn't shoot. Say the last shot in level 1 was at 40 000 ms. In level 2 the clock starts at 0, so <code>gameTime - ship.lastShot</code> is about -40 000, never more than <code>FIRE_DELAY</code>, and <code>shoot()</code> said no for 40 seconds. A power-up taken just before the end of a level would also have lasted far into the next one. <code>lastShot</code> starts at <code>-FIRE_DELAY</code>, so the first shot can come at once.</p>
        """),
        ("Step 9: Drawing the ship", """
            <p>The ship is a triangle pointing in its direction. Working out the turned corners with sin and cos is possible, but the canvas can do it for us. We move the canvas to the ship and turn the canvas. Then we draw a triangle pointing right, and it comes out turned:</p>
            <pre><code class="language-javascript">ctx.save();
            ctx.translate(ship.x, ship.y);
            ctx.rotate(ship.angle);
            ctx.beginPath();
            ctx.moveTo(20, 0);
            ctx.lineTo(-15, -10);
            ctx.lineTo(-15, 10);
            ctx.closePath();
            ctx.stroke();
            ctx.restore();</code></pre>
            <p><code>save()</code> and <code>restore()</code> put the canvas back afterwards, so everything drawn after the ship isn't turned too. While the arrow up is held, an orange flame is drawn behind the ship, a different length every frame, so it flickers.</p>
        """),
        ("Step 10: The vector look", """
            <p>The arcade games of 1979 had a special screen: instead of pixels, it drew lines, and they glowed. The canvas can make a line glow with a shadow that has no offset, only blur, in the same color as the line:</p>
            <pre><code class="language-javascript">{{fn:glow}}</code></pre>
            <p>Everything drawn after <code>glow</code> gets a soft light round it, until <code>ctx.shadowBlur</code> is set back to 0. The ship, the rocks, the bullets and the power-ups all glow. The text is in capitals, in the plain typewriter font from Paddle, and only white text glows.</p>
            <p>When a rock breaks, <strong>sparks</strong> fly out: a few small squares, more for a big rock, each in a random direction, that fade as they fly. Many small things that each live a short while are called <strong>particles</strong>:</p>
            <pre><code class="language-javascript">{{fn:breakRock}}</code></pre>
            <p>Every step, each spark moves and its <code>life</code> goes down from 1 towards 0. Sparks at 0 are taken out of the list, so it never grows for ever:</p>
            <pre><code class="language-javascript">{{js:sparks.forEa|sparks = sparks.filter(function (spark) { return spark.life > 0; });}}</code></pre>
            <pre><code class="language-javascript">{{fn:drawSparks}}</code></pre>
            <p><code>life</code> is also how see-through a spark is, so it fades out as it dies.</p>
            <p>Power-ups are rings in their color, with a letter inside: + for health, 3 and 5 for more bullets, S for speed. The letter is kept in the list with the rest:</p>
            <pre><code class="language-javascript">{{js:const POWER_UPS|=];}}</code></pre>
            <pre><code class="language-javascript">{{fn:drawPowerUp}}</code></pre>
            <p><code>ctx.globalAlpha</code> makes everything drawn after it see-through. A sine of the time goes slowly up and down between -1 and 1, so <code>pulse</code> goes between 0.3 and 1, and the ring breathes.</p>
            <p>When a rock hits the ship, a radial gradient makes the edges of the screen red, see-through in the middle:</p>
            <pre><code class="language-javascript">{{fn:drawHurt}}</code></pre>
        """),
        ("Step 11: Sounds", """
            <p>Shots, power-ups and bumps are <strong>tones that slide</strong>: an oscillator, as in the <a href="/tutorials/web/egg-clock/">Egg clock</a>, whose pitch moves from one frequency to another while the sound fades out. Down fast is a "pew", up is a happy pick-up sound, and very low is a thud:</p>
            <pre><code class="language-javascript">{{fn:tone}}</code></pre>
            <p><code>exponentialRampToValueAtTime</code> changes a value smoothly until a time. It can't go to exactly 0, so the volume goes to 0.001, which you can't hear.</p>
            <p>An explosion is not a tone at all, it is <strong>noise</strong>: random numbers, played as sound. We make half a second of it once, and play it through a <strong>filter</strong> that takes away the high sounds. Taking away more makes it deeper, so big rocks boom and small ones crack:</p>
            <pre><code class="language-javascript">{{fn:bang}}</code></pre>
            <p>As in Paddle, the <code>AudioContext</code> is made at the first key press, because browsers don't allow sound before that, and <strong>M</strong> turns the sound off and on:</p>
            <pre><code class="language-javascript">// Browsers only allow sound after the player has pressed something.
            if (audio === null &amp;&amp; window.AudioContext) {
                audio = new AudioContext();
            }
            if (key === "m" || key === "M") {
                sound = !sound;
            }</code></pre>
        """),
    ],
    "test": [
        "Hold the arrow up. The ship speeds up to a top speed and drifts to a stop when you let go. Fly off an edge and come back on the other side.",
        "Turn and shoot at the same time.",
        "Shoot a big rock: it breaks into two, then four small ones, with sparks and a boom each time. Each hit gives 10 points.",
        "Fly into a rock. The edges should glow red, with a thud.",
        "Pause in the middle of a power-up and wait. The time left shouldn't go down.",
        "Lose all health, press Enter, and check that the score and level start over.",
        "Open the Power-ups screen from the menu. Press M, and the menu should say the sound is off.",
    ],
    "test_more": """
            <p>A test with an autopilot, which turned to the nearest rock and kept shooting, played for eight minutes: it got through ten levels, broke 769 rocks with one explosion each, and never had more than 77 sparks at once.</p>
        """,
    "try": [
        "Let a large rock take two hits before it breaks, and draw it a little brighter after the first.",
        "Add a high score saved in <code>localStorage</code>.",
        "Bring back the enemy ships from the classic game: a ship that flies across the screen and shoots at you.",
    ],
}
