"""The tutorial for spin-counter. Build it with: python3 _scripts/make-tutorial.py spin-counter"""

SPEC = {
    "slug": "spin-counter", "number": "03", "title": "Spin Counter",
    "chapter": "14", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "canvas", "devicemotion", "rotationRate", "gyroscope", "accelerationIncludingGravity", "gravity", "dot product", "integration", "sensor", "requestPermission", "smoothing", "RPM", "vibrate", "pointer events", "atan2", "localStorage"],
    "open": "<a href=\"/assets/tutorials/spin-counter.html\">Open the complete game</a> (on a phone, to spin it)",
    "intro": [
        "How many turns can you spin in 10 seconds? Hold your phone tight and spin round on the spot. Or put it flat on a smooth table and spin it. The phone counts each full turn, buzzes, and shows your speed. On a computer, you drag round the dial with the mouse.",
        "<a href=\"/tutorials/web/steady-hand/\">Steady Hand</a> used the gyroscope to feel a very small tremble. Here it measures large, fast turns. Two new ideas make it work:",
        "<ul><li>The sum of the turn speeds gives the angle that the phone turned.</li><li>Gravity gives the direction of \"round\", for all the ways that you hold the phone.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>spin-counter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The dial is on a canvas, with a message and one button below it. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in Steady Hand, with a dark frame round the canvas. <code>touch-action: none</code> is more important here. A drag round the dial must not scroll the page. All the CSS is in the complete page below.</p>
        """),
        ("Step 2: From speed to distance", """
            <p>The gyroscope does not give the direction of the phone. It gives the speed of its turn, in degrees each second, with the <code>devicemotion</code> event, as <code>event.rotationRate</code>. To find the angle that it turned, the code adds:</p>
            <pre><code>degrees turned = degrees a second × seconds since the last reading</code></pre>
            <p>It is the same as in a car. 60 km an hour for half an hour is 30 km. A value comes approximately 60 times each second, and each value adds a small piece. The name of this sum of a speed is <strong>integration</strong>:</p>
            <pre><code class="language-javascript">{{fn:onMotion}}</code></pre>
            <ul>
                <li><code>event.timeStamp</code> is the time of the value, in milliseconds. The code multiplies by the time from the last value, in seconds.</li>
                <li>If the page was in the background, the gap between two values can be long. <code>Math.min(0.1, ...)</code> makes sure that one old value cannot add a very large turn.</li>
                <li>Many phone gyroscopes measure up to approximately 2000 degrees each second. That is more than five turns each second, faster than a person can spin.</li>
              </ul>
            <p>As in Steady Hand, iPhones ask for permission first, and only after a tap. The Start button runs this function before the round starts:</p>
            <pre><code class="language-javascript">{{js:async functi|=}}}</code></pre>
        """),
        ("Step 3: The direction of round", """
            <p><code>rotationRate</code> has three numbers. Each number is a turn round one of the lines of the phone:</p>
            <ul>
                <li><code>alpha</code> round the line straight out of the screen.</li>
                <li><code>beta</code> round the line from left to right.</li>
                <li><code>gamma</code> round the line from bottom to top.</li>
              </ul>
            <p>The number for the spin changes with the way that you hold the phone. Spin round on the spot with the phone up in front of you. Then it turns round its bottom-to-top line, <code>gamma</code>. Spin it flat on a table, and it turns round the line out of the screen, <code>alpha</code>. Hold it at an angle, and it is a little of the two.</p>
            <p>In all three cases, you spin round the line from up to down. The phone can feel that direction, because it feels gravity. <code>event.accelerationIncludingGravity</code> is the value of the accelerometer. When the phone is still, that is only gravity, approximately 9.8 m/s² along the up and down line. Divided by its length, it is a line with the length 1, the <code>axis</code>.</p>
            <p>Then this line in <code>onMotion</code> gives the spin:</p>
            <pre><code class="language-javascript">{{js:const round |}}</code></pre>
            <p>The name of this is <strong>dot product</strong>. Multiply the parts that agree, and add them. It takes the part of the turn round the axis, and removes the other parts. When you hold the phone upright, the axis is approximately <code>{ x: 0, y: 1, z: 0 }</code>, and <code>round</code> is only <code>gamma</code>. Flat on a table, it is <code>{ x: 0, y: 0, z: 1 }</code>, and <code>round</code> is <code>alpha</code>.</p>
            <p>The code measures the axis only when you do not spin. A phone that spins feels much more than gravity. At the length of your arm, one turn each second pushes out more than two times as hard as gravity pulls down. For this reason, the countdown asks you to hold still. Also, the code skips a value that is far from 9.8.</p>
            <p>The code also smooths the axis, as in the <a href="/tutorials/web/bubble-level/">Bubble level</a>. It moves a tenth of the distance to each new value:</p>
            <pre><code class="language-javascript">{{fn:smoothAxis}}</code></pre>
        """),
        ("Step 4: Count the turns", """
            <p>Each part of the turn goes to <code>turnBy</code>. It turns the needle. During the round, it adds to <code>spun</code>, the degrees that you spun:</p>
            <pre><code class="language-javascript">{{fn:turnBy}}</code></pre>
            <ul>
                <li>One direction adds degrees, and the other direction subtracts them. For this reason, a turn back and forward gives a sum of zero, and only a real spin counts.</li>
                <li>The full turns are <code>Math.floor(Math.abs(spun) / 360)</code>. When that number increases, a short buzz gives a signal. For this reason, you do not have to look at the screen. The ring also glows.</li>
              </ul>
        """),
        ("Step 5: The round", """
            <p>The game is in one of four <code>screen</code>s. These are <code>menu</code>, <code>countdown</code>, <code>spinning</code> and <code>done</code>. First, you hold still for 3 seconds, and then you spin for 10 seconds:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>The code also smooths the speed on the screen. Values and updates do not come at exactly the same times. For this reason, one update can have two values, and the next update none. A movement of a tenth of the distance in each update makes this smooth. The speed shows in <strong>RPM</strong>, revolutions (turns) per minute:</p>
            <pre><code class="language-javascript">{{fn:rpm}}</code></pre>
            <p>When the time is over, the code compares the turns with your best result in <code>localStorage</code>:</p>
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
        """),
        ("Step 6: Draw the dial", """
            <p>The ring fills with gold while you go round, and starts again after each full turn:</p>
            <pre><code class="language-javascript">// The ring, and in gold how far into the next turn you are. It fills
            // the way you spin.
            {{js:ctx.lineWidt|}}}</code></pre>
            <ul>
                <li><code>%</code> is the remainder after a division. 900 degrees is 2 full turns and 180 more, so the ring is half full.</li>
                <li>On a canvas, angle 0 points right. For this reason, the ring starts at <code>-Math.PI / 2</code>, the top, as a clock.</li>
                <li>The last argument of <code>arc</code> draws in the opposite direction. For this reason, the ring fills in the direction of your spin.</li>
              </ul>
            <p>The code draws the needle straight up. But first it turns the canvas by <code>heading</code>. For this reason, the needle turns while you spin:</p>
            <pre><code class="language-javascript">// The needle turns as you spin.
            {{js:ctx.save();|ctx.restore();}}</code></pre>
        """),
        ("Step 7: On a computer", """
            <p>A computer has no gyroscope, so you drag round the dial. <code>Math.atan2</code> gives the angle of the mouse round the middle of the dial:</p>
            <pre><code class="language-javascript">{{fn:pointerAngle}}</code></pre>
            <p>On a phone, the canvas can be smaller than its 360 pixels. For this reason, the code first scales the mouse position to canvas pixels. <code>clientLeft</code> and <code>clientTop</code> are the width of the frame round the canvas. Near the middle, a very small movement is a large change in angle. For this reason, there it gives <code>null</code>. This is the listener:</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerm|=});}}</code></pre>
            <p>The change in angle goes to the same <code>turnBy</code> as the gyroscope. <code>atan2</code> jumps from 180 to -180 on the left side of the dial. For this reason, a change of more than half a turn is a small step over that line.</p>
        """),
    ],
    "test": [
        "Hold the phone upright, and spin round on the spot. Count the turns yourself. Make sure that the buzzes agree.",
        "Do the same with the phone flat on a table. Make sure that it counts equally well.",
        "Turn the phone back and forward. Make sure that the count stays at 0.",
        "Reload the page. Make sure that your best result is there.",
        "On a computer, drag round the dial with the mouse.",
    ],
    "test_intro": """
            <p>You can test the count and not become dizzy. Run <code>onMotion</code> yourself in the console of the browser, with test values:</p>
            <ul>
                <li>60 still values with gravity along <code>y</code>, as if you hold the phone upright.</li>
                <li>Then <code>screen = "spinning"</code>.</li>
                <li>Then 150 values of 360 degrees each second round <code>y</code>, 1/60 second apart.</li>
              </ul>
            <p>That is 2.5 seconds at one turn each second. For this reason, the dial must show 2 turns and a half full ring. It does.</p>
        """,
    "try": [
        "Add a \"stop on the spot\" challenge. Spin exactly 5 turns, and stop as near to the top as possible.",
        "Show a graph of the speed during the round.",
        "Count turns in the two directions. Spin 3 turns left, and then 3 turns right.",
    ],
    "app": "Spin Counter is for phones.",
}
