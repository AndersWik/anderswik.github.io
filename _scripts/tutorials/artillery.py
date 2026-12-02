"""The tutorial for artillery. Build it with: python3 _scripts/make-tutorial.py artillery"""

SPEC = {
    "slug": "artillery", "number": "08", "title": "Artillery",
    "game": "artillery-game",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "physics", "gravity", "wind", "trigonometry", "sin", "cos", "angle", "turns", "gradients", "strokeText", "particles", "screen shake", "Web Audio"],
    "intro": [
        "Two tanks take turns shooting at each other over a landscape. Set the angle and the power, think about the wind, and fire. Four hits and the other tank is out.",
        "The new idea is <strong>physics</strong>: making a shell fly in a curve with a few lines of code. It uses the same game loop and screens as the <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>, so read that one first.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>artillery.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas sits in a glossy blue window, like the web games of around the year 2000, the same as in <a href="/tutorials/web/volleyball/">Volleyball</a>. Below the canvas there are sliders and a button, so the game can be played with the mouse too:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">/*
             * The game sits in a glossy window, like the web games of around the year
             * 2000: a blue title bar with a shine, and a bar at the bottom with the keys.
             */

            body {
                background: linear-gradient(180deg, #dce9f7 0%, #b9d0ea 100%);
                color: #16233d;
                text-align: center;
                font-family: "Trebuchet MS", Verdana, sans-serif;
                padding-block: 24px;
            }

            .window {
                width: 808px;
                max-width: calc(100% - 32px);
                margin: 0 auto;
                padding: 0 4px 4px;
                box-sizing: border-box;
                background: #1f5fae;
                border: 2px solid #16233d;
                border-radius: 12px;
                box-shadow: 0 10px 24px rgba(22, 35, 61, 0.35);
                overflow: hidden;
            }

            /* The title bar: a blue gradient, with a light shine over its top half. */
            .title-bar {
                position: relative;
                display: flex;
                align-items: center;
                gap: 8px;
                margin: 0 -4px 4px;
                padding: 6px 12px;
                background: linear-gradient(180deg, #6cb8ff 0%, #2a7de1 50%, #1f63c2 51%, #2f7ae0 100%);
            }

            .title-bar h1 {
                margin: 0;
                font-size: 18px;
                font-weight: bold;
                font-style: italic;
                color: white;
                text-shadow: 1px 1px 0 #16233d, -1px -1px 0 #16233d, 1px -1px 0 #16233d, -1px 1px 0 #16233d, 2px 3px 2px rgba(0, 0, 0, 0.4);
            }

            /* A little cannonball as the window's icon. */
            .title-icon {
                width: 16px;
                height: 16px;
                border: 2px solid #16233d;
                border-radius: 50%;
                background: radial-gradient(circle at 35% 35%, #9aa3b0, #222222);
            }

            canvas {
                display: block;
                width: 100%;
                height: auto;
                border-radius: 4px;
                border: 1px solid #16233d;
                box-sizing: border-box;
            }

            .status-bar {
                margin: 4px 0 0;
                padding: 4px 8px;
                font-size: 12px;
                color: white;
                background: linear-gradient(180deg, #2a6fc4, #1a4f94);
                border-radius: 0 0 8px 8px;
            }

            /* --- The control panel under the canvas ------------------------------------ */

            .controls {
                display: flex;
                flex-wrap: wrap;
                justify-content: space-around;
                align-items: center;
                gap: 10px;
                margin-top: 4px;
                padding: 10px;
                background: linear-gradient(180deg, #e9f1fc, #c3d5ee);
                border: 1px solid #16233d;
                border-radius: 4px;
            }

            .controls label {
                display: flex;
                align-items: center;
                gap: 8px;
                font-weight: bold;
                font-style: italic;
                color: #16233d;
            }

            .controls input[type="range"] {
                width: 160px;
                accent-color: #ff8c1a;
            }

            /* The numbers sit in little sunken boxes, like a display. */
            .controls label span {
                min-width: 3.2em;
                padding: 2px 6px;
                font-style: normal;
                font-variant-numeric: tabular-nums;
                color: #7dff6a;
                background: #16233d;
                border-radius: 4px;
                box-shadow: inset 0 2px 3px rgba(0, 0, 0, 0.6);
            }

            /* A big shiny red button. */
            #fireBtn {
                padding: 8px 28px;
                font: bold italic 18px "Trebuchet MS", Verdana, sans-serif;
                color: white;
                text-shadow: 1px 1px 0 #16233d, -1px -1px 0 #16233d, 1px -1px 0 #16233d, -1px 1px 0 #16233d;
                background: linear-gradient(180deg, #ff8a7a 0%, #e8392a 50%, #c4241a 51%, #e0402f 100%);
                border: 2px solid #16233d;
                border-radius: 20px;
                box-shadow: 0 3px 0 #16233d;
                cursor: pointer;
            }

            #fireBtn:active {
                transform: translateY(3px);
                box-shadow: none;
            }</code></pre>
            <p><code>accent-color</code> colors the sliders orange, without having to rebuild them. The numbers next to them look like a small display: green on dark, with an <code>inset</code> shadow that makes them look sunk into the panel. The Fire button has the same glassy two-stop gradient as the title bar, and moves down 3 pixels while it is pressed.</p>
        """),
        ("Step 2: The tanks", """
            <p>Each tank remembers its own angle and power, so when your turn comes back, the sliders are where you left them:</p>
            <pre><code class="language-javascript">{{js:tanks = [|];}}</code></pre>
            <p><code>direction</code> is 1 for the tank on the left, which shoots to the right, and -1 for the tank on the right. Multiplying by it mirrors the shot, so both tanks can use the same code. <code>dark</code> is a darker shade of the tank's color, for the shading of its body.</p>
            <p>The sliders and the tank must always agree. All changes go through <code>setAngle()</code> and <code>setPower()</code>, which also update the sliders and the text next to them:</p>
            <pre><code class="language-javascript">{{fn:setAngle}}</code></pre>
        """),
        ("Step 3: From angle and power to speed", """
            <p>A shell needs a speed sideways (<code>dx</code>) and a speed up or down (<code>dy</code>). We have an angle and a power. Trigonometry turns one into the other. For an arrow of length <code>speed</code> at an angle:</p>
            <ul>
                <li><code>Math.cos(angle) * speed</code> is how far it goes sideways.</li>
                <li><code>Math.sin(angle) * speed</code> is how far it goes up.</li>
              </ul>
            <pre><code class="language-javascript">{{fn:fire}}</code></pre>
            <ul>
                <li>JavaScript's <code>sin</code> and <code>cos</code> use <strong>radians</strong>, not degrees. A full turn is 2π radians, so degrees × π / 180 converts.</li>
                <li><code>dy</code> is negative, because up is minus on a canvas.</li>
                <li>At 45° sin and cos are equal, so the shell starts as fast sideways as upwards. At 90° it goes straight up.</li>
              </ul>
            <p>The first line makes sure you can only fire while playing and when no shell is in the air. The last two lines are the sound of the shot and of the shell whistling through the air (step 9).</p>
        """),
        ("Step 4: Gravity and wind", """
            <p>Every step, gravity pulls the shell down a little more and the wind pushes it a little sideways. Then the shell moves by its speed:</p>
            <pre><code class="language-javascript">{{js:shell.dy += |shell.y += shell.dy;}}</code></pre>
            <p>That is all the physics. The shell starts going up (negative <code>dy</code>). Gravity adds 0.5 every step, so it slows down, stops at the top and falls faster and faster. That gives the curve by itself. Change <code>GRAVITY</code> to 0.2 and you have a game on the moon.</p>
        """),
        ("Step 5: Hit or miss", """
            <pre><code class="language-javascript">const landed = shell.y &gt;= GROUND_Y;
            const landedOnTank = landed &amp;&amp; Math.abs(shell.x - shell.target.x) &lt; 16;

            if (hitsTank(shell.x, shell.y, shell.target) || landedOnTank) {
                explode(shell.x, Math.min(shell.y, GROUND_Y), shell.target);
                shell.target.health -= DAMAGE;
                if (shell.target.health &lt;= 0) {
                    winner = player;
                    shell = null;
                    screen = "gameOver";
                    // A fanfare for the winner: up a chord, and a long last note.
                    [523, 659, 784, 1047].forEach(function (note, i) {
                        tone(note, note, i === 3 ? 0.6 : 0.15, "triangle", 0.25, 0.5 + i * 0.15);
                    });
                    return;
                }
                endTurn();
            } else if (landed || shell.x &lt; 0 || shell.x &gt; WIDTH) {
                if (landed) {
                    explode(shell.x, GROUND_Y, null);
                }
                endTurn(); // missed
            }</code></pre>
            <p>A fast shell can move 30 pixels in one step. The tank is only about 24 pixels wide, so the shell could be above the tank in one step and under the ground in the next, without ever being inside it. This problem is called <strong>tunneling</strong>. Here it is easy to fix: a shell that lands right next to the tank counts as a hit.</p>
            <p>Going off the top of the screen is fine, because gravity brings the shell back down.</p>
            <p><code>endTurn()</code> removes the shell, gives the turn to the other player, and changes the wind every second shot, so both players get the same wind once.</p>
        """),
        ("Step 6: Hold Space for power", """
            <p>Holding Space makes the power go up and down between 10 and 100, and letting go fires. Pressing sets a flag, <code>update()</code> moves the power while it is set, and <code>keyup</code> fires:</p>
            <pre><code class="language-javascript">// in update()
            if (chargingPower &amp;&amp; shell === null) {
                const power = tanks[player].power;
                if (power &gt;= 100) {
                    powerGoingUp = false;
                } else if (power &lt;= 10) {
                    powerGoingUp = true;
                }
                setPower(power + (powerGoingUp ? 1 : -1));
            }

            document.addEventListener("keyup", function (event) {
                if (event.key === " " &amp;&amp; chargingPower) {
                    chargingPower = false;
                    fire();
                }
            });</code></pre>
            <p><code>chargingPower</code> is only set by a Space press while playing. So letting go of Space in the menu doesn't fire.</p>
            <p>The keyboard listener ignores keys while a slider has focus (<code>event.target.tagName === "INPUT"</code>). A focused slider already moves with the arrow keys, and we don't want the angle to change twice.</p>
        """),
        ("Step 7: Drawing the landscape", """
            <p>Each hill layer is a list of random points, and a shape goes through them and down to the bottom corners:</p>
            <pre><code class="language-javascript">{{fn:makeHills}}</code></pre>
            <p>The points are made once per game, not every frame. Otherwise the hills would jump around 60 times a second. Each layer gets a thin light line along its top, as if the light comes from above.</p>
            <p>Every game picks one of three landscapes: a night with a moon and twinkling stars, a sunset, or a sunny day with clouds. A landscape is just data, the colors and what is in the sky:</p>
            <pre><code class="language-javascript">// Each landscape: the sky from top to bottom, what is in it, three layers
            // of hills from far to near, and the grass and earth of the ground.
            {{js:const LANDSC|=];}}</code></pre>
            <p>The sun and the moon are a disc with a radial gradient round it, which fades into the sky. Each star twinkles with a sine of the time, plus its own number, so they don't all twinkle together.</p>
        """),
        ("Step 8: Cartoon tanks and big bangs", """
            <p>A tank is a few simple shapes on top of each other: the barrel first, so the turret covers its end, then a dome, a body that is wider at the top, and treads with three wheels. A gradient from white through the tank's color to its dark shade makes it look round. The tank whose turn it is gets a yellow arrow that bobs up and down with a sine:</p>
            <pre><code class="language-javascript">{{fn:drawTank}}</code></pre>
            <p>When a shell lands, it explodes: a fireball, bits of earth thrown up, and smoke. A hit on a tank also shakes the screen, and "-25!" floats up from it:</p>
            <pre><code class="language-javascript">{{fn:explode}}</code></pre>
            <p>The fireball is a radial gradient, white in the middle, then orange, then see-through red, that grows for half a second and fades. The bits of earth fall back with gravity, and the smoke rises slowly and drifts with the wind. The shell leaves a trail of smoke too:</p>
            <pre><code class="language-javascript">// A small puff of smoke behind the shell every other step: its trail.
            {{js:if (steps % |}}}</code></pre>
            <p>The screen shake moves the whole picture a few pixels in a random direction every frame, less and less as <code>shake</code> counts down. <code>save</code> and <code>restore</code> put the canvas back afterwards:</p>
            <pre><code class="language-javascript">{{js:ctx.save();|}}}</code></pre>
            <p>The text, the title and the glossy panels are the ones from Volleyball: chunky slanted letters with an outline and a drop shadow.</p>
        """),
        ("Step 9: Sounds", """
            <p>The shot is a deep boom: noise with only the low sounds let through, like the explosions in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. While the shell flies, a soft tone slides down from high to low, the classic whistle of a falling bomb. A landing is another boom, deeper and longer for a hit, with a metallic clang. The winner gets a fanfare.</p>
            <p>Browsers only allow sound after a key press or a click. Here you can play with the mouse only, so the Fire button starts the sound too:</p>
            <pre><code class="language-javascript">// in the keydown listener
            {{js:startAudio()|}}}

            {{js:fireButton.a|=});}}</code></pre>
        """),
    ],
    "test": [
        "Press Enter to start. Change the angle with the arrow keys and the power with the slider. The numbers next to the sliders should follow.",
        "Fire with 45° and power 50. When the turn passes, the sliders should show the other tank's settings, and the arrow and the yellow outline should move to the other player.",
        "Try to fire from the menu, the pause screen and the game-over screen. Nothing should happen.",
        "Hit the other tank four times. Each hit should shake the screen. The game says who won, and Enter starts a new game with a new landscape.",
        "Play with the mouse only, and press M on the menu.",
    ],
    "test_more": """
            <p>A test let both tanks fire at random until one won: after 198 shots and 7 hits, every shot had its boom and whistle, every hit its clang, and the fanfare played once.</p>
        """,
    "try": [
        "Draw a dotted line showing where the last shot went.",
        "Let the shell make a crater: cut a circle out of the ground where it lands.",
        "Play against the computer: try random angles and powers, and keep the best one.",
    ],
}
