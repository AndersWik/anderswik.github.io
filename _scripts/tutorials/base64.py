"""The tutorial for base64. Build it with: python3 _scripts/make-tutorial.py base64"""

SPEC = {
    "slug": "base64", "number": "02", "title": "Base64 encoder",
    "game": "encode-base64",
    "page": "pages/tools/encode-base64.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "base64", "btoa", "atob", "TextEncoder", "TextDecoder", "utf-8", "bytes", "Uint8Array"],
    "open": "<a href=\"/assets/tutorials/base64.html\">Open the complete Base64 encoder</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a Base64 encoder. The page is almost the same as the <a href=\"/tutorials/web/url-encoder/\">URL encoder</a>. But the JavaScript must solve an old problem. Text and bytes are not the same.",
    ],
    "steps": [
        ("Base64", """
            <p>Base64 writes all types of data, for example text or images, with only 64 safe characters. These characters are <code>A-Z</code>, <code>a-z</code>, <code>0-9</code>, <code>+</code> and <code>/</code>. Also, <code>=</code> is the padding at the end. Base64 is for locations that permit only plain text, for example email attachments, data URLs and tokens in JSON. Each 3 bytes become 4 characters, so the result is approximately one third longer.</p>
            <p>Base64 is not encryption. All persons can decode it.</p>
        """),
        ("The problem with btoa and atob", """
            <p>The browser has <code>btoa()</code> (binary to ASCII), which encodes, and <code>atob()</code>, which decodes. These functions are old. They accept only characters with codes 0-255, one character for each byte. For example:</p>
            <pre><code class="language-javascript">btoa("hello")   // "aGVsbG8="
            btoa("åäö")     // works, but gives the wrong answer for UTF-8
            btoa("😀")      // error: "The string contains characters outside of the Latin1 range"</code></pre>
            <p>Text on the web is UTF-8. In UTF-8, <code>å</code> is two bytes, and <code>😀</code> is four bytes. For this reason, the code first changes the text into UTF-8 bytes. Then it gives <code>btoa()</code> one character for each byte.</p>
        """),
        ("Step 1: The page and CSS", """
            <p>Make <code>base64.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Base64 encoder&lt;/h1&gt;

            &lt;label for="decoded-text"&gt;Text&lt;/label&gt;
            &lt;textarea id="decoded-text"&gt;&lt;/textarea&gt;

            &lt;label for="encoded-text"&gt;Base64 encoded text&lt;/label&gt;
            &lt;textarea id="encoded-text"&gt;&lt;/textarea&gt;

            &lt;button type="button" id="encode-btn"&gt;Encode&lt;/button&gt;
            &lt;button type="button" id="decode-btn"&gt;Decode&lt;/button&gt;</code></pre>
            <p>This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            label {
                display: block;
                margin-top: 16px;
            }

            textarea {
                width: 100%;
                height: 120px;
                box-sizing: border-box;
            }

            button {
                padding: 8px 16px;
                margin-top: 16px;
            }</code></pre>
            <p>Then find the elements at the start of the script, with this code:</p>
            <pre><code class="language-javascript">const plainText = document.getElementById("decoded-text");
            const base64Text = document.getElementById("encoded-text");
            const encodeButton = document.getElementById("encode-btn");
            const decodeButton = document.getElementById("decode-btn");</code></pre>
        """),
        ("Step 2: Text to bytes", """
            <p><code>TextEncoder</code> changes text into UTF-8 bytes. The result is a <code>Uint8Array</code>, which is a list of numbers from 0 to 255. Do a test in the console:</p>
            <pre><code class="language-javascript">new TextEncoder().encode("åä")   // Uint8Array [195, 165, 195, 164]</code></pre>
            <p><code>String.fromCharCode(195)</code> gives the character with code 195. The code does this for each byte. Then it joins the characters into a string, which <code>btoa()</code> accepts. This function encodes the text:</p>
            <pre><code class="language-javascript">// "åäö" -&gt; "w6XDpMO2"
            function textToBase64(text) {
                const bytes = new TextEncoder().encode(text);

                let binary = "";
                bytes.forEach(function (byte) {
                    binary += String.fromCharCode(byte);
                });

                return btoa(binary);
            }</code></pre>
        """),
        ("Step 3: Bytes back to text", """
            <p>To decode, do the same steps in the opposite sequence. <code>atob()</code> gives one character for each byte. <code>charCodeAt(0)</code> gives the number of a character, and <code>Uint8Array.from()</code> makes the list of bytes. <code>TextDecoder</code> changes UTF-8 bytes back into text. This function decodes the text:</p>
            <pre><code class="language-javascript">// "w6XDpMO2" -&gt; "åäö"
            function base64ToText(base64) {
                const binary = atob(base64.trim());

                const bytes = Uint8Array.from(binary, function (character) {
                    return character.charCodeAt(0);
                });

                return new TextDecoder().decode(bytes);
            }</code></pre>
            <p><code>trim()</code> removes spaces and new lines at the start and the end. When you copy and paste text, these characters are frequently in the text.</p>
        """),
        ("Step 4: The buttons", """
            <p>If the text is not valid Base64, <code>atob()</code> throws an error. For this reason, the code decodes in a <code>try</code>. This is the code for the buttons:</p>
            <pre><code class="language-javascript">function encode() {
                base64Text.value = textToBase64(plainText.value);
            }

            function decode() {
                try {
                    plainText.value = base64ToText(base64Text.value);
                } catch (error) {
                    plainText.value = "That is not valid Base64.";
                }
            }

            encodeButton.addEventListener("click", encode);
            decodeButton.addEventListener("click", decode);</code></pre>
        """),
    ],
    "test": [
    ],
    "test_intro": """
            <table class="table table-striped"><tr><th>Text</th><th>Base64</th></tr><tr><td><code>hello</code></td><td><code>aGVsbG8=</code></td></tr><tr><td><code>åäö</code></td><td><code>w6XDpMO2</code></td></tr><tr><td><code>åäö 😀</code></td><td><code>w6XDpMO2IPCfmIA=</code></td></tr><tr><td><code>@@@</code> (decode)</td><td>That is not valid Base64.</td></tr></table>
            <p>Encode each text, clear the text box, and decode the result. Make sure that you receive the same text.</p>
        """,
    "try": [
        "Web tokens use Base64URL. Base64URL has <code>-</code> and <code>_</code> in place of <code>+</code> and <code>/</code>, and has no <code>=</code>. Add a checkbox that changes the result with <code>replaceAll</code>.",
        "Make it possible to select a file with <code>&lt;input type=\"file\"&gt;</code>, and show the file as Base64. Use <code>FileReader.readAsDataURL()</code>.",
    ],
}
