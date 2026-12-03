"""The tutorial for mahjong-solitaire. Build it with: python3 _scripts/make-tutorial.py mahjong-solitaire"""

SPEC = {
    "slug": "mahjong-solitaire", "number": "03", "title": "Mahjong Solitaire",
    "chapter": "09", "chapter_title": "Solitaire",
    "keywords": ["javascript", "game", "canvas", "mahjong", "mahjong solitaire", "tiles", "layers",
                 "solvable deal", "shuffle", "hint", "undo", "localStorage"],
    "intro": [
        "Mahjong Solitaire uses the 144 tiles of the Chinese game mahjong, in layers. Remove them in pairs of the same tile, but only free tiles. A free tile has nothing on top, and nothing on its left or on its right. Remove all the tiles to win.",
        "Usually, you cannot win many deals of this game, which is not fun. This tutorial deals the tiles in a way that makes a win possible in each game. It uses the same method to shuffle the tiles on the board when you cannot continue.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>mahjong-solitaire.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The code draws the pile on a canvas. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
        """),
        ("Step 2: Layouts in half tiles", """
            <p>A layout is a list of rectangles of tiles, one list for each layer. The code counts the places in half tiles. For this reason, an upper layer can be half a tile to the side, as in real piles:</p>
            <pre><code class="language-javascript">{{fn:places}}</code></pre>
        """),
        ("Step 3: Free tiles", """
            <p>A tile is free if nothing on the layer above overlaps it, and it has no neighbor on one side or more. Two tiles overlap when the distance between them is less than a full tile, which is less than 2 half tiles:</p>
            <pre><code class="language-javascript">{{fn:isFree}}</code></pre>
            <p>All flowers agree with each other, and all seasons agree with each other. For this reason, a match compares groups, not types:</p>
            <pre><code class="language-javascript">{{fn:group}}</code></pre>
        """),
        ("Step 4: A deal that can be won", """
            <p>A random deal frequently makes a pile that you cannot remove fully. For this reason, the game deals backward from a win. It takes two places that are free in the full layout, and gives them a pair of the same tile. Then it removes them from the layout, and does it again with the places that are free now. If fewer than two places are free, it starts again:</p>
            <pre><code class="language-javascript">{{fn:deal}}</code></pre>
            <p>The sequence of the deal is a way to remove all the pile. For this reason, you can win each game. A test played 60 deals again in that sequence, on the two layouts. Each pair was free and the same when its turn came.</p>
            <p>That does not make the game easy. Random free pairs removed all the Pyramid only 12 times in 30. The incorrect pair early can block a necessary pair later.</p>
        """),
        ("Step 5: Play", """
            <p>A touch selects a free tile. A touch on its match removes the two tiles. The code saves each pair that it removes, so Undo can put it back:</p>
            <pre><code class="language-javascript">{{fn:tap}}

{{fn:take}}</code></pre>
            <p>The hint looks at each two free tiles for a match:</p>
            <pre><code class="language-javascript">{{fn:findPair}}</code></pre>
        """),
        ("Step 6: Shuffle when no move is possible", """
            <p>When no free tiles agree, Shuffle mixes the tiles that stay on the board. It uses the same <code>deal</code>, on the places that are full, with these tiles in pairs by group. For this reason, you can also win with the shuffled pile:</p>
            <pre><code class="language-javascript">{{fn:reshuffle}}</code></pre>
        """),
        ("Step 7: Draw the tiles", """
            <p>The code draws each tile with a thick side, so that the layers look stacked. Higher layers are a little up and to the left. The code also draws the faces. Dots are circles, bamboo is sticks, and the Chinese characters are text. Each tile also has a small letter or number in its corner. This is for players who do not read Chinese, or whose device has no Chinese font:</p>
            <pre><code class="language-javascript">{{fn:drawTile}}</code></pre>
            <p>The code draws the tiles from the lowest layer up, and examines a touch from the top down. For this reason, you select the tile that you see.</p>
        """),
    ],
    "test": [
        "Touch a tile that is not free. Make sure that the game shows that it is not free.",
        "Remove some pairs, and undo them one at a time.",
        "Push Hint. Make sure that two free tiles that agree glow.",
        "Match two different flowers, and two different seasons.",
        "Play until no move is possible, and push Shuffle. Make sure that the game mixes the same tiles, and that there is a pair to remove.",
    ],
    "try": [
        "Make your own layout, which is a list of rectangles for each layer.",
        "As an easy mode, give the free tiles a brighter face.",
        "Count the free pairs, and show the number while you play.",
    ],
    "app": "In Mahjong Solitaire, you touch the tiles to play, so the game works well on a phone or a tablet.",
}
