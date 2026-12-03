"""The tutorial for quiz. Build it with: python3 _scripts/make-tutorial.py quiz"""

SPEC = {
    "slug": "quiz", "number": "01", "title": "Quiz",
    "chapter": "12", "chapter_title": "Trivia and puzzle games",
    "keywords": ["javascript", "game", "quiz", "json", "fetch", "async", "await", "objects", "list of objects", "shuffle", "fisher-yates", "splice", "dataset", "setTimeout", "buttons", "hidden"],
    "keep_finished": True,
    "intro": [
        "Each game has a random topic. The topics are animals, space, the human body, food and drink, around the world, science and inventions, the ocean, and sports and games. You receive five questions about the topic. When you click an answer, the page shows immediately if it is correct. The correct answer becomes green, and a wrong click becomes red. After a short time, the next question comes automatically.",
        "These are the new parts:",
        "<ul><li>The questions are in a JSON file, and <code>fetch</code> loads it.</li><li>A correct shuffle of a list.</li><li>The game deals questions as cards, so they do not repeat.</li><li>A second click does not count.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make a folder for the game. Put <code>quiz.html</code> in it, from the <a href="/tutorials/web/utility-page/">skeleton</a>, and <code>questions.json</code> next to it. This is the folder and the HTML:</p>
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
            <p>The code makes the answer buttons and the dots for each question. The Play again button is <code>hidden</code> until the quiz is over. This is the CSS:</p>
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
            <p>The topic is a label with round ends. <code>border-radius: 999px</code> is more than half its height, so the ends become half circles. <code>:empty</code> selects an element with no text in it. For this reason, the label does not show before the questions load.</p>
            <p>The row with the question number and the score is a flex box. <code>display: flex</code> shows it also when it is <code>hidden</code>. For this reason, <code>.status[hidden]</code> hides it. <code>repeat(2, minmax(0, 1fr))</code> puts the four answers in two columns of the same width, two by two.</p>
        """),
        ("Step 2: The questions in a JSON file", """
            <p>400 questions make the code very long. For this reason, they are in their own file, <code>questions.json</code>, and the code only reads it. Download <a href="/assets/quiz/questions.json">questions.json</a>, or start your own file as this example:</p>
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
            <p>JSON looks as JavaScript objects and lists, with two rules. Each name is in double quotes, and there is no comma after the last item. The file has a list of <code>topics</code>. Each topic has a <code>name</code> and a list of <code>questions</code>.</p>
            <p>Each question is an object with three parts. These are the question, a list of answers, and <code>correct</code>, the index of the correct answer. 3 is the fourth answer, because lists count from 0. All the parts of one question are together, so it is easy to add more. Copy a line and change the text. Then all persons can add questions, and not touch the code.</p>
        """),
        ("Step 3: Load the file", """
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
            <p>This is the same <code>fetch</code>, <code>async</code> and <code>await</code> as in <a href="/tutorials/web/my-ip/">My IP</a>. But it is for a file next to the page, not for a web service. <code>response.json()</code> changes the text of the file into real objects and lists. If the file is not there, <code>response.ok</code> is false. Then the page shows a message, not an empty page.</p>
            <p>On the site, the file is at <code>/assets/quiz/questions.json</code>. On your own page, set <code>QUESTIONS_FILE</code> to <code>"questions.json"</code>.</p>
            <p><strong>One problem.</strong> When you open a page straight from your disk, browsers do not permit <code>fetch</code> to read files. The address of such a page starts with <code>file://</code>. You see "The questions could not be loaded". Start a small web server in the folder of the game, and open the page from it:</p>
            <pre><code class="language-bash">$ cd quiz
            $ python3 -m http.server 8000</code></pre>
            <p>Then open <code>http://localhost:8000/quiz.html</code>. (For this reason, <a href="/tutorials/web/eliza/">Eliza</a> keeps its script in a <code>.js</code> file. For this reason, it also works from disk.)</p>
        """),
        ("Step 4: A topic", """
            <pre><code class="language-javascript">// A random topic, but not the same as last game.
            function pickTopic() {
                const others = topics.filter(function (t) {
                    return t !== topic;
                });
                return randomItem(others.length &gt; 0 ? others : topics);
            }</code></pre>
            <p><code>filter</code> keeps all the topics, but not the last topic. <code>randomItem</code> selects one of them. The first game has no last topic, so <code>others</code> is all the topics.</p>
        """),
        ("Step 5: The shuffle", """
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
            <p>This is the <strong>Fisher-Yates shuffle</strong>. Start at the last item. Interchange it with a random item at or before it, possibly itself. Then do the same with the second to last, and so on to the front. All sequences have the same chance. This is not true for most other shuffle methods.</p>
            <p>The three lines with <code>temp</code> interchange two items. Put one item in <code>temp</code>, and copy the other item over it. Then put <code>temp</code> in the position of the other item. <code>list.slice()</code> with nothing between the brackets makes a copy. For this reason, the shuffle does not change the list that it received.</p>
        """),
        ("Step 6: Deal the questions", """
            <p>The first version took five random questions in each game. With only some questions, you saw the same questions again and again. Also with 50 questions, a random selection repeats very soon. For this reason, each topic deals its questions as a deck of cards:</p>
            <pre><code class="language-javascript">// The next questions from the topic's deck. When the deck runs low, the
            // whole topic is shuffled into a new deck.
            function dealQuestions(t) {
                if (!decks[t.name] || decks[t.name].length &lt; QUESTIONS_PER_GAME) {
                    decks[t.name] = shuffle(t.questions);
                }
                return decks[t.name].splice(0, QUESTIONS_PER_GAME);
            }</code></pre>
            <p><code>decks</code> has one pile for each topic, by its name. The first time, or when there are fewer than five questions in the pile, the code shuffles all the topic into a new pile. <code>splice(0, 5)</code> removes the first five questions from the pile and gives them. For this reason, the next game receives the next five. You see a question again only after you saw all 50 questions of that topic.</p>
        """),
        ("Step 7: Show a question", """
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
            <p>In the file, the correct answer is always at the same position for a question. The code shuffles the numbers 0 to 3, so the answers come in a new sequence each time. Each button must also have the index of its answer. It keeps it in <code>data-index</code>. <code>button.dataset.index = index</code> sets the attribute, and <code>answer</code> can read it. Each button also gives itself to <code>answer</code>, so <code>answer</code> can make it red.</p>
        """),
        ("Step 8: The answer", """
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
            <p>The page waits <code>NEXT_TIME</code> (1.2 seconds) before the next question. For this reason, you have time to see the colors. During that time, the buttons stay on the page. A fast double click can give two points for one question. For this reason, the first click sets <code>answered</code>, and each click after that returns immediately. The buttons are also disabled, so they look complete.</p>
            <p>The correct answer always becomes green, also when you clicked a wrong answer. This is the button whose <code>data-index</code> is <code>q.correct</code>. <code>dataset</code> values are always text. For this reason, <code>Number()</code> makes it a number before the comparison. In this way, you learn something also when you miss.</p>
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
            <p><code>results</code> has <code>true</code> or <code>false</code> for each question that you answered. A question with no answer is <code>undefined</code>, not true and not false. Its dot stays gray. If it is the current question, its dot has a ring.</p>
            <p>After the last answer, <code>endGame</code> hides the row with the question number and the score. It shows the score in large text, with some words below it. It shows Play again with <code>restartButton.hidden = false</code>. Play again runs <code>newGame</code>, which selects a new topic and deals five new questions.</p>
        """),
    ],
    "test": [
        "Answer correctly and incorrectly. Make sure that green and red show in the buttons and the dots. Only correct answers must count.",
        "Double click an answer fast. Make sure that the score increases by only one.",
        "Play some games. Make sure that the topic changes each time, and that the answers come in a new sequence.",
        "Change the name of <code>questions.json</code> for a short time. Make sure that the page shows the message \"The questions could not be loaded\".",
        "Add your own question to the file, with an error, for example no comma. Make sure that the page cannot load it. JSON is strict.",
    ],
    "try": [
        "Make it possible to select the topic from a list, not a random topic.",
        "Add a timer of 10 seconds for each question. A question without an answer counts as wrong.",
        "Save the best score in <code>localStorage</code>, so it stays there for the next time.",
    ],
}
