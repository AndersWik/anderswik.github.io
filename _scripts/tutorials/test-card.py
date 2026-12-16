"""The tutorial for test-card. Build it with: python3 _scripts/make-tutorial.py test-card"""

SPEC = {
    "slug": "test-card", "page": "pages/screensavers/test-card.html", "number": "09", "title": "Test Card",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "test card",
                 "Web Audio API", "OscillatorNode", "GainNode", "sine wave", "offscreen canvas", "drawImage",
                 "aspect ratio", "clip", "createLinearGradient", "createRadialGradient", "padStart",
                 "localStorage", "display-mode"],
    "intro": [
        "A screensaver shows a picture while you are away from the computer. This one is the test card of an old television station. The station showed it when there were no programmes. Engineers used it to adjust the picture. The grid is for the shape, and the colour bars are for the colours. The stripes are for the sharpness, and the grey steps are for the brightness.",
        "A test tone of 1000 Hz played with the card. This screensaver can play it too.",
        "The screensaver has the same start, stop and settings as <a href=\"/tutorials/web/terminal/\">Terminal</a> and <a href=\"/tutorials/web/sonar/\">Sonar</a>. These are the new parts:",
        "<ul><li>A picture with a fixed shape, 4:3, on a screen with a different shape.</li><li>A drawing on a canvas that is not on the page. The code draws it one time, and then copies it.</li><li>A clock in a box of the card.</li><li>A tone from the Web Audio API.</li><li>Lines and a band of light, as on an old television.</li><li>A slow movement, so that the picture does not burn into the screen.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>test-card.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, three settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in <a href="/tutorials/web/terminal/">Terminal</a>. In fullscreen, the canvas fills the screen, and the mouse pointer is not visible.</p>
        """),
        ("Step 2: The grid", """
            <p>The code draws the card in points, on a grid of 768 by 576. That is the 4:3 shape of an old television. Later, the code scales the points to the canvas. These are the numbers of the card:</p>
            <pre><code class="language-javascript">{{js:const CARD_W|function gy}}</code></pre>
            <p><code>gx(i)</code> gives the x of the vertical line <code>i</code>, and <code>gy(j)</code> gives the y of the horizontal line <code>j</code>. This function draws the grid:</p>
            <pre><code class="language-javascript">{{fn:drawGrid}}</code></pre>
            <ol>
              <li>The border has a black or a white block for each square of the grid.</li>
              <li>One path has all the white lines. One <code>stroke</code> draws them all.</li>
              <li>Next to a black block of the border, a small grey box covers the white line. On the real card, the grey goes to the black there.</li>
              <li>The coloured blocks are 1.5 points smaller on each side than their squares. For this reason, they cover the white lines in them, but not the lines around them. Where a block changes colour, in the middle, there is no line.</li>
            </ol>
        """),
        ("Step 3: The circle", """
            <p>This function draws the circle, from the top to the bottom:</p>
            <pre><code class="language-javascript">{{fn:drawCircle}}</code></pre>
            <p><code>clip</code> keeps all the boxes in the circle. For this reason, each box can be a simple rectangle, also at the round edge. The boxes go from the top to the bottom:</p>
            <ul>
              <li>White, with black at the two sides and a thin black line.</li>
              <li>Black and white bars, half a square wide.</li>
              <li>Six colour bars: yellow, cyan, green, magenta, red and blue.</li>
              <li>A black band, and stripes that become thinner from left to right. A sharp picture shows all the stripes. A soft picture shows the thin stripes as grey.</li>
              <li>Eleven steps of grey, from black to white.</li>
              <li>White behind the lower box, and yellow and red at the bottom.</li>
            </ul>
            <p>The white lines and the cross in the middle come last, on top of the boxes.</p>
        """),
        ("Step 4: The boxes with text", """
            <p>This function draws a black box with white text in the middle:</p>
            <pre><code class="language-javascript">{{fn:drawLabel}}</code></pre>
            <p><code>textAlign</code> and <code>textBaseline</code> put the middle of the text at the point. This function draws the lower box:</p>
            <pre><code class="language-javascript">{{fn:drawLowerBox}}</code></pre>
            <p>With the setting Clock, the box shows the time now. <code>padStart(2, "0")</code> writes each number with two digits, as 09:05:00.</p>
        """),
        ("Step 5: Draw one time, copy many times", """
            <p>The card does not change. It has many boxes, and it is not necessary to draw them again 60 times each second. This function draws the card one time, for each size:</p>
            <pre><code class="language-javascript">{{fn:makeScene}}</code></pre>
            <ol>
              <li><code>scale</code> is the smaller of the two scales, for the width and for the height. Then all the card is visible, and it keeps its shape. On a wide screen, there is black at the sides.</li>
              <li><code>document.createElement("canvas")</code> makes a canvas that is not on the page. The code draws the card on it.</li>
              <li>The canvas has the pixels of the screen. For this reason, the copy is sharp.</li>
            </ol>
            <p>This function draws a frame:</p>
            <pre><code class="language-javascript">{{fn:draw}}</code></pre>
            <p><code>drawImage</code> copies the card in one step. Then <code>translate</code> and <code>scale</code> change the canvas to the points of the card, and the code draws the lower box on top. Only the clock changes.</p>
        """),
        ("Step 6: A slow movement", """
            <p>A picture that does not move can burn into some screens. For this reason, <code>draw</code> moves the card in the screensaver:</p>
            <pre><code class="language-javascript">{{js:let x = cardX|=  }}}</code></pre>
            <p><code>Math.sin</code> and <code>Math.cos</code> go from -1 to 1 and back. With <code>t / 47</code>, one movement takes almost 5 minutes. The card moves less than 1% of the screen, and you do not see it move. In the screensaver, the card is 98% of its size, so it does not go out of the screen.</p>
        """),
        ("Step 7: Old TV", """
            <p>This function makes the card look as on an old television:</p>
            <pre><code class="language-javascript">{{fn:drawOldTv}}</code></pre>
            <ol>
              <li>A thin dark line on each third pixel.</li>
              <li>A band of light from a linear gradient. It moves down the picture in 7 seconds, and then starts again at the top.</li>
              <li>A flicker: in each frame, a black layer with a random strength from 0 to 0.04.</li>
              <li>A radial gradient makes the corners darker, as on the round glass of an old television.</li>
            </ol>
        """),
        ("Step 8: The tone", """
            <p>The Web Audio API makes sound in the browser, with no file. These functions start and stop the tone:</p>
            <pre><code class="language-javascript">{{fn:startTone}}</code></pre>
            <pre><code class="language-javascript">{{fn:stopTone}}</code></pre>
            <ol>
              <li>An <code>AudioContext</code> has the sound of the page. The code makes one at the first start, and then uses it again.</li>
              <li>An oscillator makes a sine wave. Its frequency is 1000 Hz.</li>
              <li>A gain node sets the volume. 0.126 is -18 dB, the level that stations used to adjust their sound.</li>
              <li>A tone that starts or stops at full volume makes a click. For this reason, the volume changes in 50 ms.</li>
            </ol>
            <p>A browser plays sound only after a click or a key. The click on Start screensaver is that click. <code>startSaver</code> calls <code>startTone</code>, and <code>stopSaver</code> calls <code>stopTone</code>.</p>
        """),
        ("Step 9: Start and stop", """
            <p>The loop, the start, the stop, the wake lock and the settings are the same as in <a href="/tutorials/web/sonar/">Sonar</a>. This is the loop:</p>
            <pre><code class="language-javascript">{{fn:frame}}</code></pre>
            <p>The card does not move by itself, so <code>update</code> does nothing. The loop draws a new frame for the clock, the movement and the old TV.</p>
        """),
    ],
    "test": [
        "Look at the preview. Make sure that it shows all the card. The border, the grid, the circle and the two boxes with text must be visible.",
        "Set Lower box to Clock. Make sure that the time shows in the lower box, and that the seconds change.",
        "Set the volume of the computer low. Start the screensaver. Make sure that you hear the tone, and that it stops when you move the mouse.",
        "Set Look to Old TV, and start the screensaver. Make sure that you see the lines and a band of light that moves down.",
        "Start the screensaver on a wide screen. Make sure that the card keeps its shape, with black at the sides.",
    ],
    "try": [
        "Put the date in the top box, and the time in the lower box.",
        "Play music in place of the tone, with an <code>audio</code> element.",
        "Add a setting for the name of the station, and write it in the top box.",
    ],
    "app": "As an app, an old phone or tablet can show the test card all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately. The browser does not play the tone before a click.",
}
