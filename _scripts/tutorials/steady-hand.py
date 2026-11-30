"""The tutorial for steady-hand. Build it with: python3 _scripts/make-tutorial.py steady-hand"""

SPEC = {
    "slug": "steady-hand", "number": "02", "title": "Steady Hand",
    "chapter": "13", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "canvas", "devicemotion", "rotationRate", "gyroscope", "sensor", "requestPermission", "spring", "damping", "physics", "clip", "vibrate", "pointermove", "localStorage"],
    "open": "<a href=\"/assets/tutorials/steady-hand.html\">Open the finished game</a> (on a phone, to feel the gyroscope)",
    "intro": [
        "Hold your phone like a full cup of coffee, and keep it still for 10 seconds. Every little wobble makes the coffee slosh, and if it goes over the edge, it spills. Every level fills the cup a little higher. On a computer, you hold the mouse still over the cup instead.",
        "The <a href=\"/tutorials/web/bubble-level/\">Bubble level</a> and <a href=\"/tutorials/web/marble-maze/\">Marble Maze</a> read how the phone is <em>tilted</em>. This game reads how fast it is <em>turning</em>, straight from the gyroscope, which feels even a tiny tremble. The other new idea is a spring: the coffee is pushed by the wobbles and pulled back to flat, and that is all it takes to make it slosh like real coffee.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>steady-hand.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The cup is drawn on a canvas, with a message and one button under it:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is the same as in Marble Maze: a wooden frame round the canvas, and <code>touch-action: none</code>, so a finger on the cup doesn't scroll the page. It is all in the complete page below.</p>
        """),
        ("Step 2: The gyroscope", """
            <p>A phone has two motion sensors. The <strong>accelerometer</strong> feels which way is down, and that is what <code>deviceorientation</code> uses for the tilt. The <strong>gyroscope</strong> feels how fast the phone turns, in degrees a second. For a steady hand the gyroscope is much better: a hand that trembles hardly changes the tilt, but it turns back and forth all the time, and the gyroscope feels every bit of it.</p>
            <p>Its numbers come with the <code>devicemotion</code> event, as <code>event.rotationRate</code>:</p>
            <pre><code class="language-javascript">{{fn:onMotion}}</code></pre>
            <ul>
                <li><code>beta</code> is turning forward and back, <code>gamma</code> left and right, and <code>alpha</code> round the screen, like a steering wheel. Turning round the screen hardly moves the coffee, so the game uses only <code>beta</code> and <code>gamma</code>.</li>
                <li>A phone or computer without a gyroscope may still send the event, but with <code>null</code> numbers, or no <code>rotationRate</code> at all. Then we don't use it, and <code>gyroscope</code> stays <code>false</code>.</li>
              </ul>
            <p>As in the Bubble level, iPhones ask for permission first, and only after a tap. This time it is <code>DeviceMotionEvent.requestPermission</code>, so the Start button calls this before the game starts:</p>
            <pre><code class="language-javascript">{{js:async functi|=}}}</code></pre>
        """),
        ("Step 3: Coffee on a spring", """
            <p>Coffee doesn't just lean when you move the cup. It sloshes up one side, swings back, up the other side, and slowly calms down. That is a <strong>damped spring</strong>, and it takes three forces:</p>
            <ul>
                <li><strong>The push:</strong> turning the phone pushes the coffee, harder the faster it turns (<code>PUSH</code>).</li>
                <li><strong>The pull back:</strong> the further the coffee leans, the harder it is pulled back to flat (<code>STIFFNESS</code>).</li>
                <li><strong>The damping:</strong> the faster the coffee moves, the more it is slowed down (<code>DAMPING</code>), so the sloshing dies out.</li>
              </ul>
            <pre><code class="language-javascript">{{fn:moveCoffee}}</code></pre>
            <p>The forces change the speed, and the speed changes the lean, a small step at a time, just like the marble's speed and position in Marble Maze. The coffee has an <code>x</code> part (left and right) and a <code>y</code> part (forward and back), and both are moved the same way.</p>
            <p>The pull back is what makes it swing. When the coffee has been pulled back to flat, it is still moving, so it goes past flat and up the other side, until the pull stops it there. Try <code>DAMPING = 0</code>: one jerk, and it sloshes for ever.</p>
            <p>How far the coffee climbs up the side of the cup is the length of the lean, <code>x</code> and <code>y</code> together:</p>
            <pre><code class="language-javascript">{{fn:sloshSize}}</code></pre>
        """),
        ("Step 4: Fuller and fuller cups", """
            <p>Every level fills the cup higher, so there is less <code>room</code> before the coffee goes over the edge. The room shrinks by 18 percent every level:</p>
            <pre><code class="language-javascript">{{fn:levelSettings}}</code></pre>
            <p>How do you choose numbers like 30 and 0.82? By trying them, without having to shake a phone for an hour. A test played the game with a <strong>simulated hand</strong>: random turning of a few degrees a second, like a real tremble, through the same <code>moveCoffee</code>. A hand that turns about 2 degrees a second gets to around level 9, a very steady one (0.5) to level 16, and a shaky one (8) only to level 2. So everyone gets a few levels done, and nobody runs out of levels.</p>
        """),
        ("Step 5: Countdown, hold and spill", """
            <p>The game is in one of five <code>screen</code>s: <code>menu</code>, <code>countdown</code>, <code>holding</code>, <code>spilled</code> or <code>levelDone</code>. The start of a level gives you 3 seconds to get steady, and then you hold for 10:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <ul>
                <li>During the countdown the coffee may slosh, it doesn't count yet. When the hold starts, the coffee is set flat.</li>
                <li>While holding, every step checks if the coffee has gone over the edge. It also adds up how far it sloshed, for the steadiness score at the end.</li>
                <li>If no gyroscope reading has come after 1.5 seconds, and the mouse hasn't moved either, the message says what to do on a computer.</li>
              </ul>
            <p>A spill throws drops out over the side the coffee leans to. Each drop has a speed, and gravity adds to its downward speed every step, like a thrown ball. The phone buzzes twice too:</p>
            <pre><code class="language-javascript">{{fn:spill}}</code></pre>
            <p>Holding for 10 seconds ends the level. The <strong>steadiness</strong> is 100 percent if the coffee never moved, and lower the closer it came to the edge on average. The highest level you have done is saved in <code>localStorage</code>:</p>
            <pre><code class="language-javascript">{{fn:win}}</code></pre>
        """),
        ("Step 6: Drawing the coffee", """
            <p>The coffee is a shape with a straight bottom and a wavy, tilted top. It must stay inside the mug, which is wider at the top than at the bottom. Instead of working out where the surface meets the slanted sides, we draw the mug's outline and <strong>clip</strong> to it: after <code>ctx.clip()</code>, everything drawn outside the outline is simply left out.</p>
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
                <li><code>lean</code> is how steep the surface is: 0 is flat, and it follows the left and right slosh.</li>
                <li>The forward and back slosh can't lean the surface in a picture from the side, so it makes <strong>ripples</strong> instead: a sine wave that moves with the clock, taller the more it sloshes.</li>
                <li><code>ctx.save()</code> and <code>ctx.restore()</code> switch the clip off again, so the mug, the steam and the drops are drawn normally.</li>
              </ul>
            <p>The mug's outline is used twice, for the clip and to draw the mug itself, so it is a function of its own:</p>
            <pre><code class="language-javascript">{{fn:cupPath}}</code></pre>
            <p>Under the cup, a <strong>wobble meter</strong> shows how close the coffee is to the edge. Its color goes from green to red with <code>hsl()</code>: hue 120 is green and 0 is red, so the hue is <code>120 - 120 * fill</code>.</p>
        """),
        ("Step 7: On a computer", """
            <p>A computer has no gyroscope, but you can try to hold the mouse still. How fast the mouse moves over the cup counts as turning:</p>
            <pre><code class="language-javascript">{{js:canvas.addEv|=});}}</code></pre>
            <p>The mouse only sends <code>pointermove</code> when it moves. When it stops, nothing comes, so the last speed would stay for ever. That is why <code>moveCoffee</code> lets the mouse turning fade away a little every step. Taking the mouse off the cup counts as a big wobble, so you can't just let go of it.</p>
        """),
    ],
    "test": [
        "On a phone, hold it with both hands, elbows against your body. Level 1 should be easy.",
        "Give the phone a quick jerk. The coffee should slosh up one side, swing back and calm down.",
        "Spill on purpose: the drops fly out over the side the coffee leans to, and the phone buzzes.",
        "Do a few levels and reload the page. Your best level should still be there.",
        "On a computer, hold the mouse over the cup and keep it still. Move it fast, and the coffee spills.",
    ],
    "try": [
        "Add a two-player mode: take turns, and the steadiest hand wins.",
        "Use <code>event.acceleration</code> too, so moving the phone sideways also sloshes the coffee, not only turning it.",
        "Make the hold longer on later levels, instead of filling the cup higher.",
    ],
    "app": "Steady Hand is made for phones.",
}
