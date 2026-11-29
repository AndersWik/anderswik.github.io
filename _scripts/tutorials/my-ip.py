"""The tutorial for my-ip. Build it with: python3 _scripts/make-tutorial.py my-ip"""

SPEC = {
    "slug": "my-ip", "number": "08", "title": "My IP",
    "game": "myip",
    "page": "pages/tools/myip.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "fetch", "api", "json", "async", "await", "response.ok", "ip address"],
    "open": "<a href=\"/assets/tutorials/my-ip.html\">Open the finished page</a>",
    "keep_finished": True,
    "intro": [
        "This page asks a web service which public IP address you have and shows it. It is the shortest way to learn how a page gets data from another server: <code>fetch</code>, <code>async</code> and <code>await</code>, and JSON.",
    ],
    "steps": [
        ("What we use", """
            <p>Your computer gets a local address from your router, like <code>192.168.1.20</code>, but the rest of the internet sees your router's public address. The page can't find that out by itself, so we ask a free service, <a href="https://www.ipify.org/">ipify</a>. When you open this address:</p>
            <pre><code class="language-plaintext">https://api.ipify.org?format=json</code></pre>
            <p>it answers with JSON, a text format for data:</p>
            <pre><code class="language-json">{"ip":"81.230.12.34"}</code></pre>
            <p>Note that using the page sends a request to ipify, so they see your address. That is the point of the page, but it is worth knowing whenever a page uses someone else's service.</p>
        """),
        ("Step 1: The page", """
            <p>Create <code>my-ip.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>.</p>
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
            <p><code>h1::after</code> adds a short gold line under the heading without any extra HTML. A <code>::after</code> element needs <code>content</code>, even an empty one, to show up.</p>
            <p><code>overflow-wrap: anywhere</code> lets a long IPv6 address break onto the next line on a narrow phone screen.</p>
        """),
        ("Step 2: fetch, async and await", """
            <p>Getting data from the network takes time, from milliseconds to seconds. JavaScript doesn't stop and wait, because that would freeze the whole page. Instead, <code>fetch()</code> returns a <strong>promise</strong>, a value that arrives later.</p>
            <p>Inside a function marked <code>async</code>, the word <code>await</code> waits for a promise. The rest of the page keeps working in the meantime.</p>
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
            <p>Step by step:</p>
              <ol>
                <li>We show "Loading..." so the user can see something is happening.</li>
                <li><code>await fetch(...)</code> waits for the server to answer.</li>
                <li><code>response.ok</code> is true for status codes 200-299. <code>fetch</code> only throws an error when there is no network at all. If the service answers "503 Service Unavailable", it doesn't throw, so we check the status ourselves and <code>throw</code> to jump to <code>catch</code>.</li>
                <li><code>await response.json()</code> reads the body and turns the JSON text into a JavaScript object. That is also a promise, because the body can arrive in parts.</li>
                <li><code>data.ip</code> is the address.</li>
                <li>Anything that goes wrong lands in <code>catch</code>, and we show a message instead of leaving "Loading..." forever.</li>
              </ol>
        """),
    ],
    "test": [
        "Open the page. You should see your address. Compare it with what <a href=\"https://www.ipify.org/\">ipify.org</a> shows.",
        "In the developer tools, the <strong>Network</strong> tab shows the request to <code>api.ipify.org</code> and its answer.",
        "Turn on \"Offline\" in the Network tab and reload. You should see \"Could not get your IP\".",
    ],
    "try": [
        "Add a \"Copy\" button that copies the address with <code>navigator.clipboard.writeText(ipText.textContent)</code>.",
        "<code>https://api64.ipify.org?format=json</code> gives your IPv6 address if you have one. Show both.",
    ],
}
