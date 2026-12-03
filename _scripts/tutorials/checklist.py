"""The tutorial for checklist. Build it with: python3 _scripts/make-tutorial.py checklist"""

SPEC = {
    "slug": "checklist", "number": "03", "title": "Checklist",
    "page": "pages/tools/checklist.html",
    "chapter": "01", "chapter_title": "Everyday",
    "keywords": ["javascript", "checklist", "todo", "list", "localStorage", "JSON", "JSON.stringify", "JSON.parse", "createElement", "textContent", "innerHTML", "form", "submit", "preventDefault", "blur", "splice", "filter"],
    "open": "<a href=\"/assets/tutorials/checklist.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a checklist. You can add items, mark them as done, delete them, and remove all the items that you did. The browser keeps the list, so the list is there when you open the page again.",
        "The new subjects are data that the browser keeps with <code>localStorage</code>, and a list made from the state with <code>createElement</code>.",
    ],
    "steps": [
        ("The state", """
            <p>All the checklist is one list of objects:</p>
            <pre><code class="language-javascript">let items = [
                { text: "Buy milk", done: true },
                { text: "Water the plants", done: false }
            ];</code></pre>
            <p>This is the same as in the <a href="/tutorials/web/calculator/">calculator</a>. Each action changes the state. Then one function, <code>render()</code>, makes the page from the state. Here, each action also saves the state.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>checklist.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Checklist&lt;/h1&gt;

            &lt;div class="card"&gt;
              &lt;p class="label"&gt;Checklist&lt;/p&gt;

              &lt;button type="button" id="add"&gt;+ Add an item&lt;/button&gt;

              &lt;form id="form" hidden&gt;
                &lt;input type="text" id="new-item" maxlength="200" placeholder="What needs doing?" aria-label="New item" autocomplete="off"&gt;
              &lt;/form&gt;

              &lt;ul id="items"&gt;&lt;/ul&gt;

              &lt;p id="empty"&gt;Nothing here yet&lt;/p&gt;

              &lt;div id="footer" hidden&gt;
                &lt;span id="count"&gt;&lt;/span&gt;
                &lt;button type="button" id="clear"&gt;Clear done&lt;/button&gt;
              &lt;/div&gt;
            &lt;/div&gt;</code></pre>
            <p>At the start, the <code>&lt;ul&gt;</code> is empty. JavaScript fills it. The <code>hidden</code> attribute hides an element. In JavaScript, <code>element.hidden = true</code> hides the element, and <code>false</code> shows it. Add <code>[hidden] { display: none !important; }</code> to the CSS. Then a <code>display: flex</code> rule cannot show a hidden element again.</p>
            <p>The text field is in a <code>&lt;form&gt;</code>. When you push Enter in the field, the browser <em>submits</em> the form. The code does not have to listen for the Enter key.</p>
        """),
        ("Step 2: Save and load", """
            <p><code>localStorage</code> keeps text in the browser, also after a reload or a restart. It is for one site only, so other sites cannot read it. It can keep only text, so the code first changes the list into JSON text. These functions save and load the list:</p>
            <pre><code class="language-javascript">const STORAGE_KEY = "checklist-items";

            function save() {
                localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
            }

            function load() {
                try {
                    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
                    return Array.isArray(saved) ? saved : [];
                } catch (error) {
                    return [];
                }
            }

            let items = load();</code></pre>
            <p><code>JSON.stringify</code> changes the list into text, for example <code>[{"text":"Buy milk","done":true}]</code>. <code>JSON.parse</code> changes the text back into a list. The first time, there is no saved text, and <code>getItem</code> gives <code>null</code>. <code>JSON.parse(null)</code> is <code>null</code>, which is not an array, so the list starts as <code>[]</code>.</p>
            <p>If the saved text has an error, <code>JSON.parse</code> throws an error. Then <code>try</code> and <code>catch</code> also give an empty list, and the page continues to work.</p>
        """),
        ("Step 3: Build one item", """
            <p>Each item becomes an <code>&lt;li&gt;</code> with a checkbox, the text and a delete button. <code>document.createElement</code> makes a new element. <code>append</code> puts elements into an element. This function makes one item:</p>
            <pre><code class="language-javascript">function makeItem(item, index) {
                const li = document.createElement("li");
                if (item.done) {
                    li.classList.add("done");
                }

                const box = document.createElement("input");
                box.type = "checkbox";
                box.checked = item.done;
                box.addEventListener("change", function () { toggle(index); });

                const text = document.createElement("span");
                text.textContent = item.text;

                const label = document.createElement("label");
                label.append(box, text);

                const deleteButton = document.createElement("button");
                deleteButton.type = "button";
                deleteButton.className = "delete";
                deleteButton.textContent = "×";
                deleteButton.setAttribute("aria-label", "Delete " + item.text);
                deleteButton.addEventListener("click", function () { remove(index); });

                li.append(label, deleteButton);
                return li;
            }</code></pre>
            <p>The checkbox is in the <code>&lt;label&gt;</code>, so a click on the text also marks the box.</p>
            <p><strong>Why <code>textContent</code> and not <code>innerHTML</code>?</strong> The code <code>li.innerHTML = "&lt;span&gt;" + item.text + "&lt;/span&gt;"</code> is shorter. But then, if a user types <code>&lt;b&gt;today&lt;/b&gt;</code>, the text is bold. It is worse with <code>&lt;img src=x onerror=alert(1)&gt;</code>, because that text runs code. <code>textContent</code> always shows the text as the user typed it. Use it for all text that a user writes.</p>
        """),
        ("Step 4: Draw the list", """
            <p>This function makes the list from the state:</p>
            <pre><code class="language-javascript">function render() {
                list.textContent = "";   // remove the old items
                items.forEach(function (item, index) {
                    list.append(makeItem(item, index));
                });

                const done = items.filter(function (item) { return item.done; }).length;
                count.textContent = done + " of " + items.length + " done";
                clearButton.disabled = done === 0;
                footer.hidden = items.length === 0;
                showEmpty();
            }

            function showEmpty() {
                empty.hidden = items.length &gt; 0 || !form.hidden;
            }</code></pre>
            <p>When <code>textContent</code> is <code>""</code>, the list becomes empty. Then the code makes the list again from the state. To make all the list each time is simple. It is also sufficiently fast for a list of some hundred items.</p>
            <p><code>filter</code> makes a new list with only the items for which the function gives <code>true</code>. The <code>.length</code> of that list is the number of items that you did.</p>
        """),
        ("Step 5: The actions", """
            <p>These functions are the actions:</p>
            <pre><code class="language-javascript">function add(text) {
                items.push({ text: text, done: false });
                save();
                render();
            }

            function toggle(index) {
                items[index].done = !items[index].done;
                save();
                render();
            }

            function remove(index) {
                items.splice(index, 1);   // remove 1 item at index
                save();
                render();
            }

            function clearDone() {
                items = items.filter(function (item) { return !item.done; });
                save();
                render();
            }</code></pre>
            <p>Each action has the same three steps. It changes the state, saves it, and draws the list. <code>!</code> changes <code>true</code> into <code>false</code>, and <code>false</code> into <code>true</code>.</p>
        """),
        ("Step 6: The text field", """
            <p>"Add an item" hides itself and shows the text field. Enter adds the item and keeps the field open for the next item. Escape closes the field. This is the code for the text field:</p>
            <pre><code class="language-javascript">function openForm() {
                addButton.hidden = true;
                form.hidden = false;
                input.focus();
                showEmpty();
            }

            function closeForm() {
                input.value = "";
                form.hidden = true;
                addButton.hidden = false;
                showEmpty();
            }

            addButton.addEventListener("click", openForm);

            form.addEventListener("submit", function (event) {
                event.preventDefault();   // don't reload the page
                const text = input.value.trim();
                if (text !== "") {
                    add(text);
                    input.value = "";
                }
            });

            input.addEventListener("keydown", function (event) {
                if (event.key === "Escape") {
                    closeForm();
                }
            });

            input.addEventListener("blur", function () {
                if (input.value.trim() === "") {
                    closeForm();
                }
            });</code></pre>
            <p>Usually, a form sends its data to a server and loads a new page. <code>event.preventDefault()</code> stops this. <code>trim()</code> removes spaces at the start and the end. The code does not add an item with only spaces.</p>
            <p>The <code>blur</code> event occurs when the field loses the focus, for example when you click at a different location. Then an empty field closes automatically.</p>
            <p><strong>A bug that you must prevent.</strong> <code>openForm</code> and <code>closeForm</code> use <code>showEmpty()</code>, not <code>render()</code>. For example, the field is open and empty, and you click a checkbox.</p>
            <p>The browser first sends <code>blur</code> to the field, and then the click to the checkbox. If <code>closeForm</code> uses <code>render()</code>, the code makes the list again between these two events. A new checkbox replaces the checkbox that you clicked, and the click has no effect. Change only the parts that it is necessary to change.</p>
        """),
    ],
    "test": [
        "Add three items with Enter. Load the page again. Make sure that the items are on the list.",
        "Mark one item. Make sure that a line goes through it, and that the footer shows <code>1 of 3 done</code>. Push \"Clear done\". Make sure that the item goes away.",
        "Add an item with the text <code>&lt;b&gt;bold&lt;/b&gt;</code>. Make sure that it shows the tags as text, not as bold text.",
        "Push \"Add an item\", and then immediately a checkbox. Make sure that the field closes and the box has a mark.",
        "Delete all the items. Make sure that the text \"Nothing here yet\" shows again.",
        "Open the developer tools, and then the Application (or Storage) tab, Local Storage. You can see the saved JSON.",
    ],
    "try": [
        "Make it possible to change the text of an item with a double-click.",
        "Use the <code>draggable</code> attribute, so you can drag the items into a different sequence.",
        "Keep more than one list. Save each list with a different key.",
    ],
    "after": [
        ("More about the checklist", """
            <ul>
                <li><a href="/tools/checklist/">The checklist on this site</a></li>
                <li>To make an app that you can install, see <a href="/pwa/make-pwa/">Many apps at once</a>.</li>
                <li>To make a Firefox add-on, see <a href="/firefox-plugins/make-extension/">Many apps at once</a> in the Firefox notes.</li>
              </ul>
        """),
    ],
}
