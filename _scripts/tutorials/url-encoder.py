"""The tutorial for url-encoder. Build it with: python3 _scripts/make-tutorial.py url-encoder"""

SPEC = {
    "slug": "url-encoder", "number": "01", "title": "URL encoder",
    "game": "encode-url",
    "page": "pages/tools/encode-url.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "url", "encodeURIComponent", "decodeURIComponent", "encodeURI", "try catch", "svg", "data url"],
    "open": "<a href=\"/assets/tutorials/url-encoder.html\">Open the complete URL encoder</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a URL encoder. Type text and push <strong>Encode</strong>. You receive text that you can safely put in a URL. To change the text back, push <strong>Decode</strong>. The tool also makes a piece of CSS that puts an SVG image directly into a stylesheet.",
    ],
    "steps": [
        ("URL encoding", """
            <p>A URL can contain only some characters. Other characters, for example spaces, <code>åäö</code> and quotes, become <code>%</code> and a code. Some characters, for example <code>&amp;</code>, <code>=</code>, <code>?</code> and <code>/</code>, have a special function in a URL. If they are part of a value, you must also encode them. If you do not encode them, the browser reads them as part of the URL. Some examples:</p>
            <pre><code class="language-plaintext">fish &amp; chips     -&gt;  fish%20%26%20chips
            https://site/?q=fish%20%26%20chips    q is "fish &amp; chips"
            https://site/?q=fish &amp; chips          q is "fish ", then a broken parameter</code></pre>
            <p>JavaScript has these functions:</p>
            <ul>
                <li><code>encodeURIComponent(text)</code> encodes all characters that are not letters, digits or one of <code>- _ . ! ~ * ' ( )</code>. Use it for one part of a URL, for example a search word.</li>
                <li><code>decodeURIComponent(text)</code> changes each <code>%</code> code back into a character.</li>
                <li><code>encodeURI(text)</code> encodes fewer characters. It does not change <code>/ : ? &amp; = #</code>, so a full URL stays a URL. The SVG uses it.</li>
              </ul>
        """),
        ("Step 1: The page", """
            <p>Make <code>url-encoder.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. The page has three text boxes and two buttons. The script uses the ids. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;URL encoder&lt;/h1&gt;

            &lt;label for="decoded-text"&gt;Text&lt;/label&gt;
            &lt;textarea id="decoded-text"&gt;&lt;/textarea&gt;

            &lt;label for="encoded-text"&gt;URL encoded text&lt;/label&gt;
            &lt;textarea id="encoded-text"&gt;&lt;/textarea&gt;

            &lt;button type="button" id="encode-btn"&gt;Encode&lt;/button&gt;
            &lt;button type="button" id="decode-btn"&gt;Decode&lt;/button&gt;

            &lt;label for="escaped-css"&gt;CSS for an SVG&lt;/label&gt;
            &lt;textarea id="escaped-css"&gt;&lt;/textarea&gt;</code></pre>
            <p>The buttons have <code>type="button"</code>. Usually, a button in a form submits the form. With <code>type="button"</code>, the button only runs the code. Always use it, also when there is no form.</p>
        """),
        ("Step 2: The CSS", """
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
        """),
        ("Step 3: Find the elements", """
            <p>This code finds the elements:</p>
            <pre><code class="language-javascript">const plainText = document.getElementById("decoded-text");
            const encodedText = document.getElementById("encoded-text");
            const cssText = document.getElementById("escaped-css");
            const encodeButton = document.getElementById("encode-btn");
            const decodeButton = document.getElementById("decode-btn");</code></pre>
        """),
        ("Step 4: Encode", """
            <p>To read the text in a text box, use <code>.value</code>. To write text in it, also use <code>.value</code>. This function encodes the text:</p>
            <pre><code class="language-javascript">function encode() {
                encodedText.value = encodeURIComponent(plainText.value);
            }

            encodeButton.addEventListener("click", encode);</code></pre>
            <p>Save the file and load the page again. Type <code>fish &amp; chips</code> and push Encode. Make sure that you receive <code>fish%20%26%20chips</code>.</p>
        """),
        ("Step 5: Decode, and bad input", """
            <p><code>decodeURIComponent</code> throws an error when the text has an incorrect code, for example <code>%E0%A4%A</code>. If the code does not catch the error, the function stops, and the user sees no result. With <code>try</code> and <code>catch</code>, the code catches the error and shows a message. This function decodes the text:</p>
            <pre><code class="language-javascript">function decode() {
                try {
                    plainText.value = decodeURIComponent(encodedText.value);
                } catch (error) {
                    plainText.value = "That is not a valid URL encoded text.";
                }
            }

            decodeButton.addEventListener("click", decode);</code></pre>
            <p>Do a test with <code>fish%20%26%20chips</code>, which gives <code>fish &amp; chips</code>. Then do a test with <code>%E0%A4%A</code>, which gives the message.</p>
        """),
        ("Step 6: The SVG in CSS", """
            <p>An SVG image is text, so you can put it directly into CSS as a data URL. The data URL is <code>url("data:image/svg+xml;charset=US-ASCII,...")</code>, with the encoded SVG after it.</p>
            <p>Here the code uses <code>encodeURI</code>, because it does not change <code>/ : =</code>. Then the SVG stays easy to read. But <code>encodeURI</code> also does not change <code>#</code>, and in a URL, <code>#</code> starts the fragment. A color such as <code>#f00</code> then cuts the image. For this reason, the code itself replaces <code>#</code> with its code, <code>%23</code>. This function makes the CSS:</p>
            <pre><code class="language-javascript">function encodeForSvg(text) {
                return encodeURI(text).replaceAll("#", "%23");
            }

            function buildCss(encodedSvg) {
                return ".myImage:before {\\n" +
                    "    background-image: url(\\"data:image/svg+xml;charset=US-ASCII," + encodedSvg + "\\");\\n" +
                    "    background-size: 100% 100%;\\n" +
                    "    background-repeat: no-repeat;\\n" +
                    "}";
            }</code></pre>
            <p><code>\\n</code> is a new line, and <code>\\"</code> is a quote in a string. Now <code>encode()</code> fills the two boxes:</p>
            <pre><code class="language-javascript">function encode() {
                encodedText.value = encodeURIComponent(plainText.value);
                cssText.value = buildCss(encodeForSvg(plainText.value));
            }</code></pre>
            <p>Do a test with <code>&lt;svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"&gt;&lt;circle cx="5" cy="5" r="5" fill="#f00"/&gt;&lt;/svg&gt;</code>. Make sure that the CSS box contains <code>fill=%22%23f00%22</code>.</p>
        """),
    ],
    "try": [
        "Encode the text while you type. Listen for <code>\"input\"</code> on the text box, not for <code>\"click\"</code> on the button.",
        "Add a button that copies the result with <code>navigator.clipboard.writeText(encodedText.value)</code>.",
    ],
}
