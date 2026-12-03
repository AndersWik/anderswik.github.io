"""The tutorial for vagrantfile-maker. Build it with: python3 _scripts/make-tutorial.py vagrantfile-maker"""

SPEC = {
    "slug": "vagrantfile-maker", "number": "06", "title": "Vagrantfile maker",
    "game": "vagrant",
    "page": "pages/tools/vagrant.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "fetch", "async", "await", "response.ok", "template", "replaceAll", "download", "data url", "vagrant"],
    "open": "<a href=\"/assets/tutorials/vagrantfile-maker.html\">Open the complete Vagrantfile maker</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a Vagrantfile maker. You select a template, type an IP and a host name, and download a complete <code>Vagrantfile</code>. The new subjects are how to load a file with <code>fetch</code>, and how to download text as a file.",
    ],
    "steps": [
        ("The plan", """
            <ol>
                <li>The templates are usual files in a <code>templates</code> folder next to the page. In the templates, <code>vagrantip</code> is the IP, and <code>vagranturl</code> is the host name.</li>
                <li>When you select a template, the script loads it with <code>fetch</code>.</li>
                <li>While you type, the script replaces the placeholders and shows the result.</li>
                <li>The <strong>Download file</strong> button saves the result as a file with the name <code>Vagrantfile</code>.</li>
              </ol>
        """),
        ("Step 1: The templates", """
            <p>Make a folder for the tool. Put the page and a <code>templates</code> folder in it:</p>
            <pre><code class="language-plaintext">vagrantfile-maker/
                vagrantfile-maker.html
                templates/
                    basic.Vagrantfile
                    web.Vagrantfile</code></pre>
            <p>Each template is a usual Vagrantfile with the placeholders in it. These are the two templates:</p>
            <p><strong>basic.Vagrantfile</strong></p>
            <pre><code class="language-ruby">Vagrant.configure("2") do |config|
              config.vm.box = "ubuntu/jammy64"
              config.vm.network "private_network", ip: "vagrantip"
              config.vm.hostname = "vagranturl"
            end</code></pre>
            <p><strong>web.Vagrantfile</strong></p>
            <pre><code class="language-ruby">Vagrant.configure("2") do |config|
              config.vm.box = "ubuntu/jammy64"
              config.vm.network "private_network", ip: "vagrantip"
              config.vm.hostname = "vagranturl"

              config.vm.provision "shell", inline: &lt;&lt;-SHELL
                apt-get update
                apt-get install -y apache2
                echo "&lt;h1&gt;Hello from vagranturl&lt;/h1&gt;" &gt; /var/www/html/index.html
              SHELL
            end</code></pre>
            <p>Select placeholder words that cannot be at a different location in the file, because the code replaces all copies. The web template uses the host name two times, and the code fills in the two copies.</p>
        """),
        ("Step 2: The page", """
            <p>Make <code>vagrantfile-maker.html</code> from the skeleton in <a href="/tutorials/web/utility-page/">Building a utility page</a>. This is the HTML:</p>
            <pre><code class="language-html">&lt;h1&gt;Vagrantfile maker&lt;/h1&gt;

            &lt;label for="vagrant-ip"&gt;IP&lt;/label&gt;
            &lt;input type="text" id="vagrant-ip" placeholder="192.168.56.10"&gt;

            &lt;label for="vagrant-url"&gt;Host name&lt;/label&gt;
            &lt;input type="text" id="vagrant-url" placeholder="dev.local"&gt;

            &lt;label for="vagrant-file-select"&gt;Template&lt;/label&gt;
            &lt;select id="vagrant-file-select"&gt;
              &lt;option value="templates/basic.Vagrantfile"&gt;Basic&lt;/option&gt;
              &lt;option value="templates/web.Vagrantfile"&gt;Web server&lt;/option&gt;
            &lt;/select&gt;

            &lt;button type="button" id="download"&gt;Download file&lt;/button&gt;
            &lt;a href="#" id="download-content" download="Vagrantfile" hidden&gt;&lt;/a&gt;

            &lt;textarea id="vagrant-file" rows="20" aria-label="Vagrantfile"&gt;&lt;/textarea&gt;</code></pre>
            <p>The <code>value</code> of each option is the address of a template, relative to the page. The download in step 5 uses the hidden link with <code>download="Vagrantfile"</code>. This is the CSS:</p>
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

            input,
            select {
                display: block;
                width: 100%;
                box-sizing: border-box;
                padding: 8px;
            }

            button {
                padding: 8px 16px;
                margin-top: 16px;
            }

            textarea {
                width: 100%;
                box-sizing: border-box;
                margin-top: 16px;
                font-family: monospace;
            }</code></pre>
        """),
        ("Step 3: Load a template with fetch", """
            <p><code>fetch(url)</code> asks the server for a file. The network is slow, so <code>fetch</code> does not give the file immediately. It gives a <strong>promise</strong>, which is a value that comes later. In an <code>async</code> function, <code>await</code> waits for the promise, and the page continues to work. This function loads a template:</p>
            <pre><code class="language-javascript">let template = "";

            async function loadTemplate() {
                fileText.value = "Loading...";

                try {
                    const response = await fetch(templateSelect.value);

                    if (!response.ok) {
                        throw new Error("HTTP " + response.status);
                    }
                    template = await response.text();
                    showFile();
                } catch (error) {
                    fileText.value = "Could not load the Vagrantfile.";
                }
            }</code></pre>
            <p><code>fetch</code> throws an error only when there is no network. If the file is not there, the server sends an answer with status 404 and an error page. Without the <code>response.ok</code> test, that error page goes into the Vagrantfile. <code>response.ok</code> is true for status 200-299. <code>throw</code> goes directly to <code>catch</code>, so the two types of problem show the same message.</p>
            <p>The code keeps the template as it came from the server, with the placeholders in it. Then, each time that the user types, the code can write the values into the template again.</p>
        """),
        ("Step 4: Fill in the placeholders", """
            <p>This function fills in the placeholders:</p>
            <pre><code class="language-javascript">function showFile() {
                let content = template;

                if (ipInput.value !== "") {
                    content = content.replaceAll("vagrantip", ipInput.value);
                }
                if (urlInput.value !== "") {
                    content = content.replaceAll("vagranturl", urlInput.value);
                }

                fileText.value = content;
            }</code></pre>
            <p><code>replace()</code> changes only the first match, and <code>replaceAll()</code> changes all matches. While a box is empty, the placeholder stays. For this reason, you can see the location of the value.</p>
        """),
        ("Step 5: Download the text as a file", """
            <p>A <strong>data URL</strong> holds the content of a file in the link. It is <code>data:text/plain;charset=utf-8,</code> with the URL encoded text after it. The <a href="/tutorials/web/url-encoder/">URL encoder</a> tutorial gives more information about URL encoding.</p>
            <p>The <code>download</code> attribute on a link makes the browser save the file with that name, and not open it. The code puts the data URL in the hidden link, and clicks the link. This function downloads the file:</p>
            <pre><code class="language-javascript">function downloadFile() {
                downloadLink.href = "data:text/plain;charset=utf-8," + encodeURIComponent(fileText.value);
                downloadLink.click();
            }</code></pre>
            <p>The code downloads <code>fileText.value</code>, which is the text box, not the template. If the user changes the text before the download, the file has these changes.</p>
        """),
        ("Step 6: Connect and start", """
            <p>This code connects the page and starts it:</p>
            <pre><code class="language-javascript">ipInput.addEventListener("input", showFile);
            urlInput.addEventListener("input", showFile);
            templateSelect.addEventListener("change", loadTemplate);
            downloadButton.addEventListener("click", downloadFile);

            loadTemplate();</code></pre>
            <p>The last line loads the first template immediately when the page opens.</p>
        """),
    ],
    "test": [
        "Type <code>192.168.56.10</code> and <code>dev.local</code>. Make sure that the two values show in the text while you type.",
        "Change the template. Make sure that the new template has the same values.",
        "Push <strong>Download file</strong>, and open the file. Make sure that it is the same as the text box.",
        "In the developer tools, change the <code>value</code> of one option to a file that does not exist. Select that option. Make sure that you see \"Could not load the Vagrantfile.\"",
    ],
    "test_intro": """
            <p>For safety, <code>fetch</code> cannot read files when you open a page directly from the disk. Then the address starts with <code>file://</code>. For this reason, this page must have a small web server. Python has a web server. Run this command in the <code>vagrantfile-maker</code> folder:</p>
            <pre><code class="language-bash">$ python3 -m http.server 8000</code></pre>
            <p>Then open <code>http://localhost:8000/vagrantfile-maker.html</code>. To stop the server at the end, push <code>Ctrl+C</code> in the terminal.</p>
        """,
    "try": [
        "Add a field for the quantity of memory, with a <code>vagrantmemory</code> placeholder in the templates.",
        "Before the code uses the IP, make sure that it looks like an IP. For example, use <code>/^\\d{1,3}(\\.\\d{1,3}){3}$/</code>. If it is not an IP, give the box a red border.",
    ],
}
