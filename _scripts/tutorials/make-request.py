"""The tutorial for make-request. Build it with: python3 _scripts/make-tutorial.py make-request"""

SPEC = {
    "slug": "make-request", "number": "09", "title": "Make Request",
    "page": "pages/tools/make-request.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "fetch", "http", "request", "response", "api", "rest", "postman", "cors", "preflight", "options", "headers", "json", "async", "await", "AbortController", "firefox", "extension", "host_permissions", "history", "library", "localStorage", "import", "export", "Blob", "download", "file input", "file.text"],
    "open": "<a href=\"/assets/tutorials/make-request.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a small Postman. Select a method, write a URL, add headers and a body, and push Send. The page shows the status, the time, the headers and the body of the response.",
        "The new subjects are <code>fetch()</code> with all its options, <code>async</code> and <code>await</code>, and <strong>CORS</strong>. CORS is the rule that sets the servers that a web page can use.",
        "{{open}}",
        "Read <a href=\"/tutorials/web/my-ip/\">My IP</a> first. It has a simpler <code>fetch()</code>.",
    ],
    "steps": [
        ("CORS, and what a web page cannot do", """
            <p>Postman is a program on your computer, and it can use all servers. A web page cannot. For example, you log in to your bank, and then you open a different site. If the JavaScript of that site can fetch the pages of your bank, the request has the cookies of your bank. Then the site can read your account.</p>
            <p>For this reason, browsers have the <strong>same-origin policy</strong>. A page can read responses only from its own site.</p>
            <p>With <strong>CORS</strong> (Cross-Origin Resource Sharing), a server permits other sites. Its response has this header:</p>
            <pre><code class="language-plaintext">Access-Control-Allow-Origin: *</code></pre>
            <p>Without that header, the browser receives the response, but it does not give it to your JavaScript. Then <code>fetch()</code> fails. Most public APIs send the header, for example the API of GitHub and <code>jsonplaceholder.typicode.com</code>. Most usual websites do not send it.</p>
            <p>The browser examines some requests <em>before</em> it sends them. These are a PUT, PATCH or DELETE, a JSON body, or a header such as <code>Authorization</code>. First, the browser sends an <code>OPTIONS</code> request, which is a <strong>preflight</strong>. The preflight asks the server for permission. If the server does not give permission, the browser does not send the request.</p>
            <p>A web page can never do these things, also if the server permits them:</p>
            <ul>
                <li>Set some headers, for example <code>Cookie</code>, <code>Host</code>, <code>Origin</code> and <code>Referer</code>. The browser sets them, and removes your headers without a message.</li>
                <li>Use the methods <code>CONNECT</code> and <code>TRACE</code>.</li>
                <li>Use <code>http://</code> from a page on <code>https://</code> (mixed content). But the browser permits <code>localhost</code>.</li>
                <li>Read all the response headers. A page can read only some simple headers. The server can add more headers to <code>Access-Control-Expose-Headers</code>.</li>
              </ul>
            <p>For this reason, the tool works with all APIs that permit CORS. It also works with your own server on <code>localhost</code>, if you turn on CORS there. For all other servers, see <a href="#firefox-add-on">the Firefox add-on</a> at the end.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>make-request.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. To keep the code short, the headers are a text area with one <code>Name: value</code> on each line. The <a href="/tools/make-request/">version on this site</a> has a row with two fields for each header. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Make Request&lt;/h1&gt;

            &lt;form id="form"&gt;
              &lt;div class="request"&gt;
                &lt;select id="method" aria-label="HTTP method"&gt;
                  &lt;option&gt;GET&lt;/option&gt;
                  &lt;option&gt;POST&lt;/option&gt;
                  &lt;option&gt;PUT&lt;/option&gt;
                  &lt;option&gt;PATCH&lt;/option&gt;
                  &lt;option&gt;DELETE&lt;/option&gt;
                  &lt;option&gt;HEAD&lt;/option&gt;
                &lt;/select&gt;
                &lt;input id="url" type="text" placeholder="https://api.github.com/users/octocat" aria-label="URL" spellcheck="false"&gt;
                &lt;button type="submit" id="send"&gt;Send&lt;/button&gt;
              &lt;/div&gt;

              &lt;h2&gt;Headers&lt;/h2&gt;
              &lt;textarea id="headers" rows="3" spellcheck="false" placeholder="Accept: application/json" aria-label="Headers, one per line"&gt;&lt;/textarea&gt;

              &lt;h2&gt;Body&lt;/h2&gt;
              &lt;textarea id="body" rows="5" spellcheck="false" placeholder='{ "name": "value" }' aria-label="Body"&gt;&lt;/textarea&gt;
            &lt;/form&gt;

            &lt;p id="error" hidden&gt;&lt;/p&gt;

            &lt;div id="response" hidden&gt;
              &lt;h2&gt;Response &lt;span class="status" id="status"&gt;&lt;/span&gt; &lt;small id="time"&gt;&lt;/small&gt;&lt;/h2&gt;
              &lt;h3&gt;Body&lt;/h3&gt;
              &lt;pre id="response-body"&gt;&lt;/pre&gt;
              &lt;h3&gt;Headers&lt;/h3&gt;
              &lt;pre id="response-headers"&gt;&lt;/pre&gt;
            &lt;/div&gt;</code></pre>
            <p>An <code>&lt;option&gt;</code> without a <code>value</code> uses its text as the value. The list of methods has no <code>CONNECT</code> or <code>TRACE</code>, because <code>fetch()</code> does not accept them. The Send button is a <code>type="submit"</code> in a form. For this reason, Enter in the URL field also sends the request.</p>
        """),
        ("Step 2: The headers", """
            <p><code>fetch()</code> accepts headers as a <code>Headers</code> object. The code cuts the text area into lines. Then it cuts each line at its first <code>:</code>. It uses only the first <code>:</code>, because a value can contain <code>:</code>, for example <code>Authorization: Basic a:b</code>. This function reads the headers:</p>
            <pre><code class="language-javascript">function readHeaders() {
                const headers = new Headers();
                headersInput.value.split("\\n").forEach(function (line) {
                    const colon = line.indexOf(":");
                    if (colon &gt; 0) {
                        headers.append(line.slice(0, colon).trim(), line.slice(colon + 1).trim());
                    }
                });
                return headers;
            }</code></pre>
            <p>Because of <code>colon &gt; 0</code>, the code ignores empty lines and lines without a name. For <code>Headers</code>, upper case and lower case are the same. For this reason, <code>headers.has("content-type")</code> also finds <code>Content-Type</code>.</p>
        """),
        ("Step 3: Send the request", """
            <p>This function sends the request:</p>
            <pre><code class="language-javascript">async function send() {
                errorText.hidden = true;
                const method = methodSelect.value;
                const options = { method: method, headers: readHeaders() };

                if (method !== "GET" &amp;&amp; method !== "HEAD" &amp;&amp; bodyInput.value !== "") {
                    options.body = bodyInput.value;
                    if (!options.headers.has("Content-Type")) {
                        options.headers.set("Content-Type", "application/json");
                    }
                }

                sendButton.disabled = true;
                const started = performance.now();

                try {
                    const response = await fetch(urlInput.value.trim(), options);
                    const text = await response.text();
                    const ms = Math.round(performance.now() - started);
                    showResponse(response, text, ms);
                } catch (error) {
                    showError("The request failed: " + error.message);
                } finally {
                    sendButton.disabled = false;
                }
            }</code></pre>
            <p><code>fetch()</code> does not wait for the server. It gives a <strong>promise</strong>, which is a value that comes later. In an <code>async</code> function, <code>await</code> stops the function until the value comes. The page continues to work. For this reason, you can write the steps in sequence, as usual code.</p>
            <p>The response comes in two parts. <code>await fetch()</code> waits for the status and the headers. <code>await response.text()</code> waits for the full body.</p>
            <p>GET and HEAD cannot have a body. If you give them a body, <code>fetch()</code> throws an error. When there is a body and no <code>Content-Type</code>, the code sets JSON, because most APIs use JSON.</p>
            <p><code>performance.now()</code> is a clock in milliseconds for measurements. The time includes the download of the body.</p>
            <p><code>finally</code> runs after success and also after an error. For this reason, the button always becomes available again.</p>
        """),
        ("Step 4: Errors", """
            <p><code>fetch()</code> throws only when there is no response to read. This occurs with an incorrect address, with no network, or with a CORS block. For <code>fetch()</code>, a <strong>404 or 500 is not an error</strong>. The server sent an answer, so you receive a usual response with <code>response.status</code> 404, and <code>response.ok</code> false. This tool must show all the statuses, so this is correct.</p>
            <p>When <code>fetch()</code> throws, the browser does not give the reason to the page. A CORS block and an error in the address give the same <code>TypeError</code>. The browser does this intentionally, so a page cannot use errors to find information about other servers. Only the browser console shows the reason. For this reason, the page can only show the possible reasons:</p>
            <pre><code class="language-javascript">showError("The request failed: " + error.message + "\\n\\n" +
                "If the address is right, the server probably doesn't allow CORS. " +
                "The browser console (F12) has the exact reason.");</code></pre>
            <p>Do not use <code>mode: "no-cors"</code>. It sends the request, but it gives an "opaque" response, with status 0, no headers and an empty body. It is only useful when you do not use the answer.</p>
        """),
        ("Step 5: Show the response", """
            <p>This function shows the response:</p>
            <pre><code class="language-javascript">function showResponse(response, text, ms) {
                statusText.textContent = response.status + " " + response.statusText;
                statusText.className = "status " +
                    (response.status &gt;= 400 ? "error" : response.status &gt;= 300 ? "redirect" : "ok");
                timeText.textContent = ms + " ms";
                responseBody.textContent = prettyBody(text);

                let headerLines = "";
                response.headers.forEach(function (value, name) {
                    headerLines += name + ": " + value + "\\n";
                });
                responseHeaders.textContent = headerLines;

                responseBox.hidden = false;
            }

            function prettyBody(text) {
                try {
                    return JSON.stringify(JSON.parse(text), null, 2);
                } catch (error) {
                    return text;
                }
            }</code></pre>
            <p>JSON from an API is usually one long line. <code>JSON.parse</code> reads it. <code>JSON.stringify</code> with <code>2</code> as the third argument writes it again, with an indent of two spaces. If the body is not JSON, <code>JSON.parse</code> throws an error, and the code shows the text as it is. The code uses <code>textContent</code>, because the body comes from a different server. It can contain HTML, which the page must not run.</p>
            <p>The complete page puts all this code in <code>send()</code>. The version on this site also has a Cancel button, which uses an <code>AbortController</code>:</p>
            <pre><code class="language-javascript">const controller = new AbortController();
            fetch(url, { signal: controller.signal });
            // later, on Cancel:
            controller.abort();   // fetch() throws an error with the name "AbortError"</code></pre>
        """),
    ],
    "test": [
        "Send GET to <code>https://jsonplaceholder.typicode.com/users/1</code>. Make sure that you receive <code>200</code> and JSON with indents.",
        "Send POST to <code>https://jsonplaceholder.typicode.com/posts</code> with the body <code>{\"title\": \"Hello\"}</code>. Make sure that you receive <code>201</code>, and the post with an <code>id</code>.",
        "Send GET to <code>https://jsonplaceholder.typicode.com/nothing</code>. Make sure that you receive <code>404</code> as a response, not as an error.",
        "Send GET to <code>https://example.com/</code>. It fails, because example.com does not permit CORS. Open the console (F12), and read the message of the browser.",
        "Add the header <code>Cookie: a=b</code>. Look at the request in the Network tab of the developer tools. Make sure that the header is not there.",
    ],
    "try": [
        "Add a text field above the history and the library, to search the lists.",
        "Add a field for query parameters. Make the URL with <code>new URL()</code> and <code>url.searchParams.set()</code>.",
        "Show images. If the <code>Content-Type</code> starts with <code>image/</code>, use <code>response.blob()</code> and <code>URL.createObjectURL()</code>.",
    ],
    "after": [
        ("All URLs: a Firefox add-on", """
            <p>Browser extensions have different rules. A page in an extension with <strong>host permission</strong> for a site can fetch from that site and read the response, with or without CORS. The user agrees to this when the user installs the add-on. For this reason, the same page, as an add-on, works as Postman.</p>
            <p>With <code>&lt;all_urls&gt;</code>, the manifest asks for permission for all sites:</p>
            <pre><code class="language-javascript">{
              "manifest_version": 3,
              "name": "Make Request",
              "version": "1.0",
              "host_permissions": ["&lt;all_urls&gt;"],
              "content_security_policy": {
                "extension_pages": "script-src 'self'; object-src 'self'"
              }
            }</code></pre>
            <p>The default policy for extension pages also has <code>upgrade-insecure-requests</code>, which changes each <code>http://</code> request into <code>https://</code>. The <code>content_security_policy</code> line removes this. Without the line, you cannot use an http API.</p>
            <p>The user can turn off the permission in the settings of the add-on. For this reason, the page examines the permission, and shows a button that asks for it again. The code must use <code>permissions.request()</code> directly in a click handler. If not, Firefox refuses:</p>
            <pre><code class="language-javascript">const ALL_SITES = { origins: ["&lt;all_urls&gt;"] };

            browser.permissions.contains(ALL_SITES).then(function (granted) {
                permissionNote.hidden = granted;
            });

            permissionButton.addEventListener("click", function () {
                browser.permissions.request(ALL_SITES).then(function (granted) {
                    permissionNote.hidden = granted;
                });
            });</code></pre>
            <p>In an add-on, the browser also sets some headers, for example <code>Host</code> and <code>Content-Length</code>.</p>
            <p>On this site, <code>_scripts/make-extension.py</code> makes the add-on from the same page as the website. The line in <code>_data/extensions.yml</code> has <code>all_urls: true</code>, which adds the two settings above. For the other parts, see <a href="/firefox-plugins/make-extension/">Make an extension</a>.</p>
        """, "firefox-add-on"),
        ("History and a library", """
            <p>The <a href="/tools/make-request/">version on this site</a> also records your requests. It keeps each request as a plain object. For this reason, the form, the history, the library and the exported file all use the same object:</p>
            <pre><code class="language-javascript">{ method: "POST", url: "https://...", headers: [{ name: "Accept", value: "application/json" }],
              bodyType: "json", body: "{...}" }</code></pre>
            <p>Two functions change the form into such an object and back. They are <code>currentRequest()</code> and <code>applyRequest(request)</code>. Then the code uses the same function to load a request from the history, from the library, or from the last visit.</p>
            <h3>History</h3>
            <p>The code puts each request that it sends first in a list, with its status and time. <code>unshift</code> adds to the start of a list. <code>slice(0, 50)</code> keeps the newest 50, so <code>localStorage</code> does not become full:</p>
            <pre><code class="language-javascript">function addToHistory(request, status, ms) {
                history.unshift({ ...request, status: status, ms: ms, at: Date.now() });
                history = history.slice(0, 50);
                localStorage.setItem("make-request-history", JSON.stringify(history));
                renderHistory();
            }</code></pre>
            <p><code>{ ...request, status: status }</code> makes a new object with all the fields of <code>request</code>, and <code>status</code>. Requests that failed or that you cancelled also go in the history. Their status is <code>"error"</code> or <code>"cancelled"</code>.</p>
            <h3>Library</h3>
            <p>The library is a list of requests with names. The name is the key. If you save with a name that is in the list, the new request replaces the old request. For this reason, you can change a request and save it again. <code>findIndex</code> gives the position of the first item that agrees, or <code>-1</code>:</p>
            <pre><code class="language-javascript">function putInLibrary(name, request) {
                const entry = { ...request, name: name };
                const index = library.findIndex(function (l) {
                    return l.name.toLowerCase() === name.toLowerCase();
                });
                if (index === -1) {
                    library.push(entry);
                } else {
                    library[index] = entry;
                }
            }</code></pre>
            <h3>Export a file</h3>
            <p>A web page cannot write files on your computer, but it can give a file for download. A <code>Blob</code> is a piece of data in memory. <code>URL.createObjectURL</code> gives it an address. A link with the <code>download</code> attribute saves its target as a file, and does not open it:</p>
            <pre><code class="language-javascript">function exportLibrary() {
                const data = { type: "make-request-library", version: 1, requests: library };
                const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
                const link = document.createElement("a");
                link.href = URL.createObjectURL(blob);
                link.download = "make-request-library.json";
                document.body.append(link);
                link.click();
                link.remove();
                setTimeout(function () { URL.revokeObjectURL(link.href); }, 1000);
            }</code></pre>
            <p><code>revokeObjectURL</code> releases the memory. The <code>type</code> and <code>version</code> fields identify the file, so a later version of the tool can read old files.</p>
            <h3>Import a file</h3>
            <p>With an <code>&lt;input type="file"&gt;</code>, the user can select a file. The code hides the input, and clicks it from a usual button, which looks better. <code>file.text()</code> reads the file, and gives a promise with its text:</p>
            <pre><code class="language-javascript">&lt;button type="button" id="import"&gt;Import&lt;/button&gt;
            &lt;input type="file" id="import-file" accept=".json,application/json" hidden&gt;

            importButton.addEventListener("click", function () { importFile.click(); });

            importFile.addEventListener("change", function () {
                const file = importFile.files[0];
                importFile.value = "";   // so the same file can be picked again
                file.text().then(function (text) {
                    const data = JSON.parse(text);
                    data.requests.forEach(function (item) {
                        const request = cleanRequest(item);
                        if (request) {
                            putInLibrary(item.name, request);
                        }
                    });
                    saveLibrary();
                });
            });</code></pre>
            <p><strong>Do not trust a file.</strong> It can come from a different person or from an old version. It can also be a file from a different tool. <code>cleanRequest</code> examines each field. It gives <code>null</code> for all data that it cannot use. Examples are a method that is not in the list, a URL that is not text, and headers that are not a list.</p>
            <p>The version on the site also puts <code>JSON.parse</code> in a <code>try</code>. It shows the number of requests that it added, changed and ignored. It shows the names and the URLs with <code>textContent</code>. For this reason, a file with HTML in it cannot run code on the page.</p>
        """, "history-and-library"),
        "try",
        ("More about Make Request", """
            <ul>
                <li><a href="/tools/make-request/">Make Request on this site</a></li>
                <li><a href="https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS">CORS on MDN</a></li>
              </ul>
        """),
    ],
}
