"""The tutorial for wordsmith. Build it with: python3 _scripts/make-tutorial.py wordsmith"""

SPEC = {
    "slug": "wordsmith", "number": "06", "title": "Wordsmith",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "word game", "dictionary", "fetch", "Set", "prefixes", "search",
                 "recursion", "move generation", "scoring", "computer player", "grid", "CSS grid"],
    "intro": [
        "Wordsmith is a word game. Put your letters on the board to make words, across or down. The words must cross the words on the board. Each letter has points, and the bonus squares multiply them by two or three. You play against the computer, and each game has a new board.",
        "A word game has two important parts. The game must identify the words, and the computer must find all the words that it can play. The first part is a list of 105,000 words in a <code>Set</code>. The second part is a search that puts letters one at a time. It stops immediately when no word starts with those letters.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>wordsmith.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The board is 81 buttons in a CSS grid, which the JavaScript makes. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>The bonus squares show their sign with <code>::after</code>. For this reason, the HTML has only a class:</p>
            <pre><code class="language-css">{{css:.square.dw::after}}</code></pre>
        """),
        ("Step 2: The words", """
            <p>The words come from ENABLE, a public-domain list of English words for many word games. <code>_scripts/make-wordlist.py</code> keeps the words of 2 to 9 letters, because the board is 9 squares wide. It removes bad words. The game loads the file with <code>fetch</code>, and keeps the words in a <code>Set</code>. The set answers "is this a word?" immediately:</p>
            <pre><code class="language-javascript">{{fn:loadWords}}</code></pre>
            <p>It also keeps all the starts of each word, for example "c", "ca" and "cat" for "cats". That set is the most important part of the search of the computer, in Step 5.</p>
        """),
        ("Step 3: A new board in each game", """
            <p>In each game, the bonus squares go to new positions. The code puts each type on a random square in one corner. It copies it to the other three corners, turned round the middle. For this reason, the board is fair from all sides:</p>
            <pre><code class="language-javascript">{{fn:makeBonuses}}</code></pre>
        """),
        ("Step 4: Examine a move", """
            <p>One function examines all moves, your moves and the moves of the computer. The letters must be in one line, make one word with no gaps, and touch a word on the board. Then it finds all the words that the move makes, the main word and each word across it. It compares each word with the list, and adds the points:</p>
            <pre><code class="language-javascript">{{fn:evaluateMove}}</code></pre>
            <p>Bonus squares count only for letters that you put on them in this move. For this reason, you use a bonus only one time. While you put letters, the same function runs after each letter, and the Play button shows the points.</p>
        """),
        ("Step 5: The search of the computer", """
            <p>To find its moves, the computer goes along each row and column. From each square where a word can start, it puts letters one at a time. It must use a square that has a letter. On an empty square, it tests each of its letters:</p>
            <pre><code class="language-javascript">{{fn:allMoves}}

{{fn:extend}}</code></pre>
            <p>The method uses the set of word starts. When the letters do not start a word, the code stops all that branch. With 6 letters, there are thousands of sequences. But the code stops almost all of them after two or three letters. For this reason, the search takes a maximum of approximately 27 milliseconds. Each word that it finds also goes through <code>evaluateMove</code>, so the computer follows the same rules as you.</p>
        """),
        ("Step 6: Levels", """
            <p>The hard computer plays the move with the best score. Medium selects from the top fifth of its moves. Easy prefers short words from the middle of the list:</p>
            <pre><code class="language-javascript">{{fn:computerMove}}</code></pre>
            <p>In games of the computer against itself, hard won against easy 6 games to 0, with an average of 221 points to 58. Medium also won against easy 6 to 0.</p>
        """),
        ("Step 7: The end", """
            <p>The game ends when the bag is empty and a player used all their letters. It also ends when nobody played for two rounds. At the end, the code subtracts the points of the letters in each hand:</p>
            <pre><code class="language-javascript">{{fn:finish}}</code></pre>
        """),
    ],
    "test": [
        "Make a first word that does not cover the middle. Make sure that Play stays off, with a reason.",
        "Make a word that is not in the list. Make sure that the game shows that word.",
        "Make a word that crosses a different word. Make sure that the points count the two words.",
        "Put a letter on a bonus square, and examine the points.",
        "Use all six letters at the same time, for 20 extra points.",
    ],
    "try": [
        "Add a blank tile, with no points, that can be all letters.",
        "On the easy level, show the best move of the computer as a hint.",
        "Make it possible for two players to play on the same screen. Hide each rack between turns.",
    ],
    "app": "You tap to play Wordsmith, so it works on a phone. The app keeps the word list, so it also works offline.",
}
