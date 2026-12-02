"""The tutorial for klondike. Build it with: python3 _scripts/make-tutorial.py klondike"""

SPEC = {
    "slug": "klondike", "number": "01", "title": "Klondike",
    "chapter": "09", "chapter_title": "Solitaire",
    "keywords": ["javascript", "game", "cards", "solitaire", "klondike", "patience", "drag and drop", "pointer events", "setPointerCapture", "getBoundingClientRect", "undo", "JSON", "localStorage", "em", "grid"],
    "intro": [
        "Klondike is the solitaire most people just call Solitaire. Move all 52 cards to the four foundations, one for each suit, from the ace up to the king. In the seven columns, cards go down in alternating colors: a red 9 on a black 10. Turn over cards from the stock, 1 or 3 at a time, to find the ones you need. In Sweden it is often called Harpan; real Harp is the same game with two decks.",
        "The cards are the ones from <a href=\"/tutorials/web/video-poker/\">Video Poker</a>. The new parts are drag and drop that works with a mouse and a finger, Undo, and keeping a whole game in plain lists.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>klondike.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Every place a pile can be has a <code>data-pile</code> name: <code>stock</code>, <code>waste</code>, the foundations <code>f0</code> to <code>f3</code> and the columns <code>t0</code> to <code>t6</code> (t for tableau, the French word for the columns).</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The CSS is in the complete page below. Two parts matter most. Both rows are a grid of seven places of the same width, so the piles line up. And the cards are sized in <code>em</code>, so one font size sets how big everything is. It is worked out from the width of the screen, so all seven columns fit, also on a phone:</p>
            <pre><code class="language-css">.felt {
                position: relative;
                padding: 0.8em;
                font-size: clamp(8px, calc((100vw - 64px) / 38), 18px);</code></pre>
            <p>The board is 38 em wide, cards and gaps together, so the width of the screen divided by 38 is the most one em can be.</p>
        """),
        ("Step 2: The game is a set of lists", """
            <p>Every pile is a list of cards, the bottom card first, and a card is <code>{ suit, value, rank, up }</code>. That is the whole game:</p>
            <pre><code class="language-javascript">{{fn:newGame}}</code></pre>
            <p><code>deck.splice(0, i + 1)</code> takes the first <code>i + 1</code> cards out of the deck: 1 card for the first column, 2 for the second, and so on. That is 28 cards, and the other 24 are the stock.</p>
            <p>The board on the screen is never changed by hand. After every move, <code>render()</code> throws the old cards away and draws them all again from the lists. That sounds slow, but 52 cards are nothing for a browser, and it means the screen can never show something that isn't in the lists.</p>
        """),
        ("Step 3: The rules", """
            <pre><code class="language-javascript">{{fn:canPlace}}

            {{fn:canPickUp}}</code></pre>
            <p>The name of a pile tells what kind it is: <code>name[0]</code> is its first letter, <code>f</code> or <code>t</code>. All the rules of Klondike fit in these two functions. Everything else, tapping, dragging and Finish, asks them.</p>
        """),
        ("Step 4: Moving cards", """
            <pre><code class="language-javascript">{{fn:moveCards}}</code></pre>
            <p><code>splice(index)</code> with one number takes everything from that card to the end of the list: one card, or a whole run. The three dots in <code>push(...cards)</code> put them on the other pile one by one, in the same order.</p>
            <p>The stock is a move too:</p>
            <pre><code class="language-javascript">{{fn:dealFromStock}}</code></pre>
            <p>When the stock is empty, the waste goes back. <code>reverse()</code> turns the list round, so the cards come again in the same order as the first time.</p>
        """),
        ("Step 5: Undo", """
            <p>Because the whole game is in plain lists, Undo is easy: before every move, save a copy of the lists, and Undo puts the last copy back.</p>
            <pre><code class="language-javascript">{{fn:remember}}

            {{fn:undo}}</code></pre>
            <p>Why <code>JSON.stringify</code>? <code>history.push(piles)</code> would save the same lists, not a copy, and the next move would change the "saved" game too. Turning it into text and back with <code>JSON.parse</code> makes a real copy. The same text is what we save in <code>localStorage</code>, so a game is still there tomorrow.</p>
        """),
        ("Step 6: Tap to move", """
            <p>Dragging is slow on a phone, so a tap on a card sends it where it fits best: home to a foundation if it can, then onto a column with cards, and only last into an empty column.</p>
            <pre><code class="language-javascript">{{fn:smartMove}}</code></pre>
            <p>Moving a king that already starts a column to another empty column changes nothing, so a tap on it does nothing. A card that can't go anywhere gives a small shake.</p>
        """),
        ("Step 7: Drag and drop", """
            <p>Pointer events work the same for a mouse and a finger. A press that hardly moves is a tap; when the pointer has moved more than 6 pixels, it becomes a drag:</p>
            <pre><code class="language-javascript">{{fn:startDrag}}</code></pre>
            <ul>
                <li>The dragged cards are copied into a layer of their own, which follows the pointer. The cards left behind are only hidden, so if the drop fails, <code>render()</code> shows them where they were.</li>
                <li><code>dx</code> and <code>dy</code> remember where in the card you took hold, so the card doesn't jump to put its corner under your finger.</li>
                <li><code>setPointerCapture</code> on the board, in <code>pointerdown</code>, keeps the moves coming even if the pointer leaves the board.</li>
              </ul>
            <p>Where were they dropped? Of the piles where the cards may go, we take the one whose top card they cover the most. That is much easier to hit than the exact pointer position, especially with a finger:</p>
            <pre><code class="language-javascript">{{fn:dropTarget}}</code></pre>
            <p>The overlap of two rectangles is the overlap sideways times the overlap up and down. If either is 0 or less, they don't overlap at all.</p>
        """),
        ("Step 8: A name that was taken", """
            <p>The first version of this game had a function called <code>top(pile)</code>, for the top card of a pile, and nothing worked: the board stayed empty. The browser's console said <em>cannot declare global binding 'top'</em>. Every browser already has a <code>window.top</code>, the window at the top when pages are inside each other, and a script may not replace it. Functions and variables at the top of a script become properties of <code>window</code>, so it is easy to bump into one. Other names to stay away from are <code>name</code>, <code>status</code>, <code>parent</code> and <code>self</code>. The function is now called <code>topCard</code>.</p>
        """),
        ("Step 9: Finish", """
            <p>When the stock and the waste are empty and every card is face up, the game is won: nothing is hidden any more. A Finish button sends the cards home, the lowest card first, one every 90 ms, so you can see them fly:</p>
            <pre><code class="language-javascript">{{fn:canFinish}}</code></pre>
        """),
    ],
    "test": [
        "Try every rule: a red 9 on a black 10, but not a black 9; only a king in an empty column; aces first on the foundations.",
        "Move the top card of a column. The card under it should turn over.",
        "Turn the whole stock over, and once more. The cards should come in the same order.",
        "Undo a few moves, also a deal from the stock.",
        "Drag a run of cards with a mouse, and with a finger on a phone. Drop it where it can't go: it should go back.",
        "Reload the page in the middle of a game. It should still be there.",
    ],
    "try": [
        "Add a score, as in the Windows version: 10 points for a card home, 5 for a card from the waste to a column.",
        "Let a double click send every card that can go home, home.",
        "Make Harp: two decks, eight foundations and nine columns.",
    ],
    "app": "Klondike works with a finger, so it works well on a phone.",
}
