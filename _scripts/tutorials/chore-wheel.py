"""The tutorial for chore-wheel. Build it with: python3 _scripts/make-tutorial.py chore-wheel"""

SPEC = {
    "slug": "chore-wheel", "number": "06", "title": "Chore wheel",
    "chapter": "13", "chapter_title": "Novelty games",
    "keywords": ["javascript", "game", "canvas", "wheel", "css transition", "rotate", "angles", "textContent", "form"],
    "keep_finished": True,
    "intro": [
        "Add chores and people, and spin the wheel. The names around it show the chore for each person. The chores are slices of color on a canvas. The wheel spins with a CSS transition. When it stops, each person receives the slice that their name points at.",
        "The difficult part is to calculate the slice below each name. That uses a little mathematics with angles.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>chore-wheel.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Chore wheel&lt;/h1&gt;

            &lt;form id="chore-form" autocomplete="off"&gt;
              &lt;input type="text" id="choreInput" placeholder="A chore" aria-label="Chore"&gt;
              &lt;button type="submit"&gt;Add chore&lt;/button&gt;
            &lt;/form&gt;
            &lt;form id="person-form" autocomplete="off"&gt;
              &lt;input type="text" id="personInput" placeholder="A person" aria-label="Person"&gt;
              &lt;button type="submit"&gt;Add person&lt;/button&gt;
            &lt;/form&gt;

            &lt;div id="wheel-container"&gt;
              &lt;canvas id="wheel" width="300" height="300"&gt;&lt;/canvas&gt;
              &lt;div id="names-container"&gt;&lt;/div&gt;
            &lt;/div&gt;

            &lt;button type="button" id="spinButton"&gt;Spin the wheel&lt;/button&gt;
            &lt;p id="result" aria-live="polite"&gt;&lt;/p&gt;

            &lt;div class="lists"&gt;
              &lt;div&gt;
                &lt;h2&gt;Chores&lt;/h2&gt;
                &lt;ul id="choreList"&gt;&lt;/ul&gt;
              &lt;/div&gt;
              &lt;div&gt;
                &lt;h2&gt;People&lt;/h2&gt;
                &lt;ul id="peopleList"&gt;&lt;/ul&gt;
              &lt;/div&gt;
            &lt;/div&gt;</code></pre>
            <p>The two input rows are forms, so Enter adds an item. The names go in <code>names-container</code>, on top of the wheel. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                max-width: 450px;
                text-align: center;
            }

            form {
                display: flex;
                gap: 8px;
                margin-top: 8px;
            }

            form input {
                flex: 1;
                padding: 8px;
                font-size: 16px;
            }

            button {
                padding: 8px 16px;
                font-size: 16px;
            }

            /* The names are placed around the wheel with position: absolute,
               measured from the wheel container. */
            #wheel-container {
                position: relative;
                width: min(300px, 100% - 80px);
                margin: 40px auto 30px;
            }

            #wheel {
                display: block;
                width: 100%;
                border-radius: 50%;
            }

            .name-label {
                position: absolute;
                transform: translate(-50%, -50%);
                font-weight: bold;
                white-space: nowrap;
            }

            #result {
                font-size: 18px;
                white-space: pre-line;
            }

            .lists {
                display: flex;
                gap: 16px;
                text-align: left;
            }

            .lists &gt; div {
                flex: 1;
            }

            ul {
                list-style: none;
                padding: 0;
            }

            li {
                margin-bottom: 6px;
            }

            .remove {
                margin-right: 8px;
                padding: 0 8px;
            }</code></pre>
            <p><code>#wheel-container</code> has <code>position: relative</code>, and the name labels in it have <code>position: absolute</code>. For this reason, <code>left: 50%; top: 0%</code> starts at the corner of the container. <code>transform: translate(-50%, -50%)</code> moves each label back by half its size. For this reason, the middle of the label is at the point, not its corner.</p>
        """),
        ("Step 2: Angles on a screen", """
            <p>On a canvas and in CSS, 0° points <strong>right</strong>. Angles go <strong>clockwise</strong>, because y counts downward. For this reason, 90° points down and -90° points up.</p>
        """),
        ("Step 3: Draw the wheel", """
            <p>Each chore is a slice. With 4 chores, each slice is 360 / 4 = 90°. To draw a slice, start in the center, and go along the edge with <code>arc</code>. Then go back to the center:</p>
            <pre><code class="language-javascript">const sliceAngle = 2 * Math.PI / chores.length;

            chores.forEach(function (chore, i) {
                ctx.beginPath();
                ctx.moveTo(center, center);
                ctx.arc(center, center, center, i * sliceAngle, (i + 1) * sliceAngle);
                ctx.closePath();
                ctx.fillStyle = COLORS[i % COLORS.length];
                ctx.fill();
                ctx.stroke();
                ...
            });</code></pre>
            <p><code>arc</code> uses radians. A full turn is <code>2 * Math.PI</code>. If there are more chores than colors, <code>i % COLORS.length</code> starts the colors again.</p>
            <p>The text goes along the slice. The code turns the canvas to the middle of the slice. It writes from the center outward, with the end of the text near the edge (<code>textAlign = "right"</code>):</p>
            <pre><code class="language-javascript">ctx.save();
            ctx.translate(center, center);
            ctx.rotate(i * sliceAngle + sliceAngle / 2);
            ctx.textAlign = "right";
            ctx.fillText(chore, center - 30, 5);
            ctx.restore();</code></pre>
        """),
        ("Step 4: Names around the wheel", """
            <p>The people are at equal distances around the wheel, from the top:</p>
            <pre><code class="language-javascript">function personAngle(index) {
                return index * 360 / people.length - 90;
            }</code></pre>
            <p>With 3 people, that is -90° (top), 30° (lower right) and 150° (lower left). The code puts each name with cos and sin, in percent of the container. For this reason, it follows the wheel when the page is narrow:</p>
            <pre><code class="language-javascript">const radians = personAngle(i) * Math.PI / 180;
            label.style.left = (50 + Math.cos(radians) * 57) + "%";
            label.style.top = (50 + Math.sin(radians) * 57) + "%";</code></pre>
            <p>50% is the center. The edge of the wheel is 50% from the center, so 57% puts the names immediately outside it.</p>
        """),
        ("Step 5: Lists that are safe for all text", """
            <p>The lists show the text of the user, with a remove button. The code builds them with <code>createElement</code>. It adds the text with <code>append</code>, which always adds text as text:</p>
            <pre><code class="language-javascript">const li = document.createElement("li");
            const button = document.createElement("button");
            button.type = "button";
            button.className = "remove";
            button.textContent = "X";
            button.addEventListener("click", function () {
                remove(index);
            });
            li.append(button, item);</code></pre>
            <p>The first version built the list from pieces of HTML text, <code>li.innerHTML = "&lt;button&gt;X&lt;/button&gt; " + item</code>. Then a chore with the name <code>&lt;img src=x onerror=alert(1)&gt;</code> ran code on the page. Here it shows as text.</p>
        """),
        ("Step 6: Spin with CSS", """
            <p>The canvas itself turns with a CSS <code>transform</code>. With a <code>transition</code>, the browser animates the change smoothly. <code>ease-out</code> makes it slow down at the end, as a real wheel:</p>
            <pre><code class="language-javascript">const extra = Math.floor(Math.random() * 360);
            wheel.style.transition = "transform " + SPIN_TIME + "ms ease-out";
            wheel.style.transform = "rotate(" + (rotation + TURNS * 360 + extra) + "deg)";</code></pre>
            <p>It turns 10 full turns plus a random extra angle, from its current position. When it stops, the code sets the same angle without the 10 turns, and without a transition. It looks exactly the same, but the numbers stay small:</p>
            <pre><code class="language-javascript">rotation = (rotation + extra) % 360;
            wheel.style.transition = "none";
            wheel.style.transform = "rotate(" + rotation + "deg)";</code></pre>
        """),
        ("Step 7: The chore for each person", """
            <p>The wheel turned <code>rotation</code> degrees clockwise. A person is at a fixed angle on the screen. Which part of the wheel is below the person now? Before the spin, it was <code>rotation</code> degrees <strong>before</strong> the person, counter-clockwise. For this reason, the code turns the angle of the person back by the rotation. Then it finds the slice of that angle:</p>
            <pre><code class="language-javascript">function choreAt(angle) {
                const sliceSize = 360 / chores.length;
                const onWheel = ((angle - rotation) % 360 + 360) % 360;
                return chores[Math.floor(onWheel / sliceSize)];
            }</code></pre>
            <p><code>% 360</code> keeps the angle in one turn. But in JavaScript, <code>%</code> of a negative number is negative. <code>-90 % 360</code> is <code>-90</code>. Add 360 and use <code>% 360</code> again, and the result is always 0 to 359.</p>
            <p>For example, there are 4 chores (90° each), and the wheel turned 37°. The person at the top is at -90°. -90 - 37 = -127, which is 233° on the wheel, in slice 2 (180°-270°). This is the code that shows the result:</p>
            <pre><code class="language-javascript">resultText.textContent = people.map(function (person, i) {
                return person + ": " + choreAt(personAngle(i));
            }).join("\\n");</code></pre>
        """),
    ],
    "test": [
        "Spin with no chores, and with no people.",
        "Add four chores and three people, and spin. Make sure that the chore for each name is the slice that the name points at.",
        "Add or remove an item while the wheel spins. Make sure that nothing changes.",
        "Add a chore with the name <code>&lt;b&gt;Dishes&lt;/b&gt;</code>. Make sure that it shows with the tags as text.",
    ],
    "try": [
        "Save the chores and people in <code>localStorage</code>, so the list is there next week.",
        "Add a pointer at the top, and select one chore, not one for each person.",
        "Make the slices for some chores larger, so they come up more often.",
    ],
}
