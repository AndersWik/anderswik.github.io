"""The tutorial for fireplace. Build it with: python3 _scripts/make-tutorial.py fireplace"""

SPEC = {
    "slug": "fireplace", "page": "pages/screensavers/fireplace.html", "number": "11", "title": "Fireplace",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "fire",
                 "particles", "value noise", "globalCompositeOperation", "lighter", "offscreen canvas", "drawImage",
                 "sprite", "color ramp", "createRadialGradient", "Web Audio API", "white noise",
                 "AudioBufferSource", "BiquadFilterNode", "GainNode", "exponentialRampToValueAtTime",
                 "setTargetAtTime", "localStorage", "display-mode"],
    "intro": [
        "A screensaver shows a picture while you are away from the computer. This one is a close view of a fire in a fireplace. A line of flames rises from a bed of hot embers that glow, and sparks fly up when the fire pops. The light of the fire flickers on the dark bricks behind it. You also hear the fire. It makes a soft roar, with crackles and pops.",
        "The screensaver has the same start, stop and settings as <a href=\"/tutorials/web/sonar/\">Sonar</a> and <a href=\"/tutorials/web/modem/\">Modem</a>. These are the new parts:",
        "<ul><li>Noise that changes smoothly, for the flicker and the movement of the fire.</li><li>Flames made of many small particles. Each particle is a soft spot of light that rises, changes color and fades.</li><li>Light that adds up. Where many flames overlap, the fire becomes yellow and white.</li><li>Sparks that fly up, with the crackles and pops of the sound.</li><li>A sound made of noise. Filters change white noise to a roar, a hiss and short crackles.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>fireplace.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, two settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in <a href="/tutorials/web/modem/">Modem</a>. In fullscreen, the canvas fills the screen, and the mouse pointer is not visible.</p>
        """),
        ("Step 2: Smooth noise", """
            <p>A fire never stays the same, but it does not jump at random either. Its light becomes brighter and darker slowly, and small fast changes come with the slow changes. <code>Math.random</code> gives a new number each time, and that is too much of a jump. These two functions give smooth random numbers:</p>
            <pre><code class="language-javascript">{{fn:hash}}</code></pre>
            <pre><code class="language-javascript">{{fn:smooth}}</code></pre>
            <ol>
              <li><code>hash</code> gives a number from 0 to 1 that looks random. But for the same <code>n</code>, it always gives the same number.</li>
              <li><code>smooth</code> takes a random value at each integer of <code>t</code>. Between two integers, it goes from one value to the next on a soft curve, <code>f * f * (3 - 2 * f)</code>. The curve starts and ends slowly, so there are no corners.</li>
              <li>Each <code>seed</code> gives a different line of values. So the code can have many smooth numbers that do not change together.</li>
            </ol>
            <p>The name of this method is value noise. This function gives the brightness of the fire:</p>
            <pre><code class="language-javascript">{{fn:glowAt}}</code></pre>
            <p>It adds a slow noise and a fast noise. <code>t * 3.7</code> changes about four times each second, and <code>t * 9.3</code> about nine times. The brightness goes from 0.75 to 1.</p>
        """),
        ("Step 3: The scene in points", """
            <p>The code draws the fire in points, on an area of 800 by 500. These are the numbers of the scene:</p>
            <pre><code class="language-javascript">{{js:const FLOOR|const FRAME}}</code></pre>
            <p><code>FLOOR</code> is the hearth, under the embers. <code>FRAME</code> is the part of the area that must show. This function gives the top of the bed of embers:</p>
            <pre><code class="language-javascript">{{fn:bedTop}}</code></pre>
            <p>The bed is a low heap. It is 40 points high in the middle at x 410, and its height becomes 0 at 235 points from the middle. <code>Math.max</code> keeps the height at 0 out of the heap. This function fits the scene to the canvas:</p>
            <pre><code class="language-javascript">{{fn:makeScene}}</code></pre>
            <p><code>scale</code> is the smaller of the two scales, for the width and for the height. Then all the frame is visible. The bottom of the frame is at the bottom of the canvas, so the fire stands on the bottom of the screen.</p>
        """),
        ("Step 4: The back wall", """
            <p>This function draws the bricks one time, on a canvas that is not on the page:</p>
            <pre><code class="language-javascript">{{fn:makeWall}}</code></pre>
            <ol>
              <li>The canvas has the pixels of the screen. With <code>g.scale(ratio, ratio)</code>, the code can draw in CSS pixels on it.</li>
              <li>The mortar is the color of all the canvas. Each brick is a rectangle on it, a little smaller than its place, so the mortar shows between the bricks.</li>
              <li>Each second row moves half a brick, as in a real wall.</li>
              <li><code>hash</code> gives each brick a different, very dark red. Soot makes the bricks of a fireplace almost black.</li>
            </ol>
            <p>The wall does not change. So each frame copies it with one <code>drawImage</code>, and the code does not draw hundreds of bricks again.</p>
        """),
        ("Step 5: The embers", """
            <p>This function makes the embers one time:</p>
            <pre><code class="language-javascript">{{fn:makeCoals}}</code></pre>
            <p>Each coal is on the heap, between its top and the floor. <code>sort</code> puts the coals at the back first. Then the code draws the coals at the front last. This function draws the dark heap:</p>
            <pre><code class="language-javascript">{{fn:drawBed}}</code></pre>
            <p>The loop follows <code>bedTop</code> from the left to the right, with a line each 10 points. This function draws the embers on the heap:</p>
            <pre><code class="language-javascript">{{fn:drawCoals}}</code></pre>
            <p>Each coal has its own <code>seed</code>, so it glows and fades at its own time. A hot coal is bright orange. A coal that cools down becomes dark red, and almost not visible.</p>
        """),
        ("Step 6: The colors of a flame", """
            <p>A flame is white and yellow at the bottom, where it is hottest. As it rises, it cools down, and becomes orange, red and then dark. This ramp gives the colors, from the age 0 to the age 1:</p>
            <pre><code class="language-javascript">{{js:const RAMP|];}}</code></pre>
            <p>This function finds the color between two steps of the ramp:</p>
            <pre><code class="language-javascript">{{fn:rampColor}}</code></pre>
            <p>The fire has more than a thousand particles. A radial gradient for each particle in each frame is too slow. For this reason, this function makes 16 soft spots of light one time, one for each step of the ramp:</p>
            <pre><code class="language-javascript">{{fn:makeSprites}}</code></pre>
            <p>A small picture that the code copies many times has the name sprite. Each sprite is 64 by 64 pixels. It is bright in the middle, and it becomes transparent at the edge.</p>
        """),
        ("Step 7: Hot spots and tongues", """
            <p>The flames of a real fire make tongues. A tongue becomes high, then low, and moves from side to side. These are the hot spots, where the tongues start:</p>
            <pre><code class="language-javascript">{{js:const SPOTS|}}</code></pre>
            <p>This function gives the strength of a spot at the time <code>t</code>:</p>
            <pre><code class="language-javascript">{{fn:spotStrength}}</code></pre>
            <p>A smooth noise makes each spot flare up and die down at its own time. <code>middle</code> makes the spots in the middle stronger, so the fire is highest in the middle. This function makes a new flame:</p>
            <pre><code class="language-javascript">{{fn:addFlame}}</code></pre>
            <ol>
              <li>The loop selects a spot. A strong spot has more chance, so it makes more flames.</li>
              <li>The flame starts near the spot, in the top of the embers.</li>
              <li><code>lift</code> pushes the flame up faster and faster, as hot air does. A strong spot pushes more, and its flames live longer. So its tongue is higher.</li>
            </ol>
            <p>This function makes a low flame, anywhere on the embers:</p>
            <pre><code class="language-javascript">{{fn:addLowFlame}}</code></pre>
            <p>Low flames live only for a short time. Many of them make a line of fire along all the bed, under the tall tongues.</p>
        """),
        ("Step 8: Move the flames", """
            <p>The <code>update</code> function moves the fire. First, it finds the wind in the chimney:</p>
            <pre><code class="language-javascript">{{js:// The wind in the chimney|const wind}}</code></pre>
            <p>Then it makes new flames and moves all the flames:</p>
            <pre><code class="language-javascript">{{js:emitted += 420|flames = flames.filter}}</code></pre>
            <ol>
              <li>The fire makes 420 flames each second, times the setting Fire. A frame takes about 1/60 of a second, so that is about 7 flames in each frame. <code>emitted</code> keeps the part of a flame that remains from the frame before.</li>
              <li>A third of the new flames are low flames.</li>
              <li>The flames of a spot sway together, because they use the same <code>f.spot</code> in <code>Math.sin</code>. So they make one tongue that waves.</li>
              <li><code>(400 - f.x) * 0.35</code> pulls the flames a little to the middle as they rise.</li>
              <li><code>filter</code> removes the flames that are at the end of their life.</li>
            </ol>
        """),
        ("Step 9: Light that adds up", """
            <p>This function draws the flames:</p>
            <pre><code class="language-javascript">{{fn:drawFlames}}</code></pre>
            <ol>
              <li>With <code>globalCompositeOperation = "lighter"</code>, the canvas adds the color of each sprite to the color under it. Where many flames overlap, red and orange add up to yellow and white. That is the hot middle of a real fire.</li>
              <li>The age <code>a</code> selects the sprite, from white-yellow to dark red.</li>
              <li>A new flame is wide and flat, so the bottoms of the flames join in a line. As it rises, it becomes thinner and longer, so the tongues end in points.</li>
              <li><code>globalAlpha</code> fades the flame in at the start and out at the end.</li>
            </ol>
            <p>After the flames, the code sets <code>globalCompositeOperation</code> back to <code>"source-over"</code>, the normal value. Then the next drawing covers what is under it again.</p>
        """),
        ("Step 10: Sparks and pops", """
            <p>This function makes a spark:</p>
            <pre><code class="language-javascript">{{fn:addSpark}}</code></pre>
            <p>The angle is near straight up. A fast spark goes out at a wider angle. A pop throws many fast sparks from one place:</p>
            <pre><code class="language-javascript">{{fn:pop}}</code></pre>
            <p>In a real fire, a pop is a pocket of gas or water in the wood that bursts. The pop also plays a loud crackle. Step 13 shows the crackles. The update moves the sparks:</p>
            <pre><code class="language-javascript">{{js:for (const s of sparks)|sparks = sparks.filter}}</code></pre>
            <p>The hot air takes the sparks up, and the air slows them from side to side. This function draws the sparks:</p>
            <pre><code class="language-javascript">{{fn:drawSparks}}</code></pre>
            <p>Each spark is a short line, from where it is to where it was a moment before. So a fast spark has a long trail. <code>Math.sin</code> makes the spark flicker.</p>
        """),
        ("Step 11: Draw a frame", """
            <p>This function draws a frame:</p>
            <pre><code class="language-javascript">{{fn:draw}}</code></pre>
            <ol>
              <li>In the screensaver, the fire moves 1% of the screen, very slowly. Then it does not burn into the screen.</li>
              <li><code>drawImage</code> copies the wall. Then a radial gradient adds the light of the fire, with <code>"lighter"</code>. The brightness from <code>glowAt</code> makes the light flicker on the bricks.</li>
              <li><code>translate</code> and <code>scale</code> change the canvas to the points of the scene. Then the code draws the heap, the embers, the flames and the sparks.</li>
              <li>A band of light along the top of the embers joins the bottoms of the flames. It is a radial gradient that <code>scale(1, 0.15)</code> makes flat.</li>
              <li>A linear gradient makes the top of the screen darker, where the light of the fire does not go.</li>
            </ol>
        """),
        ("Step 12: The roar", """
            <p>All the sounds of the fire come from white noise. White noise is random samples from -1 to 1. This function makes two seconds of noise:</p>
            <pre><code class="language-javascript">{{fn:makeNoise}}</code></pre>
            <p>The buffer has 16000 samples each second, and the browser changes them to the sample rate of the computer. Noise spreads its power over all the frequencies up to half the sample rate. With a fixed rate, the sound has the same volume on all computers. This function plays the noise in a loop, through a filter:</p>
            <pre><code class="language-javascript">{{fn:loopNoise}}</code></pre>
            <p>This function starts the sound:</p>
            <pre><code class="language-javascript">{{fn:startSound}}</code></pre>
            <ol>
              <li>All the sound goes to one gain node, <code>master</code>. Its volume goes up in 1.5 seconds, so the fire fades in.</li>
              <li>The roar is noise through a <code>lowpass</code> filter at 380 Hz. Only the low part of the noise passes, and it sounds as a deep rumble.</li>
              <li>A soft hiss is noise through a <code>bandpass</code> filter at 2600 Hz. It is the sound of the gas that comes out of the wood.</li>
            </ol>
            <p>The update makes the roar louder and softer with the flicker:</p>
            <pre><code class="language-javascript">{{js:// The roar follows|if (roarGain)}}</code></pre>
            <p><code>setTargetAtTime</code> moves the volume slowly to the new value. The last number, 0.15, is in seconds. A larger number gives a slower change.</p>
        """),
        ("Step 13: Crackles", """
            <p>A crackle is a very short click of noise. This function plays one:</p>
            <pre><code class="language-javascript">{{fn:crackle}}</code></pre>
            <ol>
              <li>The source starts at a random place in the noise, and plays for only a few milliseconds.</li>
              <li>A random <code>playbackRate</code> makes each crackle a little higher or lower.</li>
              <li>A <code>highpass</code> filter removes the low part of the noise. With a high <code>bright</code>, the filter removes more of the noise, and the crackle is sharper.</li>
              <li><code>exponentialRampToValueAtTime</code> makes the volume fall fast at first and then slower, as a real click. An exponential ramp cannot go to 0, so it goes to 0.0005.</li>
            </ol>
            <p>The update makes the crackles and the pops at random:</p>
            <pre><code class="language-javascript">{{js:// Crackles:|if (Math.random() < 0.12}}</code></pre>
            <p><code>6 * dt</code> is the chance in one frame. It gives about 6 crackles each second. Sometimes a few crackles come close together, and sometimes a crackle makes a spark. A pop comes about one time in 8 seconds. When the sound is off, <code>crackle</code> does nothing, but the sparks still fly.</p>
            <p>This function stops the sound:</p>
            <pre><code class="language-javascript">{{fn:stopSound}}</code></pre>
            <p>The volume goes to 0 in 0.2 seconds, so there is no click. Then the noise stops, and <code>disconnect</code> removes the gain node from the speakers.</p>
        """),
        ("Step 14: Start and stop", """
            <p>The loop, the start, the stop, the wake lock and the settings are the same as in <a href="/tutorials/web/modem/">Modem</a>. <code>startSaver</code> calls <code>startSound</code>, and <code>stopSaver</code> calls <code>stopSound</code>. A browser plays sound only after a click or a key. The click on Start screensaver is that click.</p>
            <p>When the page opens, these lines make the first second and a half of the fire:</p>
            <pre><code class="language-javascript">{{js:// Start with a fire|requestAnimationFrame(frame);}}</code></pre>
            <p>So the preview shows a fire that burns from the start, not an empty hearth.</p>
        """),
    ],
    "test": [
        "Look at the preview. Make sure that you see the flames, the embers and the dark bricks behind them.",
        "Look at the fire for a minute. Make sure that the tongues become high and low, and that the embers glow and fade.",
        "Set Fire to Small and then to Large. Make sure that the fire becomes smaller and larger.",
        "Set the volume of the computer low. Start the screensaver. Make sure that you hear the roar and the crackles, and that sparks fly up with the loud pops.",
        "Move the mouse. Make sure that the screensaver stops, and that the sound fades out.",
    ],
    "try": [
        "Add a setting for the color of the fire, for example blue flames for gas.",
        "Put logs in the fire, with cracks that glow, and make the flames start on the logs.",
        "Make the fire burn down slowly over an hour, and then add a new log.",
    ],
    "app": "As an app, an old phone or tablet can show the fire all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately. The browser does not play the sound before a click.",
}
