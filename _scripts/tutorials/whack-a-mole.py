"""The tutorial for whack-a-mole. Build it with: python3 _scripts/make-tutorial.py whack-a-mole"""

SPEC = {
    "slug": "whack-a-mole", "number": "09", "title": "Whack A Mole",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "drawing with code", "mouse", "mousedown", "difficulty", "timers in steps", "cursor", "clip", "animation", "bezierCurveTo", "strokeText", "Web Audio"],
    "open": "<a href=\"/assets/whack-a-mole/standalone.html\">Open the finished game</a>",
    "finished": "assets/whack-a-mole/standalone.html",
    "intro": [
        "Moles come up out of five holes. Hit them with the mallet before they hide again. Each mole that escapes costs a life, and you have three lives. The moles become faster when your score increases.",
        "It looks like a cartoon browser game from approximately the year 2000. It has moles that come up and become flat, a mallet that swings, and a large POW!",
        "The game has the same parts as <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>, with targets that come and go, and clicks on them. The new parts are:",
        "<ul><li>A game that automatically becomes more difficult.</li><li>A mallet in place of the mouse pointer.</li><li>A full cartoon garden with moles, drawn with code, not pictures.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>whack-a-mole.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas is in a shiny blue window, the same as in <a href="/tutorials/web/volleyball/">Volleyball</a>. This is the HTML and the CSS:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <pre><code class="language-css">/*
             * The game sits in a glossy window, like the web games of around the year
             * 2000: a blue title bar with a shine, and a bar at the bottom with the
             * keys. The same as in Volleyball and Artillery.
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

            /* A little mole hole as the window's icon. */
            .title-icon {
                width: 16px;
                height: 16px;
                border: 2px solid #16233d;
                border-radius: 50%;
                background: radial-gradient(circle at 50% 60%, #3b2414 0 40%, #8a5a32 45%, #6cc070 70%);
            }

            canvas {
                display: block;
                width: 100%;
                height: auto;
                border-radius: 4px;
                border: 1px solid #16233d;
                box-sizing: border-box;
                /* The game draws the mallet where the mouse is, instead of the pointer. */
                cursor: none;
            }

            .status-bar {
                margin: 4px 0 0;
                padding: 4px 8px;
                font-size: 12px;
                color: white;
                background: linear-gradient(180deg, #2a6fc4, #1a4f94);
                border-radius: 0 0 8px 8px;
            }</code></pre>
            <p><code>cursor: none</code> hides the mouse pointer over the canvas. The game draws the mallet at the position of the pointer.</p>
        """),
        ("Step 2: The holes", """
            <pre><code class="language-javascript">{{js:const HOLES |=];}}</code></pre>
            <p>These are the middles of the five holes, three at the back and two at the front. The game draws the holes there (step 9). A mole stands in its hole:</p>
            <pre><code class="language-javascript">{{fn:moleBox}}</code></pre>
            <p>The box is in the center over the hole, with its bottom 15 pixels below the middle of the hole. For this reason, the mole looks as if it comes out of the hole. The code uses the same box to draw the mole, and to find if a click hit it. For this reason, they always agree.</p>
        """),
        ("Step 3: Moles come and go", """
            <p>A mole is an object with its hole and its type. It also has the number of steps before it hides, and its age, for the movement up (step 7):</p>
            <pre><code class="language-javascript">{{js:moles.push({|});}}</code></pre>
            <p><code>freeHoles</code> is the holes that have no mole in them now. For this reason, two moles never share a hole. At each step, the <code>timeLeft</code> of each mole decreases by one. At 0, the mole escaped. A heart breaks, and a sad tone plays:</p>
            <pre><code class="language-javascript">{{js:moles = mole|});}}</code></pre>
            <p>The first version gave each mole its own <code>setTimeout</code>. Those timers continued during the pause and in the menu. For this reason, moles escaped while you did not play. A count of steps in <code>update</code>, which runs only during the game, cannot do that.</p>
        """),
        ("Step 4: More and more difficult", """
            <p>This code calculates the difficulty:</p>
            <pre><code class="language-javascript">{{fn:upTime}}

            {{fn:spawnTime}}</code></pre>
            <p>The difficulty is only two numbers that the code calculates from the score. <code>Math.floor(score / 1000)</code> increases by one each 1000 points. At the start, a mole stays up 90 steps (1.5 seconds), and a new mole comes each 60 steps. Each 1000 points, they stay 10 steps less and come 6 steps earlier. <code>Math.max</code> sets a limit, so the game never becomes impossible. A mole stays up for a minimum of half a second.</p>
        """),
        ("Step 5: Whack!", """
            <pre><code class="language-javascript">{{js:canvas.addEventListener("moused|=});}}</code></pre>
            <p>The hit occurs on <code>mousedown</code>, not <code>click</code>. A click comes only when you release the button. That feels slow when you must be fast. <code>canvasPosition</code> scales the mouse position to the canvas, as in Tux Shooter. This function is for a hit:</p>
            <pre><code class="language-javascript">{{fn:hit}}</code></pre>
            <p>A hit removes the mole, leaves a "POW!" over the hole, and puts the mole in <code>bonked</code>, which makes it flat (step 8). A click that hits nothing is a whoosh. In the menu and after a game, a click starts a new game. For this reason, the keyboard is never necessary.</p>
        """),
        ("Step 6: The mallet", """
            <p>This function draws the mallet:</p>
            <pre><code class="language-javascript">{{fn:drawMallet}}</code></pre>
            <p>The code draws the mallet last, on top of all the other items, at the mouse. While the button is up, the mallet is up and leans back. When you click, it swings down onto the mole. For 8 steps after a click (<code>swing</code>), it leans forward. <code>translate</code> and <code>rotate</code> turn the canvas round the mouse, as with the ship in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>. For this reason, the mallet turns with it.</p>
            <p>It shows only while the mouse is over the game. If not, it stays in the middle of the menu:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("mousel|=});}}</code></pre>
            <p>The code listens for <code>mouseup</code> on all the window. For this reason, the mallet comes up also if you release the button outside the canvas.</p>
        """),
        ("Step 7: Come up from the hole", """
            <p>A mole must not only appear. It must come up out of its hole. Each mole counts its <code>age</code>. For the first 8 steps, it goes up. For its last 8 steps, it goes down again:</p>
            <pre><code class="language-javascript">moles.forEach(function (mole) {
                // Up in RISE steps, and down again in the last RISE steps.
                const up = Math.min(1, mole.age / RISE, mole.timeLeft / RISE);
                drawMole(mole.hole, mole.picture, up, 0);
            });</code></pre>
            <p><code>up</code> is 0 down in the hole, and 1 fully up. <code>Math.min</code> takes the smallest of three values. These are the value up, the value down, and 1. To make the mole come out of the ground, <code>clip</code> cuts off the drawing below the edge of the hole. The stripes in Pool use the same method:</p>
            <pre><code class="language-javascript">{{fn:drawMole}}</code></pre>
            <p>The mole moves down by the distance that it is in the hole, and the clip hides that part. <code>translate</code> puts (0, 0) at the bottom of the mole, and <code>scale</code> sets its size. <code>squash</code> is for moles that the mallet hit. It makes the mole lower and a little wider, flat from the mallet.</p>
        """),
        ("Step 8: POW!, stars and hearts", """
            <p>A mole that the mallet hits becomes flat immediately. Then it goes down into its hole in a third of a second, with three stars that turn round its head. A star is ten points round a center, and alternate points are farther out:</p>
            <pre><code class="language-javascript">{{fn:drawStar}}</code></pre>
            <p>"POW!" is in a comic-book burst. The burst has 24 points, alternately long and short, a little flat, yellow with a red edge. It grows fast when it appears, and "+100" moves up next to it:</p>
            <pre><code class="language-javascript">{{fn:drawPow}}</code></pre>
            <p>The lives are hearts. A heart is two curves from <code>bezierCurveTo</code>, which bends a line toward two points. One curve goes from the point at the bottom, round the left top, to the middle. The other curve is the same on the right. A heart that you lose grows, becomes gray, moves up, and fades:</p>
            <pre><code class="language-javascript">{{fn:drawHeart}}</code></pre>
            <p>The text is the thick text with an outline from Volleyball. The score and the hearts are on shiny panels.</p>
        """),
        ("Step 9: Drawing it all with code", """
            <p>There are no pictures. The code draws the garden, the moles and the mallet on the canvas, in the same cartoon style as <a href="/tutorials/web/volleyball/">Volleyball</a>. All the items have a dark outline, a gradient for light and shade, and bright colors.</p>
            <p>The code draws a mole round its own (0, 0), which is the middle of its bottom. For this reason, <code>drawMole</code> can move it, set its size, and make it flat. The body is straight sides and a round top from <code>bezierCurveTo</code>. On it are a lighter belly, the eyes, whiskers, two large teeth, the mouth, a shiny nose and two paws:</p>
            <pre><code class="language-javascript">{{fn:drawMoleArt}}</code></pre>
            <p>The three types of mole are different only in the fur color and the face. Happy has round eyes and a smile. Surprised has large eyes with small pupils, raised brows, and an "o" for a mouth. Grumpy has heavy eyelids, and brows that slope down. A mole that the mallet hits has X eyes:</p>
            <pre><code class="language-javascript">{{fn:drawEyes}}</code></pre>
            <p>The garden is the same. It has a sky gradient with the sun and the clouds from Volleyball, hills, round trees, a picket fence, and a lawn with flowers. The hills are a wavy line from the sum of two sine waves, which looks less regular than one wave:</p>
            <pre><code class="language-javascript">{{fn:drawHills}}</code></pre>
            <p>A tree crown is three circles. An outline on each circle shows lines where they overlap. For this reason, the code draws the outline first, two times as thick, and the fill over it. The fill covers the inner half of each line. Only the outer edge of the full crown shows:</p>
            <pre><code class="language-javascript">{{fn:drawTree}}</code></pre>
            <p>The last subject is the sequence. A mole in a front hole stands in front of the back holes. For this reason, the code draws the holes from the back to the front. It draws each hole with its mole, and then the front edge of the hole, which covers the bottom of the mole:</p>
            <pre><code class="language-javascript">// Hole by hole, from the back to the front: the hole, its mole, then
            // the front edge of the hole. Then a mole in a front hole is drawn over
            // the holes behind it, the way it would be in a real garden.
            {{js:const backTo|});}}</code></pre>
            <p>The mallet is a wooden barrel with a grain of curved lines, two metal bands with a shine, and a handle.</p>
        """),
        ("Step 10: Sounds", """
            <p>A mole comes up with a "bloop", which is a tone that slides up. A hit is a bonk, which is a burst of low noise and a tone that falls fast. A click that misses is a whoosh of high noise. A mole that escapes is a sad tone that goes down. They use the <code>tone</code> function from Rock Blaster. The end of the game is the classic sad trombone, four notes that go down:</p>
            <pre><code class="language-javascript">// Wah, wah, wah, wahhh: four notes going down, the last one long.
            {{js:[392, 370, 3|});}}</code></pre>
            <p>The sound starts at the first click or key push, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Look at a mole. Make sure that it comes up out of its hole, and goes back down if you do not hit it.",
        "Hit a mole. Make sure that it becomes flat with stars, X eyes and a POW, and that the score increases by 100.",
        "Do not hit a mole. Make sure that a heart breaks.",
        "Pause for some time, and continue. Make sure that you do not lose lives during the pause.",
        "Score some thousand points. Make sure that the moles are faster.",
        "Click to start, and click again after the end of the game.",
    ],
    "test_more": """
            <p>A test played a full game with an autopilot that hit each mole after a random wait. 17 moles came up with 17 bloops, and the autopilot hit 13 with 13 bonks. When the third mole escaped, the trombone played.</p>
        """,
    "try": [
        "Make each mole turn its head to look at the mallet.",
        "Add a golden mole that is rare, fast, and has a value of 500 points.",
        "Add a bomb that you must not hit.",
    ],
}
