"""The tutorial for discgolf. Build it with: python3 _scripts/make-tutorial.py discgolf"""

SPEC = {
    "slug": "discgolf", "number": "02", "title": "Disc golf score card",
    "chapter": "12", "chapter_title": "Novelty games",
    "keywords": ["javascript", "state", "render", "localStorage", "json", "form", "preventDefault", "table", "createElement", "keyboard", "views"],
    "open": "<a href=\"/assets/tutorials/discgolf.html\">Open the finished page</a>",
    "keep_finished": True,
    "intro": [
        "A score card for a round of disc golf, made for a phone. Add players, choose the number of holes, and enter scores one player and one hole at a time. You can look at the whole card as a table. Nothing is lost if you close the browser in the middle of a round.",
        "This is the biggest app so far, but it is built from one simple idea, which keeps it under control.",
    ],
    "steps": [
        ("The idea: one state object, one render function", """
            <p>Everything the app knows is in one object:</p>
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
            <p>And every button follows the same pattern:</p>
              <ol>
                <li>Change the state.</li>
                <li>Call <code>changed()</code>, which saves the state and draws the page again from it.</li>
              </ol>
            <pre><code class="language-javascript">function changed() {
                saveState();
                render();
            }</code></pre>
            <p>The buttons never change the page directly. Only <code>render()</code> does that. So the page always shows what is in the state, and to find a bug you only have to ask: is the state wrong, or is the drawing wrong?</p>
            <p>The state uses index numbers. <code>scores[1][0]</code> is the second player's score on the first hole. <code>null</code> means "not entered yet", which is different from any real score.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>discgolf.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The HTML has three <code>&lt;section&gt;</code>s, one per view, and only one of them is shown at a time. The two that aren't shown have the <code>hidden</code> attribute.</p>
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
            <p>The first rule is important. <code>hidden</code> works by setting <code>display: none</code>, but a CSS rule like <code>display: flex</code> on the same element wins over it, and the element shows anyway. <code>[hidden] { display: none !important; }</code> makes <code>hidden</code> always win.</p>
        """),
        ("Step 3: Saving in the browser", """
            <p><code>localStorage</code> stores text in the browser, under a name you choose, and keeps it after the page is closed. <code>JSON.stringify</code> turns the state object into text, and <code>JSON.parse</code> turns it back:</p>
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
            <p>Two kinds of things can go wrong, and we handle both:</p>
            <ul>
                <li>Some browsers turn storage off, for example in private windows, and then <code>localStorage</code> throws an error. With <code>try</code>/<code>catch</code> the app still works, it just doesn't remember.</li>
                <li>What we load may be broken, or saved by an older version of the app. <code>JSON.parse</code> throws on broken text. Text that isn't ours could crash <code>render()</code> later, so we check that it has the parts we need before using it, and otherwise start fresh.</li>
              </ul>
            <p><code>localStorage.getItem</code> gives <code>null</code> when nothing is saved, and <code>JSON.parse(null)</code> is <code>null</code>, so a first visit also starts fresh.</p>
        """),
        ("Step 4: Setup: adding players with a form", """
            <p>The player name box and the Add button are in a <code>&lt;form&gt;</code>. That gives us Enter to add a player for free. A form normally sends the page to a server and reloads it, so we stop that with <code>event.preventDefault()</code>:</p>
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
            <p>Drawing the list builds each item with <code>createElement</code>. Names are set with <code>textContent</code>, so a name like <code>&lt;b&gt;Bo&lt;/b&gt;</code> shows as text and not as HTML. Each item gets a remove button. <code>splice(index, 1)</code> removes one item at that position from an array:</p>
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
            <p>The button shows only "×", so <code>aria-label</code> gives it a name that screen readers can read out.</p>
        """),
        ("Step 5: Starting a round", """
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
            <p><code>Array(9).fill(3)</code> makes <code>[3, 3, 3, 3, 3, 3, 3, 3, 3]</code>. <code>map</code> makes one empty score list per player. Values typed into a number box are still text, and the user can type anything, so we use <code>parseInt</code> and keep the result inside the allowed range with <code>clamp()</code>. <code>|| 3</code> uses 3 when <code>parseInt</code> gives <code>NaN</code>.</p>
            <p>The selected radio button is found with a CSS selector: <code>input[name='course-size']:checked</code>.</p>
        """),
        ("Step 6: The play view", """
            <p><code>render()</code> shows the right section and calls the drawing function for that view:</p>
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
            <p>Before a score is entered, the play view shows par in grey. Par is the most likely score, so for most players you only need to press "next". Moving on saves the shown score:</p>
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
            <p><code>currentScore()</code> gives the saved score, or par if nothing is saved. The score's name comes from a lookup table, keyed by the difference to par:</p>
            <pre><code class="language-javascript">const SCORE_NAMES = {
                "-3": "Albatross",
                "-2": "Eagle",
                "-1": "Birdie",
                "0": "Par",
                "1": "Bogey",
                "2": "Double bogey",
                "3": "Triple bogey"
            };</code></pre>
            <p><code>SCORE_NAMES[diff]</code> works with the number <code>-1</code> too, because object keys are always text and <code>-1</code> becomes <code>"-1"</code>. For differences that aren't in the table, <code>||</code> falls back to text like <code>+4</code>.</p>
        """),
        ("Step 7: The score card table", """
            <p>A table can be built with <code>createTHead()</code>, <code>createTBody()</code>, <code>insertRow()</code> and <code>insertCell()</code>, which is shorter than <code>createElement</code> for each part. Each score cell gets a click listener that opens that player and hole in the play view:</p>
            <pre><code class="language-javascript">cell.addEventListener("click", function () {
                state.hole = hole;
                state.player = player;
                state.view = "play";
                changed();
            });</code></pre>
            <p>The total par row adds up all the pars with <code>reduce</code>, which goes through an array and builds one value:</p>
            <pre><code class="language-javascript">state.par.reduce(function (sum, par) {
                return sum + par;
            }, 0);</code></pre>
        """),
        ("Step 8: Keyboard and new round", """
            <p>In the play view, the arrow keys move between players and change the score. We skip the keys while the user is typing in a box, and <code>preventDefault()</code> stops the arrows from also scrolling the page:</p>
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
            <p>"New round" asks first with <code>confirm()</code>, because it throws away all the scores. It keeps the players, since the same people often play again.</p>
        """),
    ],
    "test": [
        "Add two players, and try an empty name. Start a 9 hole round.",
        "Press + once for the first player (Bogey), then → twice. You are on hole 2.",
        "Reload the page. You are still on hole 2 with the same scores.",
        "Open the score card. Click a score to jump to it.",
        "In the console, run <code>localStorage.setItem(\"discgolf-scorecard\", \"broken\")</code> and reload. The app should start fresh instead of crashing.",
        "Look at the saved state in the developer tools under <strong>Application</strong> (Chrome) or <strong>Storage</strong> (Firefox), then <strong>Local Storage</strong>.",
    ],
    "try": [
        "Let the user name the course, and show the name on the score card.",
        "Save finished rounds in a list in <code>localStorage</code> and show a history.",
        "Show each player's best and worst hole on the score card.",
    ],
}
