"""The tutorial for eliza. Build it with: python3 _scripts/make-tutorial.py eliza"""

SPEC = {
    "slug": "eliza", "number": "01", "title": "Eliza",
    "chapter": "13", "chapter_title": "Novelty games",
    "keywords": ["javascript", "eliza", "chatbot", "weizenbaum", "parser", "recursion", "pattern matching", "backtracking", "class", "history"],
    "open": "<a href=\"/assets/tutorials/eliza.html\">Open the finished page</a>",
    "keep_finished": True,
    "intro": [
        "ELIZA was written by Joseph Weizenbaum at MIT between 1964 and 1966. It was one of the first programs you could have a conversation with. Running a script called DOCTOR, it acts like a therapist who turns what you say back into questions:",
        """<pre><code class="language-plaintext">&gt; MEN ARE ALL ALIKE.
IN WHAT WAY
&gt; THEY'RE ALWAYS BUGGING US ABOUT SOMETHING OR OTHER.
CAN YOU THINK OF A SPECIFIC EXAMPLE
&gt; WELL, MY BOYFRIEND MADE ME COME HERE.
YOUR BOYFRIEND MADE YOU COME HERE</code></pre>""",
        "The program doesn't understand anything. It looks for keywords, matches simple patterns and rearranges your words. This tutorial builds it the way Weizenbaum described it in his 1966 paper, running his original DOCTOR script. It is the biggest tutorial in the series, but each part is small.",
    ],
    "steps": [
        ("The three parts", """
            <ol>
                <li><strong>The script</strong>: the DOCTOR rules, written as text, exactly as published in 1966.</li>
                <li><strong>The program</strong>: reads the script and uses it to answer. It knows nothing about therapy. With another script it would be another character.</li>
                <li><strong>The page</strong>: shows the conversation and sends what you type to the program.</li>
              </ol>
        """),
        ("Step 1: The page", """
            <p>Create <code>eliza.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The conversation is a <code>div</code> that gets one <code>&lt;p&gt;</code> per line, and below it is a form with a text box.</p>
            <pre><code class="language-html">&lt;h1&gt;Eliza&lt;/h1&gt;
            &lt;p class="sub"&gt;Joseph Weizenbaum, MIT, 1966 &amp;mdash; running the DOCTOR script&lt;/p&gt;

            &lt;div id="log" aria-live="polite"&gt;&lt;/div&gt;

            &lt;form id="form" autocomplete="off"&gt;
              &lt;input id="input" placeholder="Type here and press Enter" aria-label="Your message" autofocus&gt;
              &lt;button type="submit"&gt;Send&lt;/button&gt;
            &lt;/form&gt;</code></pre>
            <p><code>aria-live="polite"</code> makes screen readers read out new lines when they are added.</p>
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
            <p><code>.user::before</code> puts <code>&gt; </code> in front of the user's lines with CSS, so it isn't part of the text.</p>
        """),
        ("Step 2: The script", """
            <p>The script is written as nested lists in brackets, the style of the Lisp language. Here are three entries:</p>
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
                <li><code>(DONT = DON'T)</code> only swaps a word. That is also how <code>I</code> becomes <code>YOU</code> and <code>MY</code> becomes <code>YOUR</code>.</li>
                <li><code>(REMEMBER 5 ...)</code> is a keyword with rank 5. A higher rank wins when a sentence has several keywords.</li>
                <li>After that come rules. Each rule is a pattern, followed by answers to use in turn.</li>
              </ul>
            <p>In a pattern, <code>0</code> means "any number of words" and other numbers mean "exactly that many words". Patterns are matched after the words have been swapped. So if you type <code>I remember my dog</code>, ELIZA matches <code>YOU REMEMBER YOUR DOG</code>, and <code>(0 YOU REMEMBER 0)</code> gives these parts:</p>
            <pre><code class="language-plaintext">part 1:              (0, here no words)
            part 2: YOU
            part 3: REMEMBER
            part 4: YOUR DOG     (0)</code></pre>
            <p>In an answer, a number puts that part back in, so <code>(DO YOU OFTEN THINK OF 4)</code> becomes <code>DO YOU OFTEN THINK OF YOUR DOG</code>.</p>
            <p>A few special forms:</p>
            <ul>
                <li><code>(*WANT NEED)</code> matches one of the listed words.</li>
                <li><code>(/FAMILY)</code> matches any word tagged FAMILY, like MOTHER or FATHER.</li>
                <li>The answer <code>(=WHAT)</code> means "use the rules of WHAT instead".</li>
                <li><code>(NEWKEY)</code> means "try the next keyword".</li>
              </ul>
            <p>The whole script is a text in <code>doctor.js</code>, inside backticks so it can span many lines:</p>
            <pre><code class="language-javascript">const DOCTOR_SCRIPT = `
            (HOW DO YOU DO.  PLEASE TELL ME YOUR PROBLEM)

            START

            (SORRY ((0) (PLEASE DON'T APOLIGIZE)
            ...
            `;</code></pre>
            <p>"APOLIGIZE" is a typo in the original 1966 script. We keep it as it was. The script is in a <code>.js</code> file and not a <code>.txt</code> file, because browsers don't let <code>fetch</code> read local files from a page opened from disk.</p>
        """),
        ("Step 3: Reading the lists", """
            <p>First we turn the text into JavaScript arrays. We put spaces around each bracket and split on spaces, so every bracket and word becomes a <strong>token</strong>:</p>
            <pre><code class="language-plaintext">"(DONT = DON'T)"  -&gt;  ["(", "DONT", "=", "DON'T", ")"]</code></pre>
            <p>Then <code>readOne()</code> reads one item. If the token is a word, it is the item. If it is <code>(</code>, the item is a list, and <code>readOne()</code> calls <strong>itself</strong> to read each thing inside, until it reaches <code>)</code>. A function that calls itself is called <strong>recursive</strong>. It is the natural way to read lists inside lists, however deep they go.</p>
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
            <p><code>pos</code> is shared by every call, so each call goes on from where the last one stopped. Try it in the console:</p>
            <pre><code class="language-javascript">readLists("(A (B C) D)")   // [["A", ["B", "C"], "D"]]</code></pre>
        """),
        ("Step 4: Understanding the entries", """
            <p><code>parsePattern()</code> turns a pattern list into objects that are easy to match:</p>
            <pre><code class="language-plaintext">0        { any: true }                    any number of words
            2        { count: 2 }                     exactly 2 words
            YOU      { word: "YOU" }                  this word
            (* A B)  { alternatives: ["A", "B"] }     one of these words
            (/FAM)   { tags: ["FAM"] }                a word tagged FAM</code></pre>
            <p><code>parseEntry()</code> reads one keyword. It takes the parts that are there, <code>= SUBSTITUTE</code>, a rank and <code>DLIST(/TAGS)</code>, in order, and moves <code>i</code> forward past each one. Everything after that is rules. Each rule remembers <code>next</code>, the answer to use next time:</p>
            <pre><code class="language-javascript">entry.rules.push({
                pattern: parsePattern(isLink ? ["0"] : rule[0]),
                answers: isLink ? [rule] : rule.slice(1),
                next: 0
            });</code></pre>
            <p><code>parseScript()</code> puts it together. The first list is the greeting, and the keywords go into an object, so <code>entries["SORRY"]</code> finds an entry right away.</p>
        """),
        ("Step 5: Matching a pattern", """
            <p>This is the heart of ELIZA. The hard part is <code>0</code>, because we don't know how many words it should take. In <code>(0 YOU ARE 0)</code> the first <code>0</code> must take exactly the words before <code>YOU ARE</code>, and we only know how many when the rest of the pattern has matched.</p>
            <p>The solution is to <strong>try</strong>. Give the <code>0</code> no words, and see if the rest matches. If not, give it one word, then two, and so on. When something doesn't fit, we go back and try the next choice. This is called <strong>backtracking</strong>.</p>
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
            <p><code>p</code> is the position in the pattern and <code>w</code> the position in the words. When the whole pattern is used up, it was a match only if all the words were used too. The other kinds of part are simpler. <code>count</code> takes exactly that many words, and the rest match exactly one word. Each part's words are saved in <code>parts</code>, so the answer can use them.</p>
            <pre><code class="language-javascript">match([{any:true}, {word:"YOU"}, {word:"ARE"}, {any:true}], ["I","THINK","YOU","ARE","NICE"], tagsOf)
            // [["I","THINK"], ["YOU"], ["ARE"], ["NICE"]]</code></pre>
        """),
        ("Step 6: Building the answer", """
            <p><code>reassemble()</code> goes through the answer. Words are copied, and numbers are replaced with that part of the match. <code>...</code> spreads an array into separate items, so <code>push</code> adds each word:</p>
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
        ("Step 7: Responding", """
            <p><code>respond()</code> follows Weizenbaum's steps:</p>
              <ol>
                <li>Make the input upper case and turn punctuation into words of its own.</li>
                <li>Read the words. Swap words that have a substitute, like <code>MY</code> to <code>YOUR</code>. Put keywords on the <strong>keystack</strong>: one with a higher rank than the top goes first, the others go last.</li>
                <li>A comma, period or BUT ends the sentence if a keyword has been found. If not, the words so far are thrown away, so ELIZA answers the part of what you said that has a keyword in it.</li>
                <li>Try the top keyword's rules with <code>transform()</code>. The first rule whose pattern matches gives the answer. Then <code>next</code> moves on, so the same rule gives a different answer next time.</li>
                <li>If a rule says <code>(=KEY)</code>, try KEY's rules. If it says <code>(NEWKEY)</code>, try the next keyword on the stack.</li>
                <li>If nothing works, use the rules of the special keyword <code>NONE</code>, like <code>I AM NOT SURE I UNDERSTAND YOU FULLY</code>.</li>
              </ol>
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
            <p><code>guard</code> stops the loop after 100 rounds, in case two rules point to each other forever.</p>
        """),
        ("Step 8: Memory", """
            <p>When the top keyword is <code>MY</code>, ELIZA also saves a changed copy of the sentence, using the <code>MEMORY</code> rules in the script. Later, when you say something without a keyword, it may bring that back:</p>
            <pre><code class="language-plaintext">&gt; WELL, MY BOYFRIEND MADE ME COME HERE.
            ...
            &gt; BULLIES.
            LETS DISCUSS FURTHER WHY YOUR BOYFRIEND MADE YOU COME HERE</code></pre>
            <p>The original only used a memory every fourth answer. <code>this.limit</code> counts 1, 2, 3, 4, 1... and memories are used when it is 4. This is part of what made ELIZA feel like it was listening.</p>
        """),
        ("Step 9: The class", """
            <p>The program is a <code>class</code>. A class is a template for objects that have both data and functions. <code>new Eliza(DOCTOR_SCRIPT)</code> runs the <code>constructor</code> and gives an object with its own memory and rule counters:</p>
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
            <p>Inside the class, <code>this</code> is the object itself. Two <code>new Eliza(...)</code> objects would have two separate conversations.</p>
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
            <p>Setting <code>scrollTop</code> to <code>scrollHeight</code> scrolls to the bottom, so the newest line can be seen. The answer waits 300 milliseconds with <code>setTimeout</code>. It isn't needed, but it makes it feel like a conversation.</p>
            <p>The scripts go into the page in this order: the script text, then the program, then the page script. Each one uses things from the one before.</p>
        """),
    ],
    "test": [
    ],
    "test_intro": """
            <p>Type the start of Weizenbaum's famous conversation from the paper. You should get these answers:</p>
            <pre><code class="language-plaintext">Men are all alike.                                   IN WHAT WAY
            They're always bugging us about something or other.  CAN YOU THINK OF A SPECIFIC EXAMPLE
            Well, my boyfriend made me come here.                YOUR BOYFRIEND MADE YOU COME HERE
            He says I'm depressed much of the time.              I AM SORRY TO HEAR YOU ARE DEPRESSED
            It's true. I am unhappy.                             DO YOU THINK COMING HERE WILL HELP YOU NOT TO BE UNHAPPY</code></pre>
            <p>Then try your own sentences, and find a keyword in <code>doctor.js</code> to see which rule answered. Try the same sentence three times. The answers take turns.</p>
        """,
    "try": [
        "Add a keyword of your own to the script, for example <code>(CAT 5 ((0 CAT 0) (TELL ME MORE ABOUT YOUR CAT)))</code>.",
        "Write a new script for another character, for example a grumpy shopkeeper, and load that instead of DOCTOR.",
        "Read Weizenbaum's paper \"ELIZA - A Computer Program For the Study of Natural Language Communication Between Man and Machine\" (1966). It is short and easy to read.",
    ],
}
