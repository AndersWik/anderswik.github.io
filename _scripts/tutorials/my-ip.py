"""The tutorial for my-ip. Build it with: python3 _scripts/make-tutorial.py my-ip"""

SPEC = {
    "slug": "my-ip", "number": "08", "title": "My IP",
    "game": "myip",
    "page": "pages/tools/myip.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "fetch", "api", "json", "async", "await", "response.ok", "ip address"],
    "open": "<a href=\"/assets/tutorials/my-ip.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "This page asks a web service for your public IP address, and shows it. It is the shortest method to learn how a page receives data from a different server. The subjects are <code>fetch</code>, <code>async</code> and <code>await</code>, and JSON.",
    ],
    "steps": [
        ("The service", """
            <p>Your computer receives a local address from your router, for example <code>192.168.1.20</code>. But the other computers on the internet see the public address of your router. The page cannot find that address itself. For this reason, it asks a free service, <a href="https://www.ipify.org/">ipify</a>. Open this address:</p>
            <pre><code class="language-plaintext">https://api.ipify.org?format=json</code></pre>
            <p>The service sends an answer in JSON, which is a text format for data:</p>
            <pre><code class="language-json">{"ip":"81.230.12.34"}</code></pre>
            <p>When you use the page, it sends a request to ipify, so ipify sees your address. That is the purpose of the page. But always remember it when a page uses the service of a different company.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>my-ip.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. This is the HTML and the CSS:</p>
            <pre><code class="language-html">&lt;h1&gt;My IP&lt;/h1&gt;
            &lt;p id="ip"&gt;000.000.000.000&lt;/p&gt;
            &lt;p&gt;Using the &lt;a href="https://www.ipify.org/"&gt;ipify&lt;/a&gt; service&lt;/p&gt;</code></pre>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            body {
                text-align: center;
            }

            h1::after {
                content: "";
                display: block;
                width: 48px;
                height: 3px;
                margin: 10px auto 0;
                background-color: #e8b455;
                border-radius: 2px;
            }

            #ip {
                font-size: 48px;
                overflow-wrap: anywhere;
            }</code></pre>
            <p><code>h1::after</code> adds a short gold line under the heading, without more HTML. A <code>::after</code> element must have <code>content</code> to show, also if the content is empty.</p>
            <p>With <code>overflow-wrap: anywhere</code>, a long IPv6 address can go onto the next line on a narrow phone screen.</p>
        """),
        ("Step 2: fetch, async and await", """
            <p>Data from the network comes slowly, after milliseconds or seconds. JavaScript does not stop and wait, because then all the page stops. <code>fetch()</code> gives a <strong>promise</strong>, which is a value that comes later.</p>
            <p>In an <code>async</code> function, the word <code>await</code> waits for a promise. During this time, the other parts of the page continue to work. This function asks for the address:</p>
            <pre><code class="language-javascript">async function showMyIp() {
                ipText.textContent = "Loading...";

                try {
                    const response = await fetch("https://api.ipify.org?format=json");

                    if (!response.ok) {
                        throw new Error("HTTP " + response.status);
                    }
                    const data = await response.json();
                    ipText.textContent = data.ip;
                } catch (error) {
                    ipText.textContent = "Could not get your IP";
                }
            }

            showMyIp();</code></pre>
            <p>The function does these steps:</p>
              <ol>
                <li>It shows "Loading...". Then the user sees that the page works.</li>
                <li><code>await fetch(...)</code> waits for the answer from the server.</li>
                <li><code>response.ok</code> is true for status codes 200-299. <code>fetch</code> throws an error only when there is no network. If the service answers "503 Service Unavailable", <code>fetch</code> does not throw an error. For this reason, the code itself examines the status, and uses <code>throw</code> to go to <code>catch</code>.</li>
                <li><code>await response.json()</code> reads the body, and changes the JSON text into a JavaScript object. That is also a promise, because the body can come in parts.</li>
                <li><code>data.ip</code> is the address.</li>
                <li>All errors go to <code>catch</code>. Then the code shows a message, and "Loading..." does not stay on the page.</li>
              </ol>
        """),
    ],
    "test": [
        "Open the page. Make sure that you see your address. Compare it with the address on <a href=\"https://www.ipify.org/\">ipify.org</a>.",
        "In the developer tools, the <strong>Network</strong> tab shows the request to <code>api.ipify.org</code> and its answer.",
        "In the Network tab, select \"Offline\", and load the page again. Make sure that you see \"Could not get your IP\".",
    ],
    "try": [
        "Add a \"Copy\" button that copies the address with <code>navigator.clipboard.writeText(ipText.textContent)</code>.",
        "If you have an IPv6 address, <code>https://api64.ipify.org?format=json</code> gives it. Show the two addresses.",
    ],
}
