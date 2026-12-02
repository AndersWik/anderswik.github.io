"""The tutorial for quiz. Build it with: python3 _scripts/make-tutorial.py quiz"""

SPEC = {
    "slug": "quiz", "number": "01", "title": "Quiz",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "quiz", "json", "fetch", "async", "await", "objects", "list of objects", "shuffle", "fisher-yates", "splice", "dataset", "setTimeout", "buttons", "hidden"],
    "keep_finished": True,
    "intro": [
        "Every game has a topic, picked at random: animals, space, the human body, food and drink, around the world, science and inventions, the ocean, or sports and games. You get five questions about it. Click an answer and the page shows at once if it was right: the right answer turns green, and a wrong click turns red. After a moment the next question comes by itself.",
        "The new parts are keeping the questions in a JSON file and loading it with <code>fetch</code>, shuffling a list properly, dealing questions like cards so they don't repeat, and stopping a second click from counting.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create a folder for the game with <code>quiz.html</code>, made from the <a href="/tutorials/web/utility-page/">skeleton</a>, and <code>questions.json</code> next to it:</p>
            <pre><code class="language-plaintext">quiz/
                quiz.html
                questions.json</code></pre>
            <pre><code class="language-html">&lt;h1&gt;Quiz&lt;/h1&gt;
            &lt;p id="topic" class="topic"&gt;&lt;/p&gt;
            &lt;div id="status" class="status"&gt;
              &lt;span id="progress"&gt;&lt;/span&gt;
              &lt;span&gt;Score: &lt;span id="score"&gt;0&lt;/span&gt;&lt;/span&gt;
            &lt;/div&gt;
            &lt;div id="dots" class="dots"&gt;&lt;/div&gt;
            &lt;p id="question"&gt;&lt;/p&gt;
            &lt;div id="answers"&gt;&lt;/div&gt;
            &lt;p id="result" aria-live="polite"&gt;&lt;/p&gt;
            &lt;button type="button" id="restart" hidden&gt;Play again&lt;/button&gt;</code></pre>
            <p>The answer buttons and the dots are made by the code for each question. The Play again button is <code>hidden</code> until the quiz is over.</p>
            <pre><code class="language-css">.topic {
                display: inline-block;
                min-height: 1.2em;
                margin: 8px 0 16px;
                padding: 5px 14px;
                font-size: 14px;
                font-weight: bold;
                letter-spacing: 0.08em;
                text-transform: uppercase;
                color: #6b4f12;
                background-color: #f6e3a1;
                border-radius: 999px;
            }

            .topic:empty {
                visibility: hidden;
            }

            .status[hidden] {
                display: none;
            }

            .dot {
                width: 12px;
                height: 12px;
                border-radius: 50%;
                background-color: #dddddd;
            }

            .dot.now {
                background-color: #ffffff;
                box-shadow: 0 0 0 2px #222222;
            }

            .dot.right {
                background-color: #2e9e4f;
            }

            .dot.wrong {
                background-color: #d93a3a;
            }

            #answers {
                display: grid;
                gap: 10px;
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }</code></pre>
            <p>The topic is a label with round ends: <code>border-radius: 999px</code> is more than half its height, so the ends become half circles. <code>:empty</code> matches an element with no text in it, so the label doesn't show before the questions are loaded. The row with the question number and the score is a flex box, and <code>display: flex</code> would show it even when it is <code>hidden</code>, so <code>.status[hidden]</code> says to hide it after all. <code>repeat(2, minmax(0, 1fr))</code> puts the four answers in two columns of the same width, two by two.</p>
        """),
        ("Step 2: The questions in a JSON file", """
            <p>400 questions would make the code very long. So they live in their own file, <code>questions.json</code>, and the code only reads it. Download <a href="/assets/quiz/questions.json">questions.json</a>, or start your own like this:</p>
            <pre><code class="language-json">{
              "topics": [
                {
                  "name": "Animals",
                  "questions": [
                    { "question": "How many years can a snail sleep for?", "answers": ["Five", "One", "Four", "Three"], "correct": 3 },
                    { "question": "What is the largest bird in the world?", "answers": ["Ostrich", "Albatross", "Emperor penguin", "Swan"], "correct": 0 },
                    ...
                  ]
                },
                {
                  "name": "Space",
                  "questions": [ ... ]
                }
              ]
            }</code></pre>
            <p>JSON looks like JavaScript objects and lists, with two rules: every name is in double quotes, and there is no comma after the last item. The file has a list of <code>topics</code>, and each topic has a <code>name</code> and a list of <code>questions</code>.</p>
            <p>Each question is an object with three parts: the question, a list of answers, and <code>correct</code>, the index of the right answer. 3 is the fourth answer, because lists count from 0. Keeping everything about one question together makes it easy to add more: copy a line and change the text. Then anyone can add questions without touching the code.</p>
        """),
        ("Step 3: Loading the file", """
            <pre><code class="language-javascript">const QUESTIONS_FILE = "/assets/quiz/questions.json";

            async function loadQuestions() {
                questionText.textContent = "Loading the questions...";
                try {
                    const response = await fetch(QUESTIONS_FILE);
                    if (!response.ok) {
                        throw new Error("HTTP " + response.status);
                    }
                    const data = await response.json();
                    topics = data.topics;
                    newGame();
                } catch (error) {
                    questionText.textContent = "The questions could not be loaded (" + error.message + ").";
                }
            }</code></pre>
            <p>This is the same <code>fetch</code>, <code>async</code> and <code>await</code> as in <a href="/tutorials/web/my-ip/">My IP</a>, but for a file next to the page instead of a web service. <code>response.json()</code> turns the text of the file into real objects and lists. If the file is missing, <code>response.ok</code> is false, and the page says so instead of showing nothing. On the site the file is at <code>/assets/quiz/questions.json</code>; on a page of your own, set <code>QUESTIONS_FILE</code> to <code>"questions.json"</code>.</p>
            <p><strong>One catch:</strong> browsers don't let <code>fetch</code> read files when a page is opened straight from your disk, with an address that starts with <code>file://</code>. You get "The questions could not be loaded". Start a small web server in the game's folder instead, and open the page from it:</p>
            <pre><code class="language-bash">$ cd quiz
            $ python3 -m http.server 8000</code></pre>
            <p>Then open <code>http://localhost:8000/quiz.html</code>. (<a href="/tutorials/web/eliza/">Eliza</a> keeps its script in a <code>.js</code> file for this reason, so it also works from disk.)</p>
        """),
        ("Step 4: A topic", """
            <pre><code class="language-javascript">// A random topic, but not the same as last game.
            function pickTopic() {
                const others = topics.filter(function (t) {
                    return t !== topic;
                });
                return randomItem(others.length &gt; 0 ? others : topics);
            }</code></pre>
            <p><code>filter</code> keeps every topic except the one we just played, and <code>randomItem</code> picks one of them. The very first game has no topic yet, so <code>others</code> is all of them.</p>
        """),
        ("Step 5: Shuffling", """
            <pre><code class="language-javascript">function shuffle(list) {
                const copy = list.slice();
                for (let i = copy.length - 1; i &gt; 0; i--) {
                    const j = Math.floor(Math.random() * (i + 1));
                    const temp = copy[i];
                    copy[i] = copy[j];
                    copy[j] = temp;
                }
                return copy;
            }</code></pre>
            <p>This is the <strong>Fisher-Yates shuffle</strong>. Start at the last item and swap it with a random item at or before it, maybe itself. Then do the same with the second to last, and so on to the front. Every order is just as likely, which is not true for most home-made ways of shuffling.</p>
            <p>The three lines with <code>temp</code> swap two items: save one in <code>temp</code>, copy the other over it, then put <code>temp</code> back in the other's place. <code>list.slice()</code> with nothing between the brackets makes a copy, so the shuffle doesn't mix up the list it was given.</p>
        """),
        ("Step 6: Dealing the questions", """
            <p>The first version took five random questions every game. With only a few questions, you saw the same ones again and again. Even with 50, picking at random gives repeats sooner than you'd think. So each topic deals its questions like a deck of cards:</p>
            <pre><code class="language-javascript">// The next questions from the topic's deck. When the deck runs low, the
            // whole topic is shuffled into a new deck.
            function dealQuestions(t) {
                if (!decks[t.name] || decks[t.name].length &lt; QUESTIONS_PER_GAME) {
                    decks[t.name] = shuffle(t.questions);
                }
                return decks[t.name].splice(0, QUESTIONS_PER_GAME);
            }</code></pre>
            <p><code>decks</code> has one pile for each topic, by its name. The first time, or when there are fewer than five left, the whole topic is shuffled into a new pile. <code>splice(0, 5)</code> takes the first five questions out of the pile and gives them back, so the next game gets the next five. You don't see a question again until you have seen all 50 of that topic.</p>
        """),
        ("Step 7: Showing a question", """
            <pre><code class="language-javascript">function showQuestion() {
                const q = questions[current];
                answered = false;
                progressText.textContent = "Question " + (current + 1) + " of " + questions.length;
                questionText.textContent = q.question;
                showDots();

                // The answers in a new order every time, so the right one moves around.
                // Each button remembers which answer it is with data-index.
                answersBox.innerHTML = "";
                shuffle([0, 1, 2, 3]).forEach(function (index) {
                    const button = document.createElement("button");
                    button.type = "button";
                    button.textContent = q.answers[index];
                    button.dataset.index = index;
                    button.addEventListener("click", function () {
                        answer(index, button);
                    });
                    answersBox.appendChild(button);
                });
            }</code></pre>
            <p>In the file, the right answer is always at the same place for a question. Shuffling the numbers 0 to 3 shows the answers in a new order every time. Each button still has to know which answer it is, so it gets it in <code>data-index</code>: <code>button.dataset.index = index</code> sets the attribute, and <code>answer</code> can read it back. Each button also passes itself to <code>answer</code>, so it can be colored red.</p>
        """),
        ("Step 8: Answering", """
            <pre><code class="language-javascript">function answer(index, clicked) {
                // Only the first click counts.
                if (answered) {
                    return;
                }
                answered = true;

                const q = questions[current];
                const right = index === q.correct;
                results[current] = right;

                // Always show the right answer in green. A wrong click goes red.
                answersBox.querySelectorAll("button").forEach(function (button) {
                    button.disabled = true;
                    if (Number(button.dataset.index) === q.correct) {
                        button.classList.add("correct");
                    }
                });
                if (right) {
                    score++;
                    scoreText.textContent = score;
                } else {
                    clicked.classList.add("wrong");
                }
                showDots();

                setTimeout(nextQuestion, NEXT_TIME);
            }</code></pre>
            <p>The page waits <code>NEXT_TIME</code> (1.2 seconds) before the next question, so there is time to see the colors. During that time the buttons are still there, and a fast double click could give two points for one question. So the first click sets <code>answered</code>, and every click after that returns at once. The buttons are also disabled, so they look finished.</p>
            <p>The right answer always turns green, also when you clicked a wrong one: the button whose <code>data-index</code> is <code>q.correct</code>. <code>dataset</code> values are always text, so <code>Number()</code> makes it a number before comparing. That way you learn something even when you miss.</p>
        """),
        ("Step 9: The dots, and the end", """
            <pre><code class="language-javascript">function showDots() {
                dotsBox.innerHTML = "";
                questions.forEach(function (q, index) {
                    const dot = document.createElement("span");
                    dot.className = "dot";
                    if (results[index] === true) {
                        dot.classList.add("right");
                    } else if (results[index] === false) {
                        dot.classList.add("wrong");
                    } else if (index === current) {
                        dot.classList.add("now");
                    }
                    dotsBox.appendChild(dot);
                });
            }</code></pre>
            <p><code>results</code> has <code>true</code> or <code>false</code> for each question answered, so far. A question not answered yet is <code>undefined</code>, neither true nor false, and its dot stays grey, or gets a ring if it is the question showing now.</p>
            <p>When the last question is answered, <code>endGame</code> hides the row with the question number and the score, shows the score big instead, with a few words under it, and shows Play again by setting <code>restartButton.hidden = false</code>. Play again calls <code>newGame</code>, which picks a new topic and deals five new questions.</p>
        """),
    ],
    "test": [
        "Answer right and wrong. Green and red should show, in the buttons and the dots, and only right answers should count.",
        "Double click an answer fast. The score should only go up by one.",
        "Play a few games. The topic should change every time, and the answers come in a new order.",
        "Rename <code>questions.json</code> for a moment. The page should say that the questions could not be loaded.",
        "Add a question of your own to the file, with a mistake like a missing comma. The page can't load it either: JSON is strict.",
    ],
    "try": [
        "Let the player choose the topic from a list, instead of a random one.",
        "Add a timer: 10 seconds per question, and a question without an answer counts as wrong.",
        "Save the best score in <code>localStorage</code>, so it is still there next time.",
    ],
}
