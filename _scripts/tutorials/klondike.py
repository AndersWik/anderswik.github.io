"""The tutorial for klondike. Build it with: python3 _scripts/make-tutorial.py klondike"""

SPEC = {
    "slug": "klondike", "number": "01", "title": "Klondike",
    "chapter": "09", "chapter_title": "Solitaire",
    "keywords": ["javascript", "game", "cards", "solitaire", "klondike", "patience", "drag and drop", "pointer events", "setPointerCapture", "getBoundingClientRect", "undo", "JSON", "localStorage", "em", "grid"],
    "intro": [
        "Klondike is the solitaire that most persons call only Solitaire. Move all 52 cards to the four foundations, one for each suit, from the ace up to the king. In the seven columns, cards go down in alternate colors, for example a red 9 on a black 10. Turn over cards from the stock, 1 or 3 at a time, to find the necessary cards.",
        "In Sweden, the name is frequently Harpan. Real Harp is the same game with two decks.",
        "The cards are the same as in <a href=\"/tutorials/web/video-poker/\">Video Poker</a>. The new parts are drag and drop that works with a mouse and a finger, Undo, and a full game in plain lists.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>klondike.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Each place for a pile has a <code>data-pile</code> name. The names are <code>stock</code>, <code>waste</code>, the foundations <code>f0</code> to <code>f3</code>, and the columns <code>t0</code> to <code>t6</code>. The t is for tableau, the French word for the columns. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is in the complete page below. Two parts are the most important. The two rows are a grid of seven places of the same width, so the piles are in line. The sizes of the cards are in <code>em</code>. For this reason, one font size sets the size of all the parts. The code calculates it from the width of the screen, so all seven columns fit, also on a phone:</p>
            <pre><code class="language-css">.felt {
                position: relative;
                padding: 0.8em;
                font-size: clamp(8px, calc((100vw - 64px) / 38), 18px);</code></pre>
            <p>The board is 38 em wide, with the cards and the gaps. For this reason, the width of the screen divided by 38 is the maximum size of one em.</p>
        """),
        ("Step 2: The game is a set of lists", """
            <p>Each pile is a list of cards, with the bottom card first. A card is <code>{ suit, value, rank, up }</code>. That is all the game:</p>
            <pre><code class="language-javascript">{{fn:newGame}}</code></pre>
            <p><code>deck.splice(0, i + 1)</code> removes the first <code>i + 1</code> cards from the deck. That is 1 card for the first column, 2 for the second, and so on. That is 28 cards, and the other 24 are the stock.</p>
            <p>The code never changes the board on the screen directly. After each move, <code>render()</code> removes the old cards, and draws all of them again from the lists. That seems slow, but 52 cards are easy for a browser. Also, the screen can never show something that is not in the lists.</p>
        """),
        ("Step 3: The rules", """
            <p>These functions are the rules:</p>
            <pre><code class="language-javascript">{{fn:canPlace}}

            {{fn:canPickUp}}</code></pre>
            <p>The name of a pile shows its type. <code>name[0]</code> is its first letter, <code>f</code> or <code>t</code>. All the rules of Klondike fit in these two functions. All the other code, for touches, drags and Finish, asks them.</p>
        """),
        ("Step 4: Move cards", """
            <p>This function moves cards:</p>
            <pre><code class="language-javascript">{{fn:moveCards}}</code></pre>
            <p><code>splice(index)</code> with one number removes all the cards from that card to the end of the list. This is one card, or a full run. The three dots in <code>push(...cards)</code> put them on the other pile one at a time, in the same sequence.</p>
            <p>The stock is also a move:</p>
            <pre><code class="language-javascript">{{fn:dealFromStock}}</code></pre>
            <p>When the stock is empty, the waste goes back. <code>reverse()</code> turns the list round. For this reason, the cards come again in the same sequence as the first time.</p>
        """),
        ("Step 5: Undo", """
            <p>All the game is in plain lists. For this reason, Undo is easy. Before each move, the code saves a copy of the lists, and Undo puts back the last copy:</p>
            <pre><code class="language-javascript">{{fn:remember}}

            {{fn:undo}}</code></pre>
            <p>Why <code>JSON.stringify</code>? <code>history.push(piles)</code> saves the same lists, not a copy. Then the next move also changes the "saved" game. When the code changes the lists into text, and back with <code>JSON.parse</code>, it makes a real copy. The code also saves the same text in <code>localStorage</code>, so a game is there tomorrow.</p>
        """),
        ("Step 6: Touch to move", """
            <p>A drag is slow on a phone. For this reason, a touch on a card sends it to the best place. First it goes home to a foundation if possible, then onto a column with cards, and last into an empty column:</p>
            <pre><code class="language-javascript">{{fn:smartMove}}</code></pre>
            <p>A move of a king at the start of a column to a different empty column changes nothing. For this reason, a touch on it does nothing. A card that has no place to go moves a little from side to side.</p>
        """),
        ("Step 7: Drag and drop", """
            <p>Pointer events work in the same way for a mouse and a finger. A push that moves almost nothing is a touch. When the pointer moves more than 6 pixels, it becomes a drag:</p>
            <pre><code class="language-javascript">{{fn:startDrag}}</code></pre>
            <ul>
                <li>The code copies the dragged cards into their own layer, which follows the pointer. It only hides the cards in the pile. If the drop fails, <code>render()</code> shows them at their old position.</li>
                <li><code>dx</code> and <code>dy</code> record the point on the card where you held it. For this reason, the card does not jump to put its corner below your finger.</li>
                <li><code>setPointerCapture</code> on the board, in <code>pointerdown</code>, continues to send the moves, also if the pointer goes off the board.</li>
              </ul>
            <p>Where did you drop the cards? Of the piles where the cards can go, the code takes the pile whose top card they cover the most. That is much easier to hit than the exact pointer position, especially with a finger:</p>
            <pre><code class="language-javascript">{{fn:dropTarget}}</code></pre>
            <p>The overlap of two rectangles is the overlap to the side, times the overlap up and down. If one is 0 or less, there is no overlap.</p>
        """),
        ("Step 8: A name that the browser uses", """
            <p>The first version of this game had a function with the name <code>top(pile)</code>, for the top card of a pile. Nothing worked, and the board stayed empty. The console of the browser showed the error <em>"cannot declare global binding 'top'"</em>.</p>
            <p>All browsers have a <code>window.top</code>, which is the top window when pages are in other pages. A script cannot replace it. Functions and variables at the top of a script become properties of <code>window</code>. For this reason, it is easy to use one of these names by accident.</p>
            <p>Do not use the names <code>name</code>, <code>status</code>, <code>parent</code> and <code>self</code>. Now the name of the function is <code>topCard</code>.</p>
        """),
        ("Step 9: Finish", """
            <p>When the stock and the waste are empty, and all the cards are face up, you won the game. All the cards are visible. A Finish button sends the cards home, the lowest card first, one card each 90 ms. For this reason, you can see them fly:</p>
            <pre><code class="language-javascript">{{fn:canFinish}}</code></pre>
        """),
    ],
    "test": [
        "Test each rule. You can put a red 9 on a black 10, but not a black 9. Only a king goes in an empty column. Aces go first on the foundations.",
        "Move the top card of a column. Make sure that the card below it turns over.",
        "Turn over all the stock, and do it again. Make sure that the cards come in the same sequence.",
        "Undo some moves, also a deal from the stock.",
        "Drag a run of cards with a mouse, and with a finger on a phone. Drop it where it cannot go. Make sure that it goes back.",
        "In the middle of a game, load the page again. Make sure that the game is there.",
    ],
    "try": [
        "Add a score, as in the Windows version. Give 10 points for a card home, and 5 for a card from the waste to a column.",
        "Make a double click send home all the cards that can go home.",
        "Make Harp, with two decks, eight foundations and nine columns.",
    ],
    "app": "Klondike works with a finger, so it works well on a phone.",
}
