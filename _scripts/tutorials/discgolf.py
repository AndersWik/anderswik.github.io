"""The tutorial for discgolf. Build it with: python3 _scripts/make-tutorial.py discgolf"""

SPEC = {
    "slug": "discgolf", "number": "02", "title": "Disc golf score card",
    "chapter": "13", "chapter_title": "Novelty games",
    "keywords": ["javascript", "state", "render", "localStorage", "json", "form", "preventDefault", "table", "createElement", "keyboard", "views"],
    "open": "<a href=\"/assets/tutorials/discgolf.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "This is a score card for a round of disc golf, for a phone. Add players, select the number of holes, and write scores one player and one hole at a time. You can look at all the card as a table. If you close the browser in the middle of a round, you lose nothing.",
        "This is the largest app until now. But it uses one simple idea, which keeps it under control.",
    ],
    "steps": [
        ("The idea", """
            <p>The idea is one state object and one render function. All the data of the app is in one object:</p>
            <pre><code class="language-javascript">function newState() {
                return {
                    view: "setup",  // "setup", "play" or "card"
                    players: [],    // ["Anna", "Bo"]
                    holes: 0,       // number of holes on the course
                    par: [],        // par[hole]
                    scores: [],     // scores[player][hole], null until entered
                    hole: 0,        // the hole shown in the play view
                    player: 0       // the player shown in the play view
                };
            }</code></pre>
            <p>All the buttons follow the same pattern:</p>
              <ol>
                <li>Change the state.</li>
                <li>Run <code>changed()</code>. It saves the state, and draws the page again from it.</li>
              </ol>
            <p>This is the code:</p>
            <pre><code class="language-javascript">function changed() {
                saveState();
                render();
            }</code></pre>
            <p>The buttons never change the page directly. Only <code>render()</code> does that. For this reason, the page always shows the state. To find a bug, ask only one question. Is the state wrong, or is the drawing wrong?</p>
            <p>The state uses index numbers. <code>scores[1][0]</code> is the score of the second player on the first hole. <code>null</code> means "no score", which is different from all real scores.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>discgolf.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The HTML has three <code>&lt;section&gt;</code>s, one for each view. Only one of them shows at a time. The other two have the <code>hidden</code> attribute. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Disc Golf Score Card&lt;/h1&gt;

            &lt;!-- Setup --&gt;
            &lt;section id="setup"&gt;
              &lt;h2&gt;Players&lt;/h2&gt;
              &lt;form id="player-form" class="dg-row"&gt;
                &lt;input type="text" id="player-name" placeholder="Player name" maxlength="20" autocomplete="off" /&gt;
                &lt;button type="submit" class="dg-btn"&gt;Add&lt;/button&gt;
              &lt;/form&gt;
              &lt;ul id="player-list"&gt;&lt;/ul&gt;
              &lt;p id="no-players" class="dg-muted"&gt;No players added yet.&lt;/p&gt;

              &lt;h2&gt;Course size&lt;/h2&gt;
              &lt;div class="dg-options"&gt;
                &lt;label&gt;&lt;input type="radio" name="course-size" value="9" checked /&gt; 9 holes&lt;/label&gt;
                &lt;label&gt;&lt;input type="radio" name="course-size" value="18" /&gt; 18 holes&lt;/label&gt;
                &lt;label&gt;&lt;input type="radio" name="course-size" value="custom" /&gt; Custom&lt;/label&gt;
              &lt;/div&gt;
              &lt;input type="number" id="custom-holes" min="1" max="99" value="12" hidden /&gt;

              &lt;label class="dg-par-default"&gt;
                Default par
                &lt;input type="number" id="default-par" min="2" max="9" value="3" /&gt;
              &lt;/label&gt;

              &lt;button id="start-round" class="dg-btn dg-btn-primary" disabled&gt;Start round&lt;/button&gt;
            &lt;/section&gt;

            &lt;!-- Scoring --&gt;
            &lt;section id="play" hidden&gt;
              &lt;div class="dg-hole-nav"&gt;
                &lt;button id="prev-hole" class="dg-icon-btn" aria-label="Previous hole"&gt;&amp;laquo;&lt;/button&gt;
                &lt;div&gt;
                  &lt;div class="dg-hole-title"&gt;Hole &lt;span id="hole-number"&gt;1&lt;/span&gt; / &lt;span id="hole-count"&gt;9&lt;/span&gt;&lt;/div&gt;
                  &lt;div class="dg-par"&gt;
                    Par
                    &lt;button id="par-minus" class="dg-small-btn" aria-label="Decrease par"&gt;&amp;minus;&lt;/button&gt;
                    &lt;span id="par-value"&gt;3&lt;/span&gt;
                    &lt;button id="par-plus" class="dg-small-btn" aria-label="Increase par"&gt;+&lt;/button&gt;
                  &lt;/div&gt;
                &lt;/div&gt;
                &lt;button id="next-hole" class="dg-icon-btn" aria-label="Next hole"&gt;&amp;raquo;&lt;/button&gt;
              &lt;/div&gt;

              &lt;div class="dg-player-card"&gt;
                &lt;div class="dg-player-nav"&gt;
                  &lt;button id="prev-player" class="dg-arrow" aria-label="Previous player"&gt;&amp;larr;&lt;/button&gt;
                  &lt;div id="player-current" class="dg-player-name"&gt;&lt;/div&gt;
                  &lt;button id="next-player" class="dg-arrow" aria-label="Next player"&gt;&amp;rarr;&lt;/button&gt;
                &lt;/div&gt;

                &lt;div class="dg-score"&gt;
                  &lt;button id="score-minus" class="dg-score-btn" aria-label="Decrease score"&gt;&amp;minus;&lt;/button&gt;
                  &lt;div&gt;
                    &lt;div id="score-value" class="dg-score-value"&gt;3&lt;/div&gt;
                    &lt;div id="score-label" class="dg-score-label"&gt;Par&lt;/div&gt;
                  &lt;/div&gt;
                  &lt;button id="score-plus" class="dg-score-btn" aria-label="Increase score"&gt;+&lt;/button&gt;
                &lt;/div&gt;

                &lt;div id="player-total" class="dg-muted"&gt;&lt;/div&gt;
                &lt;div id="player-dots" class="dg-dots"&gt;&lt;/div&gt;
              &lt;/div&gt;

              &lt;div class="dg-actions"&gt;
                &lt;button id="show-card" class="dg-btn"&gt;Score card&lt;/button&gt;
                &lt;button id="new-round" class="dg-btn dg-btn-danger"&gt;New round&lt;/button&gt;
              &lt;/div&gt;
            &lt;/section&gt;

            &lt;!-- Score card --&gt;
            &lt;section id="card" hidden&gt;
              &lt;div class="dg-table-wrap"&gt;
                &lt;table id="scorecard"&gt;&lt;/table&gt;
              &lt;/div&gt;
              &lt;div class="dg-actions"&gt;
                &lt;button id="back-to-play" class="dg-btn dg-btn-primary"&gt;Back to scoring&lt;/button&gt;
              &lt;/div&gt;
            &lt;/section&gt;</code></pre>
        """),
        ("Step 2: The CSS", """
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            [hidden] {
                display: none !important;
            }

            h1 {
                color: #2e9e5b;
                text-align: center;
            }

            button {
                padding: 8px 16px;
                font-size: 18px;
            }

            button:disabled {
                opacity: 0.35;
            }

            .dg-muted {
                color: #777777;
            }

            /* Setup */

            #player-form {
                display: flex;
                gap: 8px;
            }

            #player-form input {
                flex: 1;
                padding: 8px;
                font-size: 18px;
            }

            #player-list li {
                display: flex;
                justify-content: space-between;
                margin: 4px 0;
            }

            .dg-small-btn {
                padding: 0 10px;
            }

            .dg-options label,
            .dg-par-default {
                display: block;
                margin: 8px 0;
            }

            #start-round {
                margin-top: 16px;
            }

            /* Play */

            #play,
            #card {
                text-align: center;
            }

            .dg-hole-nav,
            .dg-player-nav,
            .dg-score {
                display: flex;
                justify-content: space-between;
                align-items: center;
            }

            .dg-hole-title,
            .dg-player-name {
                font-size: 24px;
                font-weight: bold;
            }

            .dg-player-nav {
                margin-top: 24px;
            }

            .dg-score {
                justify-content: center;
                gap: 32px;
            }

            .dg-score-btn {
                width: 60px;
                height: 60px;
                font-size: 32px;
            }

            .dg-score-value {
                font-size: 64px;
                font-weight: bold;
            }

            .dg-pending {
                color: #aaaaaa;
            }

            .dg-under {
                color: #1e7b3c;
            }

            .dg-over {
                color: #b02a2a;
            }

            .dg-dots {
                display: flex;
                justify-content: center;
                gap: 8px;
            }

            .dg-dot {
                width: 18px;
                height: 18px;
                padding: 0;
                border: 2px solid #2e9e5b;
                border-radius: 50%;
                background-color: white;
            }

            .dg-dot-done {
                background-color: #2e9e5b;
            }

            .dg-dot-active {
                outline: 3px solid #c98a00;
            }

            .dg-actions {
                display: flex;
                justify-content: center;
                gap: 8px;
                margin-top: 24px;
            }

            /* Score card */

            .dg-table-wrap {
                overflow-x: auto;
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th,
            td {
                padding: 6px;
                border: 1px solid #cccccc;
            }

            tbody td {
                cursor: pointer;
            }

            tfoot td {
                font-weight: bold;
            }</code></pre>
            <p>The first rule is important. <code>hidden</code> sets <code>display: none</code>. But a CSS rule such as <code>display: flex</code> on the same element wins over it, and the element shows. <code>[hidden] { display: none !important; }</code> makes <code>hidden</code> always win.</p>
        """),
        ("Step 3: Save in the browser", """
            <p><code>localStorage</code> keeps text in the browser, with a name that you select. The text stays after you close the page. <code>JSON.stringify</code> changes the state object into text, and <code>JSON.parse</code> changes it back:</p>
            <pre><code class="language-javascript">function saveState() {
                try {
                    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
                } catch (error) {
                    // Not saved, but the app still works until the page is closed.
                }
            }

            function loadState() {
                try {
                    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
                    if (saved &amp;&amp; Array.isArray(saved.players) &amp;&amp; Array.isArray(saved.scores)) {
                        return saved;
                    }
                } catch (error) {
                    // Fall through and start fresh.
                }
                return newState();
            }

            let state = loadState();</code></pre>
            <p>Two types of errors can occur, and the code handles the two:</p>
            <ul>
                <li>Some browsers turn storage off, for example in private windows. Then <code>localStorage</code> throws an error. With <code>try</code>/<code>catch</code>, the app continues to work, but it does not keep the data.</li>
                <li>The saved text can have errors, or come from an older version of the app. <code>JSON.parse</code> throws an error on broken text. Text from a different app can crash <code>render()</code> later. For this reason, the code makes sure that the text has the necessary parts before it uses it. If not, it starts again with an empty state.</li>
              </ul>
            <p><code>localStorage.getItem</code> gives <code>null</code> when there is no saved text. <code>JSON.parse(null)</code> is <code>null</code>. For this reason, a first visit also starts with an empty state.</p>
        """),
        ("Step 4: Add players with a form", """
            <p>The player name box and the Add button are in a <code>&lt;form&gt;</code>. For this reason, Enter also adds a player. A form usually sends the page to a server and reloads it. <code>event.preventDefault()</code> stops that:</p>
            <pre><code class="language-javascript">function addPlayer(event) {
                event.preventDefault();

                const name = playerNameInput.value.trim();
                if (name === "") {
                    return;
                }
                state.players.push(name);
                playerNameInput.value = "";
                playerNameInput.focus();
                changed();
            }

            playerForm.addEventListener("submit", addPlayer);</code></pre>
            <p>The code builds each item of the list with <code>createElement</code>. It sets the names with <code>textContent</code>. For this reason, a name such as <code>&lt;b&gt;Bo&lt;/b&gt;</code> shows as text, not as HTML. Each item has a remove button. <code>splice(index, 1)</code> removes one item at that position from an array:</p>
            <pre><code class="language-javascript">state.players.forEach(function (name, index) {
                const item = document.createElement("li");
                const nameText = document.createElement("span");
                nameText.textContent = name;

                const removeButton = document.createElement("button");
                removeButton.type = "button";
                removeButton.className = "dg-small-btn";
                removeButton.textContent = "×";
                removeButton.setAttribute("aria-label", "Remove " + name);
                removeButton.addEventListener("click", function () {
                    state.players.splice(index, 1);
                    changed();
                });

                item.append(nameText, removeButton);
                playerList.appendChild(item);
            });</code></pre>
            <p>The button shows only "×". For this reason, <code>aria-label</code> gives it a name for screen readers.</p>
        """),
        ("Step 5: Start a round", """
            <pre><code class="language-javascript">function startRound() {
                const holes = selectedHoleCount();
                const par = clamp(parseInt(defaultParInput.value, 10) || 3, 2, 9);

                state.holes = holes;
                state.par = Array(holes).fill(par);
                state.scores = state.players.map(function () {
                    return Array(holes).fill(null);
                });
                state.hole = 0;
                state.player = 0;
                state.view = "play";
                changed();
            }</code></pre>
            <p><code>Array(9).fill(3)</code> makes <code>[3, 3, 3, 3, 3, 3, 3, 3, 3]</code>. <code>map</code> makes one empty score list for each player. Values in a number box are text, and the user can type all characters. For this reason, the code uses <code>parseInt</code>, and <code>clamp()</code> keeps the result in the permitted range. <code>|| 3</code> uses 3 when <code>parseInt</code> gives <code>NaN</code>.</p>
            <p>A CSS selector finds the selected radio button, <code>input[name='course-size']:checked</code>.</p>
        """),
        ("Step 6: The play view", """
            <p><code>render()</code> shows the correct section, and runs the drawing function for that view:</p>
            <pre><code class="language-javascript">function render() {
                for (const name in views) {
                    views[name].hidden = name !== state.view;
                }

                if (state.view === "setup") {
                    renderSetup();
                } else if (state.view === "play") {
                    renderPlay();
                } else {
                    renderCard();
                }
            }</code></pre>
            <p>Before you write a score, the play view shows par in gray. Par is the most usual score. For this reason, for most players, you only push "next". When you go to the next player, the code saves the score on the screen:</p>
            <pre><code class="language-javascript">function nextPlayer() {
                setCurrentScore(currentScore());

                if (state.player &lt; state.players.length - 1) {
                    state.player++;
                } else if (state.hole &lt; state.holes - 1) {
                    state.player = 0;
                    state.hole++;
                }
                changed();
            }</code></pre>
            <p><code>currentScore()</code> gives the saved score, or par if there is no saved score. The name of the score comes from a table, with the difference to par as the key:</p>
            <pre><code class="language-javascript">const SCORE_NAMES = {
                "-3": "Albatross",
                "-2": "Eagle",
                "-1": "Birdie",
                "0": "Par",
                "1": "Bogey",
                "2": "Double bogey",
                "3": "Triple bogey"
            };</code></pre>
            <p><code>SCORE_NAMES[diff]</code> also works with the number <code>-1</code>, because object keys are always text. <code>-1</code> becomes <code>"-1"</code>. For differences that are not in the table, <code>||</code> uses text such as <code>+4</code>.</p>
        """),
        ("Step 7: The score card table", """
            <p>You can build a table with <code>createTHead()</code>, <code>createTBody()</code>, <code>insertRow()</code> and <code>insertCell()</code>. This is shorter than <code>createElement</code> for each part. Each score cell has a click listener that opens that player and hole in the play view:</p>
            <pre><code class="language-javascript">cell.addEventListener("click", function () {
                state.hole = hole;
                state.player = player;
                state.view = "play";
                changed();
            });</code></pre>
            <p>The total par row adds all the pars with <code>reduce</code>. It goes through an array and builds one value:</p>
            <pre><code class="language-javascript">state.par.reduce(function (sum, par) {
                return sum + par;
            }, 0);</code></pre>
        """),
        ("Step 8: Keyboard and new round", """
            <p>In the play view, the arrow keys move between players and change the score. The code skips the keys while the user types in a box. <code>preventDefault()</code> stops the scroll of the page with the arrows:</p>
            <pre><code class="language-javascript">function onKey(event) {
                if (state.view !== "play" || event.target.tagName === "INPUT") {
                    return;
                }
                const actions = {
                    ArrowRight: nextPlayer,
                    ArrowLeft: prevPlayer,
                    ArrowUp: function () { changeScore(1); },
                    ArrowDown: function () { changeScore(-1); }
                };
                if (actions[event.key]) {
                    event.preventDefault();
                    actions[event.key]();
                }
            }</code></pre>
            <p>"New round" asks first with <code>confirm()</code>, because it removes all the scores. It keeps the players, because the same people often play again.</p>
        """),
    ],
    "test": [
        "Add two players, and add an empty name. Start a 9 hole round.",
        "Push + one time for the first player (Bogey), and then push → two times. Make sure that you are on hole 2.",
        "Reload the page. Make sure that you are on hole 2 with the same scores.",
        "Open the score card. Click a score to go to it.",
        "In the console, run <code>localStorage.setItem(\"discgolf-scorecard\", \"broken\")</code> and reload. Make sure that the app starts with an empty state, and does not crash.",
        "Look at the saved state in the developer tools, in <strong>Application</strong> (Chrome) or <strong>Storage</strong> (Firefox), and then <strong>Local Storage</strong>.",
    ],
    "try": [
        "Make it possible to give the course a name. Show the name on the score card.",
        "Save complete rounds in a list in <code>localStorage</code>, and show a history.",
        "Show the best and the worst hole of each player on the score card.",
    ],
}
