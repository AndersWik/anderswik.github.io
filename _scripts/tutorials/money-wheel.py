"""The tutorial for money-wheel. Build it with: python3 _scripts/make-tutorial.py money-wheel"""

SPEC = {
    "slug": "money-wheel", "number": "08", "title": "Money Wheel",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "canvas", "wheel", "sort", "arc", "rotate", "fillText", "requestAnimationFrame", "easing", "modulo", "localStorage"],
    "intro": [
        "The Money Wheel is the large prize wheel in a casino. It has 54 places. These are 24 ones, 15 twos, 7 fives, 4 tens, 2 twenties, a Joker and a Star. Put your chip on a symbol and spin. If the wheel stops on your symbol, a 1 pays the same as your bet, and a 2 pays two times as much. The Joker and the Star pay 40 times.",
        "The game is the same as <a href=\"/tutorials/web/roulette/\">Roulette</a>. The code draws the wheel on a canvas. Before the spin, it selects a place, and the wheel stops there. The new parts are symbols at equal distances round the wheel, and a pointer that moves when the pegs go past.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>money-wheel.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The wheel is a canvas. JavaScript makes the symbols for the bets. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The seven symbols are in a grid of seven columns, or four columns on a narrow phone:</p>
            <pre><code class="language-css">{{css:.spots}}</code></pre>
        """),
        ("Step 2: The symbols as data", """
            <p>This is the list of symbols:</p>
            <pre><code class="language-javascript">{{js:const SYMBOL|=];}}</code></pre>
            <p>Each symbol has its payment, its number of places, and its colors. When a symbol has fewer places, it pays more. There are 24 ones but only one Joker.</p>
        """),
        ("Step 3: Put the places round the wheel", """
            <p>If the code puts the 24 ones first, then the 15 twos, and so on, all the ones are on one side of the wheel. They must have equal distances between them. The method is to give each place a number from 0 to 1, which is its position round the wheel. Then sort the places:</p>
            <pre><code class="language-javascript">{{fn:buildWheel}}</code></pre>
            <p>The distance between two ones is 1/24 of a turn, and between two twos 1/15 of a turn, and so on. After the sort, each symbol has equal distances round the wheel, and the symbols are in a mixed sequence. <code>start</code> moves each symbol a little, so that the Joker and the Star are on opposite sides. Then <code>map</code> keeps only the symbols, in that sequence.</p>
        """),
        ("Step 4: Drawing the wheel", """
            <p>Each place is a slice, from the middle out to the rim, in the color of its symbol. The code turns the label, so that you read it along the slice:</p>
            <pre><code class="language-javascript">// The places: a slice each, in its symbol's color, with a white line
            // between them.
            {{js:WHEEL.forEac|});}}</code></pre>
            <p><code>translate</code> moves (0, 0) to the middle of the wheel, and <code>rotate</code> turns all the drawings after it. For this reason, text at (<code>RADIUS * LABELS</code>, 0) is in the middle of the slice. A small helper puts the pegs and the lights round the rim. It changes an angle and a distance into a point:</p>
            <pre><code class="language-javascript">{{fn:pointAt}}</code></pre>
        """),
        ("Step 5: The pointer that moves", """
            <p>On a real money wheel, a leather flap at the top hits the pegs, and makes the wheel slower. Here, a peg pushes the flap to the side when it goes past. The flap falls back before the next peg:</p>
            <pre><code class="language-javascript">{{fn:drawPointer}}</code></pre>
            <p><code>between</code> is the position of the pointer between two pegs, from 0 to 1. The <code>%</code> gives the remainder of a division by the size of a slice. In JavaScript, <code>%</code> of a negative number is negative. For this reason, the code adds <code>SLICE</code> and uses <code>%</code> again. Then the number is always from 0 to <code>SLICE</code>.</p>
        """),
        ("Step 6: Spin to a selected place", """
            <p>As in Roulette, the code selects the place first. Then it turns the wheel, so that it stops there:</p>
            <pre><code class="language-javascript">// Pick the place first, then turn the wheel so it stops under the
            // pointer at the top (-90 degrees), somewhere inside the place, after
            // four whole turns.
            {{js:const index |target += Math.PI * 2 * 4;}}</code></pre>
            <p>Because of <code>inside</code>, the wheel stops at a random point in the place, not always in the middle. This looks more real. In each frame, the angle moves from the start to the target along an <strong>easing</strong> curve. The curve starts fast, and becomes slower until it stops:</p>
            <pre><code class="language-javascript">{{fn:easeOut}}</code></pre>
        """),
        ("Step 7: Pay", """
            <p>This function pays the bet:</p>
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
            <p>You receive your bet back, and the bet times the payment of the symbol.</p>
        """),
    ],
    "test": [
        "Spin some times. Make sure that the pointer moves while the wheel turns, and stops when the wheel stops.",
        "Make sure that the wheel always stops on the selected place. In the console, go through each place. Find the place below the pointer at the end angle. This game had this test, for all 54 places and three points in each place.",
        "Count the places in <code>WHEEL</code> for each symbol. The numbers must be 24, 15, 7, 4, 2, 1 and 1.",
        "Bet on the 1 many times. Make sure that you win a little less than half of the time, 24 of 54 places.",
        "Lose all your coins, and load the page again.",
    ],
    "try": [
        "Each time that a peg hits the flap, make a tick sound with the Web Audio <code>tone</code> from <a href=\"/tutorials/web/rock-blaster/\">Rock Blaster</a>.",
        "Make it possible to put chips on many symbols at the same time.",
        "Use the flap to make the wheel slower, not an easing curve. Each time that a peg goes past, the wheel becomes a little slower.",
    ],
    "app": "The Money Wheel does not use a keyboard, so it works well on a phone.",
}
