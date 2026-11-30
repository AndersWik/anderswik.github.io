"""The tutorial for scratch-card. Build it with: python3 _scripts/make-tutorial.py scratch-card"""

SPEC = {
    "slug": "scratch-card", "number": "12", "title": "Scratch Card",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "canvas", "scratch card", "globalCompositeOperation", "destination-out", "pointer events", "setPointerCapture", "touch-action", "getImageData", "probability", "transition", "localStorage"],
    "intro": [
        "Buy a scratch card, and scratch off the silver with the mouse or your finger. Under it are nine symbols. Three of the same win the prize for that symbol.",
        "The silver is a canvas on top of the symbols. The new ideas are erasing a canvas instead of painting on it, following a mouse or a finger with pointer events, and finding out how much of the silver is gone. And a card that looks random, but was decided before you started scratching.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>scratch-card.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The symbols and the silver canvas are in the same box. The box is a square, and the canvas is put exactly on top of the symbols with <code>position: absolute</code> and <code>inset: 0</code>:</p>
            <pre><code class="language-css">{{css:.scratch-area}}

            {{css:.scratch-area canvas}}</code></pre>
            <p><code>touch-action: none</code> is important on a phone: without it, scratching with a finger would scroll the page.</p>
        """),
        ("Step 2: Decide first, then make the card", """
            <p>A real scratch card is printed before it is sold: whether it wins was decided long before you scratch. We do the same. Each prize has a chance:</p>
            <pre><code class="language-javascript">{{js:const PRIZES|=];}}</code></pre>
            <p>To pick one, roll a random number from 0 to 1, and go through the prizes. Each prize takes its own part of the line from 0 to 1: the cherries from 0 to 0.2, the lemons the next 0.06, and so on. What is left, 72 percent, is a card that doesn't win:</p>
            <pre><code class="language-javascript">{{fn:pickWinner}}</code></pre>
            <p>Then the card is made to show that: three of the winning symbol, and the other places filled with the other symbols, never more than two of each. So a card can never show two winners, or a winner it wasn't meant to have:</p>
            <pre><code class="language-javascript">{{fn:makeCard}}</code></pre>
            <p>On average a card pays back 0.2 x 10 + 0.06 x 20 + 0.016 x 50 + 0.004 x 100 + 0.0004 x 500 = 4.60 coins, and it costs 5.</p>
        """),
        ("Step 3: The silver", """
            <p>The silver is a grey gradient with fine diagonal lines, and some text:</p>
            <pre><code class="language-javascript">{{fn:drawFoil}}</code></pre>
        """),
        ("Step 4: Scratching", """
            <p>Normally, drawing on a canvas paints over what is there. With <code>globalCompositeOperation = "destination-out"</code>, everything we draw makes the canvas see-through instead. So scratching is just drawing thick lines:</p>
            <pre><code class="language-javascript">{{fn:scratch}}</code></pre>
            <p>The color of the line doesn't matter, but it must be solid: a half see-through line would only erase half the silver.</p>
            <p><strong>Pointer events</strong> work for the mouse, a finger and a pen alike. <code>setPointerCapture</code> keeps sending the moves to the canvas, even if the finger slides off it:</p>
            <pre><code class="language-javascript">{{js:foil.addEven|=});}}</code></pre>
            <p>The canvas has 300 x 300 pixels, but on a phone it is shown smaller. <code>foilPoint</code> turns a position on the screen into canvas pixels, as in the arcade games.</p>
        """),
        ("Step 5: How much is gone?", """
            <p>When most of the silver is gone, the rest comes off by itself. <code>getImageData</code> gives four numbers for every pixel of a canvas: red, green, blue and alpha. Alpha is how solid the pixel is, from 0 (see-through) to 255:</p>
            <pre><code class="language-javascript">{{fn:scratchedPart}}</code></pre>
            <p>Looking at every pixel would be slow, so we look at every 8th one, and only every 10th scratch. That is plenty to know when more than 60 percent is gone.</p>
        """),
        ("Step 6: Buying and showing the card", """
            <pre><code class="language-javascript">{{fn:buy}}</code></pre>
            <p>When a card is finished, the silver fades out with a CSS <code>transition</code> on <code>opacity</code>. But a new card must get its silver back at once: a fade in would show the new symbols for a moment. So the transition is turned off, the silver is put back, and the transition is turned on again.</p>
            <pre><code class="language-javascript">{{fn:reveal}}</code></pre>
        """),
    ],
    "test": [
        "Buy a card and scratch slowly. The symbols should show where you scratch, and the rest should come off by itself when most is gone.",
        "Try it on a phone. The page should not scroll while you scratch.",
        "Press Scratch all on a new card.",
        "Check the cards: in the console, make 200,000 cards with <code>makeCard()</code>. None should have two symbols three times, or three of a symbol that isn't <code>winner</code>, and the prizes should pay back close to 92 percent. This game had no bad cards and paid back 90.9%.",
        "Lose all your coins, and reload the page.",
    ],
    "try": [
        "Make a second kind of card, with a different price and prizes.",
        "Add a sound while scratching: short bursts of noise, as in the shots of <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>.",
        "Make some symbols a \"bonus\" that doubles the prize.",
    ],
    "app": "Scratch Card is made for a finger, so it works well on a phone.",
}
