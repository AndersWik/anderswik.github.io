"""The tutorial for pint. Build it with: python3 _scripts/make-tutorial.py pint"""

SPEC = {
    "slug": "pint", "number": "05", "title": "Pint",
    "chapter": "14", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "phone", "deviceorientation", "tilt", "gravity", "vectors", "area",
                 "shoelace formula", "clipping", "bisection", "spring", "canvas", "Web Audio", "localStorage"],
    "intro": [
        "Your phone is a glass of beer. Tip it like a glass, and the beer stays level with the world and pours out over the rim, just like real beer. Tip it towards your face to drink it. The clock runs from the first sip until the glass is empty.",
        "It uses the tilt from the <a href=\"/tutorials/web/bubble-level/\">Bubble level</a> and <a href=\"/tutorials/web/marble-maze/\">Marble Maze</a>, but the new part is the beer itself. The glass is a shape with four corners, and the beer is the part of it below a straight line. How high is that line, for a given amount of beer, when the glass is tipped? And how much beer fits before it goes over the rim? A little geometry answers both.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>pint.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The glass is drawn on a canvas, tall like a phone:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p><code>touch-action: none</code> lets a finger move over the glass without scrolling the page:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: The glass as a shape", """
            <p>The glass is seen from the side: wide at the rim, narrower at the bottom. It is just four corners:</p>
            <pre><code class="language-javascript">{{js:const GLASS = |}}</code></pre>
            <p>The area of a shape with straight sides can be worked out from its corners with the <strong>shoelace formula</strong>: go round the corners, and add up <code>x1 × y2 - x2 × y1</code> for each corner and the next. Half of that is the area:</p>
            <pre><code class="language-javascript">{{fn:area}}</code></pre>
            <p>Amounts of beer are areas in square pixels. A fresh pint is 86 percent of the glass, and the rest is foam.</p>
        """),
        ("Step 3: The beer is the glass, cut by a line", """
            <p>The surface of the beer is always at right angles to gravity. If <code>g</code> is an arrow pointing down, <code>dot(p, g)</code> says how far down point <code>p</code> is. The beer is every part of the glass that is further down than the surface. To get that part, we cut the glass along the line, corner by corner:</p>
            <pre><code class="language-javascript">{{fn:below}}</code></pre>
            <p>Corners below the line are kept. Where a side crosses the line, a new corner is made where it crosses. This is the <strong>Sutherland-Hodgman</strong> way of cutting a shape, used in 3D games to cut away what is off the screen.</p>
        """),
        ("Step 4: Finding the surface", """
            <p>For an amount of beer and a tilt, where is the surface? We can't work it out directly, but we can guess and check. A higher line leaves more beer below it. So start with the whole range, try the middle, and keep the half the answer is in. After 30 halvings, the guess is exact to far less than a pixel:</p>
            <pre><code class="language-javascript">{{fn:gravity}}

{{fn:surfaceLevel}}</code></pre>
            <p>This is called <strong>bisection</strong>, the same trick as guessing a number between 1 and 100 in 7 guesses.</p>
        """),
        ("Step 5: Pouring over the rim", """
            <p>Tipped, the glass holds less: everything below the lower corner of the rim stays in, and the rest pours out:</p>
            <pre><code class="language-javascript">{{fn:capacity}}</code></pre>
            <p>Every step, any beer above what the glass can hold flows out. The further over the rim, the faster it flows, so tipping the glass more drinks faster:</p>
            <pre><code class="language-javascript">{{js:// Beer above the rim pours out|amount = Math.max}}</code></pre>
            <p>A fresh pint starts to pour at about 24 degrees, and a glass on its side, at 90 degrees, holds nothing.</p>
        """),
        ("Step 6: Which way is down?", """
            <p>The phone gives two angles: <code>beta</code>, tipped forward and back, and <code>gamma</code>, left and right. From them comes the direction of "up", seen from the phone:</p>
            <pre><code class="language-javascript">{{fn:upFromSensor}}</code></pre>
            <p>Most people hold a phone leaned back a little, so the lean at Start counts as upright: every reading is turned forward by that much. Then the tip is the angle between the phone's long side and up, in any direction, and the angle we see on the screen is the part of gravity that lies in the screen:</p>
            <pre><code class="language-javascript">{{fn:readTilt}}</code></pre>
            <p>The beer pours out by the tip, but is drawn at the angle on the screen. Tipped to the side, they are the same, and the beer pours over the corner of the rim. Tipped towards your face, the angle on the screen stays 0: the beer just gets lower, as it goes into your mouth.</p>
        """),
        ("Step 7: Sloshing, foam and bubbles", """
            <p>Real beer doesn't follow the glass at once: it sloshes. The angle the surface is drawn at follows the real one on a spring, as the coffee does in <a href="/tutorials/web/steady-hand/">Steady Hand</a>:</p>
            <pre><code class="language-javascript">{{js:// The surface follows the tilt on a spring|shown += }}</code></pre>
            <p>The foam is a band on top of the beer: the glass cut twice, below a line a little higher than the surface, and above the surface. Bubbles rise against gravity, and are gone when they reach the surface:</p>
            <pre><code class="language-javascript">{{fn:moveBubbles}}</code></pre>
        """),
        ("Step 8: Glug, fizz and burp", """
            <p>All the sounds are made with Web Audio. A glug is a short burst of noise through a narrow filter, a fizz is noise with only the high sounds left, and the burp at the end is a low buzz that wobbles in pitch:</p>
            <pre><code class="language-javascript">{{fn:noiseBurst}}

{{fn:burp}}</code></pre>
            <p>The wobble is a second, slow oscillator connected to the buzz's frequency: it pushes the pitch up and down 22 times a second.</p>
        """),
    ],
    "test": [
        "Check the areas: <code>area(GLASS)</code> should match a trapezoid's area by hand: (280 + 220) / 2 × 480 = 120,000. And <code>capacity(0)</code> should be all of it.",
        "Try the tilt without a phone: in the console, call <code>onOrientation({ beta: 60, gamma: 0 })</code>, then <code>pourDone()</code>, and feed it other poses. Leaning back 50 degrees more should give a tip of 50 degrees and an angle of 0; turning the phone like a steering wheel should give the same tip and angle. This game was checked with five poses, worked out from the geometry.",
        "Drink on a phone: tip it back slowly, then faster. Tipping steadily back empties the pint in 2 to 3 seconds.",
        "Tip the phone to the side: the beer should pour over the low corner of the rim.",
        "On a computer, move the mouse over the glass.",
        "Empty a glass, and check the best time after a reload.",
    ],
    "try": [
        "Make other drinks: a tall thin glass of lemonade, or a wide one of wine. Only <code>GLASS</code> and the colors change.",
        "Make the foam pour out first, before the beer, as it does from a real glass.",
        "Add a two-player race: two phones, and the first empty glass wins.",
    ],
    "app": "Pint is made for a phone: install it, and it works without the browser around it.",
}
