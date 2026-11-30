"""The tutorial for spin-counter. Build it with: python3 _scripts/make-tutorial.py spin-counter"""

SPEC = {
    "slug": "spin-counter", "number": "03", "title": "Spin Counter",
    "chapter": "13", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "canvas", "devicemotion", "rotationRate", "gyroscope", "accelerationIncludingGravity", "gravity", "dot product", "integration", "sensor", "requestPermission", "smoothing", "RPM", "vibrate", "pointer events", "atan2", "localStorage"],
    "open": "<a href=\"/assets/tutorials/spin-counter.html\">Open the finished game</a> (on a phone, to spin it)",
    "intro": [
        "How many turns can you spin in 10 seconds? Hold your phone tight and spin round on the spot, or lay it flat on a smooth table and spin it. The phone counts every full turn and buzzes, and shows how fast you go. On a computer, you drag round the dial with the mouse.",
        "<a href=\"/tutorials/web/steady-hand/\">Steady Hand</a> used the gyroscope to feel a tiny tremble. Here it measures big, fast turns, and two new ideas make it work: adding up the turning speed to know how far the phone has turned, and using gravity to find out which way is \"round\", however you hold the phone.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>spin-counter.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The dial is drawn on a canvas, with a message and one button under it:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in Steady Hand, with a dark frame round the canvas. <code>touch-action: none</code> matters even more here: dragging round the dial must not scroll the page. It is all in the complete page below.</p>
        """),
        ("Step 2: From speed to distance", """
            <p>The gyroscope doesn't say where the phone points. It says how fast it is turning, in degrees a second, with the <code>devicemotion</code> event, as <code>event.rotationRate</code>. To know how far it has turned, we add up:</p>
            <pre><code>degrees turned = degrees a second × seconds since the last reading</code></pre>
            <p>It is the same as driving: 60 km an hour for half an hour is 30 km. A reading comes about 60 times a second, and each one adds a small piece. Adding up a speed like this is called <strong>integration</strong>.</p>
            <pre><code class="language-javascript">{{fn:onMotion}}</code></pre>
            <ul>
                <li><code>event.timeStamp</code> is when the reading was made, in milliseconds. The time since the last reading, in seconds, is what we multiply by.</li>
                <li>If the page was in the background, the gap between two readings can be long. <code>Math.min(0.1, ...)</code> makes sure one old reading can't add a huge turn.</li>
                <li>Many phone gyroscopes measure up to about 2000 degrees a second. That is more than five turns a second, faster than anyone can spin.</li>
              </ul>
            <p>As in Steady Hand, iPhones ask for permission first, and only after a tap, so the Start button calls this before the round starts:</p>
            <pre><code class="language-javascript">{{js:async functi|=}}}</code></pre>
        """),
        ("Step 3: Which way is round?", """
            <p><code>rotationRate</code> has three numbers, each one turning round one of the phone's own lines: <code>alpha</code> round the line straight out of the screen, <code>beta</code> round the line from left to right, and <code>gamma</code> round the line from bottom to top.</p>
            <p>Which one is "spinning" depends on how you hold the phone. Spin round on the spot with the phone up in front of you, and it turns round its bottom-to-top line: <code>gamma</code>. Spin it flat on a table, and it turns round the line out of the screen: <code>alpha</code>. Hold it at an angle, and it is a bit of both.</p>
            <p>What all three have in common: you spin round the line from up to down. And the phone can feel which way that is, because it feels gravity. <code>event.accelerationIncludingGravity</code> is what the accelerometer feels, and when the phone is still, that is only gravity, about 9.8 m/s² along the up and down line. Divided by its length, it is a line 1 long, the <code>axis</code>.</p>
            <p>Then the spinning is this line in <code>onMotion</code>:</p>
            <pre><code class="language-javascript">{{js:const round |}}</code></pre>
            <p>This is called a <strong>dot product</strong>: multiply the matching parts and add them up. It takes the part of the turning that goes round the axis, and leaves the rest out. Held upright, the axis is about <code>{ x: 0, y: 1, z: 0 }</code>, and <code>round</code> is just <code>gamma</code>. Flat on a table it is <code>{ x: 0, y: 0, z: 1 }</code>, and <code>round</code> is <code>alpha</code>.</p>
            <p>The axis is only measured while you are not spinning. A spinning phone feels much more than gravity: held out at arm's length, one turn a second pushes outwards more than twice as hard as gravity pulls down. That is why the countdown asks you to hold still, and why a reading that is far from 9.8 is skipped. The axis is also smoothed, as in the <a href="/tutorials/web/bubble-level/">Bubble level</a>, by moving a tenth of the way to each new reading:</p>
            <pre><code class="language-javascript">{{fn:smoothAxis}}</code></pre>
        """),
        ("Step 4: Counting turns", """
            <p>Every bit of turning goes to <code>turnBy</code>. It turns the needle, and during the round it adds to <code>spun</code>, the degrees spun so far:</p>
            <pre><code class="language-javascript">{{fn:turnBy}}</code></pre>
            <ul>
                <li>One way adds degrees and the other way takes them away. So turning back and forth adds up to nothing, and only real spinning counts.</li>
                <li>The full turns are <code>Math.floor(Math.abs(spun) / 360)</code>. When that number goes up, a short buzz tells you without looking at the screen, and the ring glows.</li>
              </ul>
        """),
        ("Step 5: The round", """
            <p>The game is in one of four <code>screen</code>s: <code>menu</code>, <code>countdown</code>, <code>spinning</code> or <code>done</code>. First 3 seconds to hold still, then 10 to spin:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>The speed shown is smoothed too. Readings and updates don't come at exactly the same times, so in one update there may be two readings, and in the next none. Moving a tenth of the way each update evens that out. Speed is shown in <strong>RPM</strong>, revolutions (turns) per minute:</p>
            <pre><code class="language-javascript">{{fn:rpm}}</code></pre>
            <p>When the time is up, the turns are compared with your best, which is saved in <code>localStorage</code>:</p>
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
        """),
        ("Step 6: Drawing the dial", """
            <p>The ring fills in gold as you go round, and starts again after every full turn:</p>
            <pre><code class="language-javascript">// The ring, and in gold how far into the next turn you are. It fills
            // the way you spin.
            {{js:ctx.lineWidt|}}}</code></pre>
            <ul>
                <li><code>%</code> is what is left after dividing: 900 degrees is 2 full turns and 180 left, so the ring is half full.</li>
                <li>On a canvas, angle 0 points right, so the ring starts at <code>-Math.PI / 2</code>, the top, like a clock.</li>
                <li>The last argument of <code>arc</code> draws the other way round. So the ring fills the way you spin.</li>
              </ul>
            <p>The needle is drawn pointing straight up, but first the canvas is turned by <code>heading</code>, so it turns as you spin:</p>
            <pre><code class="language-javascript">// The needle turns as you spin.
            {{js:ctx.save();|ctx.restore();}}</code></pre>
        """),
        ("Step 7: On a computer", """
            <p>A computer has no gyroscope, so you drag round the dial instead. <code>Math.atan2</code> gives the angle of the mouse round the middle of the dial:</p>
            <pre><code class="language-javascript">{{fn:pointerAngle}}</code></pre>
            <p>The canvas may be drawn smaller than its 360 pixels, on a phone, so the mouse position is scaled to canvas pixels first. <code>clientLeft</code> and <code>clientTop</code> are the width of the frame round the canvas. Close to the middle, a tiny move would be a big change in angle, so there it gives <code>null</code>.</p>
            <pre><code class="language-javascript">{{js:canvas.addEventListener("pointerm|=});}}</code></pre>
            <p>The change in angle goes to the same <code>turnBy</code> as the gyroscope. <code>atan2</code> jumps from 180 to -180 on the left side of the dial, so a change of more than half a turn is really a small step over that line.</p>
        """),
    ],
    "test": [
        "Spin round on the spot holding the phone upright, and count the turns yourself. The buzzes should match.",
        "Do the same with the phone flat on a table. It should count just as well.",
        "Turn the phone back and forth. The count should stay at 0.",
        "Reload the page. Your best should still be there.",
        "On a computer, drag round the dial with the mouse.",
    ],
    "test_intro": """
            <p>You can test the counting without getting dizzy, by calling <code>onMotion</code> yourself in the browser's console with made-up readings: 60 still readings with gravity along <code>y</code>, as if the phone is held upright, then <code>screen = "spinning"</code> and 150 readings of 360 degrees a second round <code>y</code>, 1/60 second apart. That is 2.5 seconds at one turn a second, so the dial should show 2 turns and a half full ring. It does.</p>
        """,
    "try": [
        "Add a \"stop on the spot\" challenge: spin exactly 5 turns, and stop as close to the top as you can.",
        "Show a graph of the speed during the round.",
        "Count turns both ways: spin 3 turns left, then 3 right.",
    ],
    "app": "Spin Counter is made for phones.",
}
