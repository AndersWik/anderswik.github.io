#!/usr/bin/env python3
"""
Build a game's tutorial page, and its finished game, from the game's files
and a spec in _scripts/tutorials/<slug>.py.

    python3 _scripts/make-tutorial.py mines                    one tutorial
    python3 _scripts/make-tutorial.py mines hnefatafl          several
    python3 _scripts/make-tutorial.py --all                    every spec

It writes:

    pages/tutorials/web/<chapter>-<number>-<slug>.html    the tutorial
    assets/tutorials/<slug>.html                      the finished game, one file

The code in the tutorial is copied from the game itself
(pages/games/<slug>.html, assets/<slug>/<slug>.css and <slug>.js), so after
changing a game, run this again and the tutorial matches. Tools work the same
way, with "page" set to their page in pages/tools/. A tutorial that builds a
simpler or older version than the app on the site is kept as a snapshot
instead ("keep_finished"): its code is in the spec, not copied.

A spec is a Python file with one dict, SPEC:

    slug           the tutorial's address, and the game, as in assets/<slug>/
    game           the game, when its slug is not the tutorial's (optional)
    page           the app's page, if not pages/games/<game>.html, like
                   pages/tools/<game>.html for a tool, or
                   pages/screensavers/<game>.html (optional)
    number         its place in the chapter, like "15"
    chapter        "06" (the default) or another chapter, like "07"
    chapter_title  "Casino games" (the default), "Board games", ...
    title          the tutorial's title
    keywords       a list of words; quote any that start with ":"
    intro          paragraphs before the steps; one that starts with <pre, <ol
                   or <ul is written as it is, not as a paragraph, and
                   "{{open}}" is where the link to the finished game goes
                   (without it, the link comes after the intro)
    open           the link to the finished game, if not the usual one
    finished       where to write the finished game, if not the usual
                   assets/tutorials/<slug>.html
    keep_finished  True to keep the finished game file as it is, and show it
                   as the complete page, instead of making it from the game's
                   files: for a tutorial that builds a simpler or older
                   version of the game (optional)
    steps          a list of (heading, text); the text is HTML, indented by
                   12 spaces, with placeholders for code (see below). Steps
                   are usually called "Step 1: ...", and other sections, like
                   "The rules", can come between them
    test           list items for the "Test it" step, added last (can be
                   empty; without the key, there is no "Test it" step)
    test_intro     HTML before that list, like a step's text (optional)
    test_more      HTML after that list, like a step's text (optional)
    before_complete  (heading, text) sections between "Test it" and the
                   complete page (optional)
    try            list items for "Try this" (optional)
    after          more (heading, text) sections at the end, like "Next"; the
                   string "try" in the list is where "Try this" goes, if
                   not first (optional)
                   Any section can be (heading, text, id), for <h2 id="...">.
    file_name      the file name above the complete page, if not <slug>.html
                   (None: no file name)
    app            a sentence for "Make it an app" (optional: without it,
                   there is no such section)
    app_more       a sentence after the usual text of "Make it an app" (optional)

Placeholders in a step's text:

    {{html}}               the page's HTML
    {{css:selector}}       one CSS rule, as in the finished page (".game " removed)
    {{fn:name}}            a whole JavaScript function
    {{js:start|end}}       JavaScript lines: from the line that starts with
                           "start" to the next line that starts with "end".
                           An empty end is just the one line; "=}" ends at a
                           line that is exactly "}".

Needs: Python 3.
"""

import argparse
import html
import re
import runpy
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = Path(__file__).resolve().parent / "tutorials"


def esc(text):
    return html.escape(text, quote=False)


def indent(text, n):
    return "\n".join((" " * n + line if line.strip() else "") for line in text.split("\n"))


def convert(css):
    """The game's CSS as in the finished page: .game removed, indents doubled."""
    css = re.sub(r"^\.game \{", "body {", css, flags=re.M).replace(".game ", "")

    def fix(m):
        n = len(m.group(1))
        return " " * (n * 2 if n % 2 == 0 else (n - 3) * 2 + 3 if n >= 3 else n)
    return re.sub(r"^( +)", fix, css, flags=re.M)


