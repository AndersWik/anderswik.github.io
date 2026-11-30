"""The tutorial for slot-machine. Build it with: python3 _scripts/make-tutorial.py slot-machine"""

SPEC = {
    "slug": "slot-machine", "number": "02", "title": "Slot machine",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "setInterval", "clearInterval", "timer", "animation", "disabled", "classList toggle", "css animation", "keyframes", "linear-gradient", "radial-gradient", "background-clip text", "box-shadow", "pseudo-elements", "\"::before\"", "\":has()\"", "custom properties", "nth-child", "steps()", "prefers-reduced-motion"],
    "intro": [
        "A spin costs one coin. The three reels spin, and stop one after the other. Press Stop to stop the next reel at once. Three of the same symbol is a jackpot of 10 coins: the lights round the sign chase, the sign pops and shines, and coins rain down. When your coins run out, you can start again.",
        "The reels are moved by a timer that ticks every 60 milliseconds, like the spinning coin in <a href=\"/tutorials/web/coin-flip/\">Coin flip</a>. The new part is one timer that controls several things that stop at different times. The machine itself, with its lights, lever and coins, is drawn with CSS only, without a single picture.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>slot-machine.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The three reels have the class <code>slot</code>. The code finds them with <code>document.querySelectorAll(".slot")</code>, so you could add a fourth reel in the HTML and the code would use it. The card symbols ♠ ♥ ♦ ♣ are normal text characters.</p>
            <p>The tray, the lever and the twelve empty <code>&lt;i&gt;</code> elements, the coins of the jackpot, are only there to be drawn by the CSS. <code>aria-hidden="true"</code> tells screen readers to skip them. Steps 6 and 7 make it look like a slot machine. Until then the page works, it just looks plain.</p>
        """),
        ("Step 2: Starting a spin", """
            <pre><code class="language-javascript">{{fn:spin}}</code></pre>
            <p><code>spinTimer</code> is <code>null</code> when the reels stand still, and the timer's number while they spin. So it tells us if we are spinning, and we need it to stop the timer later.</p>
            <p>Each reel gets the tick it stops at: <code>stopAt</code> is <code>[15, 23, 31]</code>. With 60 ms ticks, the first reel stops after 0.9 seconds, then one more every half second.</p>
        """),
        ("Step 3: Ticking", """
            <pre><code class="language-javascript">{{fn:tick}}</code></pre>
            <p>Every tick, each reel that hasn't reached its stop shows a new random symbol. The last symbol it shows is its result. When no reel is spinning any more, the timer is stopped and we check for a win.</p>
            <p>The first version made a list of the results before spinning, and then never used it. The result was read back from the page text afterwards. Here the results are kept in <code>results</code> as they happen.</p>
            <pre><code class="language-javascript">{{fn:showReel}}</code></pre>
            <p><code>classList.toggle("red", true)</code> adds the class and <code>toggle("red", false)</code> removes it. One line instead of an <code>if</code> with <code>add</code> and <code>remove</code>.</p>
        """),
        ("Step 4: Stop!", """
            <pre><code class="language-javascript">{{fn:stopNext}}</code></pre>
            <p>The Stop button doesn't stop the timer. It just moves the stop of the next spinning reel to now. <code>findIndex</code> gives the index of the first reel whose stop is still to come, or -1 if there is none. The timer does the rest as usual. In the first version, Stop stopped everything at once, and pressing it when nothing was spinning checked the old result again.</p>
        """),
        ("Step 5: Buttons that fit the moment", """
            <pre><code class="language-javascript">{{fn:showButtons}}</code></pre>
            <p>One function sets every button from the state: Spin works when we are not spinning and have coins, Stop only while spinning, and New game only shows when the coins are gone. It is called after every change. That is simpler than turning each button on and off in many places, and the buttons can't end up wrong.</p>
        """),
        ("Step 6: Drawing the machine with CSS", """
            <p>The whole machine is boxes, borders, shadows and gradients. The cabinet is a red gradient, darker at the bottom, with a gold border and three shadows: a light line at the top edge, a dark edge at the bottom inside, and a soft shadow under the machine:</p>
            <pre><code class="language-css">{{css:.slot-machine}}</code></pre>
            <p>A reel is a drum that turns, so the middle is closest to you and lit, and the top and bottom curve away into the dark. A <code>linear-gradient</code> from grey to white and back to grey gives exactly that:</p>
            <pre><code class="language-css">{{css:.slot}}</code></pre>
            <p>The glass in front of the reels is a <strong>pseudo-element</strong>: <code>::before</code> makes an extra box inside the reel window without any HTML. <code>inset: 0</code> makes it cover the window, and a white gradient that fades out gives the shine:</p>
            <pre><code class="language-css">{{css:.reels::before}}</code></pre>
            <p>The lights round the sign are not elements either. A <code>radial-gradient</code> can draw one dot: a small circle of color, then transparent. Repeated along the top edge with <code>repeat-x</code>, it is a row of dots. Two rows on top of each other, lit dots and dim dots in turn, make a row of lights, and the same again along the bottom:</p>
            <pre><code class="language-css">{{css:.marquee}}

            {{css:@keyframes chase}}</code></pre>
            <p>Halfway, the animation moves each row by one dot, 14 pixels. Now every lit dot is where a dim one was, and the other way round: the lights seem to chase round the sign. <code>steps(1)</code> makes it jump instead of slide, like real light bulbs. <code>--on</code> and <code>--off</code> are <strong>custom properties</strong>, colors we can change later, for the jackpot.</p>
            <p>The gold letters are a gradient too. <code>background-clip: text</code> shows the background only where the letters are, and <code>color: transparent</code> lets it through:</p>
            <pre><code class="language-css">{{css:#machine-title}}</code></pre>
        """),
        ("Step 7: The jackpot", """
            <p>The script only does two things the CSS can see: the Stop button is enabled while the reels spin, and the title gets the class <code>jackpot</code> after a win. Everything else reacts to that with <code>:has()</code>, which picks an element by what is inside it. <code>.container:has(#stop:enabled)</code> is "the container, while it has an enabled Stop button": while spinning. So the lever is pulled once, at the start of every spin:</p>
            <pre><code class="language-css">{{css:.container:has(#stop:enabled) .lever .rod}}

            {{css:@keyframes pull}}</code></pre>
            <p>An animation plays when an element gets it, so it plays every time the selector starts to match. Pulled towards you, the rod looks shorter, so it shrinks to 14 pixels and grows back, and the red ball on top goes with it.</p>
            <p>The win runs three animations on the title at once. <strong>pop</strong> grows it from small and tilted, and the <code>cubic-bezier</code> with 1.8 in it overshoots, so it grows a bit too big and settles back. <strong>shine</strong> moves a white band, a second background, across the letters. <strong>glow</strong> makes a gold shadow grow and shrink:</p>
            <pre><code class="language-css">{{css:#machine-title.jackpot}}

            {{css:@keyframes pop}}

            {{css:@keyframes shine}}

            {{css:@keyframes glow}}</code></pre>
            <p>The coins are the twelve <code>&lt;i&gt;</code> elements: gold circles, hidden until a jackpot, when they fall from behind the sign and spin as they fall. <code>rotateY</code> turns a coin round its upright line, so it looks thin, then round, then thin again, like a real spinning coin:</p>
            <pre><code class="language-css">{{css:.slot-machine:has(.jackpot) .coin-shower i}}

            {{css:@keyframes coin-fall}}</code></pre>
            <p>If all coins fell from the same place at the same time, it would look like one coin. So each one gets its own place, delay and speed, with custom properties set by <code>nth-child</code>. The animation reads them with <code>var()</code>:</p>
            <pre><code class="language-css">.coin-shower i:nth-child(1)  { --x: 6%;  --delay: 0s;    --time: 1.3s; }
            .coin-shower i:nth-child(2)  { --x: 18%; --delay: 0.35s; --time: 1.5s; }
            .coin-shower i:nth-child(3)  { --x: 30%; --delay: 0.1s;  --time: 1.2s; }
            /* ... and so on, for all twelve */</code></pre>
            <p>Some people get dizzy or sick from things moving on the screen, and set their phone or computer to <strong>reduce motion</strong>. <code>prefers-reduced-motion</code> lets the page respect that. The lights and the glow stay, but nothing jumps, spins or falls:</p>
            <pre><code class="language-css">{{css:@media (prefers-reduced-motion: reduce)}}</code></pre>
        """),
    ],
    "test": [
        "Spin and wait. The reels should stop left to right, and the coins go down by one. The lever should be pulled as the reels start.",
        "Spin and press Stop three times quickly. Each press should stop one reel.",
        "Press Spin again while spinning. Nothing should happen, and no extra coin should be taken.",
        "Spin until the coins run out, then press New game.",
        "A jackpot comes once in 16 spins, so test it without waiting: type <code>results = [\"♥\", \"♥\", \"♥\"]; checkWin();</code> in the browser's console. The sign should pop and shine, and coins rain down.",
        "Turn on \"reduce motion\" in your system's settings, and do the same. The sign should glow, but nothing should move.",
    ],
    "try": [
        "Pay 2 coins for two of the same symbol.",
        "Add a rare 7 symbol that pays 50 coins. (Put it in <code>SYMBOLS</code> just once, and the other symbols several times, to make it rare.)",
        "Make each reel slow down before it stops, by making the tick longer near the end.",
    ],
}
