"""The tutorial for page-search. Build it with: python3 _scripts/make-tutorial.py page-search"""

SPEC = {
    "slug": "page-search", "number": "10", "title": "Page Search",
    "page": "pages/tools/page-search.html",
    "chapter": "02", "chapter_title": "Developer tools",
    "keywords": ["javascript", "regex", "regular expression", "RegExp", "matchAll", "search", "fetch", "DOMParser", "textContent", "sitemap", "sitemap.xml", "sitemapindex", "xml", "application/xml", "parsererror", "radio button", "cors", "iframe", "same-origin", "contentDocument", "async", "await", "for loop", "csv"],
    "open": "<a href=\"/assets/tutorials/page-search.html\">Open the complete page</a>",
    "keep_finished": True,
    "intro": [
        "This tutorial makes a tool that searches many web pages at the same time. You give it a regular expression and a list of pages. The tool downloads each page, and shows the matches on each page. You can write the list, or read it from the <strong>sitemap</strong> of the site.",
        "The tool is useful to examine your own site. For example, you can find the pages that link to an old address, the pages about a product, or the locations of an email address.",
        "The new subjects are <code>matchAll</code>, which finds all matches, and <code>DOMParser</code>, which gives the text of HTML and reads XML. The tool also uses <code>await</code> in a loop, for one page at a time.",
        "{{open}}",
        "Read <a href=\"/tutorials/web/make-request/\">Make Request</a> first. It explains <code>fetch()</code> and CORS.",
    ],
    "steps": [
        ("The pages that the tool can read", """
            <p>The rule is the same as in Make Request. <code>fetch()</code> can read all the pages on the same site as the tool. It can read pages on other sites only if the server permits it with CORS. Most websites do not. For this reason, the tool is best for your own site, and for APIs that permit CORS. The <a href="#firefox-add-on">Firefox add-on</a> version can read all pages.</p>
        """),
        ("Step 1: The page", """
            <p>Make <code>page-search.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Two radio buttons select the source of the pages. Each source has its own part of the form. This is the HTML:</p>
            <pre><code class="language-html">&lt;form id="form"&gt;
              &lt;p&gt;
                Pages from:
                &lt;label&gt;&lt;input type="radio" name="source" value="list" checked&gt; a list of URLs&lt;/label&gt;
                &lt;label&gt;&lt;input type="radio" name="source" value="sitemap"&gt; a sitemap&lt;/label&gt;
              &lt;/p&gt;

              &lt;div id="list-part"&gt;
                &lt;label for="url-list"&gt;Pages to search, one per line&lt;/label&gt;
                &lt;textarea id="url-list" rows="5" spellcheck="false"&gt;&lt;/textarea&gt;
              &lt;/div&gt;

              &lt;div id="sitemap-part" hidden&gt;
                &lt;label for="sitemap-url"&gt;Sitemap address&lt;/label&gt;
                &lt;input id="sitemap-url" type="text" spellcheck="false"&gt;
                &lt;button type="button" id="load"&gt;Load&lt;/button&gt;

                &lt;label for="sitemap"&gt;or paste the sitemap XML&lt;/label&gt;
                &lt;textarea id="sitemap" rows="6" spellcheck="false"&gt;&lt;/textarea&gt;
                &lt;p id="count"&gt;&lt;/p&gt;
              &lt;/div&gt;

              &lt;label for="pattern"&gt;Regular expression (ignores case)&lt;/label&gt;
              &lt;input id="pattern" type="text" spellcheck="false" placeholder="\\bsunt\\b"&gt;

              &lt;label&gt;&lt;input type="checkbox" id="search-html"&gt; Search the HTML source, not the text&lt;/label&gt;

              &lt;button type="submit" id="start"&gt;Search&lt;/button&gt;
            &lt;/form&gt;

            &lt;p id="summary"&gt;&lt;/p&gt;
            &lt;ul id="results"&gt;&lt;/ul&gt;</code></pre>
            <p>Radio buttons with the same <code>name</code> are a group. When you select one button, the other buttons become clear. At the start, the <code>hidden</code> attribute hides the sitemap part.</p>
            <p>Load has <code>type="button"</code>. Usually, a button in a form is a submit button. Without <code>type="button"</code>, Load starts the search.</p>
        """),
        ("Step 2: Change between the two sources", """
            <p>This code shows the part for the selected source:</p>
            <pre><code class="language-javascript">function source() {
                return form.elements.source.value;
            }

            form.addEventListener("change", function () {
                listPart.hidden = source() !== "list";
                sitemapPart.hidden = source() !== "sitemap";
            });</code></pre>
            <p><code>form.elements.source</code> is the group of radio buttons with the name <code>source</code>. Its <code>value</code> is the value of the selected button. The <code>change</code> event goes up from each field to the form. For this reason, one listener on the form is sufficient. When <code>hidden</code> is <code>true</code>, the browser hides the element. When it is <code>false</code>, the browser shows it.</p>
        """),
        ("Step 3: Read a list of URLs", """
            <p>This function reads the list of URLs:</p>
            <pre><code class="language-javascript">function readUrls(text) {
                const urls = [];
                text.split(/\\s+/).forEach(function (part) {
                    if (part === "") {
                        return;
                    }
                    try {
                        const url = new URL(part, location.href).href;
                        if (!urls.includes(url)) {
                            urls.push(url);
                        }
                    } catch (error) {
                        // Not a URL, skip it.
                    }
                });
                return urls;
            }</code></pre>
            <p><code>split(/\\s+/)</code> cuts the text at each group of spaces, tabs and new lines. For this reason, you can write one URL on each line, or many URLs on a line.</p>
            <p><code>new URL(part, location.href)</code> reads the address. The second argument is the base for addresses without a site. For example, <code>/tools/</code> becomes <code>https://www.anderswik.se/tools/</code>. If the text cannot be an address, <code>new URL</code> throws an error, and the code ignores the text. With <code>includes</code>, the code does not search the same page two times.</p>
        """),
        ("Step 4: Sitemaps", """
            <p>Most sites have a list of their pages, which is the sitemap. With the sitemap, search engines can find all the pages.</p>
            <p>The sitemap is usually at <code>/sitemap.xml</code>. Frequently, <code>/robots.txt</code> contains its address. The sitemap is XML. XML looks like HTML, but you make the names of the tags. This is a sitemap:</p>
            <pre><code class="language-xml">&lt;?xml version="1.0" encoding="UTF-8"?&gt;
            &lt;urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"&gt;
              &lt;url&gt;
                &lt;loc&gt;https://example.com/&lt;/loc&gt;
                &lt;lastmod&gt;2026-11-01&lt;/lastmod&gt;
              &lt;/url&gt;
              &lt;url&gt;
                &lt;loc&gt;https://example.com/about/&lt;/loc&gt;
              &lt;/url&gt;
            &lt;/urlset&gt;</code></pre>
            <p>Each page is a <code>&lt;loc&gt;</code> (location) in a <code>&lt;url&gt;</code>. A sitemap can have only 50,000 pages. For this reason, a large site has a <strong>sitemap index</strong>, which is a list of sitemaps with the same <code>&lt;loc&gt;</code> tag:</p>
            <pre><code class="language-xml">&lt;sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"&gt;
              &lt;sitemap&gt;&lt;loc&gt;https://example.com/sitemap-pages.xml&lt;/loc&gt;&lt;/sitemap&gt;
              &lt;sitemap&gt;&lt;loc&gt;https://example.com/sitemap-posts.xml&lt;/loc&gt;&lt;/sitemap&gt;
            &lt;/sitemapindex&gt;</code></pre>
        """),
        ("Step 5: Read the sitemap", """
            <p><code>DOMParser</code> changes text into a document, the same type of object as <code>document</code>. With <code>"application/xml"</code>, it reads XML. This function reads a sitemap:</p>
            <pre><code class="language-javascript">function parseSitemap(xml) {
                const doc = new DOMParser().parseFromString(xml, "application/xml");
                if (doc.querySelector("parsererror")) {
                    throw new Error("This is not valid XML.");
                }
                const locs = [];
                for (const loc of doc.getElementsByTagName("loc")) {
                    locs.push(loc.textContent.trim());
                }
                if (doc.documentElement.localName === "sitemapindex") {
                    return { urls: [], sitemaps: locs };
                }
                return { urls: locs, sitemaps: [] };
            }</code></pre>
            <p>HTML accepts errors. If an end tag is not there, the browser adds it and continues. XML does not accept errors. One error makes all the file incorrect.</p>
            <p>Then <code>parseFromString</code> does not throw an error. It gives a document with a <code>&lt;parsererror&gt;</code> element, which describes the problem. For this reason, the code looks for that element.</p>
            <p><code>getElementsByTagName("loc")</code> finds all the <code>&lt;loc&gt;</code> elements, at all locations. <code>documentElement</code> is the outermost element. Its name shows if this is a <code>urlset</code> or a <code>sitemapindex</code>. The code uses <code>localName</code>, which is the name without a namespace prefix, because some sitemaps have <code>&lt;sm:sitemapindex&gt;</code>.</p>
            <p>To read an index, the code downloads each sitemap in it, and adds its pages:</p>
            <pre><code class="language-javascript">async function download(url) {
                const response = await fetch(url);
                if (!response.ok) {
                    throw new Error("HTTP " + response.status);
                }
                return response.text();
            }

            async function sitemapUrls(xml) {
                const parsed = parseSitemap(xml);
                let urls = parsed.urls;
                for (const address of parsed.sitemaps) {
                    const inner = parseSitemap(await download(address));
                    urls = urls.concat(inner.urls);
                }
                return urls;
            }</code></pre>
            <p>For a usual sitemap, the loop does nothing, and the result is the pages. <code>concat</code> joins two lists into a new list.</p>
            <p>For <code>fetch()</code>, a 404 is not an error. See <a href="/tutorials/web/make-request/">Make Request</a>. Without the <code>response.ok</code> test, a sitemap that is not there gives the text of a "Not found" page. That text is not valid XML, and the message is not clear. The code also uses <code>download</code> for the pages, so the result for a page that is not there is "failed".</p>
            <p>The code downloads the sitemap with <code>fetch()</code>, so CORS also applies. The sitemap of your own site works. The sitemaps of other sites work only if they permit CORS. But you can always open a sitemap in the browser, copy it, and paste it into the text area. The tool must also have access to the pages in the sitemap.</p>
        """),
        ("Step 6: Text, not HTML", """
            <p>A search for <code>class</code> in the HTML of a page finds hundreds of <code>class="..."</code> attributes. Usually, you search the <em>text</em> of the page. <code>DOMParser</code> with <code>"text/html"</code> reads HTML. It does not show the HTML, and it does not run its scripts. This function gives the text of a page:</p>
            <pre><code class="language-javascript">function pageText(html) {
                const doc = new DOMParser().parseFromString(html, "text/html");
                doc.querySelectorAll("script, style, noscript, template").forEach(function (el) {
                    el.remove();
                });
                return doc.body.textContent.replace(/\\s+/g, " ");
            }</code></pre>
            <p><code>textContent</code> is all the text in an element, without tags. But it includes the code in <code>&lt;script&gt;</code> and <code>&lt;style&gt;</code>. For this reason, the code first removes these elements. HTML has many line breaks and indents. <code>replace(/\\s+/g, " ")</code> changes each group of white space into one space. Then a search for <code>Hello world</code> finds <code>Hello&lt;br&gt;\\n    world</code>.</p>
            <p>With the checkbox, you can also search the HTML. Then you can find, for example, a link to an old address in an <code>href</code>.</p>
        """),
        ("Step 7: Find all matches", """
            <p>This function finds all matches in a text:</p>
            <pre><code class="language-javascript">const regex = new RegExp(patternInput.value, "gi");

            function findMatches(text, regex) {
                const counts = {};
                let total = 0;
                for (const match of text.matchAll(regex)) {
                    counts[match[0]] = (counts[match[0]] || 0) + 1;
                    total++;
                }
                return { total: total, counts: counts };
            }</code></pre>
            <p><code>new RegExp(text, flags)</code> makes a regular expression from the text that the user typed. If the text is not a valid expression, for example <code>(abc</code>, it throws an error. For this reason, <code>search()</code> puts it in a <code>try</code>. The flag <code>i</code> ignores upper case and lower case. The flag <code>g</code> is "global", which finds all matches, not only the first match.</p>
            <p><code>matchAll</code> must have the <code>g</code> flag. It gives all the matches, one after the other. <code>match[0]</code> is the text of the match. The code counts each different text. For this reason, the result can show "Test ×3, test ×1", and not a long list.</p>
            <p>Why <code>matchAll</code> and not a loop with <code>regex.exec()</code>? A pattern such as <code>a*</code> can match zero characters. Then an <code>exec</code> loop finds the same empty match at the same location again and again, and the page stops. <code>matchAll</code> moves forward automatically.</p>
        """),
        ("Step 8: One page at a time", """
            <p>First, the code makes the list of pages from the text area or from the sitemap. The sitemap can fail, so the code reads it in a <code>try</code>:</p>
            <pre><code class="language-javascript">let urls;
            try {
                urls = source() === "list" ? readUrls(urlList.value) : await sitemapUrls(sitemapInput.value);
            } catch (error) {
                summary.textContent = "Could not read the sitemap: " + error.message;
                return;
            }</code></pre>
            <p>After this, the source of the list is not important. This code searches the pages:</p>
            <pre><code class="language-javascript">async function searchPage(url, regex) {
                const html = await download(url);
                const text = searchHtml.checked ? html : pageText(html);
                return findMatches(text, regex);
            }

            for (let i = 0; i &lt; urls.length; i++) {
                summary.textContent = "Searching " + (i + 1) + " of " + urls.length + "…";
                try {
                    const found = await searchPage(urls[i], regex);
                    showMatches(rows[i], found);
                } catch (error) {
                    showFailed(rows[i], error);
                }
            }</code></pre>
            <p><code>await</code> in a <code>for</code> loop waits for each page before it starts the next page. This is slower than a download of all the pages at the same time, but it is better for the server. A hundred requests at the same time can look like an attack, and the server can block you.</p>
            <p>The <code>try</code> is in the loop. For this reason, if one page fails, the search continues with the other pages. The code makes the list of results before the loop, with "waiting" for each page. Then you can see the progress.</p>
        """),
    ],
    "test": [
    ],
    "test_intro": """
            <ul>
                <li>Search <code>https://jsonplaceholder.typicode.com/posts/1</code> and <code>https://jsonplaceholder.typicode.com/posts/2</code> for <code>\\bsunt\\b</code>. That API permits CORS, so it works from all sites.</li>
                <li>Add <code>https://example.com/</code>. It fails, because example.com does not permit CORS.</li>
                <li>Select sitemap, paste this text, and search for <code>\\bsunt\\b</code> again. Make sure that the tool finds the same matches:
                  <pre><code class="language-xml">&lt;urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"&gt;
              &lt;url&gt;&lt;loc&gt;https://jsonplaceholder.typicode.com/posts/1&lt;/loc&gt;&lt;/url&gt;
              &lt;url&gt;&lt;loc&gt;https://jsonplaceholder.typicode.com/posts/2&lt;/loc&gt;&lt;/url&gt;
            &lt;/urlset&gt;</code></pre></li>
                <li>Remove the last <code>&gt;</code>. Make sure that the count shows that the XML is not valid.</li>
                <li>Put the complete page on a web server with some other pages, a sitemap index and two sitemaps. Load the index. Make sure that the tool reads the two sitemaps.</li>
                <li>Search for <code>(abc</code>. Make sure that you see an error message, and that the page continues to work.</li>
              </ul>
        """,
    "try": [
        "Show a small part of the text around each match, as a search engine does. <code>match.index</code> is the start of the match.",
        "Search two or three pages at the same time. This makes the search faster, and the server does not receive too many requests.",
        "Also read <code>&lt;lastmod&gt;</code> from the sitemap. Search only the pages that changed after a date.",
        "Find the sitemap automatically. Download <code>/robots.txt</code>, and find a line that starts with <code>Sitemap:</code>.",
        "Follow the links on each page. Then you can search a full site from only its front page.",
    ],
    "after": [
        ("Pages that JavaScript makes: a frame", """
            <p><code>fetch()</code> gives the HTML from the server. Some pages are almost empty HTML, and JavaScript fills them when they show. To search these pages, the <a href="/tools/page-search/">version on this site</a> can load each page in an <code>&lt;iframe&gt;</code>. Then it waits a short time, and reads the text on the page:</p>
            <pre><code class="language-javascript">loader.onload = function () {
                setTimeout(function () {
                    const doc = loader.contentDocument;
                    const text = doc.body.innerText;
                    // search the text
                }, delay);
            };
            loader.src = url;</code></pre>
            <p><code>contentDocument</code> is the document in the frame. But the browser gives it only if the page in the frame is from the <strong>same site</strong>. For all other sites, it is <code>null</code>, and CORS does not change this. Without this rule, all sites can open your webmail in a hidden frame and read it. For this reason, the frame works only for your own site. The tool examines the site before it loads a page:</p>
            <pre><code class="language-javascript">if (new URL(url).origin !== location.origin) {
                // can't be read in a frame, use fetch instead
            }</code></pre>
            <p>An <strong>origin</strong> is the scheme, the host and the port together, for example <code>https://www.anderswik.se</code>. <code>https://anderswik.se</code> and <code>https://www.anderswik.se</code> are different origins.</p>
        """),
        ("The version on this site", """
            <p><a href="/tools/page-search/">Page Search on this site</a> also has these functions:</p>
            <ul>
                <li>A Stop button and a progress bar.</li>
                <li>Flags for the regular expression. For this reason, you can turn off "ignore case".</li>
                <li>If you push Search with only an address, it loads the sitemap automatically.</li>
                <li>If it cannot read a sitemap in an index, it ignores that sitemap, and shows its name. It does not stop. It reads a maximum of 50 sitemaps from an index. Then a very large site does not take too much time.</li>
                <li>A limit. Do a test of your search on the first 10 pages. Then search all the pages.</li>
                <li>It keeps the form in <code>localStorage</code>, in the same way as <a href="/tutorials/web/checklist/">Checklist</a>.</li>
                <li>It saves the results as a CSV file, which you can open in a spreadsheet.</li>
              </ul>
            <p>The code makes the CSV in the same way as the export in <a href="/tutorials/web/make-request/#history-and-library">Make Request</a>, with a <code>Blob</code>. Text with a comma, a quote or a line break goes in quotes. Each quote in the text becomes two quotes:</p>
            <pre><code class="language-javascript">function csvCell(text) {
                return /[",\\n\\r]/.test(text) ? '"' + text.replace(/"/g, '""') + '"' : text;
            }</code></pre>
        """),
        ("Any site: the Firefox add-on", """
            <p>Page Search is also a Firefox add-on with permission for all sites, as <a href="/tutorials/web/make-request/#firefox-add-on">Make Request</a> is. In the add-on, <code>fetch()</code> can read all pages and sitemaps. The frame works only for pages from the add-on. For this reason, in the add-on, always use Download.</p>
        """, "firefox-add-on"),
        "try",
    ],
}
