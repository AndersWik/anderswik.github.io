"""The tutorial for marble-maze. Build it with: python3 _scripts/make-tutorial.py marble-maze"""

SPEC = {
    "slug": "marble-maze", "number": "01", "title": "Marble Maze",
    "chapter": "14", "chapter_title": "Mobile games",
    "keywords": ["javascript", "game", "canvas", "deviceorientation", "tilt", "sensor", "gyroscope", "accelerometer", "maze", "maze generation", "recursive backtracker", "seeded random", "breadth-first search", "physics", "collision", "vibrate", "localStorage"],
    "open": "<a href=\"/assets/tutorials/marble-maze.html\">Open the complete game</a> (on a phone, to tilt it)",
    "intro": [
        "Tilt your phone to roll a marble through a maze to the green hole. It must not fall into the black holes. Each level is a larger maze, with more holes. On a computer, the arrow keys tilt the board.",
        "It puts together three parts from earlier tutorials:",
        "<ul><li>The tilt of the phone from the <a href=\"/tutorials/web/bubble-level/\">Bubble level</a>.</li><li>The bounce off walls from <a href=\"/tutorials/web/mini-golf/\">Mini Golf</a>.</li><li>The breadth-first search from <a href=\"/tutorials/web/chinese-checkers/\">Chinese Checkers</a>.</li></ul>",
        "The new idea is to make a maze. Each level has a different maze, but each time you play a level, its maze is the same.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>marble-maze.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is a canvas in portrait, as you hold a phone. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS gives the canvas a wooden frame and <code>touch-action: none</code>. For this reason, a finger on the board does not scroll the page. All the CSS is in the complete page below.</p>
        """),
        ("Step 2: The same random maze each time", """
            <p><code>Math.random()</code> gives new numbers each time. For this reason, a maze from it is also new each time. Level 5 must be the same maze for all players. For this, the code must have random numbers that are always the same from the same start, the <strong>seed</strong>. Some lines of mathematics with the name mulberry32 do that:</p>
            <pre><code class="language-javascript">{{fn:seeded}}</code></pre>
            <p>It mixes the bits of a number, so that they look random, and changes the number each time. <code>seeded(5)</code> always gives the same list of numbers. The game uses the level number times 7919 (a prime number) as the seed.</p>
        """),
        ("Step 3: Cut the maze", """
            <p>The maze is a grid of cells, and each cell starts with all four walls. Then the code goes through it:</p>
              <ol>
                <li>Start in the first cell.</li>
                <li>Select a random neighbor that you did not visit. Remove the wall between the two cells, and go there.</li>
                <li>If you visited all the neighbors, go back one cell and do this again from there.</li>
                <li>When you are back at the start and cannot go to a new cell, you visited all the cells.</li>
              </ol>
            <p>The name of this method is <strong>recursive backtracker</strong>. The list <code>stack</code> keeps the path back. The code never goes into a cell two times. For this reason, there is exactly one path between two cells. This is a "perfect" maze:</p>
            <pre><code class="language-javascript">{{fn:makeMaze}}</code></pre>
            <ul>
                <li>From level 4, the code removes some extra walls. For this reason, there are loops, and more than one path.</li>
                <li>A breadth-first search finds the distance of each cell from the start. The goal goes in the cell furthest away. For this reason, you must go through all the maze.</li>
                <li>When you follow <code>parent</code> back from the goal, you find the shortest path. The code puts the holes only in cells <strong>off</strong> that path. For this reason, you can always complete each level.</li>
                <li>The code changes the walls into straight lines. The ball in Mini Golf bounces off the same type of lines.</li>
              </ul>
        """),
        ("Step 4: The tilt", """
            <p>The tilt comes from the <code>deviceorientation</code> event, as in the <a href="/tutorials/web/bubble-level/">Bubble level</a>. <code>gamma</code> is the tilt left to right, and <code>beta</code> front to back. The phone combines its accelerometer and gyroscope for these values. For this reason, they are fast and steady.</p>
            <pre><code class="language-javascript">{{fn:tilt}}</code></pre>
            <ul>
                <li><strong>Flat is the angle at which you hold it.</strong> Nobody plays with the phone flat on a table. When you push Start, the code keeps the angles at that time in <code>flat</code>. It measures the tilt from there. The button "Make this flat" does it again.</li>
                <li><strong>As real gravity.</strong> On a slope, the speed of a marble increases by gravity times the sine of the slope. For this reason, the tilt is <code>Math.sin</code> of the angle. A gentle slope rolls the marble slowly, and a steep slope fast.</li>
                <li><strong>Not too steep.</strong> More than 30 degrees counts as 30. For this reason, you can continue to see the screen.</li>
                <li>The arrow keys also set the tilt. For this reason, you can play and test the game on a computer.</li>
              </ul>
        """),
        ("Step 5: The roll and the bounce", """
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>In each step, the tilt adds to the speed of the marble, and the speed moves the marble. The marble bounces off each wall that it touches. As in Mini Golf, this occurs in 4 small steps. For this reason, a fast marble cannot jump through a wall. A little friction slows it down, so it does not roll for all time.</p>
            <p>The bounce is the bounce from Mini Golf, with one addition. A hard hit makes the phone buzz:</p>
            <pre><code class="language-javascript">{{fn:bounceOffWall}}</code></pre>
            <p><code>navigator.vibrate(12)</code> buzzes for 12 milliseconds, only a tick. A fall into a hole is a longer pattern. <code>[30, 40, 30]</code> is buzz, pause, buzz. Phones that cannot vibrate do not have <code>navigator.vibrate</code>. For this reason, the code examines it first.</p>
        """),
        ("Step 6: Holes and the goal", """
            <p>The marble falls into a hole when its middle is over the hole. Then it becomes smaller for a short time, as if it falls, and starts again from the start. The green hole ends the level. The code compares the time with your best time for that level, in <code>localStorage</code>:</p>
            <pre><code class="language-javascript">{{fn:finishLevel}}</code></pre>
        """),
        ("Step 7: A shiny marble", """
            <pre><code class="language-javascript">{{fn:drawMarble}}</code></pre>
            <p>A <strong>radial gradient</strong> goes from one circle to a different circle. Here, it goes from white in a small circle at the top left, to dark gray at the edge. That one method makes a flat circle look as a steel ball with light on it. The shadow is the same circle, dark and a little to the bottom right.</p>
        """),
    ],
    "test": [
        "Hold the phone at an angle, and push Start. Make sure that the marble stays still, until you tilt from there.",
        "Tilt right. Make sure that the marble rolls right. Tilt the top away from you. Make sure that it rolls up.",
        "Roll into a black hole. Make sure that the marble falls, and starts again.",
        "Play level 3 two times. Make sure that the maze is the same the two times.",
        "On a computer, play with the arrow keys.",
    ],
    "test_intro": """
            <p>Can you complete each level? A maze can have a corridor too narrow for the marble, or a hole in a bad position. In a test, an <strong>autopilot</strong> played. It tilts the board toward the next cell on the path to the goal. It also tilts a little against the speed of the marble, so it does not go too far. It completed all the levels 1 to 12, and did not fall one time.</p>
        """,
    "try": [
        "Add a second marble. The two marbles must go to a goal.",
        "Make some floor tiles icy, with less friction, or sticky, with more friction.",
        "Add a timer that counts down. You must complete each level in the time.",
    ],
    "app": "Marble Maze is for phones.",
}
