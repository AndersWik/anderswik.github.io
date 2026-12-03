"""The tutorial for color-hex. Build it with: python3 _scripts/make-tutorial.py color-hex"""

SPEC = {
    "slug": "color-hex", "number": "05", "title": "Color picker",
    "game": "colorhex",
    "page": "pages/tools/colorhex.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "color", "hex", "rgb", "rgba", "alpha", "range slider", "location.hash", "hashchange", "history.replaceState", "createElement"],
    "open": "<a href=\"/assets/tutorials/color-hex.html\">Open the complete color picker</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a color picker. With sliders for red, green, blue and alpha, you set a color. The page shows the color as <code>rgb()</code>, <code>rgba()</code> and hex. It also shows the opposite color, 10 lighter colors, 10 darker colors, and a list of favorites.",
        "The address also keeps the color, for example <code>color-hex.html#ff8800</code>. For this reason, you can bookmark the color or send it to a friend.",
    ],
    "steps": [
        ("Colors on a screen", """
            <p>A pixel mixes red, green and blue light, each from 0 to 255. You can write the same color in different ways:</p>
            <pre><code class="language-plaintext">rgb(255, 136, 0)          three numbers
            #ff8800                   the same numbers in hexadecimal: ff = 255, 88 = 136, 00 = 0
            rgba(255, 136, 0, 0.5)    plus alpha: 0 is see-through, 1 is solid</code></pre>
            <p>Hexadecimal counts with 16 digits, <code>0-9</code> and then <code>a-f</code>. For this reason, two hex digits hold 0 to 255. In JavaScript, <code>(255).toString(16)</code> gives <code>"ff"</code>, and <code>parseInt("ff", 16)</code> gives <code>255</code>.</p>
        """),
        ("The plan", """
            <p>The sliders are the state. Each time that a slider moves, <code>render()</code> reads all the sliders and draws all the page again. There is only one method to draw the page. For this reason, the page always agrees with the sliders.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>color-hex.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Color picker&lt;/h1&gt;

            &lt;div class="panels"&gt;
              &lt;div id="color-panel-rgb"&gt;&lt;p id="color-panel-text-rgb"&gt;&lt;/p&gt;&lt;/div&gt;
              &lt;div id="color-panel-rgba"&gt;&lt;p id="color-panel-text-rgba"&gt;&lt;/p&gt;&lt;/div&gt;
              &lt;div id="color-panel-hex"&gt;&lt;p id="color-panel-text-hex"&gt;&lt;/p&gt;&lt;/div&gt;
            &lt;/div&gt;
            &lt;div class="panels"&gt;
              &lt;div id="color-panel-inverted"&gt;&lt;p id="color-panel-text-inverted"&gt;&lt;/p&gt;&lt;/div&gt;
            &lt;/div&gt;

            &lt;label&gt;Alpha &lt;input type="range" id="alpha" min="0" max="100" value="50"&gt;&lt;/label&gt;
            &lt;label&gt;Red &lt;input type="range" id="red" min="0" max="255" value="200"&gt;&lt;/label&gt;
            &lt;label&gt;Green &lt;input type="range" id="green" min="0" max="255" value="200"&gt;&lt;/label&gt;
            &lt;label&gt;Blue &lt;input type="range" id="blue" min="0" max="255" value="50"&gt;&lt;/label&gt;
            &lt;label&gt;Hex &lt;input type="text" id="hex"&gt;&lt;/label&gt;

            &lt;h2&gt;Lighter&lt;/h2&gt;
            &lt;div id="lighter-color-container" class="swatches"&gt;&lt;/div&gt;

            &lt;h2&gt;Darker&lt;/h2&gt;
            &lt;div id="darker-color-container" class="swatches"&gt;&lt;/div&gt;

            &lt;h2&gt;Favorites&lt;/h2&gt;
            &lt;div id="favorite-color-container" class="swatches"&gt;&lt;/div&gt;</code></pre>
            <p>The lists of lighter colors, darker colors and favorites are empty <code>div</code> elements, which JavaScript fills. When a <code>label</code> contains its input, <code>for</code> is not necessary. This is the CSS:</p>
            <pre><code class="language-css">body {
                font-family: sans-serif;
                max-width: 800px;
                margin: 40px auto;
                padding: 0 16px;
            }

            .panels {
                display: flex;
                flex-wrap: wrap;
            }

            .panels &gt; div {
                flex: 1;
                min-width: 200px;
                height: 120px;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            #color-panel-inverted {
                font-size: 30px;
            }

            label {
                display: flex;
                align-items: center;
                gap: 8px;
                margin-top: 12px;
            }

            label input {
                flex: 1;
            }

            .swatches {
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
            }

            .go-to-color {
                height: 60px;
                display: flex;
                align-items: center;
                justify-content: center;
                text-decoration: none;
            }</code></pre>
            <p><code>display: flex</code> with <code>align-items: center</code> and <code>justify-content: center</code> puts the text in the middle of each panel. The lists of swatches use a grid with <code>repeat(auto-fill, minmax(120px, 1fr))</code>. This grid has as many columns of 120px as the space permits.</p>
            <p>At the start, the script finds the elements, and makes a list of favorite colors:</p>
            <pre><code class="language-javascript">const redSlider = document.getElementById("red");
            const greenSlider = document.getElementById("green");
            const blueSlider = document.getElementById("blue");
            const alphaSlider = document.getElementById("alpha");
            const hexInput = document.getElementById("hex");

            const rgbPanel = document.getElementById("color-panel-rgb");
            const rgbText = document.getElementById("color-panel-text-rgb");
            // ... the same for rgba, hex and inverted

            const lighterList = document.getElementById("lighter-color-container");
            const darkerList = document.getElementById("darker-color-container");
            const favoriteList = document.getElementById("favorite-color-container");

            const favorites = ["#afc0bc", "#7c878f", "#253746", "#8db9ca", "#ca9a8e",
                               "#d9c89e", "#899064", "#6ba4b8", "#d9d9d6", "#caffca"];</code></pre>
        """),
        ("Step 2: Colors as objects", """
            <p>The code keeps a color as an object, for example <code>{ red: 255, green: 136, blue: 0 }</code>. The helpers below only calculate. They do not change the page, so you can test each helper in the console:</p>
            <pre><code class="language-javascript">// Keep a value inside 0-255 and make it a whole number.
            function clamp(value) {
                return Math.min(255, Math.max(0, Math.round(value)));
            }

            // { red: 255, green: 136, blue: 0 } -&gt; "#ff8800"
            function toHex(color) {
                const parts = [color.red, color.green, color.blue].map(function (value) {
                    return clamp(value).toString(16).padStart(2, "0");
                });
                return "#" + parts.join("");
            }</code></pre>
            <p><code>padStart(2, "0")</code> is necessary because <code>(8).toString(16)</code> is only <code>"8"</code>. A hex color must have <code>"08"</code>.</p>
            <p>For the opposite direction, a regular expression makes sure that the text is exactly six hex digits. With the <code>i</code> at the end, upper case and lower case are both correct. <code>slice(0, 2)</code> gives the first two characters. This function reads a hex color:</p>
            <pre><code class="language-javascript">// "#ff8800" -&gt; { red: 255, green: 136, blue: 0 }, or null if not valid.
            function fromHex(hex) {
                hex = hex.replace("#", "");

                if (!/^[0-9a-f]{6}$/i.test(hex)) {
                    return null;
                }
                return {
                    red: parseInt(hex.slice(0, 2), 16),
                    green: parseInt(hex.slice(2, 4), 16),
                    blue: parseInt(hex.slice(4, 6), 16)
                };
            }</code></pre>
        """),
        ("Step 3: Alpha, opposite, lighter and darker", """
            <p>A transparent color on a white page looks like a lighter solid color. To calculate that solid color, the code mixes each part with white (255). Alpha gives the weight. These functions calculate the colors:</p>
            <pre><code class="language-javascript">function onWhite(color, alpha) {
                function mix(value) {
                    return clamp(alpha * value + (1 - alpha) * 255);
                }
                return { red: mix(color.red), green: mix(color.green), blue: mix(color.blue) };
            }

            // The opposite color: black &lt;-&gt; white, red &lt;-&gt; cyan...
            function invert(color) {
                return { red: 255 - color.red, green: 255 - color.green, blue: 255 - color.blue };
            }

            // Positive amount = lighter, negative = darker.
            function shade(color, amount) {
                return {
                    red: clamp(color.red + amount),
                    green: clamp(color.green + amount),
                    blue: clamp(color.blue + amount)
                };
            }</code></pre>
            <p>The text has the opposite color, so you can always read it on the background.</p>
        """),
        ("Step 4: Swatches made with createElement", """
            <p>Each swatch is a link, for example <code>&lt;a href="#ff8800"&gt;</code>. The code makes it with <code>document.createElement</code> and sets <code>textContent</code>. It does not join strings of HTML. Then the HTML cannot have errors. These functions make the swatches:</p>
            <pre><code class="language-javascript">function showSwatches(list, hexColors) {
                list.innerHTML = "";    // remove the old swatches

                hexColors.forEach(function (hex) {
                    const link = document.createElement("a");
                    link.href = hex;
                    link.className = "go-to-color";
                    link.style.backgroundColor = hex;
                    link.style.color = toHex(invert(fromHex(hex)));

                    const label = document.createElement("span");
                    label.textContent = hex;
                    link.appendChild(label);

                    list.appendChild(link);
                });
            }</code></pre>
        """),
        ("Step 5: render()", """
            <p>This function draws the page:</p>
            <pre><code class="language-javascript">function render() {
                const color = {
                    red: Number(redSlider.value),
                    green: Number(greenSlider.value),
                    blue: Number(blueSlider.value)
                };
                const alpha = Number(alphaSlider.value) / 100;

                const solid = onWhite(color, alpha);
                const solidHex = toHex(solid);
                const invertedHex = toHex(invert(solid));

                const rgb = "rgb(" + solid.red + ", " + solid.green + ", " + solid.blue + ")";
                const rgba = "rgba(" + color.red + ", " + color.green + ", " + color.blue + ", " + alpha + ")";

                paintPanel(rgbPanel, rgbText, rgb, invertedHex);
                paintPanel(rgbaPanel, rgbaText, rgba, invertedHex);
                paintPanel(hexPanel, hexText, solidHex, invertedHex);
                paintPanel(invertedPanel, invertedText, invertedHex, solidHex);

                hexInput.value = toHex(color);
                history.replaceState(null, "", toHex(color));

                const lighter = [];
                const darker = [];
                for (let step = 0; step &lt; 50; step += 5) {
                    lighter.push(toHex(shade(color, step)));
                    darker.push(toHex(shade(color, -step)));
                }
                showSwatches(lighterList, lighter);
                showSwatches(darkerList, darker);
            }</code></pre>
            <p><code>paintPanel()</code> sets the background and the text color of a panel, and writes the CSS text in it. The <code>value</code> of a slider is always text, also for <code>type="range"</code>. For this reason, the code uses <code>Number()</code>.</p>
        """),
        ("Step 6: The color in the address", """
            <p>The part of the address after <code>#</code> is the <strong>hash</strong>. When the hash changes, the browser does not load a new page. But it sends a <code>"hashchange"</code> event. The code uses the hash in two directions:</p>
            <ul>
                <li>A swatch is a link to <code>#ff8800</code>. When you click it, the hash changes. The code listens for <code>"hashchange"</code> and moves the sliders.</li>
                <li>When a slider moves, the code writes the color into the hash with <code>history.replaceState()</code>. This changes the address, but adds no history entry. For this reason, the back button does not go through all the slider moves. It also does not send <code>"hashchange"</code>.</li>
              </ul>
            <p>The second part is more important than it seems. Without it, this problem occurs. You click <code>#ff8800</code>, move a slider, and click <code>#ff8800</code> again. The hash does not change, there is no event, and nothing occurs. This code connects the sliders and the hash:</p>
            <pre><code class="language-javascript">function loadHex(hex) {
                const color = fromHex(hex);

                if (color === null) {
                    return;
                }
                redSlider.value = color.red;
                greenSlider.value = color.green;
                blueSlider.value = color.blue;
                alphaSlider.value = 100;
                render();
            }

            window.addEventListener("hashchange", function () {
                loadHex(window.location.hash);
            });</code></pre>
            <p>When you type a valid hex in the hex box, the code also puts it into the address. Then the color loads in the same way:</p>
            <pre><code class="language-javascript">hexInput.addEventListener("input", function () {
                if (fromHex(hexInput.value) !== null) {
                    window.location.hash = hexInput.value.replace("#", "");
                }
            });</code></pre>
        """),
        ("Step 7: Start", """
            <p>At the start, the code shows the favorites. If the address has a color, the code loads it. If not, it draws the default color of the sliders:</p>
            <pre><code class="language-javascript">showSwatches(favoriteList, favorites);

            if (fromHex(window.location.hash) !== null) {
                loadHex(window.location.hash);
            } else {
                render();
            }</code></pre>
        """),
    ],
    "test": [
        "Drag each slider. Make sure that all the panels and swatches change while you drag. <code>\"input\"</code> occurs during the drag, and <code>\"change\"</code> occurs only at the end.",
        "Type <code>ff8800</code> in the hex box. Make sure that the address ends with <code>#ff8800</code>.",
        "Click a swatch, move a slider, and then click the same swatch again. Make sure that the color loads again.",
        "In a new tab, add <code>#253746</code> to the end of the address, and push Enter. Make sure that the page starts with that color.",
    ],
    "try": [
        "Accept short hex colors, for example <code>#f80</code>. If there are three digits, write each digit two times.",
        "Add a slider for hue, with <code>hsl()</code> colors.",
    ],
}
