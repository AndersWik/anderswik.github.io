"""The tutorial for echo. Build it with: python3 _scripts/make-tutorial.py echo"""

SPEC = {
    "slug": "echo", "number": "05", "title": "Echo",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "memory", "sequence", "timers", "setTimeout", "requestAnimationFrame",
                 "web audio", "pentatonic scale", "keyboard", "pointer events", "CSS custom properties", "localStorage"],
    "intro": [
        "Echo is a memory game. The bells play a short tune, and you play it again. In each round, the tune becomes one note longer and a little faster, until you miss a note. How long a tune can you remember?",
        "The game is mostly about time. <code>setTimeout</code> plays the notes one after the other. You have some seconds for each note. Old timers must not start after a game is over. The game is also about sound. Web Audio makes bells that sound real, with notes that make all tunes sound good.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>echo.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The JavaScript makes the bells in the <code>pads</code> box. Below them is a bar for the time to the end. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: Glass bells", """
            <p>Each bell is a button with the same CSS. It has its own color in a custom property, <code>--bell</code>, which the JavaScript sets. <code>color-mix</code> makes a darker shade of it for the bottom of the dome. This is the CSS and the function that makes the bells:</p>
            <pre><code class="language-css">{{css:.pad}}

{{css:.pad.lit}}</code></pre>
            <pre><code class="language-javascript">{{fn:makePads}}</code></pre>
            <p>The bells react to <code>pointerdown</code>, not <code>click</code>. A click comes only when you lift the finger. In a fast tune, that is too late.</p>
        """),
        ("Step 3: Bells that sound good", """
            <p>The six bells play C, D, E, G, A and the next C. This is a pentatonic scale, as the notes of the black keys on a piano. It has no adjacent notes that sound bad together. For this reason, all sequences of them sound as a tune. A bell is a tone that starts immediately and fades slowly. It has a quieter tone three times as high, as a real bell:</p>
            <pre><code class="language-javascript">{{fn:bell}}</code></pre>
        """),
        ("Step 4: Play the tune", """
            <p>Each round adds one random bell to the tune, and plays it. Each note has its own <code>setTimeout</code>, one note length after the other. The notes become shorter when the tune becomes longer:</p>
            <pre><code class="language-javascript">{{fn:noteTime}}

{{fn:nextRound}}</code></pre>
            <p>Each timer first examines <code>thisGame === game</code>. <code>game</code> increases when a game ends or a new game starts. For this reason, a note from an old game does nothing. Without it, if you push Start two times fast, two tunes play at the same time.</p>
        """),
        ("Step 5: Play it again", """
            <p>The code compares each push with the next note of the answer. The answer is the tune, or the tune backward in the backward game:</p>
            <pre><code class="language-javascript">{{fn:press}}</code></pre>
            <p>You have some seconds for each note. A <code>setTimeout</code> ends the game when the time is over. A loop with <code>requestAnimationFrame</code> makes the bar shorter. Near the end, the bar becomes red:</p>
            <pre><code class="language-javascript">{{fn:startTimer}}

{{fn:drawTimer}}</code></pre>
        """),
        ("Step 6: Game over", """
            <p>A wrong bell shakes, and the correct bell rings. For this reason, you see your error. <code>localStorage</code> keeps the best score, one for each type of game:</p>
            <pre><code class="language-javascript">{{fn:lose}}</code></pre>
        """),
    ],
    "test": [
        "Play some rounds. Make sure that the tune becomes one note longer each time, and a little faster.",
        "Push a wrong bell. Make sure that it shakes, and the correct bell rings.",
        "Wait, and do not play. Make sure that after some seconds the bar becomes empty and the game is over.",
        "Push Start, and then change the game in the menu fast. Make sure that no notes from the old game play.",
        "Play with the number keys 1 to 4. Then play with six bells, and the backward game.",
    ],
    "try": [
        "Add a practice mode. A wrong note plays the tune again, and does not end the game.",
        "Make two players take turns. Each player adds a note to the same tune.",
        "Use real recorded sounds, with <code>new Audio(\"bell.mp3\")</code>, not Web Audio.",
    ],
    "app": "You tap the bells to play Echo, so it works well on a phone.",
}