def build(spec):
    """Write the tutorial and the finished game. Returns the tutorial's path."""
    slug = spec["slug"]
    game = spec.get("game", slug)
    files = [ROOT / spec.get("page", f"pages/games/{game}.html"), ROOT / f"assets/{game}/{game}.css",
             ROOT / f"assets/{game}/{game}.js"]
    if all(f.is_file() for f in files):
        page = files[0].read_text(encoding="utf-8")
        body = re.match(r"^---\n.*?\n---\n(.*)$", page, re.S).group(1)
        body = body.split('<p class="text-center')[0].strip("\n")
        css = convert(files[1].read_text(encoding="utf-8")).rstrip("\n")
        js = files[2].read_text(encoding="utf-8").rstrip("\n")
    elif spec.get("keep_finished"):
        # A snapshot needs no app: its code is all in the spec.
        body = css = js = ""
    else:
        sys.exit(f"{slug}: " + ", ".join(str(f.relative_to(ROOT)) for f in files if not f.is_file()) + " not found")
    lines = js.split("\n")
    title = spec["title"]
    chapter = spec.get("chapter", "06")
    chapter_title = spec.get("chapter_title", "Casino games")

    # The finished game: the page, its CSS and its JavaScript in one file.
    standalone = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n  <meta charset=\"utf-8\">\n"
                  "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
                  f"  <title>{title}</title>\n  <style>\n" + indent(css, 4) + "\n  </style>\n</head>\n<body>\n"
                  + indent(body, 2) + "\n\n  <script>\n" + indent(js, 4) + "\n  </script>\n</body>\n</html>\n")
    finished = ROOT / spec.get("finished", f"assets/tutorials/{slug}.html")
    if spec.get("keep_finished"):
        standalone = finished.read_text(encoding="utf-8")
    else:
        finished.write_text(standalone, encoding="utf-8")

    def css_rule(selector):
        css_lines = css.split("\n")
        # A rule on one line, like ".a { color: red; }", is just that line.
        for line in css_lines:
            if line.startswith(selector + " { ") and line.endswith("}"):
                return line
        start = next(i for i, l in enumerate(css_lines) if l == selector + " {")
        end = next(i for i in range(start, len(css_lines)) if css_lines[i] == "}")
        return "\n".join(css_lines[start:end + 1])

    def function(name):
        start = next(i for i, l in enumerate(lines) if re.match(rf"function {re.escape(name)}\(", l))
        end = next(i for i in range(start, len(lines)) if lines[i] == "}")
        return "\n".join(lines[start:end + 1])

    def js_lines(start_text, end_text):
        start = next(i for i, l in enumerate(lines) if l.strip().startswith(start_text))
        if end_text == "":
            end = start                      # just the one line
        elif end_text.startswith("="):
            end = next(i for i in range(start + 1, len(lines)) if lines[i] == end_text[1:])   # exactly this line
        else:
            end = next(i for i in range(start + 1, len(lines)) if lines[i].strip().startswith(end_text))
        return textwrap.dedent("\n".join(lines[start:end + 1]))

    def fill(text):
        def one(m):
            kind, _, arg = m.group(1).partition(":")
            try:
                if kind == "html":
                    return esc(body)
                if kind == "css":
                    return esc(css_rule(arg))
                if kind == "fn":
                    return esc(function(arg))
                if kind == "js":
                    a, b = arg.split("|")
                    return esc(js_lines(a, b))
            except StopIteration:
                sys.exit(f"{slug}: {m.group(0)} is not in the game's files")
            sys.exit(f"{slug}: unknown placeholder {m.group(0)}")
        # "}}" followed by another "}" belongs to the placeholder, as in {{js:a|=}}}.
        return re.sub(r"\{\{(.+?)\}\}(?!\})", one, text)

    out = ["---", "layout: default", f"title: {title}", f"permalink: /tutorials/web/{slug}/",
           f'chapter: "{chapter}"', f'chapter_title: "{chapter_title}"',
           "keywords: [" + ", ".join(spec["keywords"]) + "]", "---", "",
           '<div class="tutorials container-sm mt-3 mb-3 pt-5 pb-5">', f"  <h1>{title}</h1>"]
    link = "  <p>" + spec.get("open", f'<a href="/assets/tutorials/{slug}.html">Open the complete game</a>') + "</p>"
    intro = spec["intro"] if "{{open}}" in spec["intro"] else spec["intro"] + ["{{open}}"]
    out += [link if p == "{{open}}" else f"  {p}" if p.startswith(("<pre", "<ol", "<ul")) else f"  <p>{p}</p>" for p in intro]

    def step_text(text):
        # Take the spec's 12 spaces of indent off every line that has them.
        text = "\n".join(line[12:] if line.startswith(" " * 12) else line for line in text.split("\n"))
        return "  " + (fill(text.strip()).replace("\n<p>", "\n  <p>").replace("\n<pre>", "\n  <pre>")
                       .replace("\n<ul>", "\n  <ul>").replace("\n<table", "\n  <table").replace("\n<h3>", "\n  <h3>"))

    def section(item):
        heading, text = item[0], item[1]
        h2 = f'<h2 id="{item[2]}">' if len(item) > 2 else "<h2>"
        return ["", f"  {h2}{heading}</h2>", step_text(text)]

    for item in spec["steps"]:
        out += section(item)
    numbered = sum(1 for item in spec["steps"] if re.match(r"Step \d+:", item[0]))
    if "test" in spec:
        out += ["", f"  <h2>Step {numbered + 1}: Test it</h2>"]
        if "test_intro" in spec:
            out.append(step_text(spec["test_intro"]))
        if spec["test"]:
            out += ["  <ul>"] + [f"    <li>{t}</li>" for t in spec["test"]] + ["  </ul>"]
        if "test_more" in spec:
            out.append(step_text(spec["test_more"]))
    for item in spec.get("before_complete", []):
        out += section(item)
    out += ["", "  <h2>The complete page</h2>"]
    if spec.get("file_name", "") is not None:
        out.append(f"  <p><strong>{spec.get('file_name', slug + '.html')}</strong></p>")
    out += [
            '  <pre><code class="language-html">' + esc(standalone.rstrip("\n")) + "</code></pre>"]
    tail = spec.get("after", [])
    if "try" not in tail:
        tail = ["try"] + tail
    for item in tail:
        if item == "try":
            if spec.get("try"):
                out += ["", "  <h2>More tasks</h2>", "  <ul>"] + [f"    <li>{t}</li>" for t in spec["try"]] + ["  </ul>"]
        else:
            out += section(item)
    if "app" in spec:
        out += ["", "  <h2>Make it an app</h2>",
                f"  <p>{spec['app']} To install it as a Progressive Web App, see <a href=\"/pwa/make-pwa/\">Many apps at once</a>. "
                "To make it a browser extension, see <a href=\"/firefox-plugins/make-extension/\">Many apps at once</a> in the Firefox notes."
                + (" " + spec["app_more"] if "app_more" in spec else "") + "</p>"]
    out += ["  {% include chapter.html %}", "  <h2>Keywords</h2>", "  <p>{{ page.keywords | join: \", \" }}</p>",
            "  {% include trail.html %}", "</div>", ""]
    text = "\n".join(out)
    path = ROOT / f"pages/tutorials/web/{chapter}-{spec['number']}-{slug}.html"
    path.write_text(text, encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser(description="Build tutorials from the specs in _scripts/tutorials/.")
    parser.add_argument("slugs", nargs="*", help="the games to build")
    parser.add_argument("--all", action="store_true", help="build every spec")
    args = parser.parse_args()
    slugs = sorted(p.stem for p in SPECS.glob("*.py")) if args.all else args.slugs
    if not slugs:
        parser.error("name one or more games, or use --all")
    for slug in slugs:
        spec_file = SPECS / f"{slug}.py"
        if not spec_file.is_file():
            sys.exit(f"{slug}: there is no {spec_file.relative_to(ROOT)}")
        path = build(runpy.run_path(str(spec_file))["SPEC"])
        print(f"{slug:26} {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
