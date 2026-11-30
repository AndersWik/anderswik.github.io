"""The tutorial for clock-solitaire. Build it with: python3 _scripts/make-tutorial.py clock-solitaire"""

SPEC = {
    "slug": "clock-solitaire", "number": "02", "title": "Clock Solitaire",
    "chapter": "08", "chapter_title": "Solitaire",
    "keywords": ["javascript", "game", "cards", "solitaire", "patience", "clock", "circle", "Math.sin", "Math.cos", "angles", "em", "calc", "simulation", "probability", "setInterval", "localStorage"],
    "intro": [
        "Clock is one of the simplest solitaires. The cards are dealt face down in 13 piles of 4: twelve round a clock, one for each hour, with the kings in the middle. Turn over a card from the middle, put it under the pile of its hour, and turn over the next card from that pile. If every card comes up before the fourth king, you win.",
        "There are no choices: the deal decides everything, and you win about one game in 13. So this is a short tutorial about two things: placing things round a circle with <code>Math.cos</code> and <code>Math.sin</code>, and finding out how likely a win is by letting the computer play thousands of games. The cards are the ones from <a href=\"/tutorials/web/klondike/\">Klondike</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>clock-solitaire.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The clock is one round box of felt, and JavaScript puts the piles on it:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>Everything on the clock is placed in <code>em</code> from its middle, so the font size of the felt sets the size of the whole clock. On a phone it gets smaller, so the clock always fits:</p>
            <pre><code class="language-css">.felt {
                position: relative;
                width: 37em;
                height: 37em;</code></pre>
        """),
        ("Step 2: Thirteen piles", """
            <pre><code class="language-javascript">{{fn:newGame}}</code></pre>
            <p>Each pile has two lists: <code>down</code>, its face-down cards, and <code>up</code>, the face-up cards put under it. Pile 0 is the aces' pile, at 1 o'clock, and pile 12 the kings' pile in the middle, so a card's pile is just its rank minus 1:</p>
            <pre><code class="language-javascript">{{fn:pileFor}}</code></pre>
        """),
        ("Step 3: Round a circle", """
            <p>To place twelve piles round a clock, we turn the hour into an angle, and the angle into a place. A whole turn is 360 degrees, so one hour is 30. <code>Math.cos(angle)</code> is how far right a point on a circle is, and <code>Math.sin(angle)</code> how far down, for a circle of radius 1. Multiplied by the radius, they give the place:</p>
            <pre><code class="language-javascript">{{fn:pilePosition}}</code></pre>
            <ul>
                <li>The angles of <code>sin</code> and <code>cos</code> start at 3 o'clock, but our hours start at 12. Taking 90 degrees away turns the clock back a quarter, so 12 is at the top.</li>
                <li>On the screen, y grows downwards, so a positive <code>sin</code> is down. That makes the angles go clockwise, just like on a clock.</li>
                <li><code>Math.PI / 180</code> turns degrees into radians, which is what <code>sin</code> and <code>cos</code> want.</li>
              </ul>
            <p>Each pile is then placed with <code>calc()</code>, half the box plus its place in em:</p>
            <pre><code class="language-javascript">{{js:box.style.le|box.style.top = "calc(50% + " + at.y + "em)";}}</code></pre>
            <p>And the CSS moves the pile back by half its own size, <code>transform: translate(-50%, -50%)</code>, so its middle, not its corner, is at the place. The face-up cards peek out from under the pile in the same direction, <code>at.x / RADIUS</code> and <code>at.y / RADIUS</code>, which is the way from the middle out to the pile.</p>
        """),
        ("Step 4: Playing", """
            <pre><code class="language-javascript">{{fn:turnOver}}

            {{fn:place}}</code></pre>
            <p>The only thing the player does is tap the right pile. A wrong one gives a hint and a shake, and nothing moves. When a pile has no face-down cards left to turn, the game is over.</p>
            <p>Why can that only happen in the middle? Look at any other pile, say 7 o'clock. We only ever turn a card from it right after putting a 7 there. There are four 7s, and the pile has four cards to turn, so it can never run out. The middle is different: its first card was turned at the very start, before any king had been put there. So by the time the fourth king arrives, the middle has already been turned four times, and it is empty. The game always ends with the fourth king, and you win if no other pile still has cards face down.</p>
        """),
        ("Step 5: Play it for me", """
            <p>Since there are no choices, the computer can play the game for you, one card every 300 ms:</p>
            <pre><code class="language-javascript">{{fn:toggleAuto}}</code></pre>
        """),
        ("Step 6: How often do you win?", """
            <p>Mathematicians have worked out that you win Clock exactly one time in 13. We can check that without any math: let the computer play 2000 games, as fast as it can, and count. In the browser's console:</p>
            <pre><code class="language-javascript">let wins = 0;
            for (let g = 0; g &lt; 2000; g++) {
                newGame();
                while (!over) {
                    place(pileFor(hand));
                }
                if (piles.every(pile =&gt; pile.down.length === 0)) {
                    wins++;
                }
            }
            console.log(wins / 2000);</code></pre>
            <p>When this game was tested, it won 148 of 2000, which is 7.4%. One in 13 is 7.7%, so that is as close as you can expect from 2000 games. This is called a <strong>simulation</strong>, or a Monte Carlo method, after the casino: when the math is hard, play it many times and count. It is also a good test of the rules: if the number had been far off, something would be wrong in the code.</p>
            <p>The game saves how many games you have played and won, so you can see for yourself how rare a win is.</p>
        """),
    ],
    "test": [
        "Tap the wrong pile. You should get a hint, and nothing should move.",
        "Play a game to the end. It should always end with the fourth king.",
        "Press \"Play it for me\" a few times, and watch the score: about one win in 13.",
        "Make the window narrow. The clock should get smaller and still fit.",
    ],
    "try": [
        "Move the card from the hand to its pile with an animation, so you can see where it goes.",
        "Add a timer, and save the fastest win.",
        "Show the face-up cards more, so you can see which cards have come up at each hour.",
    ],
    "app": "Clock Solitaire is played with taps, so it works well on a phone.",
}
