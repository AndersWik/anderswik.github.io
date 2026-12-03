"""The tutorial for sea-battle. Build it with: python3 _scripts/make-tutorial.py sea-battle"""

SPEC = {
    "slug": "sea-battle", "number": "19", "title": "Sea Battle",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "board game", "sea battle", "battleship", "grid", "neighbors",
                 "random placement", "hunt and target", "probability", "computer player", "CSS grid", "localStorage"],
    "intro": [
        "Sea Battle is the old pencil and paper game of hidden ships. You and the computer each hide a fleet on a sea of 10 by 10 squares. In turn, you shoot at the sea of the other player. A hit is fire, and a miss is a splash. When all the squares of a ship have hits, it sinks. Sink all the enemy fleet to win.",
        "Ships cannot touch, not also at the corners, as in the Nordic rules. The code is a list of 100 squares for each sea. Most of the code is small functions. They find the squares of a ship, if a ship fits, and the neighbors of a square.",
        "The best part is the hard computer. It counts all the possible positions of the enemy ships. It shoots where the most of them have a hit.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>sea-battle.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. JavaScript makes the two seas. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>Each sea is a grid of 11 x 11. It has letters across the top, numbers down the side, and 100 squares of sea:</p>
            <pre><code class="language-css">{{css:.grid}}</code></pre>
            <p>A ship is gray steel, with round ends. The class <code>h</code> or <code>v</code> gives its direction. <code>first</code> and <code>last</code> show the ends:</p>
            <pre><code class="language-css">{{css:.cell.ship.h.first}}

{{css:.cell.ship.h.last}}</code></pre>
            <p><code>::after</code> draws the hits and the misses. A hit is a fire with a glow, and a miss is a white splash.</p>
        """),
        ("Step 2: A sea", """
            <p>A sea has its ships, and a list of the 100 squares with the shot at each square:</p>
            <pre><code class="language-javascript">{{fn:newSea}}</code></pre>
            <p>Square <code>i</code> is in row <code>Math.floor(i / 10)</code> and column <code>i % 10</code>. A ship is a list of the squares that it covers. The code calculates them from its first square, its size and its direction:</p>
            <pre><code class="language-javascript">{{fn:shipCells}}</code></pre>
        """),
        ("Step 3: Ships cannot touch", """
            <p>The squares around a square are the 8 squares one step away, in all directions, that are on the sea:</p>
            <pre><code class="language-javascript">{{fn:neighbors}}</code></pre>
            <p>A ship fits if no square of it has a ship on it or next to it:</p>
            <pre><code class="language-javascript">{{fn:fits}}</code></pre>
        """),
        ("Step 4: A random fleet", """
            <p>The fleet of the computer, and your fleet if you push Random, has random positions. The code selects a random square and a random direction, until the ship fits:</p>
            <pre><code class="language-javascript">{{fn:randomFleet}}</code></pre>
            <p>The largest ship goes first, because it is the most difficult to fit. Sometimes the small ships find no space. For this reason, after 200 attempts, all the fleet starts again. That is rare, and fast.</p>
        """),
        ("Step 5: Put your ships on the sea", """
            <p>While you put your ships on the sea, the ship follows the mouse over your sea. It is green where it fits, and red where it does not fit. A click puts it there. A click on a ship that you put there lifts it again:</p>
            <pre><code class="language-javascript">{{fn:placeAt}}</code></pre>
            <p><code>toPlace</code> is the list of ships that are not on the sea. A ship that you lift goes back to the front of the list, with <code>unshift</code>.</p>
        """),
        ("Step 6: Shoot", """
            <p>This function shoots at a square:</p>
            <pre><code class="language-javascript">{{fn:fire}}</code></pre>
            <p>When a ship sinks, the code marks all the squares around it as empty. Ships cannot touch, so there cannot be a ship there. For this reason, the two players use fewer shots.</p>
        """),
        ("Step 7: The easy computer", """
            <p>The easy computer shoots at random until it hits a ship. Then it shoots next to the hit. When it has two hits in a line, it shoots only along the line, until the ship sinks:</p>
            <pre><code class="language-javascript">{{fn:easyShot}}</code></pre>
            <p>The name of this method is <strong>hunt and target</strong>. It uses approximately 51 shots to sink a fleet.</p>
        """),
        ("Step 8: The hard computer", """
            <p>The hard computer examines each ship that did not sink. Each of them can be at many positions, on each square, in the two directions. But it can be only on squares without a shot, or on hits. For each square, the computer counts the positions that cover it. The square with the most positions most probably holds a ship:</p>
            <pre><code class="language-javascript">{{fn:hardShot}}</code></pre>
            <p>At the start, that is the middle of the sea. A ship can be over the middle in more ways than over a corner. After a hit, only the positions that cover the hit count. Positions that cover two hits count 20 times more than one hit. For this reason, the computer sinks the ship fast. It uses only approximately 38 shots to sink a fleet, which is as good as a strong human player.</p>
        """),
    ],
    "test": [
        "In the console, make 1,000 random fleets, and examine each fleet. It must have five ships of the correct sizes, and no ship on or next to a different ship. This game had no bad fleets.",
        "In the console, sink a small ship in the middle of an empty sea. Make sure that the 10 squares around it are empty.",
        "Make each computer sink 300 random fleets, without the page, and count the shots. There must be approximately 51 for the easy computer, and 38 for the hard computer.",
        "Put your ships on the sea by hand. Put one ship next to a different ship. Make sure that it becomes red, and that the game does not accept it.",
        "Play a game to the end. Load the page again, and examine the score.",
    ],
    "try": [
        "Give a player one more shot after each hit, as in some rules.",
        "Add a game for two players on one screen. Hide your fleet, give the phone to the other player, and that player hides a fleet.",
        "Make a salvo game. In each turn, shoot one shot for each ship that you have.",
    ],
    "app": "Sea Battle does not use a keyboard, so it works well on a phone.",
}
