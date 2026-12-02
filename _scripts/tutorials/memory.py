"""The tutorial for memory. Build it with: python3 _scripts/make-tutorial.py memory"""

SPEC = {
    "slug": "memory", "number": "05", "title": "Memory",
    "chapter": "08", "chapter_title": "Board games",
    "keywords": ["javascript", "game", "memory", "cards", "pairs", "shuffle", "images", "objects", "setTimeout", "clearTimeout", "css background"],
    "open": "<a href=\"/assets/memory/standalone.html\">Open the finished game</a>",
    "finished": "assets/memory/standalone.html",
    "keep_finished": True,
    "intro": [
        "All the cards lie face down, and every picture is on two of them. Turn up two cards. If they match, they stay up. If not, they turn back after a moment, and you try to remember where they were. Find all the pairs in as few moves as you can. You can choose how many cards to play with.",
        "The game uses the shuffle from <a href=\"/tutorials/web/quiz/\">Quiz</a>. The new parts are keeping a card's data and its button together in one object, and making sure the player can only have two cards up at a time.",
    ],
    "steps": [
        ("The pictures", """
            <p>Make a folder for the game, with the page and a folder called <code>images</code>:</p>
            <pre><code class="language-plaintext">memory/
                memory.html
                images/
                    card-back.svg
                    apple.svg
                    ...</code></pre>
            <p>Download these into <code>images</code> (right-click a link and save it):</p>
            <p><a href="/assets/memory/images/card-back.svg">card-back.svg</a>, <a href="/assets/memory/images/apple.svg">apple.svg</a>, <a href="/assets/memory/images/banana.svg">banana.svg</a>, <a href="/assets/memory/images/grapes.svg">grapes.svg</a>, <a href="/assets/memory/images/kiwi.svg">kiwi.svg</a>, <a href="/assets/memory/images/watermelon.svg">watermelon.svg</a>, <a href="/assets/memory/images/orange.svg">orange.svg</a>, <a href="/assets/memory/images/pear.svg">pear.svg</a>, <a href="/assets/memory/images/cherries.svg">cherries.svg</a>, <a href="/assets/memory/images/strawberry.svg">strawberry.svg</a>, <a href="/assets/memory/images/lemon.svg">lemon.svg</a>, <a href="/assets/memory/images/pineapple.svg">pineapple.svg</a>, <a href="/assets/memory/images/peach.svg">peach.svg</a></p>
            <p><code>card-back.svg</code> is the back of the cards: blue, with a white pattern. The others are the fruit on the front. They are SVG files, pictures made of shapes, so they are sharp in every size. Open one in a text editor: an apple is a red path, a brown line for the stem and a green leaf.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>memory.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>:</p>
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
            <p>The value of each size is the number of <strong>pairs</strong>. The code can use it right away, instead of looking up what "M" means. The first version also had an XL size in the code, but not in the list, so nobody could choose it.</p>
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
            <p><code>minmax(0, 1fr)</code> means an equal share of the width, like <code>1fr</code>, but a column may get narrower than the picture in it. With plain <code>1fr</code> the big SVG pictures would push the columns wider than the board.</p>
            <p>Every card is a button with its picture inside. A card lying face down has the class <code>down</code>. Then the back of the card is shown as the button's background, and the picture is hidden with <code>visibility: hidden</code>. Turning a card is just adding or removing <code>down</code>.</p>
            <p><code>background: #1d4f9c url(...) center / cover no-repeat</code> is a short way to write five background settings at once: the color, the picture, its position, its size (<code>cover</code> fills the whole button) and that it should not repeat.</p>
        """),
        ("Step 2: The deck", """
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
            <p>Take as many pictures as there are pairs. <code>names.concat(names)</code> puts the list after itself, so every picture is there twice. Then shuffle it with the same <code>shuffle</code> as in <a href="/tutorials/web/quiz/">Quiz</a>.</p>
            <p><code>sizeSelect.value</code> is always text, like <code>"8"</code>, even if it looks like a number. <code>Number()</code> makes it a real number.</p>
        """),
        ("Step 3: A card is an object", """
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
            <p>For each name in the deck, we make a button with the picture in it, and an object for the card: its <code>name</code>, its button <code>element</code>, and if it is <code>up</code>. <code>map</code> collects the objects into the list <code>cards</code>.</p>
            <p>The click handler gets the card object itself, not just the button. The first version kept the data in <code>data-</code> attributes on the buttons, and had to read them back as text all the time. With an object, <code>card.name</code> and <code>card.up</code> are just there.</p>
            <p><code>alt</code> is the text a screen reader reads: the name of the fruit, like "apple". A face down card has its picture hidden with <code>visibility</code>, which hides it from screen readers too, so the alt text doesn't give the game away.</p>
        """),
        ("Step 4: Turning cards", """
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
            <p><code>open</code> is the list of cards turned up in this move. The first line is the important one:</p>
            <ul>
                <li><code>card.up</code>: a card that is already up can't be turned again. In the first version you could click the same card twice. It then matched itself and counted as a pair.</li>
                <li><code>open.length === 2</code>: while two cards that don't match are showing, more clicks are ignored. In the first version, a third click started another timer, and when that timer ran there were no cards to turn back, and the game stopped with an error.</li>
              </ul>
            <p>If the two cards match, they just stay up and <code>open</code> is emptied for the next move. If not, <code>turnBack</code> runs after <code>TURN_BACK_TIME</code> (0.8 seconds), so you have time to see them:</p>
            <pre><code class="language-javascript">function turnBack() {
                open.forEach(function (card) {
                    card.up = false;
                    card.element.classList.add("down");
                });
                open = [];
            }</code></pre>
            <p>When <code>pairsFound</code> is half the number of cards, every card has been found, and <code>showStatus</code> shows how many moves it took.</p>
        """),
        ("Step 5: A new game", """
            <p><code>newGame</code> runs when the page loads, when you press New game, and when you choose a new size. It starts with <code>clearTimeout(turnBackTimer)</code>, like in <a href="/tutorials/web/four-in-a-row-ai/">Four in a Row vs computer</a>. Otherwise a timer from the old game could turn back two cards in the new one.</p>
        """),
    ],
    "test": [
        "Click the same card twice. It should not count as a pair.",
        "Turn up two cards that don't match and quickly click a third. Nothing should happen until the two have turned back.",
        "Find all pairs. The message should say how many moves it took.",
        "Try every size.",
    ],
    "try": [
        "Add a clock that shows how long the game has taken.",
        "Make it a game for two players: a player who finds a pair goes again, and gets a point.",
        "Turn the cards with a CSS animation, using <code>transform: rotateY(180deg)</code>.",
    ],
}
