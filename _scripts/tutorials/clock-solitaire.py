"""The tutorial for clock-solitaire. Build it with: python3 _scripts/make-tutorial.py clock-solitaire"""

SPEC = {
    "slug": "clock-solitaire", "number": "02", "title": "Clock Solitaire",
    "chapter": "09", "chapter_title": "Solitaire",
    "keywords": ["javascript", "game", "cards", "solitaire", "patience", "clock", "circle", "Math.sin", "Math.cos", "angles", "em", "calc", "simulation", "probability", "setInterval", "localStorage"],
    "intro": [
        "Clock is one of the simplest solitaires. The deal puts the cards face down in 13 piles of 4. Twelve piles are round a clock, one for each hour, and the kings are in the middle. Turn over a card from the middle. Put it below the pile of its hour, and turn over the next card from that pile. If all the cards come up before the fourth king, you win.",
        "There are no decisions. The deal decides all the game, and you win approximately one game in 13. For this reason, this is a short tutorial about two subjects:",
        "<ul><li>Positions round a circle with <code>Math.cos</code> and <code>Math.sin</code>.</li><li>The probability of a win, from thousands of games that the computer plays.</li></ul>",
        "The cards are the same as in <a href=\"/tutorials/web/klondike/\">Klondike</a>.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>clock-solitaire.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The clock is one round box of felt, and JavaScript puts the piles on it. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The positions of all the parts of the clock are in <code>em</code> from its middle. For this reason, the font size of the felt sets the size of all the clock. On a phone, it becomes smaller, so that the clock always fits:</p>
            <pre><code class="language-css">.felt {
                position: relative;
                width: 37em;
                height: 37em;</code></pre>
        """),
        ("Step 2: Thirteen piles", """
            <p>This function starts a new game:</p>
            <pre><code class="language-javascript">{{fn:newGame}}</code></pre>
            <p>Each pile has two lists. <code>down</code> is its face-down cards, and <code>up</code> is the face-up cards below it. Pile 0 is the pile of the aces, at 1 o'clock. Pile 12 is the pile of the kings, in the middle. For this reason, the pile of a card is only its rank minus 1:</p>
            <pre><code class="language-javascript">{{fn:pileFor}}</code></pre>
        """),
        ("Step 3: Round a circle", """
            <p>To put twelve piles round a clock, the code changes the hour into an angle, and the angle into a position. A full turn is 360 degrees, so one hour is 30 degrees. For a circle of radius 1, <code>Math.cos(angle)</code> is the distance to the right of a point on a circle. <code>Math.sin(angle)</code> is the distance down. Multiply them by the radius, and the result is the position:</p>
            <pre><code class="language-javascript">{{fn:pilePosition}}</code></pre>
            <ul>
                <li>The angles of <code>sin</code> and <code>cos</code> start at 3 o'clock, but the hours of the clock start at 12. Subtract 90 degrees to turn the clock back a quarter. Then 12 is at the top.</li>
                <li>On the screen, y increases downward, so a positive <code>sin</code> is down. For this reason, the angles go clockwise, as on a clock.</li>
                <li><code>Math.PI / 180</code> changes degrees into radians, which <code>sin</code> and <code>cos</code> use.</li>
              </ul>
            <p>Then <code>calc()</code> puts each pile at half of the box plus its position in em:</p>
            <pre><code class="language-javascript">{{js:box.style.le|box.style.top = "calc(50% + " + at.y + "em)";}}</code></pre>
            <p>The CSS moves the pile back by half of its size, <code>transform: translate(-50%, -50%)</code>. For this reason, its middle, not its corner, is at the position. The face-up cards show a little from below the pile in the same direction, <code>at.x / RADIUS</code> and <code>at.y / RADIUS</code>. That is the direction from the middle out to the pile.</p>
        """),
        ("Step 4: Play", """
            <p>This function is for a touch on a pile:</p>
            <pre><code class="language-javascript">{{fn:turnOver}}

            {{fn:place}}</code></pre>
            <p>The player only touches the correct pile. An incorrect pile gives a hint and moves from side to side, and nothing moves. When a pile has no more face-down cards to turn, the game ends.</p>
            <p>Why can that occur only in the middle? Look at any other pile, for example 7 o'clock. The code turns a card from it only immediately after it puts a 7 there. There are four 7s, and the pile has four cards to turn. For this reason, it can never become empty.</p>
            <p>The middle is different. The code turned its first card at the start, before a king was there. For this reason, when the fourth king comes, the code turned the middle four times, and it is empty. The game always ends with the fourth king. You win if no other pile has cards face down.</p>
        """),
        ("Step 5: Play it for me", """
            <p>There are no decisions. For this reason, the computer can play the game for you, one card each 300 ms:</p>
            <pre><code class="language-javascript">{{fn:toggleAuto}}</code></pre>
        """),
        ("Step 6: How often do you win?", """
            <p>Mathematicians calculated that you win Clock exactly one time in 13. You can examine that without mathematics. Make the computer play 2000 games, as fast as it can, and count. Type this in the console of the browser:</p>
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
            <p>In the test of this game, it won 148 of 2000, which is 7.4%. One in 13 is 7.7%. That difference is usual for 2000 games. The name of this method is <strong>simulation</strong>, or a Monte Carlo method, from the casino. When the mathematics is difficult, play many times and count.</p>
            <p>It is also a good test of the rules. If the number is very different, there is an error in the code.</p>
            <p>The game saves the number of games that you played and won. For this reason, you can see that a win is rare.</p>
        """),
    ],
    "test": [
        "Touch an incorrect pile. Make sure that you receive a hint, and that nothing moves.",
        "Play a game to the end. Make sure that it always ends with the fourth king.",
        "Push \"Play it for me\" some times, and look at the score. It must be approximately one win in 13.",
        "Make the window narrow. Make sure that the clock becomes smaller and fits.",
    ],
    "try": [
        "Move the card from the hand to its pile with an animation. Then you can see where it goes.",
        "Add a timer, and save the fastest win.",
        "Show more of the face-up cards. Then you can see the cards that came up at each hour.",
    ],
    "app": "In Clock Solitaire, you touch the piles to play, so the game works well on a phone.",
}
