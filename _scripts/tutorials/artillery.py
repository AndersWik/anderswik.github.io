"""The tutorial for artillery. Build it with: python3 _scripts/make-tutorial.py artillery"""

SPEC = {
    "slug": "artillery", "number": "08", "title": "Artillery",
    "game": "artillery-game",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "physics", "gravity", "wind", "trigonometry", "sin", "cos", "angle", "turns", "gradients", "strokeText", "particles", "screen shake", "Web Audio"],
    "intro": [
        "Two tanks, in turn, shoot at each other over a landscape. Set the angle and the power, look at the wind, and fire. After four hits, the other tank is out of the game.",
        "The new subject is <strong>physics</strong>. Some lines of code make a shell fly in a curve. The game uses the same game loop and screens as the <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>. For this reason, read that tutorial first.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>artillery.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in a shiny blue window, as in <a href="/tutorials/web/volleyball/">Volleyball</a>. Below the canvas, there are sliders and a button. For this reason, you can also play the game with the mouse. This is the HTML and the CSS:</p>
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
            <p><code>accent-color</code> makes the sliders orange, and you do not have to make new sliders. The numbers next to them look like a small display. They are green on dark, with an <code>inset</code> shadow that makes them look lower than the panel. The Fire button has the same gradient of glass with two stops as the title bar. It moves down 3 pixels while you push it.</p>
        """),
        ("Step 2: The tanks", """
            <p>Each tank records its own angle and power. For this reason, at your next turn, the sliders have the same values as at the end of your last turn:</p>
            <pre><code class="language-javascript">{{js:tanks = [|];}}</code></pre>
            <p><code>direction</code> is 1 for the tank on the left, which shoots to the right, and -1 for the tank on the right. When the code multiplies by it, the shot changes direction. For this reason, the two tanks can use the same code. <code>dark</code> is a darker color of the tank, for the shade of its body.</p>
            <p>The sliders and the tank must always agree. All changes go through <code>setAngle()</code> and <code>setPower()</code>, which also change the sliders and the text next to them:</p>
            <pre><code class="language-javascript">{{fn:setAngle}}</code></pre>
        """),
        ("Step 3: From angle and power to speed", """
            <p>A shell must have a speed to the side (<code>dx</code>), and a speed up or down (<code>dy</code>). The code has an angle and a power. Trigonometry changes one into the other. For an arrow of length <code>speed</code> at an angle:</p>
            <ul>
                <li><code>Math.cos(angle) * speed</code> is the distance to the side.</li>
                <li><code>Math.sin(angle) * speed</code> is the distance up.</li>
              </ul>
            <p>This function fires a shell:</p>
            <pre><code class="language-javascript">{{fn:fire}}</code></pre>
            <ul>
                <li><code>sin</code> and <code>cos</code> in JavaScript use <strong>radians</strong>, not degrees. A full turn is 2π radians. For this reason, degrees × π / 180 gives radians.</li>
                <li><code>dy</code> is negative, because up is minus on a canvas.</li>
                <li>At 45°, sin and cos are equal. For this reason, the shell starts as fast to the side as up. At 90°, it goes straight up.</li>
              </ul>
            <p>The first line makes sure that you can fire only during the game, and when no shell is in the air. The last two lines make the sound of the shot, and the whistle of the shell in the air (step 9).</p>
        """),
        ("Step 4: Gravity and wind", """
            <p>At each step, gravity pulls the shell down a little more, and the wind pushes it a little to the side. Then the shell moves by its speed:</p>
            <pre><code class="language-javascript">{{js:shell.dy += |shell.y += shell.dy;}}</code></pre>
            <p>That is all the physics. At the start, the shell goes up (negative <code>dy</code>). Gravity adds 0.5 at each step. For this reason, it becomes slower, stops at the top, and falls faster and faster. That gives the curve automatically. Change <code>GRAVITY</code> to 0.2, and you have a game on the moon.</p>
        """),
        ("Step 5: Hit or miss", """
            <p>This code finds a hit or a miss:</p>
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
            <p>A fast shell can move 30 pixels in one step. The tank is only approximately 24 pixels wide. For this reason, the shell can be above the tank in one step, and below the ground in the next step. It is never in the tank.</p>
            <p>The name of this problem is <strong>tunneling</strong>. Here, it is easy to solve. A shell that lands directly next to the tank counts as a hit.</p>
            <p>The shell can go off the top of the screen, because gravity brings it back down.</p>
            <p><code>endTurn()</code> removes the shell and gives the turn to the other player. It changes the wind after each second shot. For this reason, the two players have the same wind one time.</p>
        """),
        ("Step 6: Hold Space for power", """
            <p>While you hold Space, the power goes up and down between 10 and 100. When you release it, the tank fires. A push sets a flag. <code>update()</code> moves the power while the flag is true, and <code>keyup</code> fires:</p>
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
            <p>Only a push on Space during the game sets <code>chargingPower</code>. For this reason, if you release Space in the menu, the tank does not fire.</p>
            <p>The keyboard listener ignores keys while a slider has the focus (<code>event.target.tagName === "INPUT"</code>). A slider with the focus moves with the arrow keys. Without this rule, the angle changes two times.</p>
        """),
        ("Step 7: Draw the landscape", """
            <p>Each layer of hills is a list of random points. A shape goes through them, and down to the bottom corners:</p>
            <pre><code class="language-javascript">{{fn:makeHills}}</code></pre>
            <p>The code makes the points one time for each game, not for each frame. If not, the hills jump around 60 times each second. Each layer has a thin light line along its top, as if the light comes from above.</p>
            <p>Each game selects one of three landscapes. These are a night with a moon and stars that twinkle, a sunset, or a day with sun and clouds. A landscape is only data, which is the colors and the items in the sky:</p>
            <pre><code class="language-javascript">// Each landscape: the sky from top to bottom, what is in it, three layers
            // of hills from far to near, and the grass and earth of the ground.
            {{js:const LANDSC|=];}}</code></pre>
            <p>The sun and the moon are a disc with a radial gradient round it, which fades into the sky. Each star twinkles with a sine of the time, plus its own number. For this reason, they do not all twinkle together.</p>
        """),
        ("Step 8: Cartoon tanks and large explosions", """
            <p>A tank is some simple shapes on top of each other. The barrel is first, so that the turret covers its end. Then come a dome, a body that is wider at the top, and treads with three wheels. A gradient from white through the color of the tank to its dark color makes it look round. The tank of the current turn has a yellow arrow that moves up and down with a sine:</p>
            <pre><code class="language-javascript">{{fn:drawTank}}</code></pre>
            <p>When a shell lands, it explodes. There is a fireball, small pieces of earth that fly up, and smoke. A hit on a tank also shakes the screen, and "-25!" moves up from it:</p>
            <pre><code class="language-javascript">{{fn:explode}}</code></pre>
            <p>The fireball is a radial gradient, white in the middle, then orange, then transparent red. It grows for half a second, and fades. The small pieces of earth fall back with gravity. The smoke goes up slowly, and moves with the wind. The shell also leaves a trail of smoke:</p>
            <pre><code class="language-javascript">// A small puff of smoke behind the shell every other step: its trail.
            {{js:if (steps % |}}}</code></pre>
            <p>The screen shake moves all the picture some pixels in a random direction at each frame. The movement decreases while <code>shake</code> counts down. <code>save</code> and <code>restore</code> put back the canvas after that:</p>
            <pre><code class="language-javascript">{{js:ctx.save();|}}}</code></pre>
            <p>The text, the title and the shiny panels are the same as in Volleyball. They have thick slanted letters with an outline and a drop shadow.</p>
        """),
        ("Step 9: Sounds", """
            <p>The shot is a deep boom. It is noise with only the low sounds, as the explosions in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. While the shell flies, a soft tone slides down from high to low, which is the classic whistle of a bomb that falls. When the shell lands, there is one more boom, deeper and longer for a hit, with a metal clang. The winner receives a fanfare.</p>
            <p>Browsers permit sound only after a key push or a click. Here you can play with only the mouse. For this reason, the Fire button also starts the sound:</p>
            <pre><code class="language-javascript">// in the keydown listener
            {{js:startAudio()|}}}

            {{js:fireButton.a|=});}}</code></pre>
        """),
    ],
    "test": [
        "Push Enter to start. Change the angle with the arrow keys, and the power with the slider. Make sure that the numbers next to the sliders change with them.",
        "Fire with 45° and power 50. At the next turn, make sure that the sliders show the settings of the other tank. Make sure that the arrow and the yellow outline move to the other player.",
        "Fire from the menu, the pause screen and the game-over screen. Make sure that nothing occurs.",
        "Hit the other tank four times. Make sure that each hit shakes the screen. Make sure that the game shows the winner, and that Enter starts a new game with a new landscape.",
        "Play with only the mouse, and push M on the menu.",
    ],
    "test_more": """
            <p>In a test, the two tanks fired at random until one tank won. After 198 shots and 7 hits, each shot had its boom and whistle, and each hit its clang. The fanfare played one time.</p>
        """,
    "try": [
        "Draw a dotted line that shows the path of the last shot.",
        "Make the shell make a crater. Cut a circle out of the ground where it lands.",
        "Play against the computer. Use random angles and powers, and keep the best result.",
    ],
}
