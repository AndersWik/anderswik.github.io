"""The tutorial for mahjong-solitaire. Build it with: python3 _scripts/make-tutorial.py mahjong-solitaire"""

SPEC = {
    "slug": "mahjong-solitaire", "number": "03", "title": "Mahjong Solitaire",
    "chapter": "09", "chapter_title": "Solitaire",
    "keywords": ["javascript", "game", "canvas", "mahjong", "mahjong solitaire", "tiles", "layers",
                 "solvable deal", "shuffle", "hint", "undo", "localStorage"],
    "intro": [
        "Mahjong Solitaire uses the 144 tiles of the Chinese game mahjong, piled up in layers. Take them away in matching pairs, but only free tiles: ones with nothing on top, and nothing on their left or their right. Clear the pile to win.",
        "Many deals of this game can't be won, which is no fun. This tutorial deals the tiles in a way that makes every game winnable, and uses the same trick to shuffle the tiles that are left when you get stuck.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>mahjong-solitaire.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The pile is drawn on a canvas:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: Layouts in half tiles", """
            <p>A layout is a list of rectangles of tiles, one list for each layer. Places are counted in half tiles, so an upper layer can sit half a tile over, the way real piles are built:</p>
            <pre><code class="language-javascript">{{fn:places}}</code></pre>
        """),
        ("Step 3: Free tiles", """
            <p>A tile is free if nothing on the layer above overlaps it, and it has no neighbor on at least one side. Two tiles overlap when they are less than a whole tile apart, that is less than 2 half tiles:</p>
            <pre><code class="language-javascript">{{fn:isFree}}</code></pre>
            <p>Flowers match any flower, and seasons any season, so a match compares groups, not kinds:</p>
            <pre><code class="language-javascript">{{fn:group}}</code></pre>
        """),
        ("Step 4: A deal that can be won", """
            <p>Dealing the tiles at random often makes a pile that can't be cleared. So the game deals backwards from a win. Take two places that are free in the full layout, and give them a matching pair of tiles. Then pretend they are gone, and do it again with the places that are free now. If at some point fewer than two are free, start over:</p>
            <pre><code class="language-javascript">{{fn:deal}}</code></pre>
            <p>The order the pairs were dealt in is a way to clear the pile, so every game can be won. A test replayed 60 deals in that order, on both layouts: every pair was free and matching when its turn came.</p>
            <p>That doesn't make it easy. Taking random free pairs cleared the Pyramid only 12 times in 30: the wrong pair early can block what you need later.</p>
        """),
        ("Step 5: Playing", """
            <p>A tap picks a free tile; a tap on its match takes both away. Each pair taken is saved, so Undo can put it back:</p>
            <pre><code class="language-javascript">{{fn:tap}}

{{fn:take}}</code></pre>
            <p>The hint looks at every two free tiles for a match:</p>
            <pre><code class="language-javascript">{{fn:findPair}}</code></pre>
        """),
        ("Step 6: Shuffling when stuck", """
            <p>When no free tiles match, Shuffle mixes the tiles that are left. It uses the same <code>deal</code>, on the places that are still full, with the tiles that are left, paired up by group. So the shuffled pile can still be won:</p>
            <pre><code class="language-javascript">{{fn:reshuffle}}</code></pre>
        """),
        ("Step 7: Drawing the tiles", """
            <p>Each tile is drawn with a thick side, so the layers look stacked, and higher layers are shifted up and to the left. The faces are drawn too: dots as circles, bamboo as sticks, and the Chinese characters as text. Each also gets a small letter or number in its corner, for players who don't read Chinese, or whose device has no Chinese font:</p>
            <pre><code class="language-javascript">{{fn:drawTile}}</code></pre>
            <p>Tiles are drawn from the lowest layer up, and a tap is checked from the top down, so the tile you see is the one you get.</p>
        """),
    ],
    "test": [
        "Tap a tile that isn't free: it should say so.",
        "Take a few pairs, and Undo them one by one.",
        "Press Hint: two matching free tiles should glow.",
        "Match two different flowers, and two different seasons.",
        "Play until you are stuck, and press Shuffle: the same tiles should be mixed, and there should be a pair to take.",
    ],
    "try": [
        "Make your own layout: a list of rectangles for each layer.",
        "Show which tiles are free with a brighter face, as an easy mode.",
        "Count how many pairs are free, and show it while you play.",
    ],
    "app": "Mahjong Solitaire is played by tapping the tiles, so it works well on a phone or a tablet.",
}
