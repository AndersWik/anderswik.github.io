"""The tutorial for whack-a-mole. Build it with: python3 _scripts/make-tutorial.py whack-a-mole"""

SPEC = {
    "slug": "whack-a-mole", "number": "09", "title": "Whack A Mole",
    "chapter": "09", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "drawing with code", "mouse", "mousedown", "difficulty", "timers in steps", "cursor", "clip", "animation", "bezierCurveTo", "strokeText", "Web Audio"],
    "open": "<a href=\"/assets/whack-a-mole/standalone.html\">Open the finished game</a>",
    "finished": "assets/whack-a-mole/standalone.html",
    "intro": [
        "Moles pop up out of five holes. Hit them with the mallet before they hide again. Every mole that gets away costs a life, and you have three. The moles get quicker as your score goes up. It looks like a cartoon browser game from around the year 2000: moles that pop up and get squashed, a swinging mallet, and a big POW!",
        "It is built like <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>: targets that come and go, and clicking on them. The new parts are a game that gets harder by itself, replacing the mouse pointer with a mallet, and drawing a whole cartoon garden, moles and all, with code instead of pictures.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>whack-a-mole.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The canvas sits in a glossy blue window, like the web games of around the year 2000, the same as in <a href="/tutorials/web/volleyball/">Volleyball</a>:</p>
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
            <p><code>cursor: none</code> hides the mouse pointer over the canvas. The game draws the mallet where the pointer is instead.</p>
        """),
        ("Step 2: The holes", """
            <pre><code class="language-javascript">{{js:const HOLES |=];}}</code></pre>
            <p>These are the middles of the five holes: three at the back and two at the front. The game draws the holes there (step 9). A mole stands in its hole:</p>
            <pre><code class="language-javascript">{{fn:moleBox}}</code></pre>
            <p>Centered over the hole, with its bottom 15 pixels below the middle of the hole, so it looks like it comes out of it. The same box is used to draw the mole and to check if a click hit it, so they always agree.</p>
        """),
        ("Step 3: Moles come and go", """
            <p>A mole is an object with its hole, its kind, how many steps it has left before it hides, and how old it is, for popping up (step 7):</p>
            <pre><code class="language-javascript">{{js:moles.push({|});}}</code></pre>
            <p><code>freeHoles</code> is the holes that have no mole in them now, so two moles never share a hole. Every step, each mole's <code>timeLeft</code> goes down by one, and when it reaches 0 the mole got away. A heart breaks, and a sad tone plays:</p>
            <pre><code class="language-javascript">{{js:moles = mole|});}}</code></pre>
            <p>The first version gave every mole its own <code>setTimeout</code>. Those timers kept running in the pause and the menu, so moles got away while you weren't playing. Counting steps in <code>update</code>, which only runs while playing, can't do that.</p>
        """),
        ("Step 4: Getting harder", """
            <pre><code class="language-javascript">{{fn:upTime}}

            {{fn:spawnTime}}</code></pre>
            <p>Difficulty is just two numbers worked out from the score. <code>Math.floor(score / 1000)</code> goes up by one every 1000 points. At the start a mole stays up 90 steps (1.5 seconds) and a new one comes every 60 steps. Every 1000 points, they stay 10 steps less and come 6 steps sooner. <code>Math.max</code> sets a limit, so it never gets impossible: at least half a second up.</p>
        """),
        ("Step 5: Whack!", """
            <pre><code class="language-javascript">{{js:canvas.addEventListener("moused|=});}}</code></pre>
            <p>We hit on <code>mousedown</code>, not <code>click</code>. A click only comes when the button is let go, and that feels slow when you are trying to be fast. <code>canvasPosition</code> scales the mouse position to the canvas, as in Tux Shooter.</p>
            <pre><code class="language-javascript">{{fn:hit}}</code></pre>
            <p>A hit removes the mole, leaves a "POW!" over the hole, and puts the mole in <code>bonked</code>, to be squashed (step 8). A click that hits nothing is a whoosh. In the menu and after a game, a click starts a new game, so you never need the keyboard.</p>
        """),
        ("Step 6: The mallet", """
            <pre><code class="language-javascript">{{fn:drawMallet}}</code></pre>
            <p>The mallet is drawn last, on top of everything, at the mouse. While the button is up, it is lifted and leans back. When you click, it swings down onto the mole: for 8 steps after a click (<code>swing</code>) it leans forward. <code>translate</code> and <code>rotate</code> turn the canvas round the mouse, as with the ship in <a href="/tutorials/web/rock-blaster/">Rock Blaster</a>, so the mallet turns with it.</p>
            <p>It only shows while the mouse is over the game. Otherwise it would hang in the middle of the menu:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("mousel|=});}}</code></pre>
            <p><code>mouseup</code> is listened for on the whole window, so the mallet comes up even if you let go outside the canvas.</p>
        """),
        ("Step 7: Popping up", """
            <p>A mole shouldn't just appear: it should come up out of its hole. Each mole counts its <code>age</code>. For the first 8 steps it rises, and for its last 8 steps it sinks again:</p>
            <pre><code class="language-javascript">moles.forEach(function (mole) {
                // Up in RISE steps, and down again in the last RISE steps.
                const up = Math.min(1, mole.age / RISE, mole.timeLeft / RISE);
                drawMole(mole.hole, mole.picture, up, 0);
            });</code></pre>
            <p><code>up</code> is 0 down in the hole and 1 all the way up. <code>Math.min</code> takes the smallest of three: the rising, the sinking, and 1. To make it come out of the ground, everything under the edge of the hole is cut off with <code>clip</code>, as the stripes in Pool:</p>
            <pre><code class="language-javascript">{{fn:drawMole}}</code></pre>
            <p>The mole moves down by how far it is still in the hole, and the clip hides that part. <code>translate</code> puts (0, 0) at the bottom of the mole, and <code>scale</code> sets its size. <code>squash</code> is for whacked moles: it makes the mole lower and a bit wider, flattened by the mallet.</p>
        """),
        ("Step 8: POW!, stars and hearts", """
            <p>A whacked mole is squashed flat at once, then sinks into its hole in a third of a second, with three stars spinning round its head. A star is ten points round a center, every other one further out:</p>
            <pre><code class="language-javascript">{{fn:drawStar}}</code></pre>
            <p>"POW!" sits in a comic-book burst: 24 points, long and short in turn, squashed a little flat, yellow with a red edge. It grows quickly when it appears, and "+100" floats up next to it:</p>
            <pre><code class="language-javascript">{{fn:drawPow}}</code></pre>
            <p>The lives are hearts. A heart is two curves, made with <code>bezierCurveTo</code>, which bends a line towards two points: from the point at the bottom, round the left top, to the middle, and the same on the right. A heart that is lost grows, goes grey, floats up and fades:</p>
            <pre><code class="language-javascript">{{fn:drawHeart}}</code></pre>
            <p>The text is the chunky, outlined kind from Volleyball, and the score and the hearts sit on glossy panels.</p>
        """),
        ("Step 9: Drawing it all with code", """
            <p>There are no pictures: the garden, the moles and the mallet are all drawn with the canvas, in the same cartoon style as <a href="/tutorials/web/volleyball/">Volleyball</a>. Everything has a dark outline, a gradient for light and shade, and bright colors.</p>
            <p>A mole is drawn round its own (0, 0), the middle of its bottom, so <code>drawMole</code> can move, size and squash it. The body is straight sides and a round top made with <code>bezierCurveTo</code>. On it go a lighter belly, the eyes, whiskers, two big teeth, the mouth, a shiny nose and two paws:</p>
            <pre><code class="language-javascript">{{fn:drawMoleArt}}</code></pre>
            <p>The three kinds of mole only differ in the fur color and the face. Happy has round eyes and a smile. Surprised has big eyes with small pupils, raised brows, and an "o" for a mouth. Grumpy has heavy eyelids and brows that slope down. A whacked mole gets X eyes:</p>
            <pre><code class="language-javascript">{{fn:drawEyes}}</code></pre>
            <p>The garden is the same: a sky gradient with the sun and clouds from Volleyball, rolling hills, round trees, a picket fence and a lawn with flowers. The hills are a wavy line made of two sine waves added together, which looks less regular than one:</p>
            <pre><code class="language-javascript">{{fn:drawHills}}</code></pre>
            <p>A tree crown is three circles. Outlining each one would show lines where they overlap. So the outline is drawn first, twice as thick, and the fill over it: the fill covers the inner half of every line, and only the outer edge of the whole crown shows:</p>
            <pre><code class="language-javascript">{{fn:drawTree}}</code></pre>
            <p>Last, the order. A mole in a front hole stands in front of the back holes. So the holes are drawn from the back to the front, each with its mole and then the front edge of the hole, which covers the bottom of the mole:</p>
            <pre><code class="language-javascript">// Hole by hole, from the back to the front: the hole, its mole, then
            // the front edge of the hole. Then a mole in a front hole is drawn over
            // the holes behind it, the way it would be in a real garden.
            {{js:const backTo|});}}</code></pre>
            <p>The mallet is a wooden barrel with a grain of curved lines, two metal bands with a shine, and a handle.</p>
        """),
        ("Step 10: Sounds", """
            <p>A mole pops up with a "bloop", a tone that slides up. A whack is a bonk: a burst of low noise and a tone that falls fast. A missed click is a whoosh of high noise, and a mole that gets away a sad falling tone. They use the <code>tone</code> function from Rock Blaster. And the end of the game is the classic sad trombone, four notes going down:</p>
            <pre><code class="language-javascript">// Wah, wah, wah, wahhh: four notes going down, the last one long.
            {{js:[392, 370, 3|});}}</code></pre>
            <p>The sound starts at the first click or key press, and <strong>M</strong> turns it off and on.</p>
        """),
    ],
    "test": [
        "Watch a mole: it should rise out of its hole, and sink back if you leave it.",
        "Hit a mole: it should be squashed with stars, X eyes and a POW, and the score go up 100.",
        "Let a mole get away: a heart should break.",
        "Pause for a while and go on. No lives should be lost during the pause.",
        "Get to a few thousand points. The moles should be quicker.",
        "Click to start, and click again after the game is over.",
    ],
    "test_more": """
            <p>A test with an autopilot that hit each mole after a random wait played a whole game: 17 moles came up with 17 bloops, 13 were whacked with 13 bonks, and when the third one got away, the trombone played.</p>
        """,
    "try": [
        "Make the moles rise out of the hole and sink back, instead of popping up. (Draw the picture lower, by less and less, and clip it at the hole.)",
        "Add a golden mole that is rare, quick and worth 500 points.",
        "Add a bomb that you must not hit.",
    ],
}
