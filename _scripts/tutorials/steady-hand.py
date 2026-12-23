"""The tutorial for steady-hand. Build it with: python3 _scripts/make-tutorial.py steady-hand"""

SPEC = {
    "slug": "steady-hand", "number": "02", "title": "Steady Hand",
    "chapter": "14", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "canvas", "devicemotion", "rotationRate", "gyroscope", "sensor", "requestPermission", "spring", "damping", "physics", "clip", "vibrate", "pointermove", "localStorage"],
    "open": "<a href=\"/assets/tutorials/steady-hand.html\">Open the complete game</a> (on a phone, to feel the gyroscope)",
    "intro": [
        "Hold your phone as a full cup of coffee, and keep it still for 10 seconds. Each small wobble makes the coffee slosh. If it goes over the edge, it spills. Each level fills the cup a little higher. On a computer, you hold the mouse still over the cup.",
        "The <a href=\"/tutorials/web/bubble-level/\">Bubble level</a> and <a href=\"/tutorials/web/marble-maze/\">Marble Maze</a> read the <em>tilt</em> of the phone. This game reads the speed of its <em>turn</em>, straight from the gyroscope. The gyroscope feels also a very small tremble.",
        "The other new idea is a spring. The wobbles push the coffee, and the spring pulls it back to flat. That is sufficient to make it slosh as real coffee.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>steady-hand.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The cup is on a canvas, with a message and one button below it. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in Marble Maze. It has a wooden frame round the canvas, and <code>touch-action: none</code>. For this reason, a finger on the cup does not scroll the page. All the CSS is in the complete page below.</p>
        """),
        ("Step 2: The gyroscope", """
            <p>A phone has two motion sensors. The <strong>accelerometer</strong> feels the direction of down. <code>deviceorientation</code> uses it for the tilt. The <strong>gyroscope</strong> feels the speed of the turn of the phone, in degrees each second.</p>
            <p>For a steady hand, the gyroscope is much better. A hand that trembles changes the tilt very little. But it turns back and forward all the time, and the gyroscope feels all of it.</p>
            <p>Its numbers come with the <code>devicemotion</code> event, as <code>event.rotationRate</code>. This function reads them:</p>
            <pre><code class="language-javascript">{{fn:onMotion}}</code></pre>
            <ul>
                <li><code>beta</code> is the turn forward and back, <code>gamma</code> left and right, and <code>alpha</code> round the screen, as a steering wheel. A turn round the screen moves the coffee very little. For this reason, the game uses only <code>beta</code> and <code>gamma</code>.</li>
                <li>A phone or computer without a gyroscope can also send the event, but with <code>null</code> numbers, or with no <code>rotationRate</code>. Then the code does not use it, and <code>gyroscope</code> stays <code>false</code>.</li>
              </ul>
            <p>As in the Bubble level, iPhones ask for permission first, and only after a tap. Here it is <code>DeviceMotionEvent.requestPermission</code>. The Start button runs this function before the game starts:</p>
            <pre><code class="language-javascript">{{js:async functi|=}}}</code></pre>
        """),
        ("Step 3: Coffee on a spring", """
            <p>When you move the cup, coffee does not only lean. It sloshes up one side, swings back, up the other side, and slowly becomes calm. That is a <strong>damped spring</strong>, with three forces:</p>
            <ul>
                <li><strong>The push.</strong> The turn of the phone pushes the coffee. A faster turn pushes harder (<code>PUSH</code>).</li>
                <li><strong>The pull back.</strong> The spring pulls the coffee back to flat. When the coffee leans more, the pull is harder (<code>STIFFNESS</code>).</li>
                <li><strong>The damping.</strong> When the coffee moves faster, the damping slows it more (<code>DAMPING</code>). For this reason, the slosh stops.</li>
              </ul>
            <p>This function moves the coffee:</p>
            <pre><code class="language-javascript">{{fn:moveCoffee}}</code></pre>
            <p>The forces change the speed, and the speed changes the lean, a small step at a time. This is the same as the speed and the position of the marble in Marble Maze. The coffee has an <code>x</code> part (left and right) and a <code>y</code> part (forward and back). The code moves the two parts in the same way.</p>
            <p>The pull back makes it swing. When the coffee is back at flat, it continues to move. For this reason, it goes past flat and up the other side, until the pull stops it there. Set <code>DAMPING = 0</code>. After one jerk, it sloshes for all time.</p>
            <p>The distance that the coffee goes up the side of the cup is the length of the lean, <code>x</code> and <code>y</code> together:</p>
            <pre><code class="language-javascript">{{fn:sloshSize}}</code></pre>
        """),
        ("Step 4: Fuller and fuller cups", """
            <p>Each level fills the cup higher. For this reason, there is less <code>room</code> before the coffee goes over the edge. The room decreases by 18 percent on each level:</p>
            <pre><code class="language-javascript">{{fn:levelSettings}}</code></pre>
            <p>How do you select numbers such as 30 and 0.82? Test them, but do not shake a phone for an hour. A test played the game with a <strong>simulated hand</strong>. This is a random turn of some degrees each second, as a real tremble, through the same <code>moveCoffee</code>.</p>
            <p>A hand that turns approximately 2 degrees each second goes to approximately level 9. A very steady hand (0.5) goes to level 16, and a shaky hand (8) only to level 2. For this reason, all players complete some levels, and no player completes all the levels.</p>
        """),
        ("Step 5: Countdown, hold and spill", """
            <p>The game is in one of five <code>screen</code>s. These are <code>menu</code>, <code>countdown</code>, <code>holding</code>, <code>spilled</code> and <code>levelDone</code>. At the start of a level, you have 3 seconds to become steady. Then you hold for 10 seconds:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <ul>
                <li>During the countdown, the coffee can slosh, but it does not count. When the hold starts, the code sets the coffee flat.</li>
                <li>During the hold, each step examines if the coffee went over the edge. It also adds the size of the slosh, for the steadiness score at the end.</li>
                <li>After 1.5 seconds with no gyroscope value and no mouse movement, the message gives the instructions for a computer.</li>
              </ul>
            <p>A spill throws drops out over the side where the coffee leans. Each drop has a speed. In each step, gravity adds to its speed down, as a ball that you throw. The phone also buzzes two times:</p>
            <pre><code class="language-javascript">{{fn:spill}}</code></pre>
            <p>A hold of 10 seconds ends the level. The <strong>steadiness</strong> is 100 percent if the coffee never moved. It is lower when the coffee was, on average, nearer to the edge. <code>localStorage</code> keeps the highest level that you completed:</p>
            <pre><code class="language-javascript">{{fn:win}}</code></pre>
        """),
        ("Step 6: Draw the coffee", """
            <p>The coffee is a shape with a straight bottom and a wavy, tilted top. It must stay in the mug, which is wider at the top than at the bottom. It is difficult to calculate where the surface touches the sloped sides. For this reason, the code draws the outline of the mug, and <strong>clips</strong> to it. After <code>ctx.clip()</code>, the drawings outside the outline do not show. This is the code:</p>
            <pre><code class="language-javascript">// The coffee, inside the cup: the surface leans with the slosh, and
            // ripples a little with the forward and back part of it.
            const lean = Math.max(-1.4, Math.min(1.4, slosh.x / (CUP.right - CUP.left) * 2));
            const width = CUP.right - CUP.left;
            ctx.save();
            cupPath();
            ctx.clip();
            ctx.fillStyle = "#6f4e37";
            ctx.beginPath();
            ctx.moveTo(CUP.left, CUP.bottom);
            for (let x = 0; x &lt;= width; x += 5) {
                const ripple = Math.sin(x / 14 + clock / 120) * Math.min(6, Math.abs(slosh.y) * 0.4);
                ctx.lineTo(CUP.left + x, surface + (x - width / 2) * lean + ripple);
            }
            ctx.lineTo(CUP.right, CUP.bottom);
            ctx.closePath();
            ctx.fill();
            // ... the foam line, drawn the same way ...
            ctx.restore();</code></pre>
            <ul>
                <li><code>lean</code> is the slope of the surface. 0 is flat, and it follows the left and right slosh.</li>
                <li>In a picture from the side, the forward and back slosh cannot lean the surface. For this reason, it makes <strong>ripples</strong>. This is a sine wave that moves with the clock. A larger slosh makes it taller.</li>
                <li><code>ctx.save()</code> and <code>ctx.restore()</code> turn the clip off again. For this reason, the code draws the mug, the steam and the drops normally.</li>
              </ul>
            <p>The code uses the outline of the mug two times, for the clip and to draw the mug itself. For this reason, it is a separate function:</p>
            <pre><code class="language-javascript">{{fn:cupPath}}</code></pre>
            <p>Below the cup, a <strong>wobble meter</strong> shows the distance of the coffee to the edge. Its color goes from green to red with <code>hsl()</code>. Hue 120 is green and 0 is red, so the hue is <code>120 - 120 * fill</code>.</p>
        """),
        ("Step 7: On a computer", """
            <p>A computer has no gyroscope, but you can hold the mouse still. The speed of the mouse over the cup counts as a turn:</p>
            <pre><code class="language-javascript">{{js:canvas.addEv|=});}}</code></pre>
            <p>The mouse sends <code>pointermove</code> only when it moves. When it stops, no events come, so the last speed stays for all time. For this reason, <code>moveCoffee</code> makes the mouse turn fade a little in each step. When the mouse goes off the cup, that counts as a large wobble. For this reason, you cannot release the mouse.</p>
        """),
    ],
    "test": [
        "On a phone, hold it with the two hands, with your elbows against your body. Make sure that level 1 is easy.",
        "Give the phone a fast jerk. Make sure that the coffee sloshes up one side, swings back and becomes calm.",
        "Spill the coffee. Make sure that the drops fly out over the side where the coffee leans, and the phone buzzes.",
        "Complete some levels and reload the page. Make sure that your best level is there.",
        "On a computer, hold the mouse still over the cup. Move it fast, and make sure that the coffee spills.",
    ],
    "try": [
        "Add a two-player mode. The players take turns, and the steadiest hand wins.",
        "Also use <code>event.acceleration</code>. Then a sideways movement of the phone also sloshes the coffee, not only a turn.",
        "Make the hold longer on later levels, and do not fill the cup higher.",
    ],
    "app": "Steady Hand is for phones.",
}
