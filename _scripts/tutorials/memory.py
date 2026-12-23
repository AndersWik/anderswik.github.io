"""The tutorial for memory. Build it with: python3 _scripts/make-tutorial.py memory"""

SPEC = {
    "slug": "memory", "number": "05", "title": "Memory",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "memory", "cards", "pairs", "shuffle", "images", "objects", "setTimeout", "clearTimeout", "css background"],
    "open": "<a href=\"/assets/memory/standalone.html\">Open the complete game</a>",
    "finished": "assets/memory/standalone.html",
    "keep_finished": True,
    "intro": [
        "All the cards are face down, and each picture is on two cards. Turn over two cards. If they are the same, they stay face up. If not, they turn back after a short time. Then you must remember their positions.",
        "Find all the pairs in as few moves as possible. You can select the number of cards.",
        "The game uses the shuffle from <a href=\"/tutorials/web/quiz/\">Quiz</a>. The new parts are the data of a card and its button together in one object. There is also a rule that permits only two cards face up at a time.",
    ],
    "steps": [
        ("The pictures", """
            <p>Make a folder for the game, with the page and a folder with the name <code>images</code>:</p>
            <pre><code class="language-plaintext">memory/
                memory.html
                images/
                    card-back.svg
                    apple.svg
                    ...</code></pre>
            <p>Download these files into <code>images</code>. Right-click a link, and save the file:</p>
            <p><a href="/assets/memory/images/card-back.svg">card-back.svg</a>, <a href="/assets/memory/images/apple.svg">apple.svg</a>, <a href="/assets/memory/images/banana.svg">banana.svg</a>, <a href="/assets/memory/images/grapes.svg">grapes.svg</a>, <a href="/assets/memory/images/kiwi.svg">kiwi.svg</a>, <a href="/assets/memory/images/watermelon.svg">watermelon.svg</a>, <a href="/assets/memory/images/orange.svg">orange.svg</a>, <a href="/assets/memory/images/pear.svg">pear.svg</a>, <a href="/assets/memory/images/cherries.svg">cherries.svg</a>, <a href="/assets/memory/images/strawberry.svg">strawberry.svg</a>, <a href="/assets/memory/images/lemon.svg">lemon.svg</a>, <a href="/assets/memory/images/pineapple.svg">pineapple.svg</a>, <a href="/assets/memory/images/peach.svg">peach.svg</a></p>
            <p><code>card-back.svg</code> is the back of the cards. It is blue, with a white pattern.</p>
            <p>The other files are the fruit on the front. They are SVG files, which are pictures of shapes. For this reason, they are sharp in all sizes. Open one in a text editor. An apple is a red path, a brown line for the stem, and a green leaf.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>memory.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Memory&lt;/h1&gt;
            &lt;div id="board"&gt;&lt;/div&gt;
            &lt;p id="status" aria-live="polite"&gt;&lt;/p&gt;
            &lt;label for="size"&gt;Size:&lt;/label&gt;
            &lt;select id="size"&gt;
              &lt;option value="4"&gt;XS (8 cards)&lt;/option&gt;
              &lt;option value="6"&gt;S (12 cards)&lt;/option&gt;
              &lt;option value="8" selected&gt;M (16 cards)&lt;/option&gt;
              &lt;option value="10"&gt;L (20 cards)&lt;/option&gt;
              &lt;option value="12"&gt;XL (24 cards)&lt;/option&gt;
            &lt;/select&gt;
            &lt;button type="button" id="restart"&gt;New game&lt;/button&gt;</code></pre>
            <p>The value of each size is the number of <strong>pairs</strong>. The code can use it immediately. It does not have to change "M" into a number. The first version also had an XL size in the code, but not in the list. For this reason, you cannot select it. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            #board {
                display: grid;
                grid-template-columns: repeat(4, minmax(0, 1fr));
                gap: 10px;
                max-width: 440px;
                margin: 0 auto;
            }

            .card {
                aspect-ratio: 1;
                box-sizing: border-box;
                padding: 8px;
                background: #ffffff;
                border: 1px solid #d6d6d6;
                border-radius: 4px;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.15);
                cursor: pointer;
            }

            .card img {
                display: block;
                width: 100%;
                height: 100%;
            }

            .card.down {
                background: #1d4f9c url("images/card-back.svg") center / cover no-repeat;
                border-color: #1d4f9c;
            }

            .card.down img {
                visibility: hidden;
            }

            #status {
                font-size: 18px;
            }</code></pre>
            <p><code>minmax(0, 1fr)</code> gives an equal part of the width, as <code>1fr</code> does. But a column can become narrower than the picture in it. With only <code>1fr</code>, the large SVG pictures make the columns wider than the board.</p>
            <p>Each card is a button with its picture in it. A card that is face down has the class <code>down</code>. Then the back of the card is the background of the button, and <code>visibility: hidden</code> hides the picture. To turn a card, the code only adds or removes <code>down</code>.</p>
            <p><code>background: #1d4f9c url(...) center / cover no-repeat</code> is a short method to write five background settings at the same time. They are the color, the picture, its position, its size (<code>cover</code> fills all the button), and no repeat.</p>
        """),
        ("Step 2: The deck", """
            <p>This function makes the deck:</p>
            <pre><code class="language-javascript">const IMAGE_FOLDER = "images/";

            // The most different ones first, so the small games have no look-alikes.
            const PICTURES = [
                "apple", "banana", "grapes", "kiwi",
                "watermelon", "orange", "pear", "cherries",
                "strawberry", "lemon", "pineapple", "peach"
            ];

            const pairs = Number(sizeSelect.value);
            const names = PICTURES.slice(0, pairs);
            const deck = shuffle(names.concat(names));</code></pre>
            <p>The function takes one picture for each pair. <code>names.concat(names)</code> puts a copy of the list after the list, so each picture is there two times. Then it shuffles the list with the same <code>shuffle</code> as in <a href="/tutorials/web/quiz/">Quiz</a>.</p>
            <p><code>sizeSelect.value</code> is always text, for example <code>"8"</code>, also if it looks like a number. <code>Number()</code> changes it into a real number.</p>
        """),
        ("Step 3: A card is an object", """
            <p>This code makes the cards:</p>
            <pre><code class="language-javascript">cards = deck.map(function (name) {
                const element = document.createElement("button");
                element.type = "button";
                element.className = "card down";
                const image = document.createElement("img");
                image.src = IMAGE_FOLDER + name + ".svg";
                image.alt = name;
                element.appendChild(image);
                board.appendChild(element);

                const card = { name: name, element: element, up: false };
                element.addEventListener("click", function () {
                    turnUp(card);
                });
                return card;
            });</code></pre>
            <p>For each name in the deck, the code makes a button with the picture in it. It also makes an object for the card, with its <code>name</code>, its button <code>element</code>, and if it is <code>up</code>. <code>map</code> collects the objects into the list <code>cards</code>.</p>
            <p>The click handler receives the card object, not only the button. The first version kept the data in <code>data-</code> attributes on the buttons. It had to read them again as text each time. With an object, <code>card.name</code> and <code>card.up</code> are immediately available.</p>
            <p><code>alt</code> is the text that a screen reader reads, which is the name of the fruit, for example "apple". On a card that is face down, <code>visibility</code> hides the picture. This also hides it from screen readers. For this reason, the alt text does not give the answer.</p>
        """),
        ("Step 4: Turn cards", """
            <p>This function turns a card:</p>
            <pre><code class="language-javascript">function turnUp(card) {
                if (open.length === 2 || card.up) {
                    return;
                }
                card.up = true;
                card.element.classList.remove("down");
                open.push(card);

                if (open.length === 2) {
                    moves++;
                    if (open[0].name === open[1].name) {
                        pairsFound++;
                        open = [];
                    } else {
                        turnBackTimer = setTimeout(turnBack, TURN_BACK_TIME);
                    }
                }
                showStatus();
            }</code></pre>
            <p><code>open</code> is the list of cards that you turned up in this move. The first line is the important line:</p>
            <ul>
                <li><code>card.up</code>: you cannot turn again a card that is up. In the first version, you can click the same card two times. Then it agreed with itself, and counted as a pair.</li>
                <li><code>open.length === 2</code>: while two cards that are not the same show, the code ignores more clicks. In the first version, a third click started one more timer. When that timer ran, there were no cards to turn back, and the game stopped with an error.</li>
              </ul>
            <p>If the two cards are the same, they stay up, and the code makes <code>open</code> empty for the next move. If not, <code>turnBack</code> runs after <code>TURN_BACK_TIME</code> (0.8 seconds). For this reason, you have time to see them:</p>
            <pre><code class="language-javascript">function turnBack() {
                open.forEach(function (card) {
                    card.up = false;
                    card.element.classList.add("down");
                });
                open = [];
            }</code></pre>
            <p>When <code>pairsFound</code> is half of the number of cards, you found all the cards. Then <code>showStatus</code> shows the number of moves.</p>
        """),
        ("Step 5: A new game", """
            <p><code>newGame</code> runs when the page loads, when you push New game, and when you select a new size. It starts with <code>clearTimeout(turnBackTimer)</code>, as in <a href="/tutorials/web/four-in-a-row-ai/">Four in a Row vs computer</a>. If not, a timer from the old game can turn back two cards in the new game.</p>
        """),
    ],
    "test": [
        "Click the same card two times. Make sure that it does not count as a pair.",
        "Turn over two cards that are not the same, and click a third card fast. Make sure that nothing occurs until the two cards turn back.",
        "Find all pairs. Make sure that the message shows the number of moves.",
        "Do a test with each size.",
    ],
    "try": [
        "Add a clock that shows the time of the game.",
        "Make it a game for two players. A player who finds a pair plays again, and receives a point.",
        "Turn the cards with a CSS animation, with <code>transform: rotateY(180deg)</code>.",
    ],
}
