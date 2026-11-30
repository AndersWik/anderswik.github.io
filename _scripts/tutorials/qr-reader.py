"""The tutorial for qr-reader. Build it with: python3 _scripts/make-tutorial.py qr-reader"""

SPEC = {
    "slug": "qr-reader", "number": "05", "title": "QR Reader",
    "page": "pages/tools/qr-reader.html",
    "chapter": "05", "chapter_title": "Phone sensors",
    "keywords": ["javascript", "camera", "getUserMedia", "video", "facingMode", "playsinline", "QR code", "BarcodeDetector", "jsQR", "library", "feature detection", "canvas", "getImageData", "pixels", "regular expression", "URL", "clipboard", "createImageBitmap", "file input", "textContent", "localStorage"],
    "open": "<a href=\"/assets/tutorials/qr-reader.html\">Open the finished reader</a> (it needs a camera, and a page on https)",
    "keep_finished": True,
    "intro": [
        "Point the camera at a QR code, and the page reads it: a link, a Wi-Fi network with its password, or just text. It can also read a QR code from a picture, and it remembers the last ten codes.",
        "Read the <a href=\"/tutorials/web/guitar-tuner/\">Guitar tuner</a> first: the camera is asked for in the same way as the microphone. The new ideas are using a feature the browser may or may not have, with a <strong>library</strong> to fall back on, and handling text from strangers safely.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>qr-reader.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The camera picture is a <code>&lt;video&gt;</code> in a square box, with a frame on top to aim with. Under it are the result, the Start button, a file input for pictures, and the codes read before:</p>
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
            <p><code>hidden</code> hides an element until we show it. The CSS makes the box square with <code>aspect-ratio: 1 / 1</code>, and <code>object-fit: cover</code> fills it with the camera picture, cutting off the sides. The frame darkens everything outside it with a trick: a huge <code>box-shadow</code> spreads 999 pixels out from the frame, and the box's <code>overflow: hidden</code> cuts it off at the edges. It is all in the complete page below.</p>
        """),
        ("Step 2: The camera", """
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
                <li><code>getUserMedia</code> asks for the camera with <code>video</code>, the way the Guitar tuner asks for the microphone with <code>audio</code>. It only works on <code>https://</code> pages.</li>
                <li><code>facingMode: "environment"</code> asks for the camera on the back, the one facing the world. A computer only has one camera, and gets that.</li>
                <li>The camera goes into the video with <code>video.srcObject = stream</code>, and <code>play()</code> starts it.</li>
                <li>On an iPhone, a video jumps to full screen when it plays, unless it has <code>playsinline</code>. That is why the <code>&lt;video&gt;</code> tag has it. <code>muted</code> lets it play without a tap.</li>
              </ul>
            <p>Stopping turns the camera off, and its light with it. It is also called when you switch to another app, through the <code>visibilitychange</code> event, so the camera never stays on in the background:</p>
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
        ("Step 3: Two ways to read a code", """
            <p>Reading a QR code is hard. The reader must find the three squares in the corners, straighten the picture if the code is held at an angle, read the black and white squares as bits, and fix the bits that were misread. Some browsers have all of that built in: the <strong>BarcodeDetector</strong>. But only some: Chrome and Edge on Android and Mac have it, Safari on iPhone and Firefox don't.</p>
            <p>So we first check if the browser has one that reads QR codes. Checking for a feature, instead of for a browser name, is called <strong>feature detection</strong>:</p>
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
            <p>For all other browsers we use <strong>jsQR</strong>, a library: someone else's code, in a file of its own, that we load before our own script. Pin the version, here 1.4.0, so it can't change under you, and add <code>integrity</code>, a fingerprint of the file. If the file on the other site is ever changed, the fingerprint doesn't match and the browser won't run it:</p>
            <pre><code class="language-html">&lt;script src="https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.js"
                    integrity="sha384-b5Ya4Bq3qCyz39m2ISh+4DxjAIljdeFwK/BsXLuj9gugaNwAcj/ia15fxNZL9Nlx"
                    crossorigin="anonymous"&gt;&lt;/script&gt;</code></pre>
            <p>The QR Reader on this site keeps its own copy of the file instead, next to its other files, so it also works offline when it is installed as an app.</p>
            <p>Then one function reads a code either way:</p>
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
                <li>The BarcodeDetector takes the video or picture as it is, and gives a list of the codes it found.</li>
                <li>jsQR needs the <strong>pixels</strong>. We draw the picture on a canvas that is never shown, and <code>getImageData</code> gives its pixels as a long list of numbers: red, green, blue and alpha, for every pixel.</li>
                <li>A camera picture can be 1920 pixels wide, and jsQR is slow on that many pixels. Shrunk to at most 640, it is much faster, and still sharp enough for a code that fills the frame.</li>
                <li>Most codes are dark on light. <code>inversionAttempts: "dontInvert"</code> only looks for those, which is twice as fast. For a picture, where speed doesn't matter, <code>"attemptBoth"</code> also finds light codes on a dark background.</li>
              </ul>
        """),
        ("Step 4: Looking a few times a second", """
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
            <p>This runs every frame, about 60 times a second, but only looks for a code every 150 milliseconds: that is plenty, and leaves the phone time for everything else. <code>readCode</code> takes a little while, so <code>busy</code> makes sure we never start a new look before the last one is done. When a code is found, the frame turns green, the phone buzzes, and the camera stops.</p>
        """),
        ("Step 5: What is in the code?", """
            <p>A QR code just holds text. Some text follows a pattern: a link starts with <code>https://</code>, and a Wi-Fi network looks like <code>WIFI:T:WPA;S:MyNetwork;P:secret;;</code>, where <code>S</code> is the network's name and <code>P</code> the password.</p>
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
                <li><code>new URL(text)</code> takes a link apart. Its <code>hostname</code> is the site it goes to, like <code>www.anderswik.se</code>.</li>
                <li>In the Wi-Fi pattern, a <code>;</code> ends each field. A name or password that has a <code>;</code> in it writes <code>\\;</code> instead. The <strong>regular expression</strong> <code>((?:\\\\.|[^;])*)</code> reads "any number of: a backslash and any letter, or any letter but <code>;</code>". Then <code>replace(/\\\\(.)/g, "$1")</code> takes the backslashes away.</li>
              </ul>
        """),
        ("Step 6: Showing it safely", """
            <p>A QR code on a poster could have been put there by anyone. It may hold a link to a fake bank, or text made to look like HTML. Three rules keep the reader safe:</p>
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
                <li><strong>Text, never HTML.</strong> <code>textContent</code> shows the code as letters. If we used <code>innerHTML</code>, a code with <code>&lt;img src=x onerror=...&gt;</code> in it would run its own script on our page.</li>
                <li><strong>Never open a link by itself.</strong> You see the whole address, and the site it goes to, and decide. A code for <code>https://www.anderswik.se.bad-site.com</code> shows "Goes to www.anderswik.se.bad-site.com".</li>
                <li><strong>Only web links get a button.</strong> Only <code>http</code> and <code>https</code> links can be opened. A link like <code>javascript:...</code> is shown as text. The link opens in a new tab with <code>rel="noopener"</code>, so the new page can't reach back to ours.</li>
              </ul>
            <p>Copy uses the clipboard, which also only works on <code>https</code> pages:</p>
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
        ("Step 7: Pictures, and codes read before", """
            <p>A computer may have no camera, and a QR code may be in a screenshot. The file input lets you pick a picture. <code>createImageBitmap</code> turns the file into a picture that both readers can take:</p>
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
            <p>Every code read is saved in <code>localStorage</code>, newest first, at most ten. A code read again moves to the top, instead of being in the list twice:</p>
            <pre><code class="language-javascript">function remember(text) {
                history = [text].concat(history.filter(function (old) { return old !== text; })).slice(0, HISTORY_LENGTH);
                try {
                    localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
                } catch (error) {
                    // Not saved, but the list still works until the page is closed.
                }
                drawHistory();
            }</code></pre>
            <p>The list is made with <code>createElement</code> and <code>textContent</code>, for the same reason as in step 6.</p>
        """),
    ],
    "test": [
        "Read a QR code from a phone screen, a poster, or a package. The frame should turn green.",
        "Read a Wi-Fi code, like the one on many routers. Copy password should copy just the password.",
        "Read the same code twice. It should only be in the list once.",
        "Switch to another app while it scans. The camera light should go off.",
        "The line at the bottom tells which reader the browser uses. Try a phone with Chrome and one with Safari.",
    ],
    "test_intro": """
            <p>To test reading without holding up a phone, make a few QR codes as pictures, for example with Python's <code>qrcode</code> package, and give them to <code>readCode</code>. Tested like that in Firefox, which has no BarcodeDetector and so uses jsQR:</p>
            <ul>
                <li>A link, a line of text, and a Wi-Fi code with a <code>\\;</code> in both the name and the password were all read right, and <code>describe</code> gave the right name and password.</li>
                <li>A light code on a dark background was only found with <code>"attemptBoth"</code>, as expected: so pictures find it, and the camera, which is quicker, doesn't.</li>
              </ul>
            <p>Then test with the camera:</p>
        """,
    "try": [
        "Make QR codes too: type a text, and draw its code on a canvas. That is a lot more work without a library.",
        "Read other codes: the BarcodeDetector also knows the barcodes on food, <code>\"ean_13\"</code>.",
        "Draw an outline round the code that was found. Both readers tell where its corners are.",
    ],
}
