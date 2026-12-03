"""The tutorial for scratch-card. Build it with: python3 _scripts/make-tutorial.py scratch-card"""

SPEC = {
    "slug": "scratch-card", "number": "12", "title": "Scratch Card",
    "chapter": "06", "chapter_title": "Casino games",
    "keywords": ["javascript", "game", "canvas", "scratch card", "globalCompositeOperation", "destination-out", "pointer events", "setPointerCapture", "touch-action", "getImageData", "probability", "transition", "localStorage"],
    "intro": [
        "Buy a scratch card, and scratch the silver away with the mouse or your finger. Below it are nine symbols. Three of the same symbol win the prize for that symbol.",
        "The silver is a canvas on top of the symbols. The new subjects are:",
        "<ul><li>A canvas that you erase, not paint.</li><li>Pointer events that follow a mouse or a finger.</li><li>A calculation of the part of the silver that is gone.</li><li>A card that looks random, but that the code made before you started to scratch.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>scratch-card.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The symbols and the silver canvas are in the same box. The box is a square. <code>position: absolute</code> and <code>inset: 0</code> put the canvas exactly on top of the symbols:</p>
            <pre><code class="language-css">{{css:.scratch-area}}

            {{css:.scratch-area canvas}}</code></pre>
            <p><code>touch-action: none</code> is important on a phone. Without it, your finger scrolls the page when you scratch.</p>
        """),
        ("Step 2: Decide first, then make the card", """
            <p>A company prints a real scratch card before it sells it. The company sets the result of the card long before you scratch. This game does the same. Each prize has a probability:</p>
            <pre><code class="language-javascript">{{js:const PRIZES|=];}}</code></pre>
            <p>To select a prize, the code makes a random number from 0 to 1, and goes through the prizes. Each prize has its own part of the line from 0 to 1. The cherries have 0 to 0.2, the lemons the next 0.06, and so on. The other 72 percent is a card that does not win:</p>
            <pre><code class="language-javascript">{{fn:pickWinner}}</code></pre>
            <p>Then the code makes the card to show that result. The card has three of the symbol that wins. The other places have the other symbols, never more than two of each. For this reason, a card can never show two winners, or a winner that it must not have:</p>
            <pre><code class="language-javascript">{{fn:makeCard}}</code></pre>
            <p>On average, a card pays back 0.2 x 10 + 0.06 x 20 + 0.016 x 50 + 0.004 x 100 + 0.0004 x 500 = 4.60 coins. It costs 5 coins.</p>
        """),
        ("Step 3: The silver", """
            <p>The silver is a gray gradient with thin diagonal lines, and some text:</p>
            <pre><code class="language-javascript">{{fn:drawFoil}}</code></pre>
        """),
        ("Step 4: Scratch", """
            <p>Usually, a drawing on a canvas paints over the old content. With <code>globalCompositeOperation = "destination-out"</code>, all the drawings make the canvas transparent. For this reason, to scratch, the code only draws thick lines:</p>
            <pre><code class="language-javascript">{{fn:scratch}}</code></pre>
            <p>The color of the line is not important, but it must be solid. A line that is half transparent erases only half of the silver.</p>
            <p><strong>Pointer events</strong> work in the same way for the mouse, a finger and a pen. <code>setPointerCapture</code> continues to send the moves to the canvas, also if the finger moves off it:</p>
            <pre><code class="language-javascript">{{js:foil.addEven|=});}}</code></pre>
            <p>The canvas has 300 x 300 pixels, but on a phone it is smaller. <code>foilPoint</code> changes a position on the screen into canvas pixels, as in the arcade games.</p>
        """),
        ("Step 5: How much silver is gone?", """
            <p>When most of the silver is gone, the other silver goes away automatically. <code>getImageData</code> gives four numbers for each pixel of a canvas, which are red, green, blue and alpha. Alpha shows how solid the pixel is, from 0 (transparent) to 255:</p>
            <pre><code class="language-javascript">{{fn:scratchedPart}}</code></pre>
            <p>It is slow to examine all the pixels. For this reason, the code examines only each 8th pixel, and only after each 10th scratch. This is sufficient to find when more than 60 percent is gone.</p>
        """),
        ("Step 6: Buy and show the card", """
            <p>This function buys a card:</p>
            <pre><code class="language-javascript">{{fn:buy}}</code></pre>
            <p>When a card is complete, the silver fades out with a CSS <code>transition</code> on <code>opacity</code>. But a new card must have its silver immediately. A fade in shows the new symbols for a short time. For this reason, the code turns off the transition, puts back the silver, and turns on the transition again. This function shows all the card:</p>
            <pre><code class="language-javascript">{{fn:reveal}}</code></pre>
        """),
    ],
    "test": [
        "Buy a card, and scratch slowly. Make sure that the symbols show where you scratch. When most of the silver is gone, make sure that the other silver goes away automatically.",
        "Use the game on a phone. Make sure that the page does not scroll while you scratch.",
        "On a new card, push Scratch all.",
        "Test the cards. In the console, make 200,000 cards with <code>makeCard()</code>. No card must have two symbols three times, or three of a symbol that is not <code>winner</code>. The prizes must pay back approximately 92 percent. This game had no bad cards, and paid back 90.9%.",
        "Lose all your coins, and load the page again.",
    ],
    "try": [
        "Make a second type of card, with a different price and prizes.",
        "While you scratch, add a sound. Use short bursts of noise, as in the shots of <a href=\"/tutorials/web/tux-shooter/\">Tux Shooter</a>.",
        "Make some symbols a \"bonus\" that doubles the prize.",
    ],
    "app": "Scratch Card is for a finger, so it works well on a phone.",
}
