"""The tutorial for marble-maze. Build it with: python3 _scripts/make-tutorial.py marble-maze"""

SPEC = {
    "slug": "marble-maze", "number": "01", "title": "Marble Maze",
    "chapter": "13", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "canvas", "deviceorientation", "tilt", "sensor", "gyroscope", "accelerometer", "maze", "maze generation", "recursive backtracker", "seeded random", "breadth-first search", "physics", "collision", "vibrate", "localStorage"],
    "open": "<a href=\"/assets/tutorials/marble-maze.html\">Open the finished game</a> (on a phone, to tilt it)",
    "intro": [
        "Tilt your phone to roll a marble through a maze to the green hole, without falling into the black ones. Every level is a bigger maze, with more holes. On a computer, the arrow keys tilt the board.",
        "It brings together three things from earlier tutorials: the phone's tilt from the <a href=\"/tutorials/web/bubble-level/\">Bubble level</a>, bouncing off walls from <a href=\"/tutorials/web/mini-golf/\">Mini Golf</a>, and the breadth-first search from <a href=\"/tutorials/web/chinese-checkers/\">Chinese Checkers</a>. The new idea is making a maze, a different one for every level, but the same every time you play that level.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>marble-maze.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is a canvas in portrait, the way a phone is held:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS gives the canvas a wooden frame and <code>touch-action: none</code>, so a finger on the board doesn't scroll the page. It is all in the complete page below.</p>
        """),
        ("Step 2: The same random maze every time", """
            <p><code>Math.random()</code> gives new numbers every time, so a maze made with it would be new every time too. To make level 5 the same maze for everyone, we need random numbers that always come out the same from the same start, the <strong>seed</strong>. A few lines of math called mulberry32 does that:</p>
            <pre><code class="language-javascript">{{fn:seeded}}</code></pre>
            <p>It mixes the bits of a number around so they look random, and changes the number each time. <code>seeded(5)</code> always gives the same list of numbers. The game uses the level number times 7919 (a prime number) as the seed.</p>
        """),
        ("Step 3: Carving the maze", """
            <p>The maze is a grid of cells, and every cell starts with all four walls. Then we walk through it:</p>
              <ol>
                <li>Start in the first cell.</li>
                <li>Pick a random neighbour we haven't been to, knock down the wall between, and go there.</li>
                <li>If every neighbour has been visited, go back one cell and try again from there.</li>
                <li>When we are back at the start with nowhere to go, every cell has been visited.</li>
              </ol>
            <p>This is called a <strong>recursive backtracker</strong>. The list <code>stack</code> remembers the way back. Because we never go into a cell twice, there is exactly one way between any two cells: a "perfect" maze.</p>
            <pre><code class="language-javascript">{{fn:makeMaze}}</code></pre>
            <ul>
                <li>From level 4, a few extra walls are knocked down, so there are loops and more than one way.</li>
                <li>A breadth-first search finds how far every cell is from the start. The goal goes in the cell furthest away, so you have to go through the whole maze.</li>
                <li>Following <code>parent</code> back from the goal gives the shortest way. The holes are only put in cells <strong>off</strong> that way, so every level can always be done.</li>
                <li>The walls are turned into straight lines, the same kind of lines that Mini Golf bounces the ball off.</li>
              </ul>
        """),
        ("Step 4: The tilt", """
            <p>The tilt comes from the <code>deviceorientation</code> event, as in the <a href="/tutorials/web/bubble-level/">Bubble level</a>: <code>gamma</code> is the tilt left to right, <code>beta</code> front to back. Behind it the phone combines its accelerometer and gyroscope, which makes it fast and steady.</p>
            <pre><code class="language-javascript">{{fn:tilt}}</code></pre>
            <ul>
                <li><strong>Flat is how you hold it.</strong> Nobody plays with the phone flat on a table. When you press Start, the angles at that moment are saved in <code>flat</code>, and the tilt is measured from there. The button "Make this flat" does it again.</li>
                <li><strong>Like real gravity.</strong> A marble on a slope speeds up by gravity times the sine of the slope. So the tilt is <code>Math.sin</code> of the angle: a gentle slope rolls it slowly, a steep one fast.</li>
                <li><strong>Not too steep.</strong> Over 30 degrees counts as 30, so you can still see the screen.</li>
                <li>The arrow keys set the tilt too, so the game can be played, and tested, on a computer.</li>
              </ul>
        """),
        ("Step 5: Rolling and bouncing", """
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>Each step, the tilt adds to the marble's speed, the speed moves the marble, and it bounces off any wall it touches. As in Mini Golf, this happens in 4 small steps, so a fast marble can't jump through a wall. A little friction slows it down, so it doesn't roll for ever.</p>
            <p>The bounce is the one from Mini Golf, with one addition: a hard knock makes the phone buzz.</p>
            <pre><code class="language-javascript">{{fn:bounceOffWall}}</code></pre>
            <p><code>navigator.vibrate(12)</code> buzzes for 12 milliseconds, just a tick. A fall into a hole is a longer pattern: <code>[30, 40, 30]</code> is buzz, pause, buzz. Phones that can't vibrate don't have <code>navigator.vibrate</code>, so we check first.</p>
        """),
        ("Step 6: Holes and the goal", """
            <p>The marble falls into a hole when its middle is over the hole. Then it shrinks for a moment, as if it falls, and starts again from the start. Reaching the green hole ends the level, and the time is compared with your best for that level, saved in <code>localStorage</code>:</p>
            <pre><code class="language-javascript">{{fn:finishLevel}}</code></pre>
        """),
        ("Step 7: A shiny marble", """
            <pre><code class="language-javascript">{{fn:drawMarble}}</code></pre>
            <p>A <strong>radial gradient</strong> goes from one circle to another: from white in a small circle at the top left, to dark grey at the edge. That one trick makes a flat circle look like a steel ball with light on it. The shadow is the same circle, dark and a little to the bottom right.</p>
        """),
    ],
    "test": [
        "Press Start holding the phone at an angle. The marble should lie still, until you tilt from there.",
        "Tilt right: the marble rolls right. Tilt the top away from you: it rolls up.",
        "Roll into a black hole. It should fall, and start again.",
        "Play level 3 twice. It should be the same maze both times.",
        "On a computer, play with the arrow keys.",
    ],
    "test_intro": """
            <p>Can every level really be done? A maze could have a corridor too narrow for the marble, or a hole in a bad place. A test let an <strong>autopilot</strong> play: it tilts the board towards the next cell on the way to the goal, and a little against the marble's speed, so it doesn't overshoot. It got through all of levels 1 to 12 without falling once.</p>
        """,
    "try": [
        "Add a second marble: both must reach a goal.",
        "Make some floor tiles icy, with less friction, or sticky, with more.",
        "Add a timer that counts down, so each level must be done in time.",
    ],
    "app": "Marble Maze is made for phones.",
}
