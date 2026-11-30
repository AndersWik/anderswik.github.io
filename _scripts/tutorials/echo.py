"""The tutorial for echo. Build it with: python3 _scripts/make-tutorial.py echo"""

SPEC = {
    "slug": "echo", "number": "05", "title": "Echo",
    "chapter": "11", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "memory", "sequence", "timers", "setTimeout", "requestAnimationFrame",
                 "web audio", "pentatonic scale", "keyboard", "pointer events", "CSS custom properties", "localStorage"],
    "intro": [
        "Echo is a memory game: the bells play a short tune, and you play it back. Every round the tune gets one note longer, and a little faster, until you miss a note. How long a tune can you remember?",
        "The game is mostly about time: playing the notes one after another with <code>setTimeout</code>, giving you a few seconds for each note, and making sure old timers can't fire after a game is over. And it's about sound: real-sounding bells from Web Audio, tuned so that any tune sounds good.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>echo.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The bells are made by the JavaScript, in the <code>pads</code> box. Under them is a bar for the time left:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: Glass bells", """
            <p>Each bell is a button with the same CSS, and its own color in a custom property, <code>--bell</code>, set by the JavaScript. <code>color-mix</code> makes a darker shade of it for the bottom of the dome:</p>
            <pre><code class="language-css">{{css:.pad}}

{{css:.pad.lit}}</code></pre>
            <pre><code class="language-javascript">{{fn:makePads}}</code></pre>
            <p>The bells react to <code>pointerdown</code>, not <code>click</code>: a click only comes when the finger is lifted, and in a fast tune that feels late.</p>
        """),
        ("Step 3: Bells that sound good", """
            <p>The six bells play C, D, E, G, A and the next C: a pentatonic scale, the notes of the black keys on a piano. It has no notes next to each other that clash, so any order of them sounds like a tune. A bell is a tone that starts at once and rings out slowly, with a quieter tone three times as high, like a real bell:</p>
            <pre><code class="language-javascript">{{fn:bell}}</code></pre>
        """),
        ("Step 4: Playing the tune", """
            <p>Every round adds one random bell to the tune, and plays it: each note gets its own <code>setTimeout</code>, one note's length after the other. The notes get shorter as the tune grows:</p>
            <pre><code class="language-javascript">{{fn:noteTime}}

{{fn:nextRound}}</code></pre>
            <p>Every timer first checks <code>thisGame === game</code>. <code>game</code> goes up when a game ends or a new one starts, so a note still waiting from an old game does nothing. Without it, pressing Start twice quickly would play two tunes over each other.</p>
        """),
        ("Step 5: Playing it back", """
            <p>Each press is checked against the next note of the answer, which is the tune, or the tune backwards in the backwards game:</p>
            <pre><code class="language-javascript">{{fn:press}}</code></pre>
            <p>You get a few seconds for each note. A <code>setTimeout</code> ends the game when the time is up, and a loop with <code>requestAnimationFrame</code> shrinks the bar, which turns red near the end:</p>
            <pre><code class="language-javascript">{{fn:startTimer}}

{{fn:drawTimer}}</code></pre>
        """),
        ("Step 6: Game over", """
            <p>A wrong bell shakes, and the right one rings, so you see what you missed. The best score is saved in <code>localStorage</code>, one for each kind of game:</p>
            <pre><code class="language-javascript">{{fn:lose}}</code></pre>
        """),
    ],
    "test": [
        "Play a few rounds: the tune should get one note longer each time, and a little faster.",
        "Press a wrong bell: it should shake, and the right one ring.",
        "Wait without playing: after a few seconds, the bar runs out and the game is over.",
        "Press Start, then quickly change the game in the menu: no notes should be played from the old game.",
        "Play with the number keys 1 to 4, then try six bells and the backwards game.",
    ],
    "try": [
        "Add a practice mode, where a wrong note plays the tune again instead of ending the game.",
        "Let two players take turns, each adding a note to the same tune.",
        "Use real recorded sounds, with <code>new Audio(\"bell.mp3\")</code>, instead of Web Audio.",
    ],
    "app": "Echo is played by tapping the bells, so it works well on a phone.",
}
