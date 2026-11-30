"""The tutorial for money-wheel. Build it with: python3 _scripts/make-tutorial.py money-wheel"""

SPEC = {
    "slug": "money-wheel", "number": "08", "title": "Money Wheel",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "canvas", "wheel", "sort", "arc", "rotate", "fillText", "requestAnimationFrame", "easing", "modulo", "localStorage"],
    "intro": [
        "The Money Wheel is the big prize wheel in a casino. It has 54 places: 24 ones, 15 twos, 7 fives, 4 tens, 2 twenties, a Joker and a Star. Put your chip on a symbol and spin. If the wheel stops on your symbol, a 1 pays as much as you bet, a 2 twice as much, and the Joker and the Star 40 times.",
        "It is built like <a href=\"/tutorials/web/roulette/\">Roulette</a>: the wheel is drawn on a canvas, and it spins to a place that was picked before it starts. The new parts are spreading the symbols evenly round the wheel, and a pointer that flaps as the pegs go past.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>money-wheel.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The wheel is a canvas, and the symbols to bet on are made by JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The seven symbols are in a grid of seven columns, and four on a narrow phone:</p>
            <pre><code class="language-css">{{css:.spots}}</code></pre>
        """),
        ("Step 2: The symbols as data", """
            <pre><code class="language-javascript">{{js:const SYMBOL|=];}}</code></pre>
            <p>Each symbol knows what it pays, how many places it has, and its colors. The fewer places, the more it pays: there are 24 ones but only one Joker.</p>
        """),
        ("Step 3: Spreading the places round the wheel", """
            <p>If we just put the 24 ones first, then the 15 twos, and so on, all the ones would be on one side of the wheel. They should be spread out evenly. The trick: give every place a number from 0 to 1, how far round the wheel it belongs, and sort:</p>
            <pre><code class="language-javascript">{{fn:buildWheel}}</code></pre>
            <p>The ones are 1/24 of a turn apart, the twos 1/15 of a turn apart, and so on. After sorting, every symbol is spread evenly round the wheel, and the symbols are mixed. <code>start</code> moves each symbol a little, so the Joker and the Star are on opposite sides. <code>map</code> then keeps only the symbols, in that order.</p>
        """),
        ("Step 4: Drawing the wheel", """
            <p>Each place is a slice, from the middle out to the rim, in its symbol's color. The label is drawn turned, so it reads along the slice:</p>
            <pre><code class="language-javascript">// The places: a slice each, in its symbol's color, with a white line
            // between them.
            {{js:WHEEL.forEac|});}}</code></pre>
            <p><code>translate</code> moves (0, 0) to the middle of the wheel, and <code>rotate</code> turns everything after it, so drawing the text at (<code>RADIUS * LABELS</code>, 0) puts it in the middle of the slice. The pegs and the lights round the rim are placed with a small helper that turns an angle and a distance into a point:</p>
            <pre><code class="language-javascript">{{fn:pointAt}}</code></pre>
        """),
        ("Step 5: The pointer that flaps", """
            <p>On a real money wheel, a leather flap at the top hits the pegs, and that is what slows the wheel down. Here the flap is pushed aside just after a peg goes past, and falls back before the next one:</p>
            <pre><code class="language-javascript">{{fn:drawPointer}}</code></pre>
            <p><code>between</code> is where the pointer is between two pegs, from 0 to 1. The <code>%</code> gives what is left after dividing by the size of a slice. In JavaScript, <code>%</code> of a negative number is negative, so we add <code>SLICE</code> and use <code>%</code> once more, to always get a number from 0 to <code>SLICE</code>.</p>
        """),
        ("Step 6: Spinning to a chosen place", """
            <p>As in Roulette, the place is picked first, and then the wheel is turned so it stops there:</p>
            <pre><code class="language-javascript">// Pick the place first, then turn the wheel so it stops under the
            // pointer at the top (-90 degrees), somewhere inside the place, after
            // four whole turns.
            {{js:const index |target += Math.PI * 2 * 4;}}</code></pre>
            <p><code>inside</code> makes the wheel stop somewhere in the place, not always in the middle, which looks more real. Every frame, the angle moves from the start to the target along an <strong>easing</strong> curve, which starts fast and slows down to a stop:</p>
            <pre><code class="language-javascript">{{fn:easeOut}}</code></pre>
        """),
        ("Step 7: Paying out", """
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
            <p>You get your bet back, and the bet times what the symbol pays.</p>
        """),
    ],
    "test": [
        "Spin a few times. The pointer should flap while the wheel turns, and stand still when it stops.",
        "Check that the wheel always stops on the place that was picked. In the console, go through every place and check which one ends up under the pointer at the end angle. This game was checked that way, for all 54 places and three points inside each.",
        "Count the places in <code>WHEEL</code> for each symbol: 24, 15, 7, 4, 2, 1 and 1.",
        "Bet on the 1 many times. You should win a bit less than half the time: 24 of 54 places.",
        "Lose all your coins, and reload the page.",
    ],
    "try": [
        "Add a tick sound each time a peg hits the flap, with the Web Audio <code>tone</code> from <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>.",
        "Let the player put chips on several symbols at once.",
        "Make the wheel slow down by the flap: a little slower every time a peg goes past, instead of an easing curve.",
    ],
    "app": "The Money Wheel needs no keyboard, so it works well on a phone.",
}
