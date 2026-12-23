"""The tutorial for pint. Build it with: python3 _scripts/make-tutorial.py pint"""

SPEC = {
    "slug": "pint", "number": "05", "title": "Pint",
    "chapter": "14", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "phone", "deviceorientation", "tilt", "gravity", "vectors", "area",
                 "shoelace formula", "clipping", "bisection", "spring", "canvas", "Web Audio", "localStorage"],
    "intro": [
        "Your phone is a glass of beer. Tip it as a glass. The beer stays level with the world, and pours out over the rim, as real beer. To drink it, tip it toward your face. The clock runs from the first sip until the glass is empty.",
        "It uses the tilt from the <a href=\"/tutorials/web/bubble-level/\">Bubble level</a> and <a href=\"/tutorials/web/marble-maze/\">Marble Maze</a>. The new part is the beer itself. The glass is a shape with four corners, and the beer is the part of it below a straight line.",
        "When the glass tips, what is the height of that line for an amount of beer? How much beer fits before it goes over the rim? A little geometry answers the two questions.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>pint.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The glass is on a canvas, tall as a phone. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>With <code>touch-action: none</code>, a finger can move over the glass, and the page does not scroll:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: The glass as a shape", """
            <p>You see the glass from the side. It is wide at the rim, and narrower at the bottom. It is only four corners:</p>
            <pre><code class="language-javascript">{{js:const GLASS = |}}</code></pre>
            <p>The <strong>shoelace formula</strong> calculates the area of a shape with straight sides from its corners. Go round the corners, and add <code>x1 × y2 - x2 × y1</code> for each corner and the next corner. Half of that sum is the area:</p>
            <pre><code class="language-javascript">{{fn:area}}</code></pre>
            <p>Amounts of beer are areas in square pixels. A new pint is 86 percent of the glass, and the other part is foam.</p>
        """),
        ("Step 3: The beer is the glass, cut by a line", """
            <p>The surface of the beer is always at a right angle to gravity. If <code>g</code> is an arrow that points down, <code>dot(p, g)</code> gives the distance down to point <code>p</code>. The beer is all the parts of the glass that are further down than the surface. To find that part, the code cuts the glass along the line, one corner at a time:</p>
            <pre><code class="language-javascript">{{fn:below}}</code></pre>
            <p>The code keeps the corners below the line. Where a side crosses the line, it makes a new corner at that point. This is the <strong>Sutherland-Hodgman</strong> method to cut a shape. 3D games use it to cut away the parts that are off the screen.</p>
        """),
        ("Step 4: Find the surface", """
            <p>For an amount of beer and a tilt, where is the surface? The code cannot calculate it directly, but it can guess and examine the guess. A higher line has more beer below it. For this reason, start with the full range, and test the middle. Keep the half with the answer. After 30 divisions, the error of the guess is much less than a pixel:</p>
            <pre><code class="language-javascript">{{fn:gravity}}

{{fn:surfaceLevel}}</code></pre>
            <p>The name of this method is <strong>bisection</strong>. It is the same method that finds a number between 1 and 100 in 7 guesses.</p>
        """),
        ("Step 5: Pour over the rim", """
            <p>When it tips, the glass holds less. All the beer below the lower corner of the rim stays in, and the other beer pours out:</p>
            <pre><code class="language-javascript">{{fn:capacity}}</code></pre>
            <p>In each step, the beer above the capacity of the glass flows out. When more beer is over the rim, it flows faster. For this reason, when you tip the glass more, you drink faster:</p>
            <pre><code class="language-javascript">{{js:// Beer above the rim pours out|amount = Math.max}}</code></pre>
            <p>A new pint starts to pour at approximately 24 degrees. A glass on its side, at 90 degrees, holds nothing.</p>
        """),
        ("Step 6: The direction of down", """
            <p>The phone gives two angles. <code>beta</code> is the tip forward and back, and <code>gamma</code> left and right. From them comes the direction of "up", as seen from the phone:</p>
            <pre><code class="language-javascript">{{fn:upFromSensor}}</code></pre>
            <p>Most people hold a phone a little back. For this reason, the angle at Start counts as upright. The code turns each value forward by that angle. Then the tip is the angle between the long side of the phone and up, in all directions. The angle on the screen is the part of gravity that is in the plane of the screen:</p>
            <pre><code class="language-javascript">{{fn:readTilt}}</code></pre>
            <p>The beer pours out by the tip, but the code draws it at the angle on the screen. When you tip the phone to the side, they are the same, and the beer pours over the corner of the rim. When you tip it toward your face, the angle on the screen stays 0. The beer only becomes lower, as it goes into your mouth.</p>
        """),
        ("Step 7: Slosh, foam and bubbles", """
            <p>Real beer does not follow the glass immediately. It sloshes. The angle of the surface on the screen follows the real angle on a spring, as the coffee in <a href="/tutorials/web/steady-hand/">Steady Hand</a>:</p>
            <pre><code class="language-javascript">{{js:// The surface follows the tilt on a spring|shown += }}</code></pre>
            <p>The foam is a band on top of the beer. It is the glass, cut two times. The first cut keeps the part below a line a little higher than the surface. The second cut keeps the part above the surface. Bubbles go up against gravity, and go away at the surface:</p>
            <pre><code class="language-javascript">{{fn:moveBubbles}}</code></pre>
        """),
        ("Step 8: Glug, fizz and burp", """
            <p>Web Audio makes all the sounds. A glug is a short burst of noise through a narrow filter. A fizz is noise with only the high sounds. The burp at the end is a low buzz that wobbles in pitch:</p>
            <pre><code class="language-javascript">{{fn:noiseBurst}}

{{fn:burp}}</code></pre>
            <p>The wobble is a second, slow oscillator, connected to the frequency of the buzz. It pushes the pitch up and down 22 times each second.</p>
        """),
    ],
    "test": [
        "Examine the areas. <code>area(GLASS)</code> must be the area of a trapezoid, (280 + 220) / 2 × 480 = 120,000. <code>capacity(0)</code> must be all of it.",
        "Test the tilt without a phone. In the console, run <code>onOrientation({ beta: 60, gamma: 0 })</code>, then <code>pourDone()</code>. Then give it other poses.",
        "Lean back 50 degrees more. Make sure that the tip is 50 degrees and the angle is 0. Turn the phone as a steering wheel. Make sure that the tip and the angle are the same. The test for this game used five poses, calculated from the geometry.",
        "Drink on a phone. Tip it back slowly, and then faster. A steady tip back empties the pint in 2 to 3 seconds.",
        "Tip the phone to the side. Make sure that the beer pours over the low corner of the rim.",
        "On a computer, move the mouse over the glass.",
        "Empty a glass, and reload the page. Make sure that the best time is there.",
    ],
    "try": [
        "Make other drinks, for example a tall thin glass of lemonade, or a wide glass of wine. Change only <code>GLASS</code> and the colors.",
        "Make the foam pour out first, before the beer, as from a real glass.",
        "Add a two-player race on two phones. The first empty glass wins.",
    ],
    "app": "Pint is for a phone. Install it, and it works without the browser around it.",
}
