"""The tutorial for modem. Build it with: python3 _scripts/make-tutorial.py modem"""

SPEC = {
    "slug": "modem", "page": "pages/screensavers/modem.html", "number": "10", "title": "Modem",
    "chapter": "15", "chapter_title": "Screensavers",
    "keywords": ["javascript", "screensaver", "canvas", "Fullscreen API", "Screen Wake Lock API", "modem",
                 "dial-up", "56k", "V.90", "AT commands", "DTMF", "FSK", "Web Audio API", "OscillatorNode",
                 "GainNode", "BiquadFilterNode", "AudioBufferSource", "white noise", "linearRampToValueAtTime",
                 "bezierCurveTo", "roundRect", "createRadialGradient", "localStorage", "display-mode"],
    "intro": [
        "A screensaver shows a picture while you are away from the computer. This one is an old white dial-up modem. Before broadband, a modem connected the computer to the internet through the telephone line. It called a number, and the modem at the other end answered. Then the two modems tested the line with whistles and hiss, and you heard all of it from the speaker of the modem.",
        "In this screensaver, the modem calls, connects and hangs up, again and again. The green lights on the front come on in the order of a real call. The sound follows a sound file of a real 56k modem.",
        "The screensaver has the same start, stop and settings as <a href=\"/tutorials/web/sonar/\">Sonar</a> and <a href=\"/tutorials/web/test-card/\">Test Card</a>. These are the new parts:",
        "<ul><li>A time line. The lights, the text and the sound all follow the same clock.</li><li>A box in perspective, from a few points and curves.</li><li>Lights that blink at random, but always the same at the same time.</li><li>Many sounds on the time line of the Web Audio API. There are tones, touch-tones, data tones, noise through filters and a pattern that repeats.</li><li>Sound that starts again with the picture, at the start of each call.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>modem.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The page has a small canvas for the preview, two settings and a button. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in <a href="/tutorials/web/test-card/">Test Card</a>. In fullscreen, the canvas fills the screen, and the mouse pointer is not visible.</p>
        """),
        ("Step 2: The time line of a call", """
            <p>One call takes 54 seconds. Then it starts again. These numbers give the time of each part, in seconds from the start of the call:</p>
            <pre><code class="language-javascript">{{js:const CYCLE|const NUMBER}}</code></pre>
            <p>The times from <code>ANSWER</code> to <code>CONNECT</code> come from a sound file of a real 56k modem. The code uses these names for the lights, the text and the sound. So all three stay together.</p>
            <p>A modem has a row of lights on the front, each with a short name:</p>
            <pre><code class="language-javascript">{{js:const LIGHTS|}}</code></pre>
            <ul>
              <li>MR, modem ready: the modem has power.</li>
              <li>TR, terminal ready: the computer uses the modem.</li>
              <li>OH, off hook: the modem has the line, as a telephone that you lift.</li>
              <li>CD, carrier detect: the modem hears the other modem.</li>
              <li>HS, high speed: the connection is fast.</li>
              <li>SD and RD, send data and receive data. They blink when data goes out and comes in.</li>
              <li>AA, auto answer: the modem answers calls. This modem only calls, so AA stays off.</li>
            </ul>
            <p>The computer controls the modem with text commands. Each command starts with AT. These lines show the commands and the replies of the modem:</p>
            <pre><code class="language-javascript">{{js:const LINES|=];}}</code></pre>
            <p><code>ATZ</code> resets the modem, and the modem replies <code>OK</code>. <code>ATDT</code> dials a number with touch-tones. <code>CONNECT</code> gives the speed. <code>NO CARRIER</code> means that the other end hung up.</p>
        """),
        ("Step 3: The lights", """
            <p>This function gives the lights that are on at the time <code>t</code> of the call:</p>
            <pre><code class="language-javascript">{{fn:lightsAt}}</code></pre>
            <p>Most lights are on from one time to another time. For example, OH comes on when the modem dials, and goes off when the line hangs up. SD and RD blink with the commands, the replies and the data. These two functions make the blinks:</p>
            <pre><code class="language-javascript">{{fn:hash}}</code></pre>
            <pre><code class="language-javascript">{{fn:busy}}</code></pre>
            <ol>
              <li><code>hash</code> gives a number from 0 to 1 that looks random. But for the same <code>n</code>, it always gives the same number.</li>
              <li><code>busy</code> cuts the time into steps of 40 ms, 25 steps each second. In each step, the light is on if the hash is less than <code>density</code>.</li>
              <li>With a density of 0.55, RD is on in more steps than SD with 0.3. A computer receives more data than it sends.</li>
            </ol>
            <p><code>Math.random</code> gives a new number in each frame. Then a light changes 60 times each second, and that is too fast for the eye. <code>busy</code> gives the same answer for all of a step.</p>
        """),
        ("Step 4: The box", """
            <p>The code draws the modem in points, on an area of 800 by 500. These are the four corners of the top:</p>
            <pre><code class="language-javascript">{{js:const TOP|}}</code></pre>
            <p>The back of the top is shorter than the front. So the top goes away from you, in perspective. This function gives a point on the top:</p>
            <pre><code class="language-javascript">{{fn:onTop}}</code></pre>
            <p><code>u</code> goes from 0 at the left to 1 at the right, and <code>v</code> goes from 0 at the front to 1 at the back. The function finds the point at <code>u</code> on the front edge and on the back edge. Then it finds the point at <code>v</code> between the two. This function draws the box:</p>
            <pre><code class="language-javascript">{{fn:drawBody}}</code></pre>
            <ol>
              <li>A radial gradient in an ellipse makes a soft shadow on the desk.</li>
              <li><code>roundRect</code> draws the base and the front, with round corners.</li>
              <li>The top is the shape of the four corners. <code>quadraticCurveTo</code> makes each corner a little round.</li>
              <li><code>bezierCurveTo</code> draws the curved edge of the lid. A dark line and a white line along the edge make it look raised.</li>
              <li><code>onTop</code> puts the air holes in rows on the top. The holes at the back are smaller.</li>
              <li><code>measureText</code> gives the width of "Faxmodem". Then the code writes "56K " in red before it.</li>
            </ol>
        """),
        ("Step 5: The lights and the text", """
            <p>This function draws the lights:</p>
            <pre><code class="language-javascript">{{fn:drawLights}}</code></pre>
            <p>Each light is a small triangle under its name. A light that is on is light green, with a radial gradient round it for the glow. A light that is off is dark. This function draws the commands over the modem:</p>
            <pre><code class="language-javascript">{{fn:drawLines}}</code></pre>
            <p>A line shows when its time comes. The computer types the commands at 14 letters each second. <code>slice(-5)</code> keeps only the last five lines.</p>
        """),
        ("Step 6: Fit and draw", """
            <p>This function fits the modem and the text to the canvas:</p>
            <pre><code class="language-javascript">{{js:const FRAME|=}}}</code></pre>
            <p><code>FRAME</code> is the part of the area with the modem, its shadow and the text. <code>scale</code> is the smaller of the two scales, for the width and for the height. Then all the modem is visible. In the screensaver, the modem is 92% of its size, so it can move. This function draws a frame:</p>
            <pre><code class="language-javascript">{{fn:draw}}</code></pre>
            <ol>
              <li>A radial gradient makes the room dark, a little lighter round the modem.</li>
              <li>In the screensaver, the modem moves 1% of the screen, very slowly. Then it does not burn into the screen.</li>
              <li><code>t % CYCLE</code> is the time in the call now. The lights and the text use this time.</li>
            </ol>
        """),
        ("Step 7: Tones on a time line", """
            <p>The Web Audio API has a clock, <code>audio.currentTime</code>, in seconds. The code can start and stop each sound at a time on this clock, also in the future. So the code puts all the sounds of one call on the clock at the start of the call. This function plays one or more tones together:</p>
            <pre><code class="language-javascript">{{fn:tone}}</code></pre>
            <ol>
              <li>A gain node sets the volume of the tones. It goes up in 10 ms at the start, and down in 10 ms at the end. A sound that starts or stops at full volume makes a click.</li>
              <li>Each frequency has an oscillator. All the oscillators go to the same gain node.</li>
              <li><code>start</code> and <code>stop</code> on the oscillator give the times on the clock.</li>
            </ol>
            <p>A touch-tone key plays two tones together. One tone is for its row, and one tone is for its column. This function gives the two tones of a key:</p>
            <pre><code class="language-javascript">{{js:const DTMF_ROWS|=}}}</code></pre>
            <p>For example, the key 5 is in the row 770 Hz and the column 1336 Hz.</p>
        """),
        ("Step 8: The start of the call", """
            <p>This is the start of the function that plays a call:</p>
            <pre><code class="language-javascript">{{js:function playCall|call.connect}}</code></pre>
            <ol>
              <li><code>stopCall</code> stops the sounds of the last call, if they play.</li>
              <li>The browser makes one <code>AudioContext</code>, at the first call, and then uses it again.</li>
              <li><code>t0</code> is the time of the start of the call on the audio clock. The call can start a little after the lights. For this reason, the code subtracts the time of the call now.</li>
              <li>All the sounds of the call go to one gain node, <code>call</code>. To stop the call, the code sets this gain to 0.</li>
            </ol>
            <p>These are the sounds of the telephone:</p>
            <pre><code class="language-javascript">{{js:// The dial tone|tone(call, [440, 480]}}</code></pre>
            <p>The dial tone is 350 Hz and 440 Hz together. Each key of the number plays for 0.1 seconds, with 0.07 seconds of silence after it. The ring at the other end is 440 Hz and 480 Hz.</p>
        """),
        ("Step 9: The answer and the data tones", """
            <p>The other modem answers with a tone of 2100 Hz. On a real line, this tone stops the echo cancellers of the telephone network. A change of volume 15 times a second shows the network that a fast modem calls:</p>
            <pre><code class="language-javascript">{{js:// The answer|wobble.stop}}</code></pre>
            <p>A second oscillator, <code>wobble</code>, goes through a small gain node to the gain of the tone. So the volume goes up and down 15 times a second. This function sends data as tones:</p>
            <pre><code class="language-javascript">{{fn:fsk}}</code></pre>
            <p>This is FSK. One tone is a 0 and another tone is a 1. Each bit takes 1/300 of a second. <code>setValueAtTime</code> changes the frequency at each bit. The bits are random, but they sound like real data. The two modems send a list of their standards, at the same time:</p>
            <pre><code class="language-javascript">{{js:// The calling modem|fsk(call, 1650}}</code></pre>
            <p>The modem that calls uses 980 Hz and 1180 Hz. The modem that answers uses higher tones, 1650 Hz and 1850 Hz. So the two modems can hear each other at the same time.</p>
        """),
        ("Step 10: The line test", """
            <p>Next, the modems test the line. This function gives the tones of the test:</p>
            <pre><code class="language-javascript">{{fn:probeTones}}</code></pre>
            <p>The test plays all the multiples of 150 Hz together. The modem measures how well the line carries each tone. Four tones are not in the test, because the modems use them for other signals. This code plays the test:</p>
            <pre><code class="language-javascript">{{js:// The line test|tone(call, [1800, 2400], t0 + PROBE + 1.3}}</code></pre>
        """),
        ("Step 11: Noise and hiss", """
            <p>After the test, the modems train. They send data at full speed, and to the ear, it is a loud hiss. This function makes white noise:</p>
            <pre><code class="language-javascript">{{fn:noise}}</code></pre>
            <p>White noise is random samples from -1 to 1. A buffer holds one second of noise. The source plays it again and again, with <code>loop</code>.</p>
            <p>The buffer has 16000 samples each second, and the browser changes them to the sample rate of the computer. Noise spreads its power over all the frequencies up to half the sample rate. With a fixed rate, the hiss has the same volume on all computers. This function changes the noise to the hiss of a telephone line:</p>
            <pre><code class="language-javascript">{{fn:hiss}}</code></pre>
            <ol>
              <li>A <code>highpass</code> filter removes the frequencies under <code>low</code>.</li>
              <li>A <code>lowpass</code> filter removes the frequencies over <code>high</code>. A telephone line carries only from about 300 Hz to 3400 Hz.</li>
              <li><code>linearRampToValueAtTime</code> changes the volume slowly from <code>level</code> to <code>endLevel</code>. So the hiss can fade.</li>
            </ol>
            <p><code>connect</code> returns the node that it connects to. For this reason, one line can connect the noise, the two filters and the gain.</p>
        """),
        ("Step 12: The digital test", """
            <p>A 56k modem uses the digital part of the telephone network. That part sends 8000 numbers each second. The modem tests it with a short pattern, again and again. This function makes that sound:</p>
            <pre><code class="language-javascript">{{fn:digitalTest}}</code></pre>
            <ol>
              <li>The buffer has 126 samples at 8000 samples each second. The browser changes that to the sample rate of the computer.</li>
              <li>The samples are random, as noise. But the source plays the same short buffer in a loop.</li>
              <li>A sound that repeats 63.5 times each second has tones at all the multiples of 63.5 Hz. To the ear, it is a metallic buzz.</li>
            </ol>
            <p>This function makes a gain that goes up at the start and down at the end:</p>
            <pre><code class="language-javascript">{{fn:envelope}}</code></pre>
        """),
        ("Step 13: The end of the call", """
            <p>These are the last sounds of the handshake:</p>
            <pre><code class="language-javascript">{{js:// The training|click(call, t0}}</code></pre>
            <ol>
              <li>The modems train. First there is a loud burst, and then two long parts of hiss. Each part has different filters, as in the sound file.</li>
              <li>The digital test, and then a short tone of 1334 Hz.</li>
              <li>A last hiss that fades. If the sound stops suddenly, the call sounds incomplete.</li>
              <li>The modem connects, and the computer turns off the speaker. This function makes its click:</li>
            </ol>
            <pre><code class="language-javascript">{{fn:click}}</code></pre>
            <p>This function stops the call:</p>
            <pre><code class="language-javascript">{{fn:stopCall}}</code></pre>
            <p>The gain goes to 0 in 50 ms, so there is no click. After 100 ms, <code>disconnect</code> removes the call from the speakers. The sounds that are on the clock for later do not play.</p>
        """),
        ("Step 14: Start and stop", """
            <p>The loop, the start, the stop, the wake lock and the settings are the same as in <a href="/tutorials/web/test-card/">Test Card</a>. This function starts a new call with the clock:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>At the start of each call, <code>clock % CYCLE</code> is less than the time of one frame. Then <code>update</code> calls <code>playCall</code>, and the sound starts again with the lights. <code>startSaver</code> sets <code>clock</code> to 0 and calls <code>playCall</code>. <code>stopSaver</code> calls <code>stopCall</code>.</p>
            <p>A browser plays sound only after a click or a key. The click on Start screensaver is that click.</p>
        """),
    ],
    "test": [
        "Look at the preview. Make sure that the modem, its lights and the commands are visible.",
        "Look at the lights for one call. Make sure that MR and TR come on first, then OH. Make sure that CD and HS come on with CONNECT.",
        "Set the volume of the computer low. Start the screensaver. Make sure that you hear the dial tone, the number, the ring and the handshake.",
        "Make sure that the sound stops when CONNECT shows, and that it stops when you move the mouse.",
        "Clear Commands, and start the screensaver. Make sure that the text is not visible.",
        "Wait for NO CARRIER. Make sure that OH, CD and HS go off, and that a new call starts after a few seconds.",
    ],
    "try": [
        "Add a setting for the telephone number.",
        "Make an old 14.4k modem. It does not have the digital test, and its handshake is shorter.",
        "Make the line busy on some calls. Play the busy tone, 480 Hz and 620 Hz, and show BUSY.",
    ],
    "app": "As an app, an old phone or tablet can show the modem all the time.",
    "app_more": "In <code>_data/pwa.yml</code>, <code>display: fullscreen</code> opens the app with no status bar. Then the last line of the code starts the screensaver immediately. The browser does not play the sound before a click.",
}
