"""The tutorial for eliza. Build it with: python3 _scripts/make-tutorial.py eliza"""

SPEC = {
    "slug": "eliza", "number": "01", "title": "Eliza",
    "chapter": "13", "chapter_title": "Novelty games",
    "keywords": ["javascript", "eliza", "chatbot", "weizenbaum", "parser", "recursion", "pattern matching", "backtracking", "class", "history"],
    "open": "<a href=\"/assets/tutorials/eliza.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "Joseph Weizenbaum wrote ELIZA at MIT between 1964 and 1966. It was one of the first programs that people had a conversation with. With a script called DOCTOR, it acts as a therapist. It changes your words into questions:",
        """<pre><code class="language-plaintext">&gt; MEN ARE ALL ALIKE.
IN WHAT WAY
&gt; THEY'RE ALWAYS BUGGING US ABOUT SOMETHING OR OTHER.
CAN YOU THINK OF A SPECIFIC EXAMPLE
&gt; WELL, MY BOYFRIEND MADE ME COME HERE.
YOUR BOYFRIEND MADE YOU COME HERE</code></pre>""",
        "The program does not understand the words. It looks for keywords, compares simple patterns and puts your words in a new sequence. This tutorial builds it as the 1966 paper by Weizenbaum describes it, with the original DOCTOR script. It is the largest tutorial in the series, but each part is small.",
    ],
    "steps": [
        ("The three parts", """
            <ol>
                <li><strong>The script</strong>. The DOCTOR rules as text, exactly as in the 1966 paper.</li>
                <li><strong>The program</strong>. It reads the script and uses it to answer. It has no information about therapy. With a different script, it is a different character.</li>
                <li><strong>The page</strong>. It shows the conversation, and sends your text to the program.</li>
              </ol>
        """),
        ("Step 1: The page", """
            <p>Make <code>eliza.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The conversation is a <code>div</code> with one <code>&lt;p&gt;</code> for each line. Below it is a form with a text box. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Eliza&lt;/h1&gt;
            &lt;p class="sub"&gt;Joseph Weizenbaum, MIT, 1966 &amp;mdash; running the DOCTOR script&lt;/p&gt;

            &lt;div id="log" aria-live="polite"&gt;&lt;/div&gt;

            &lt;form id="form" autocomplete="off"&gt;
              &lt;input id="input" placeholder="Type here and press Enter" aria-label="Your message" autofocus&gt;
              &lt;button type="submit"&gt;Send&lt;/button&gt;
            &lt;/form&gt;</code></pre>
            <p>With <code>aria-live="polite"</code>, screen readers read each new line. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                color: #9fef9f;
                background-color: #101410;
                font-family: monospace;
                font-size: 16px;
            }

            .sub {
                color: #5f9f5f;
            }

            #log {
                min-height: 360px;
                max-height: 65vh;
                overflow-y: auto;
                padding: 16px;
                border: 1px solid #2a3a2a;
                background-color: #0a0d0a;
            }

            .line {
                margin: 0 0 10px;
            }

            .user {
                color: #e8e8c8;
            }

            .user::before {
                content: "&gt; ";
                color: #5f9f5f;
            }

            form {
                display: flex;
                gap: 8px;
                margin-top: 12px;
            }

            input,
            button {
                padding: 10px;
                border: 1px solid #9fef9f;
                color: inherit;
                background-color: #0a0d0a;
                font: inherit;
            }

            input {
                flex: 1;
            }</code></pre>
            <p><code>.user::before</code> puts <code>&gt; </code> in front of the lines of the user with CSS. For this reason, it is not part of the text.</p>
        """),
        ("Step 2: The script", """
            <p>The script is lists in lists, in brackets, in the style of the Lisp language. These are three entries:</p>
            <pre><code class="language-plaintext">(SORRY ((0) (PLEASE DON'T APOLIGIZE)
                (APOLOGIES ARE NOT NECESSARY) (WHAT FEELINGS
                DO YOU HAVE WHEN YOU APOLOGIZE) (I'VE TOLD YOU
                THAT APOLOGIES ARE NOT REQUIRED)))
            (DONT = DON'T)
            (REMEMBER 5
                ((0 YOU REMEMBER 0) (DO YOU OFTEN THINK OF 4)
                    (DOES THINKING OF 4 BRING ANYTHING ELSE TO MIND)
                    ...)</code></pre>
            <p>Each entry starts with a word:</p>
            <ul>
                <li><code>(DONT = DON'T)</code> only replaces a word. In the same way, <code>I</code> becomes <code>YOU</code> and <code>MY</code> becomes <code>YOUR</code>.</li>
                <li><code>(REMEMBER 5 ...)</code> is a keyword with rank 5. When a sentence has many keywords, the higher rank wins.</li>
                <li>After that come rules. Each rule is a pattern, and then answers to use in turn.</li>
              </ul>
            <p>In a pattern, <code>0</code> means "a number of words", and other numbers mean "exactly that number of words". The code compares patterns after it replaces the words. For this reason, if you type <code>I remember my dog</code>, ELIZA compares <code>YOU REMEMBER YOUR DOG</code>. <code>(0 YOU REMEMBER 0)</code> gives these parts:</p>
            <pre><code class="language-plaintext">part 1:              (0, here no words)
            part 2: YOU
            part 3: REMEMBER
            part 4: YOUR DOG     (0)</code></pre>
            <p>In an answer, a number puts that part back in. For this reason, <code>(DO YOU OFTEN THINK OF 4)</code> becomes <code>DO YOU OFTEN THINK OF YOUR DOG</code>.</p>
            <p>These are some special forms:</p>
            <ul>
                <li><code>(*WANT NEED)</code> agrees with one of the words in the list.</li>
                <li><code>(/FAMILY)</code> agrees with each word with the tag FAMILY, for example MOTHER or FATHER.</li>
                <li>The answer <code>(=WHAT)</code> means "use the rules of WHAT".</li>
                <li><code>(NEWKEY)</code> means "use the next keyword".</li>
              </ul>
            <p>All the script is a text in <code>doctor.js</code>, in backticks, so that it can have many lines:</p>
            <pre><code class="language-javascript">const DOCTOR_SCRIPT = `
            (HOW DO YOU DO.  PLEASE TELL ME YOUR PROBLEM)

            START

            (SORRY ((0) (PLEASE DON'T APOLIGIZE)
            ...
            `;</code></pre>
            <p>"APOLIGIZE" is an error in the original 1966 script. The code keeps it. The script is in a <code>.js</code> file, not a <code>.txt</code> file. When you open a page from disk, browsers do not permit <code>fetch</code> to read local files.</p>
        """),
        ("Step 3: Read the lists", """
            <p>First, the code changes the text into JavaScript arrays. It puts spaces around each bracket and divides the text at the spaces. For this reason, each bracket and word becomes a <strong>token</strong>:</p>
            <pre><code class="language-plaintext">"(DONT = DON'T)"  -&gt;  ["(", "DONT", "=", "DON'T", ")"]</code></pre>
            <p>Then <code>readOne()</code> reads one item. If the token is a word, it is the item. If it is <code>(</code>, the item is a list. Then <code>readOne()</code> runs <strong>itself</strong> to read each item in the list, until it arrives at <code>)</code>. The name of a function that runs itself is <strong>recursive</strong>. It is the natural method to read lists in lists, at all depths.</p>
            <pre><code class="language-javascript">function readOne() {
                const token = tokens[pos];
                pos++;

                if (token === ")") {
                    throw new Error('ELIZA script: unexpected ")"');
                }
                if (token !== "(") {
                    return token;
                }
                const list = [];
                while (tokens[pos] !== ")") {
                    if (pos &gt;= tokens.length) {
                        throw new Error('ELIZA script: missing ")"');
                    }
                    list.push(readOne());
                }
                pos++; // skip the ")"
                return list;
            }</code></pre>
            <p>All the calls share <code>pos</code>. For this reason, each call continues from the position where the last call stopped. Do this test in the console:</p>
            <pre><code class="language-javascript">readLists("(A (B C) D)")   // [["A", ["B", "C"], "D"]]</code></pre>
        """),
        ("Step 4: Understand the entries", """
            <p><code>parsePattern()</code> changes a pattern list into objects that are easy to compare:</p>
            <pre><code class="language-plaintext">0        { any: true }                    any number of words
            2        { count: 2 }                     exactly 2 words
            YOU      { word: "YOU" }                  this word
            (* A B)  { alternatives: ["A", "B"] }     one of these words
            (/FAM)   { tags: ["FAM"] }                a word tagged FAM</code></pre>
            <p><code>parseEntry()</code> reads one keyword. It takes the parts that are there, <code>= SUBSTITUTE</code>, a rank and <code>DLIST(/TAGS)</code>, in sequence. It moves <code>i</code> forward past each part. All the parts after that are rules. Each rule keeps <code>next</code>, the answer for the next time:</p>
            <pre><code class="language-javascript">entry.rules.push({
                pattern: parsePattern(isLink ? ["0"] : rule[0]),
                answers: isLink ? [rule] : rule.slice(1),
                next: 0
            });</code></pre>
            <p><code>parseScript()</code> puts it together. The first list is the greeting. The keywords go into an object, so <code>entries["SORRY"]</code> finds an entry immediately.</p>
        """),
        ("Step 5: Compare a pattern", """
            <p>This is the most important part of ELIZA. The difficult part is <code>0</code>, because the number of words for it is not known. In <code>(0 YOU ARE 0)</code>, the first <code>0</code> must take exactly the words before <code>YOU ARE</code>. The code finds that number only when the other part of the pattern agrees.</p>
            <p>The solution is to <strong>test</strong>. Give the <code>0</code> no words, and look if the other part agrees. If not, give it one word, then two, and so on. When a part does not fit, go back and test the next choice. The name of this is <strong>backtracking</strong>.</p>
            <pre><code class="language-javascript">function matchFrom(p, w) {
                if (p === pattern.length) {
                    return w === words.length; // done only if all words are used
                }
                const part = pattern[p];

                if (part.any) {
                    for (let n = 0; w + n &lt;= words.length; n++) {
                        parts[p] = words.slice(w, w + n);
                        if (matchFrom(p + 1, w + n)) {
                            return true;
                        }
                    }
                    return false;
                }
                ...
            }</code></pre>
            <p><code>p</code> is the position in the pattern, and <code>w</code> is the position in the words. At the end of the pattern, the pattern agrees only if the code also used all the words. The other types of part are simpler. <code>count</code> takes exactly that number of words. The other parts take exactly one word. The code keeps the words of each part in <code>parts</code>, so the answer can use them.</p>
            <pre><code class="language-javascript">match([{any:true}, {word:"YOU"}, {word:"ARE"}, {any:true}], ["I","THINK","YOU","ARE","NICE"], tagsOf)
            // [["I","THINK"], ["YOU"], ["ARE"], ["NICE"]]</code></pre>
        """),
        ("Step 6: Build the answer", """
            <p><code>reassemble()</code> goes through the answer. It copies words, and replaces numbers with that part of the match. <code>...</code> divides an array into separate items, so <code>push</code> adds each word:</p>
            <pre><code class="language-javascript">function reassemble(answer, parts) {
                const words = [];
                for (const atom of answer) {
                    if (/^\\d+$/.test(atom)) {
                        words.push(...(parts[Number(atom) - 1] || []));
                    } else {
                        words.push(atom);
                    }
                }
                return words;
            }</code></pre>
        """),
        ("Step 7: The response", """
            <p><code>respond()</code> follows the steps of Weizenbaum:</p>
              <ol>
                <li>Change the input to upper case. Change punctuation into separate words.</li>
                <li>Read the words. Replace words that have a substitute, for example <code>MY</code> with <code>YOUR</code>. Put keywords on the <strong>keystack</strong>. A keyword with a higher rank than the top goes first. The other keywords go last.</li>
                <li>If there is a keyword, a comma, period or BUT ends the sentence. If not, the code removes the words before it. For this reason, ELIZA answers the part of your text that has a keyword.</li>
                <li>Use the rules of the top keyword with <code>transform()</code>. The first rule whose pattern agrees gives the answer. Then <code>next</code> moves forward, so the same rule gives a different answer the next time.</li>
                <li>If a rule says <code>(=KEY)</code>, use the rules of KEY. If it says <code>(NEWKEY)</code>, use the next keyword on the stack.</li>
                <li>If nothing works, use the rules of the special keyword <code>NONE</code>, for example <code>I AM NOT SURE I UNDERSTAND YOU FULLY</code>.</li>
              </ol>
            <p>This is the code:</p>
            <pre><code class="language-javascript">let entry = keystack.shift();
            for (let guard = 0; entry &amp;&amp; guard &lt; 100; guard++) {
                const result = this.transform(entry, words);
                if (result.reply) {
                    return result.reply;
                }
                if (result.pre) {
                    words = result.pre;
                }
                entry = result.link ? entries[result.link] : keystack.shift();
            }</code></pre>
            <p><code>guard</code> stops the loop after 100 rounds. For this reason, two rules that point to each other cannot continue for all time.</p>
        """),
        ("Step 8: Memory", """
            <p>When the top keyword is <code>MY</code>, ELIZA also keeps a changed copy of the sentence. It uses the <code>MEMORY</code> rules in the script. Later, when you type a sentence without a keyword, it can use that copy:</p>
            <pre><code class="language-plaintext">&gt; WELL, MY BOYFRIEND MADE ME COME HERE.
            ...
            &gt; BULLIES.
            LETS DISCUSS FURTHER WHY YOUR BOYFRIEND MADE YOU COME HERE</code></pre>
            <p>The original used a memory only in each fourth answer. <code>this.limit</code> counts 1, 2, 3, 4, 1... When it is 4, ELIZA uses a memory. Because of this, ELIZA seemed to listen.</p>
        """),
        ("Step 9: The class", """
            <p>The program is a <code>class</code>. A class is a template for objects that have data and functions. <code>new Eliza(DOCTOR_SCRIPT)</code> runs the <code>constructor</code>, and gives an object with its own memory and rule counters:</p>
            <pre><code class="language-javascript">class Eliza {
                constructor(scriptText) {
                    this.script = parseScript(scriptText);
                    this.memory = [];
                    this.limit = 1;
                }

                greeting() {
                    return this.script.greeting;
                }

                respond(input) {
                    ...
                }
            }</code></pre>
            <p>In the class, <code>this</code> is the object itself. Two <code>new Eliza(...)</code> objects have two separate conversations.</p>
        """),
        ("Step 10: The page script", """
            <pre><code class="language-javascript">const eliza = new Eliza(DOCTOR_SCRIPT);

            function say(text, who) {
                const line = document.createElement("p");
                line.className = "line " + who;
                line.textContent = text;
                log.appendChild(line);
                log.scrollTop = log.scrollHeight;
            }

            function send(event) {
                event.preventDefault();

                const text = input.value.trim();
                if (text === "") {
                    return;
                }
                input.value = "";
                say(text.toUpperCase(), "user");

                setTimeout(function () {
                    say(eliza.respond(text), "eliza");
                }, 300);
            }

            form.addEventListener("submit", send);
            say(eliza.greeting(), "eliza");</code></pre>
            <p>When you set <code>scrollTop</code> to <code>scrollHeight</code>, the page scrolls to the bottom. For this reason, you can see the newest line. The answer waits 300 milliseconds with <code>setTimeout</code>. This is not necessary, but it feels as a conversation.</p>
            <p>The scripts go into the page in this sequence. First the script text, then the program, and then the page script. Each one uses parts of the one before.</p>
        """),
    ],
    "test": [
    ],
    "test_intro": """
            <p>Type the start of the famous conversation from the paper by Weizenbaum. Make sure that you receive these answers:</p>
            <pre><code class="language-plaintext">Men are all alike.                                   IN WHAT WAY
            They're always bugging us about something or other.  CAN YOU THINK OF A SPECIFIC EXAMPLE
            Well, my boyfriend made me come here.                YOUR BOYFRIEND MADE YOU COME HERE
            He says I'm depressed much of the time.              I AM SORRY TO HEAR YOU ARE DEPRESSED
            It's true. I am unhappy.                             DO YOU THINK COMING HERE WILL HELP YOU NOT TO BE UNHAPPY</code></pre>
            <p>Then type your own sentences. Find a keyword in <code>doctor.js</code>, to see the rule that answered. Type the same sentence three times. Make sure that the answers take turns.</p>
        """,
    "try": [
        "Add a keyword of your own to the script, for example <code>(CAT 5 ((0 CAT 0) (TELL ME MORE ABOUT YOUR CAT)))</code>.",
        "Write a new script for a different character, for example an angry shopkeeper. Load it, not DOCTOR.",
        "Read the paper by Weizenbaum, \"ELIZA - A Computer Program For the Study of Natural Language Communication Between Man and Machine\" (1966). It is short and easy to read.",
    ],
}
