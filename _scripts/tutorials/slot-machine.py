"""The tutorial for slot-machine. Build it with: python3 _scripts/make-tutorial.py slot-machine"""

SPEC = {
    "slug": "slot-machine", "number": "02", "title": "Slot machine",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "setInterval", "clearInterval", "timer", "animation", "disabled", "classList toggle", "css animation", "keyframes", "linear-gradient", "radial-gradient", "background-clip text", "box-shadow", "pseudo-elements", "\"::before\"", "\":has()\"", "custom properties", "nth-child", "steps()", "prefers-reduced-motion"],
    "intro": [
        "A spin costs one coin. The three reels turn, and stop one after the other. To stop the next reel immediately, push Stop. Three of the same symbol is a jackpot of 10 coins. Then the lights round the sign move, the sign grows and shines, and coins fall. When you have no coins, you can start again.",
        "A timer moves the reels. It ticks each 60 milliseconds, as the coin in <a href=\"/tutorials/web/coin-flip/\">Coin flip</a> does. The new part is one timer that controls many items that stop at different times. CSS draws the machine, with its lights, lever and coins, without pictures.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>slot-machine.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The three reels have the class <code>slot</code>. The code finds them with <code>document.querySelectorAll(".slot")</code>. For this reason, if you add a fourth reel to the HTML, the code uses it. The card symbols ♠ ♥ ♦ ♣ are usual text characters.</p>
            <p>The tray, the lever and the twelve empty <code>&lt;i&gt;</code> elements, which are the coins of the jackpot, are only for the CSS. <code>aria-hidden="true"</code> makes screen readers ignore them. Steps 6 and 7 make the page look like a slot machine. Until then, the page works, but it looks plain.</p>
        """),
        ("Step 2: Start a spin", """
            <p>This function starts a spin:</p>
            <pre><code class="language-javascript">{{fn:spin}}</code></pre>
            <p><code>spinTimer</code> is <code>null</code> when the reels do not move. While they turn, it is the number of the timer. For this reason, it shows if the reels turn, and the code uses it to stop the timer later.</p>
            <p>Each reel has the tick at which it stops. <code>stopAt</code> is <code>[15, 23, 31]</code>. With ticks of 60 ms, the first reel stops after 0.9 seconds. Then one more reel stops each half second.</p>
        """),
        ("Step 3: The ticks", """
            <p>This function runs for each tick:</p>
            <pre><code class="language-javascript">{{fn:tick}}</code></pre>
            <p>At each tick, each reel that is not at its stop shows a new random symbol. The last symbol that it shows is its result. When no reel turns, the code stops the timer and looks for a win.</p>
            <p>The first version made a list of the results before the spin, and then did not use it. It read the result from the text on the page after the spin. Here, the code keeps the results in <code>results</code> when they occur. This function shows a reel:</p>
            <pre><code class="language-javascript">{{fn:showReel}}</code></pre>
            <p><code>classList.toggle("red", true)</code> adds the class, and <code>toggle("red", false)</code> removes it. This is one line, not an <code>if</code> with <code>add</code> and <code>remove</code>.</p>
        """),
        ("Step 4: Stop!", """
            <p>This function stops the next reel:</p>
            <pre><code class="language-javascript">{{fn:stopNext}}</code></pre>
            <p>The Stop button does not stop the timer. It only moves the stop of the next reel to now. <code>findIndex</code> gives the index of the first reel that has its stop in the future. If there is no such reel, it gives -1. The timer does the other work as usual.</p>
            <p>In the first version, Stop stopped all the reels at the same time. When you pushed it while no reel turned, it examined the old result again.</p>
        """),
        ("Step 5: Buttons for the current state", """
            <p>This function sets the buttons:</p>
            <pre><code class="language-javascript">{{fn:showButtons}}</code></pre>
            <p>One function sets all the buttons from the state.</p>
            <p>Spin works when the reels do not turn and you have coins. Stop works only while the reels turn. New game shows only when you have no coins. The code uses this function after each change. This is simpler than code at many locations that turns each button on and off. Also, the buttons cannot be incorrect.</p>
        """),
        ("Step 6: Drawing the machine with CSS", """
            <p>All the machine is boxes, borders, shadows and gradients. The cabinet is a red gradient, which is darker at the bottom. It has a gold border and three shadows. These are:</p>
            <ul><li>A light line at the top edge.</li><li>A dark edge on the inner side of the bottom.</li><li>A soft shadow below the machine.</li></ul>
            <p>This is the CSS:</p>
            <pre><code class="language-css">{{css:.slot-machine}}</code></pre>
            <p>A reel is a drum that turns. The middle is nearest to you and has the most light. The top and the bottom curve away into the dark. A <code>linear-gradient</code> from gray to white and back to gray gives this effect:</p>
            <pre><code class="language-css">{{css:.slot}}</code></pre>
            <p>The glass in front of the reels is a <strong>pseudo-element</strong>. <code>::before</code> makes one more box in the reel window, without HTML. <code>inset: 0</code> makes it cover the window. A white gradient that fades out gives the shine:</p>
            <pre><code class="language-css">{{css:.reels::before}}</code></pre>
            <p>The lights round the sign are also not elements. A <code>radial-gradient</code> can draw one dot, which is a small circle of color and then transparent. With <code>repeat-x</code>, it repeats along the top edge, and gives a row of dots. Two rows, one on top of the other, make a row of lights that are alternately bright and dim. The bottom edge has the same lights:</p>
            <pre><code class="language-css">{{css:.marquee}}

            {{css:@keyframes chase}}</code></pre>
            <p>At the half, the animation moves each row by one dot, 14 pixels. Then each bright dot is where a dim dot was, and each dim dot is where a bright dot was. For this reason, the lights seem to move round the sign. <code>steps(1)</code> makes the lights jump, not slide, as real light bulbs do. <code>--on</code> and <code>--off</code> are <strong>custom properties</strong>, which are colors that the jackpot changes later.</p>
            <p>The gold letters are also a gradient. <code>background-clip: text</code> shows the background only at the letters. <code>color: transparent</code> makes the background visible through the letters:</p>
            <pre><code class="language-css">{{css:#machine-title}}</code></pre>
        """),
        ("Step 7: The jackpot", """
            <p>The script does only two things that the CSS can see. The code enables the Stop button while the reels turn. It gives the title the class <code>jackpot</code> after a win. All the other CSS uses these two things with <code>:has()</code>, which selects an element by its content.</p>
            <p><code>.container:has(#stop:enabled)</code> selects the container while it has an enabled Stop button, which is during the spin. For this reason, the lever moves one time, at the start of each spin:</p>
            <pre><code class="language-css">{{css:.container:has(#stop:enabled) .lever .rod}}

            {{css:@keyframes pull}}</code></pre>
            <p>An animation plays when an element receives it. For this reason, it plays each time that the selector starts to select the element. When the rod comes toward you, it looks shorter. For this reason, it becomes 14 pixels long and then grows back. The red ball on top moves with it.</p>
            <p>The win runs three animations on the title at the same time. <strong>pop</strong> makes it grow from small and tilted. The <code>cubic-bezier</code> with 1.8 in it goes too far. For this reason, the title becomes a little too large, and then goes back. The animation <strong>shine</strong> moves a white band, which is a second background, across the letters. The animation <strong>glow</strong> makes a gold shadow grow and shrink:</p>
            <pre><code class="language-css">{{css:#machine-title.jackpot}}

            {{css:@keyframes pop}}

            {{css:@keyframes shine}}

            {{css:@keyframes glow}}</code></pre>
            <p>The coins are the twelve <code>&lt;i&gt;</code> elements. They are gold circles, which the CSS hides until a jackpot. Then they fall from behind the sign, and turn while they fall. <code>rotateY</code> turns a coin round its vertical line. For this reason, it looks thin, then round, and then thin again, as a real coin that turns:</p>
            <pre><code class="language-css">{{css:.slot-machine:has(.jackpot) .coin-shower i}}

            {{css:@keyframes coin-fall}}</code></pre>
            <p>If all the coins fall from the same location at the same time, they look like one coin. For this reason, each coin has its own location, delay and speed, in custom properties that <code>nth-child</code> sets. The animation reads them with <code>var()</code>:</p>
            <pre><code class="language-css">.coin-shower i:nth-child(1)  { --x: 6%;  --delay: 0s;    --time: 1.3s; }
            .coin-shower i:nth-child(2)  { --x: 18%; --delay: 0.35s; --time: 1.5s; }
            .coin-shower i:nth-child(3)  { --x: 30%; --delay: 0.1s;  --time: 1.2s; }
            /* ... and so on, for all twelve */</code></pre>
            <p>Movement on the screen makes some persons dizzy or sick. These persons set their phone or computer to <strong>reduce motion</strong>. With <code>prefers-reduced-motion</code>, the page obeys this setting. The lights and the glow stay, but nothing jumps, turns or falls:</p>
            <pre><code class="language-css">{{css:@media (prefers-reduced-motion: reduce)}}</code></pre>
        """),
    ],
    "test": [
        "Push Spin and wait. Make sure that the reels stop from left to right, and that the coins decrease by one. Make sure that the lever moves when the reels start.",
        "Push Spin, and then push Stop three times fast. Make sure that each push stops one reel.",
        "While the reels turn, push Spin again. Make sure that nothing occurs, and that the game does not take one more coin.",
        "Spin until you have no coins. Then push New game.",
        "A jackpot occurs one time in 16 spins. To test it immediately, type <code>results = [\"♥\", \"♥\", \"♥\"]; checkWin();</code> in the console of the browser. Make sure that the sign grows and shines, and that coins fall.",
        "In the settings of your system, turn on \"reduce motion\", and do the same test. Make sure that the sign glows, but that nothing moves.",
    ],
    "try": [
        "Pay 2 coins for two of the same symbol.",
        "Add a rare 7 symbol that pays 50 coins. To make it rare, put it in <code>SYMBOLS</code> only one time, and the other symbols many times.",
        "Make each reel slower before it stops. Make the tick longer near the end.",
    ],
}
