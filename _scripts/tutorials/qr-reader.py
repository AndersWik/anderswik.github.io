"""The tutorial for qr-reader. Build it with: python3 _scripts/make-tutorial.py qr-reader"""

SPEC = {
    "slug": "qr-reader", "number": "05", "title": "QR Reader",
    "page": "pages/tools/qr-reader.html",
    "chapter": "05", "chapter_title": "Phone sensors",
    "keywords": ["javascript", "camera", "getUserMedia", "video", "facingMode", "playsinline", "QR code", "BarcodeDetector", "jsQR", "library", "feature detection", "canvas", "getImageData", "pixels", "regular expression", "URL", "clipboard", "createImageBitmap", "file input", "textContent", "localStorage"],
    "open": "<a href=\"/assets/tutorials/qr-reader.html\">Open the complete reader</a> (it must have a camera, and a page on https)",
    "keep_finished": True,
    "intro": [
        "Point the camera at a QR code, and the page reads it. The code can be a link, a Wi-Fi network with its password, or only text. The page can also read a QR code from a picture, and it keeps the last ten codes.",
        "Read the <a href=\"/tutorials/web/guitar-tuner/\">Guitar tuner</a> tutorial first. The code asks for the camera in the same way as for the microphone. The new subjects are:",
        "<ul><li>A function that some browsers have and some do not have, with a <strong>library</strong> for the other browsers.</li><li>Safe use of text from unknown persons.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>qr-reader.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The camera picture is a <code>&lt;video&gt;</code> in a square box, with a frame on top to aim. Below it are the result, the Start button, a file input for pictures, and the codes that you read before. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;QR Reader&lt;/h1&gt;
            &lt;p id="message"&gt;Press Start and point the camera at a QR code.&lt;/p&gt;

            &lt;div id="viewfinder" class="viewfinder"&gt;
              &lt;video id="video" playsinline muted&gt;&lt;/video&gt;
              &lt;div class="frame"&gt;&lt;/div&gt;
            &lt;/div&gt;

            &lt;div id="result" class="result" hidden&gt;
              &lt;p id="result-type" class="label"&gt;Text&lt;/p&gt;
              &lt;p id="result-text" class="result-text"&gt;&lt;/p&gt;
              &lt;p id="result-host" class="result-host" hidden&gt;&lt;/p&gt;
              &lt;a id="open-link" target="_blank" rel="noopener noreferrer" hidden&gt;Open link&lt;/a&gt;
              &lt;button type="button" id="copy"&gt;Copy&lt;/button&gt;
            &lt;/div&gt;

            &lt;button type="button" id="button-start"&gt;Start&lt;/button&gt;

            &lt;p class="label"&gt;&lt;label for="file"&gt;Or read a QR code from a picture&lt;/label&gt;&lt;/p&gt;
            &lt;input type="file" id="file" accept="image/*"&gt;

            &lt;div id="history-box" hidden&gt;
              &lt;p class="label"&gt;Read before&lt;/p&gt;
              &lt;ul id="history" class="history"&gt;&lt;/ul&gt;
              &lt;button type="button" id="clear-history"&gt;Clear the list&lt;/button&gt;
            &lt;/div&gt;
            &lt;p id="engine"&gt;&amp;nbsp;&lt;/p&gt;</code></pre>
            <p><code>hidden</code> hides an element until the code shows it. The CSS makes the box square with <code>aspect-ratio: 1 / 1</code>. <code>object-fit: cover</code> fills the box with the camera picture, and cuts the sides.</p>
            <p>The frame makes all the area outside it darker with a special method. A very large <code>box-shadow</code> goes 999 pixels out from the frame. The <code>overflow: hidden</code> of the box cuts it at the edges. All the CSS is in the complete page below.</p>
        """),
        ("Step 2: The camera", """
            <p>This function starts the camera:</p>
            <pre><code class="language-javascript">async function start() {
                if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                    message.textContent = "This browser can't use a camera here. It needs a page on https.";
                    return;
                }
                try {
                    // "environment" is the camera on the back, if there is one.
                    stream = await navigator.mediaDevices.getUserMedia({
                        video: { facingMode: "environment" },
                        audio: false
                    });
                } catch (error) {
                    message.textContent = error.name === "NotFoundError"
                        ? "No camera found. You can still read a QR code from a picture."
                        : "The page may not use the camera. Allow it in the browser's settings.";
                    return;
                }
                video.srcObject = stream;
                await video.play();
                scanning = true;
                viewfinder.classList.remove("found");
                startButton.textContent = "Stop";
                startButton.className = "btn btn-warning";
                message.textContent = "Point the camera at a QR code.";
                requestAnimationFrame(scan);
            }</code></pre>
            <ul>
                <li><code>getUserMedia</code> asks for the camera with <code>video</code>, as the Guitar tuner asks for the microphone with <code>audio</code>. It works only on <code>https://</code> pages.</li>
                <li><code>facingMode: "environment"</code> asks for the camera on the back of the phone. A computer has only one camera, and uses it.</li>
                <li><code>video.srcObject = stream</code> puts the camera picture into the video, and <code>play()</code> starts it.</li>
                <li>On an iPhone, a video goes to full screen when it plays, if it does not have <code>playsinline</code>. For this reason, the <code>&lt;video&gt;</code> tag has it. With <code>muted</code>, the video can play without a touch.</li>
              </ul>
            <p>Stop turns off the camera and its light. When you change to a different app, the <code>visibilitychange</code> event also runs this function. For this reason, the camera never stays on in the background:</p>
            <pre><code class="language-javascript">function stop(text) {
                scanning = false;
                if (stream !== null) {
                    stream.getTracks().forEach(function (track) { track.stop(); });   // the camera light goes off
                    stream = null;
                }
                video.srcObject = null;
                startButton.textContent = current === null ? "Start" : "Scan again";
                startButton.className = "btn btn-success";
                message.textContent = text;
            }</code></pre>
        """),
        ("Step 3: Two methods to read a code", """
            <p>It is difficult to read a QR code. The reader must find the three squares in the corners. If the code is at an angle, it must make the picture straight. It must read the black and white squares as bits, and correct the bits that have errors.</p>
            <p>Some browsers can do all of this with the <strong>BarcodeDetector</strong>. Chrome and Edge on Android and Mac have it. Safari on iPhone and Firefox do not.</p>
            <p>For this reason, the code first looks for a BarcodeDetector that reads QR codes. The code looks for a function, not for the name of a browser. The name of this method is <strong>feature detection</strong>:</p>
            <pre><code class="language-javascript">async function makeDetector() {
                if (!("BarcodeDetector" in window)) {
                    return null;
                }
                try {
                    const formats = await BarcodeDetector.getSupportedFormats();
                    if (formats.includes("qr_code")) {
                        return new BarcodeDetector({ formats: ["qr_code"] });
                    }
                } catch (error) {
                    // No built-in reader after all.
                }
                return null;
            }</code></pre>
            <p>For all other browsers, the code uses <strong>jsQR</strong>. jsQR is a library, which is code from a different person, in its own file. The page loads it before its own script. Set a fixed version, here 1.4.0, so that the library cannot change. Also add <code>integrity</code>, which is a fingerprint of the file. If a person changes the file on the other site, the fingerprint is different, and the browser does not run the file:</p>
            <pre><code class="language-html">&lt;script src="https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.js"
                    integrity="sha384-b5Ya4Bq3qCyz39m2ISh+4DxjAIljdeFwK/BsXLuj9gugaNwAcj/ia15fxNZL9Nlx"
                    crossorigin="anonymous"&gt;&lt;/script&gt;</code></pre>
            <p>The QR Reader on this site keeps its own copy of the file, next to its other files. For this reason, it also works offline when you install it as an app.</p>
            <p>Then one function reads a code with the two methods:</p>
            <pre><code class="language-javascript">async function readCode(picture, width, height, thorough) {
                if (detector !== null) {
                    try {
                        const codes = await detector.detect(picture);
                        return codes.length &gt; 0 ? codes[0].rawValue : null;
                    } catch (error) {
                        return null;
                    }
                }
                const scale = Math.min(1, (thorough ? PICTURE_SIZE : VIDEO_SIZE) / Math.max(width, height));
                canvas.width = Math.round(width * scale);
                canvas.height = Math.round(height * scale);
                ctx.drawImage(picture, 0, 0, canvas.width, canvas.height);
                const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height);
                const code = jsQR(pixels.data, pixels.width, pixels.height, {
                    inversionAttempts: thorough ? "attemptBoth" : "dontInvert"
                });
                return code ? code.data : null;
            }</code></pre>
            <ul>
                <li>The BarcodeDetector accepts the video or the picture without a change. It gives a list of the codes that it found.</li>
                <li>jsQR must have the <strong>pixels</strong>. The code draws the picture on a canvas that it never shows. <code>getImageData</code> gives its pixels as a long list of numbers. For each pixel, the numbers give red, green, blue and alpha.</li>
                <li>A camera picture can have a width of 1920 pixels, and jsQR is slow with that many pixels. With a maximum width of 640, it is much faster. The picture is also sufficiently sharp for a code that fills the frame.</li>
                <li>Most codes are dark on light. <code>inversionAttempts: "dontInvert"</code> looks only for these codes, which is two times faster. For a picture, the speed is not important. Then <code>"attemptBoth"</code> also finds light codes on a dark background.</li>
              </ul>
        """),
        ("Step 4: Look some times each second", """
            <p>This function runs for each frame:</p>
            <pre><code class="language-javascript">function scan(now) {
                if (!scanning) {
                    return;
                }
                requestAnimationFrame(scan);
                if (busy || now - lastScan &lt; SCAN_EVERY || video.readyState &lt; video.HAVE_CURRENT_DATA) {
                    return;
                }
                busy = true;
                lastScan = now;
                readCode(video, video.videoWidth, video.videoHeight, false).then(function (text) {
                    busy = false;
                    if (text !== null &amp;&amp; scanning) {
                        viewfinder.classList.add("found");
                        if (navigator.vibrate) {
                            navigator.vibrate(80);
                        }
                        show(text);
                        remember(text);
                        stop("Found a QR code.");
                    }
                });
            }</code></pre>
            <p>This function runs for each frame, approximately 60 times each second. But it looks for a code only each 150 milliseconds. That is sufficient, and gives the phone time for its other work. <code>readCode</code> takes a short time. For this reason, <code>busy</code> makes sure that a new search never starts before the last search ends. When the code finds a QR code, the frame becomes green, the phone vibrates, and the camera stops.</p>
        """),
        ("Step 5: The content of the code", """
            <p>A QR code holds only text. Some text has a pattern. A link starts with <code>https://</code>. A Wi-Fi network looks like <code>WIFI:T:WPA;S:MyNetwork;P:secret;;</code>. In it, <code>S</code> is the name of the network, and <code>P</code> is the password. This function describes the content:</p>
            <pre><code class="language-javascript">function describe(text) {
                if (/^https?:\\/\\//i.test(text)) {
                    let host = "";
                    try {
                        host = new URL(text).hostname;
                    } catch (error) {
                        // Not a real address after all: show it as text.
                        return { type: "Text", text: text, copy: text };
                    }
                    return { type: "Link", text: text, copy: text, link: text, host: host };
                }
                if (/^WIFI:/i.test(text)) {
                    // WIFI:T:WPA;S:name;P:password;; where \\ makes the next letter plain.
                    const fields = {};
                    const pattern = /([A-Z]):((?:\\\\.|[^;])*);/g;
                    let match;
                    while ((match = pattern.exec(text.slice(5))) !== null) {
                        fields[match[1]] = match[2].replace(/\\\\(.)/g, "$1");
                    }
                    if (fields.S) {
                        return {
                            type: "Wi-Fi network",
                            text: "Network: " + fields.S + (fields.P ? "\\nPassword: " + fields.P : ""),
                            copy: fields.P || fields.S
                        };
                    }
                }
                return { type: "Text", text: text, copy: text };
            }</code></pre>
            <ul>
                <li><code>new URL(text)</code> divides a link into its parts. Its <code>hostname</code> is the site of the link, for example <code>www.anderswik.se</code>.</li>
                <li>In the Wi-Fi pattern, a <code>;</code> ends each field. In a name or a password, a <code>;</code> becomes <code>\\;</code>. The <strong>regular expression</strong> <code>((?:\\\\.|[^;])*)</code> finds a series of characters. Each character is a backslash and a letter, or a letter that is not <code>;</code>. Then <code>replace(/\\\\(.)/g, "$1")</code> removes the backslashes.</li>
              </ul>
        """),
        ("Step 6: Show the content safely", """
            <p>All persons can put a QR code on a poster. It can hold a link to a false bank, or text that looks like HTML. Three rules keep the reader safe:</p>
            <pre><code class="language-javascript">function show(text) {
                current = describe(text);
                resultType.textContent = current.type;
                resultText.textContent = current.text;   // textContent, never innerHTML: a code may hold anything
                resultHost.hidden = !current.host;
                resultHost.textContent = current.host ? "Goes to " + current.host : "";
                openLink.hidden = !current.link;
                openLink.href = current.link || "#";
                copyButton.textContent = current.type === "Wi-Fi network" ? "Copy password" : "Copy";
                resultBox.hidden = false;
            }</code></pre>
            <ul>
                <li><strong>Text, never HTML.</strong> <code>textContent</code> shows the code as letters. With <code>innerHTML</code>, a code with <code>&lt;img src=x onerror=...&gt;</code> in it runs its own script on the page.</li>
                <li><strong>Never open a link automatically.</strong> You see the full address and its site, and you decide. A code for <code>https://www.anderswik.se.bad-site.com</code> shows "Goes to www.anderswik.se.bad-site.com".</li>
                <li><strong>Only web links have a button.</strong> You can open only <code>http</code> and <code>https</code> links. The page shows a link such as <code>javascript:...</code> as text. The link opens in a new tab with <code>rel="noopener"</code>, so the new page cannot have access to the reader.</li>
              </ul>
            <p>Copy uses the clipboard, which also works only on <code>https</code> pages:</p>
            <pre><code class="language-javascript">copyButton.addEventListener("click", async function () {
                if (current === null) {
                    return;
                }
                const label = copyButton.textContent;
                try {
                    await navigator.clipboard.writeText(current.copy);
                    copyButton.textContent = "Copied";
                } catch (error) {
                    copyButton.textContent = "Can't copy here";
                }
                setTimeout(function () { copyButton.textContent = label; }, 1500);
            });</code></pre>
        """),
        ("Step 7: Pictures, and old codes", """
            <p>A computer can have no camera, and a QR code can be in a screenshot. With the file input, you can select a picture. <code>createImageBitmap</code> changes the file into a picture that the two readers accept:</p>
            <pre><code class="language-javascript">fileInput.addEventListener("change", async function () {
                const file = fileInput.files[0];
                if (!file) {
                    return;
                }
                if (scanning) {
                    stop("");
                }
                let picture;
                try {
                    picture = await createImageBitmap(file);
                } catch (error) {
                    message.textContent = "That file isn't a picture this browser can open.";
                    return;
                }
                const text = await readCode(picture, picture.width, picture.height, true);
                fileInput.value = "";
                if (text === null) {
                    message.textContent = "No QR code found in the picture. Try a sharper one, or one closer to the code.";
                    return;
                }
                show(text);
                remember(text);
                startButton.textContent = "Start";
                message.textContent = "Read a QR code from the picture.";
            });</code></pre>
            <p>The code saves each QR code in <code>localStorage</code>, the newest first, with a maximum of ten. When you read a code again, it moves to the top. It is not two times in the list:</p>
            <pre><code class="language-javascript">function remember(text) {
                history = [text].concat(history.filter(function (old) { return old !== text; })).slice(0, HISTORY_LENGTH);
                try {
                    localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
                } catch (error) {
                    // Not saved, but the list still works until the page is closed.
                }
                drawHistory();
            }</code></pre>
            <p>The code makes the list with <code>createElement</code> and <code>textContent</code>, for the same reason as in step 6.</p>
        """),
    ],
    "test": [
        "Read a QR code from a phone screen, a poster, or a package. Make sure that the frame becomes green.",
        "Read a Wi-Fi code, as on many routers. Make sure that Copy password copies only the password.",
        "Read the same code two times. Make sure that it is in the list only one time.",
        "While the reader scans, change to a different app. Make sure that the camera light goes off.",
        "The line at the bottom shows the reader that the browser uses. Do a test on a phone with Chrome, and on a phone with Safari.",
    ],
    "test_intro": """
            <p>You can test the reader without a phone. Make some QR codes as pictures, for example with the <code>qrcode</code> package of Python. Give them to <code>readCode</code>. These are the results of this test in Firefox, which has no BarcodeDetector and uses jsQR:</p>
            <ul>
                <li>The reader correctly read a link and a line of text. It also read a Wi-Fi code with a <code>\\;</code> in the name and in the password. <code>describe</code> gave the correct name and password.</li>
                <li>The reader found a light code on a dark background only with <code>"attemptBoth"</code>. This is correct. Pictures find this code, but the camera, which is faster, does not.</li>
              </ul>
            <p>Then do a test with the camera:</p>
        """,
    "try": [
        "Also make QR codes. Type a text, and draw its code on a canvas. Without a library, this is much more work.",
        "Read other codes. The BarcodeDetector can also read the barcodes on food, <code>\"ean_13\"</code>.",
        "Draw an outline round the code that the reader found. The two readers give the positions of its corners.",
    ],
}
