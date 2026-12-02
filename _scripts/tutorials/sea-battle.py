"""The tutorial for sea-battle. Build it with: python3 _scripts/make-tutorial.py sea-battle"""

SPEC = {
    "slug": "sea-battle", "number": "19", "title": "Sea Battle",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "sea battle", "battleship", "grid", "neighbors",
                 "random placement", "hunt and target", "probability", "computer player", "CSS grid", "localStorage"],
    "intro": [
        "Sea Battle is the old pencil and paper game of hidden ships. You and the computer each hide a fleet on a sea of 10 by 10 squares, and take turns to shoot at each other's sea. A hit is fire, a miss is a splash, and when every square of a ship is hit, it sinks. Sink the whole enemy fleet to win.",
        "Ships may not touch, not even at the corners, as in the Nordic way of playing. The code is a list of 100 squares for each sea, and most of it is small functions: where would a ship go, does it fit, what are a square's neighbors. The best part is the hard computer: it counts every way the enemy ships could still lie, and shoots where most of them would be hit.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>sea-battle.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The two seas are made by JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>Each sea is a grid of 11 x 11: letters across the top, numbers down the side, and 100 squares of sea:</p>
            <pre><code class="language-css">{{css:.grid}}</code></pre>
            <p>A ship is grey steel, with round ends. The class <code>h</code> or <code>v</code> says which way it lies, and <code>first</code> and <code>last</code> which end a square is:</p>
            <pre><code class="language-css">{{css:.cell.ship.h.first}}

{{css:.cell.ship.h.last}}</code></pre>
            <p>Hits and misses are drawn with <code>::after</code>: a fire with a glow for a hit, a white splash for a miss.</p>
        """),
        ("Step 2: A sea", """
            <p>A sea has its ships, and a list of the 100 squares with the shot fired at each one:</p>
            <pre><code class="language-javascript">{{fn:newSea}}</code></pre>
            <p>Square <code>i</code> is in row <code>Math.floor(i / 10)</code> and column <code>i % 10</code>. A ship is a list of the squares it covers, worked out from its first square, its size and the way it lies:</p>
            <pre><code class="language-javascript">{{fn:shipCells}}</code></pre>
        """),
        ("Step 3: Ships may not touch", """
            <p>The squares around a square are the 8 one step away, in every direction, that are still on the sea:</p>
            <pre><code class="language-javascript">{{fn:neighbors}}</code></pre>
            <p>A ship fits if none of its squares has a ship on it or next to it:</p>
            <pre><code class="language-javascript">{{fn:fits}}</code></pre>
        """),
        ("Step 4: A random fleet", """
            <p>The computer's fleet, and yours if you press Random, is placed at random: a random square and a random way, until the ship fits:</p>
            <pre><code class="language-javascript">{{fn:randomFleet}}</code></pre>
            <p>The biggest ship goes first, because it is the hardest to fit. Sometimes the small ships find no room at all, so after 200 tries the whole fleet starts again. That is rare, and quick.</p>
        """),
        ("Step 5: Placing your own ships", """
            <p>While you place your ships, the ship follows the mouse over your sea: green where it fits, red where it doesn't. A click puts it there, and a click on a ship you have placed picks it up again:</p>
            <pre><code class="language-javascript">{{fn:placeAt}}</code></pre>
            <p><code>toPlace</code> is the list of ships still to place. A picked-up ship goes back to the front of it, with <code>unshift</code>.</p>
        """),
        ("Step 6: Firing", """
            <pre><code class="language-javascript">{{fn:fire}}</code></pre>
            <p>When a ship sinks, every square around it is marked empty: as ships may not touch, there can't be a ship there. That saves both players shots.</p>
        """),
        ("Step 7: The easy computer", """
            <p>The easy computer shoots at random, until it hits something. Then it shoots next to the hit, and once it has two hits in a line, only along the line, until the ship sinks:</p>
            <pre><code class="language-javascript">{{fn:easyShot}}</code></pre>
            <p>This is called <strong>hunt and target</strong>. It needs about 51 shots to sink a fleet.</p>
        """),
        ("Step 8: The hard computer", """
            <p>The hard computer thinks about every ship that hasn't sunk. Each of them could lie in many places: every square, both ways, as long as it is only on squares that haven't been shot, or on hits. For every square, it counts how many of those places cover it. The square that most places cover is the most likely to hold a ship:</p>
            <pre><code class="language-javascript">{{fn:hardShot}}</code></pre>
            <p>At the start, that is the middle of the sea: a ship can lie over the middle in more ways than over a corner. After a hit, only the places that cover the hit count, and places that cover two hits count 20 times as much as one, so it finishes the ship quickly. This needs only about 38 shots to sink a fleet, about as good as a strong human player.</p>
        """),
    ],
    "test": [
        "Make 1,000 random fleets in the console, and check each: five ships of the right sizes, and no ship on or next to another. This game had no bad fleets.",
        "Sink a small ship in the middle of an empty sea, in the console: the 10 squares around it should be marked empty.",
        "Let each computer sink 300 random fleets, without the page, and count the shots: about 51 for the easy one and 38 for the hard one.",
        "Place your ships by hand: try to put one next to another. It should turn red, and not be placed.",
        "Play a game to the end, and check the score after a reload.",
    ],
    "try": [
        "Give a player another shot after every hit, as in some ways of playing.",
        "Add a two-player game on one screen: hide your fleet, hand the phone over, and the other player hides theirs.",
        "Make a salvo game: each turn, fire one shot for every ship you have left.",
    ],
    "app": "Sea Battle needs no keyboard, so it works well on a phone.",
}
