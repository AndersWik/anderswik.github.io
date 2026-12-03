"""The tutorial for rock-blaster. Build it with: python3 _scripts/make-tutorial.py rock-blaster"""

SPEC = {
    "slug": "rock-blaster", "number": "02", "title": "Rock Blaster",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "keys held", "wrap around", "collision", "circles", "rotate", "translate", "power-ups", "levels", "shadowBlur", "particles", "globalAlpha", "Web Audio", "noise", "BiquadFilter", "exponentialRampToValueAtTime"],
    "intro": [
        "Fly a small ship in space and shoot the rocks. Large rocks break into two medium rocks, and medium rocks into two small rocks. Rings that glow are power-ups. Fly into them for more bullets, speed or health.",
        "The game looks and sounds like the arcade game from 1979. It has thin lines that glow, sparks when a rock breaks, and a loud explosion.",
        "The new subjects are keys that you <strong>hold down</strong>, items that <strong>wrap around</strong> the screen, and <strong>collisions between circles</strong>. It uses the same game loop, screens and game time as the <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>rock-blaster.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Again, it is only a canvas, in the same TV frame as <a href="/tutorials/web/paddle/">Paddle</a>, with the keys below it. This is the HTML and the CSS:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">{{css:body}}

            /* The screen: a dark, rounded frame round the canvas, like an old TV. */
            {{css:.screen}}

            {{css:canvas}}

            /* Faint lines across the screen, and darker corners, laid over the canvas.
               pointer-events: none lets clicks through to the canvas. */
            {{css:.screen::after}}

            {{css:.keys}}</code></pre>
            <p>The pale lines across the screen are a <code>::after</code> box over the canvas, as in Paddle.</p>
        """),
        ("Step 2: All the items are circles that move", """
            <p>The ship, the bullets, the rocks and the power-ups all have the same parts. These are <code>x</code> and <code>y</code> for the position, <code>dx</code> and <code>dy</code> for the speed in each step, and a <code>radius</code>. Because they are the same, one function can move all of them:</p>
            <pre><code class="language-javascript">{{fn:move}}

            {{js:move(ship);|powerUps.forEach(move);}}</code></pre>
            <p><code>%</code> gives the remainder of a division, and it makes items <strong>wrap around</strong>. With a width of 800, x = 805 becomes 5. For this reason, an item that goes off on the right shows again on the left. The code first adds <code>WIDTH</code> for the other side. Then x = -3 becomes 797.</p>
            <p>One function finds if two of them touch. Two circles touch when the distance between their centers is less than the sum of their two radii. <code>Math.hypot(a, b)</code> is Pythagoras, √(a² + b²):</p>
            <pre><code class="language-javascript">{{fn:touching}}</code></pre>
        """),
        ("Step 3: Keys that you hold down", """
            <p>In the earlier games, each key push did one thing. Here, you hold the arrow up to fly, and you can turn and shoot at the same time. A <code>keydown</code> event only shows that a key went down. For this reason, the code records the keys that are down now:</p>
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
            <p>Then <code>update()</code> asks <code>keys.ArrowUp</code> at each step. The <code>blur</code> part is important. If you go to a different window while you hold a key, the page never receives the <code>keyup</code>. Then the ship continues to fly with no end.</p>
        """),
        ("Step 4: Fly", """
            <p>This code moves the ship:</p>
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
                <li>Thrust pushes in the direction of the ship. It uses the cosine and the sine of the angle, as the shot in <a href="/tutorials/web/artillery/">Artillery</a>.</li>
                <li>Thrust <strong>adds</strong> to the speed. For this reason, the ship continues to move when you release the key, as in space. Friction removes 1% each step, so it slowly stops. Real space has no friction, but the game is easier with it.</li>
                <li>To limit the speed, the code calculates the total speed with Pythagoras. If it is too high, the code makes the two parts smaller by the same quantity. For this reason, the direction stays the same.</li>
              </ul>
        """),
        ("Step 5: Shoot", """
            <p>When you hold Space, the ship shoots a bullet each 200 ms. With a power-up, more bullets fly out at small angles:</p>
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
            <p>Bullets start 20 pixels in front of the ship, at its nose. Power-ups use game time, as all the other parts do. <code>shotUntil</code> is the time when the power-up ends. A pause does not use its time.</p>
        """),
        ("Step 6: Break rocks", """
            <p>The code examines each bullet against the rocks. It removes a bullet that hits. It also removes the rock, which breaks into two smaller rocks:</p>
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
            <p><code>find</code> gives the first rock that the bullet touches, or <code>undefined</code>. The code removes the rock from the list <strong>immediately</strong>. If the code only marks it as broken, a second bullet in the same step can hit the same rock and break it two times.</p>
            <p>A table gives the result when a rock breaks. For this reason, an <code>if</code> chain is not necessary:</p>
            <pre><code class="language-javascript">{{js:const ROCK_S|=const SPLITS_INTO = { large: "medium", medium: "small", small: null };}}</code></pre>
            <p>The same function makes a rock that comes in from the edge, and a rock that breaks off a different rock. Each rock has its own shape. It has ten corners, each at a random distance from the middle, between 70% and 110% of its radius. It also has a random direction to turn, so some turn left and some turn right:</p>
            <pre><code class="language-javascript">{{fn:drawRock}}</code></pre>
            <p>To draw it, the code goes round the rock. Corner number <code>i</code> is at the angle <code>i / 10</code> of a full turn, plus the angle of the rock. <code>Math.cos</code> and <code>Math.sin</code> give the position at that angle and distance:</p>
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
            <p>The rock is light gray, with a glow round its lines from <code>glow</code> (step 10).</p>
            <p>The test for hits uses a circle with the radius of the rock, as in step 2. The edge of the rock goes a little in and out of that circle. That is sufficiently accurate, and much simpler than a test of an irregular shape.</p>
        """),
        ("Step 7: Hit rocks", """
            <p>When the ship touches a rock, they bounce apart, and the ship receives damage:</p>
            <pre><code class="language-javascript">{{fn:crash}}</code></pre>
            <p><code>(nx, ny)</code> points from the ship to the rock, with length 1. The code pushes the ship in the opposite direction, and the rock in this direction. For this reason, they bounce apart. The <code>if</code> finds if they move apart at that time. They touch for some steps after a bounce. Without the test, the ship receives damage at each of those steps.</p>
            <p><code>|| 1</code> prevents a division by zero if the centers are exactly on top of each other. The last lines make the edges of the screen glow red for a quarter of a second, and play a low thud (step 11).</p>
        """),
        ("Step 8: Levels and power-ups", """
            <p>Each level sends <code>5 + level</code> large rocks, one at a time from a random edge, a little faster on each level. The level is complete when all of them came, and you destroyed them. Each level adds a new type of power-up. <code>POWER_UPS.slice(0, level)</code> is the list of the power-ups that you can receive now.</p>
            <p>Each level starts its clock, <code>gameTime</code>, at 0 again. All the values that record a time must also start again:</p>
            <pre><code class="language-javascript">{{fn:startLevel}}</code></pre>
            <p>The first version of this game did not do that, and after level 1 you cannot shoot. For example, the last shot in level 1 was at 40 000 ms. In level 2, the clock starts at 0. For this reason, <code>gameTime - ship.lastShot</code> is approximately -40 000, never more than <code>FIRE_DELAY</code>. Then <code>shoot()</code> refused for 40 seconds.</p>
            <p>A power-up that you took immediately before the end of a level also continued far into the next level. <code>lastShot</code> starts at <code>-FIRE_DELAY</code>, so the first shot can come immediately.</p>
        """),
        ("Step 9: Draw the ship", """
            <p>The ship is a triangle that points in its direction. You can calculate the turned corners with sin and cos, but the canvas can do it. The code moves the canvas to the ship, and turns the canvas. Then it draws a triangle that points right, and the result points in the direction of the ship:</p>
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
            <p><code>save()</code> and <code>restore()</code> put back the canvas after this. For this reason, the drawings after the ship are not turned. While you hold the arrow up, the code draws an orange flame behind the ship. It has a different length in each frame, so it flickers.</p>
        """),
        ("Step 10: The vector look", """
            <p>The arcade games of 1979 had a special screen. It drew lines, not pixels, and the lines glowed. The canvas can make a line glow with a shadow that has no offset, only blur, in the same color as the line:</p>
            <pre><code class="language-javascript">{{fn:glow}}</code></pre>
            <p>All the drawings after <code>glow</code> have a soft light round them, until the code sets <code>ctx.shadowBlur</code> back to 0. The ship, the rocks, the bullets and the power-ups all glow. The text is in capitals, in the plain typewriter font from Paddle, and only white text glows.</p>
            <p>When a rock breaks, <strong>sparks</strong> fly out. They are some small squares, more for a large rock, each in a random direction. They fade while they fly. The name of many small items that each exist for a short time is <strong>particles</strong>:</p>
            <pre><code class="language-javascript">{{fn:breakRock}}</code></pre>
            <p>At each step, each spark moves, and its <code>life</code> decreases from 1 toward 0. The code removes sparks at 0 from the list. For this reason, the list never grows without an end:</p>
            <pre><code class="language-javascript">{{js:sparks.forEa|sparks = sparks.filter(function (spark) { return spark.life > 0; });}}</code></pre>
            <pre><code class="language-javascript">{{fn:drawSparks}}</code></pre>
            <p><code>life</code> also sets the transparency of a spark, so it fades out at its end.</p>
            <p>Power-ups are rings in their color, with a letter in them. The + is for health, 3 and 5 are for more bullets, and S is for speed. The list keeps the letter with the other data:</p>
            <pre><code class="language-javascript">{{js:const POWER_UPS|=];}}</code></pre>
            <pre><code class="language-javascript">{{fn:drawPowerUp}}</code></pre>
            <p><code>ctx.globalAlpha</code> makes all the drawings after it transparent. A sine of the time goes slowly up and down between -1 and 1. For this reason, <code>pulse</code> goes between 0.3 and 1, and the ring becomes brighter and darker.</p>
            <p>When a rock hits the ship, a radial gradient makes the edges of the screen red, and the middle transparent:</p>
            <pre><code class="language-javascript">{{fn:drawHurt}}</code></pre>
        """),
        ("Step 11: Sounds", """
            <p>Shots, power-ups and hits are <strong>tones that slide</strong>. An oscillator, as in the <a href="/tutorials/web/egg-clock/">Egg clock</a>, moves its pitch from one frequency to a different frequency while the sound fades out. Fast down is a "pew", up is a happy sound for a power-up, and very low is a thud:</p>
            <pre><code class="language-javascript">{{fn:tone}}</code></pre>
            <p><code>exponentialRampToValueAtTime</code> changes a value smoothly until a time. It cannot go to exactly 0. For this reason, the volume goes to 0.001, which you cannot hear.</p>
            <p>An explosion is not a tone. It is <strong>noise</strong>, which is random numbers that play as sound. The code makes half a second of noise one time. It plays it through a <strong>filter</strong> that removes the high sounds. When the filter removes more, the sound is deeper. For this reason, large rocks boom, and small rocks crack:</p>
            <pre><code class="language-javascript">{{fn:bang}}</code></pre>
            <p>As in Paddle, the code makes the <code>AudioContext</code> at the first key push, because browsers do not permit sound before that. <strong>M</strong> turns the sound off and on:</p>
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
        "Hold the arrow up. Make sure that the ship increases speed to a maximum, and stops slowly when you release the key. Fly off an edge, and make sure that the ship shows again on the other side.",
        "Turn and shoot at the same time.",
        "Shoot a large rock. Make sure that it breaks into two rocks, then four small rocks, with sparks and a boom each time. Each hit gives 10 points.",
        "Fly into a rock. Make sure that the edges glow red, with a thud.",
        "Pause in the middle of a power-up, and wait. Make sure that the time of the power-up does not decrease.",
        "Lose all health, and push Enter. Make sure that the score and the level start again.",
        "From the menu, open the Power-ups screen. Push M. Make sure that the menu shows that the sound is off.",
    ],
    "test_more": """
            <p>A test with an autopilot played for eight minutes. The autopilot turned to the nearest rock, and shot continuously. It completed ten levels, and broke 769 rocks with one explosion each. There were never more than 77 sparks at the same time.</p>
        """,
    "try": [
        "Make a large rock break only after two hits. Draw it a little brighter after the first hit.",
        "Add a high score, and save it in <code>localStorage</code>.",
        "Add the enemy ships from the classic game. An enemy ship flies across the screen and shoots at you.",
    ],
}
