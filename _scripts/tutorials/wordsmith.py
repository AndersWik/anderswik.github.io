"""The tutorial for wordsmith. Build it with: python3 _scripts/make-tutorial.py wordsmith"""

SPEC = {
    "slug": "wordsmith", "number": "06", "title": "Wordsmith",
    "chapter": "11", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "word game", "dictionary", "fetch", "Set", "prefixes", "search",
                 "recursion", "move generation", "scoring", "computer player", "grid", "CSS grid"],
    "intro": [
        "Wordsmith is a word game: put your letters on the board to make words, across or down, that cross the words already there. Every letter has points, and the bonus squares double or triple them. You play against the computer, and every game has a new board.",
        "Two things make a word game: knowing what a word is, and, for the computer, finding every word it could play. The first is a list of 105,000 words in a <code>Set</code>. The second is a search that lays letters one by one, and gives up the moment no word starts that way.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>wordsmith.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is 81 buttons in a CSS grid, made by the JavaScript:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The bonus squares show their sign with <code>::after</code>, so the HTML only needs a class:</p>
            <pre><code class="language-css">{{css:.square.dw::after}}</code></pre>
        """),
        ("Step 2: The words", """
            <p>The words come from ENABLE, a public-domain list of English words used by many word games. <code>_scripts/make-wordlist.py</code> keeps the words of 2 to 9 letters, as the board is 9 squares wide, and takes out swear words and slurs. The game loads the file with <code>fetch</code>, and keeps the words in a <code>Set</code>, which answers "is this a word?" at once:</p>
            <pre><code class="language-javascript">{{fn:loadWords}}</code></pre>
            <p>It also keeps every start of every word: "c", "ca" and "cat" for "cats". That set is the key to the computer's search, in Step 5.</p>
        """),
        ("Step 3: A new board every game", """
            <p>The bonus squares are put in new places every game. Each kind is put on a random square in one corner, and copied to the other three corners, turned round the middle, so the board is fair from every side:</p>
            <pre><code class="language-javascript">{{fn:makeBonuses}}</code></pre>
        """),
        ("Step 4: Checking a move", """
            <p>One function checks any move, yours or the computer's: the letters must be in one line, make one word with no gaps, and touch a word already there. Then it finds every word the move makes, the main one and every word across it, checks each against the list, and adds up the points:</p>
            <pre><code class="language-javascript">{{fn:evaluateMove}}</code></pre>
            <p>Bonus squares only count for letters put on them in this move, so a bonus is used once. As you lay letters, the same function runs after each one, and the Play button shows the points.</p>
        """),
        ("Step 5: The computer's search", """
            <p>To find its moves, the computer goes along every row and column, and from every square where a word could start, lays letters one at a time. A square with a letter already on it must be used; on an empty one, it tries each of its letters:</p>
            <pre><code class="language-javascript">{{fn:allMoves}}

{{fn:extend}}</code></pre>
            <p>The trick is the set of word starts: as soon as the letters so far don't start any word, that whole branch is dropped. With 6 letters there are thousands of orders, but almost all are dropped after two or three letters, so the search takes at most about 27 milliseconds. Every word it finds still goes through <code>evaluateMove</code>, so the computer follows exactly the same rules as you.</p>
        """),
        ("Step 6: Levels", """
            <p>The hard computer plays its best-scoring move. Medium picks from the top fifth of its moves, and easy prefers short words from the middle of the list:</p>
            <pre><code class="language-javascript">{{fn:computerMove}}</code></pre>
            <p>In games of the computer against itself, hard beat easy 6 games to 0, with an average of 221 points to 58, and medium beat easy 6 to 0 too.</p>
        """),
        ("Step 7: The end", """
            <p>The game ends when the bag is empty and a player has used all their letters, or when nobody has played for two rounds. Letters left in a hand count against it:</p>
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
        """),
    ],
    "test": [
        "Make a first word that doesn't cover the middle: Play should stay off, with a reason.",
        "Make a word that isn't a word: it should name the word that isn't in the list.",
        "Make a word that crosses another one: the points should count both words.",
        "Put a letter on a bonus square, and check the points.",
        "Use all six letters at once, for 20 extra points.",
    ],
    "try": [
        "Add a blank tile, worth nothing, that can be any letter.",
        "Show the computer's best move as a hint, on the easy level.",
        "Let two players play on the same screen, hiding each rack between turns.",
    ],
    "app": "Wordsmith is played by tapping, so it works on a phone. The word list is saved with the app, so it works offline too.",
}
