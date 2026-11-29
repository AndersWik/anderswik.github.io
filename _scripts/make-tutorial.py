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
changing a game, run this again and the tutorial matches.

A spec is a Python file with one dict, SPEC:

    slug           the game, as in assets/<slug>/
    number         its place in the chapter, like "15"
    chapter        "04" (the default) or another chapter, like "05"
    chapter_title  "Casino games" (the default), "Board Games", ...
    title          the tutorial's title
    keywords       a list of words; quote any that start with ":"
    intro          paragraphs before the steps
    steps          a list of (heading, text); the text is HTML, indented by
                   12 spaces, with placeholders for code (see below)
    test           list items for the "Test it" step, added last
    try            list items for "Try this"
    app            a sentence for "Make it an app"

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
    page = (ROOT / f"pages/games/{slug}.html").read_text(encoding="utf-8")
    body = re.match(r"^---\n.*?\n---\n(.*)$", page, re.S).group(1)
    body = body.split('<p class="text-center')[0].strip("\n")
    css = convert((ROOT / f"assets/{slug}/{slug}.css").read_text(encoding="utf-8")).rstrip("\n")
    js = (ROOT / f"assets/{slug}/{slug}.js").read_text(encoding="utf-8").rstrip("\n")
    lines = js.split("\n")
    title = spec["title"]
    chapter = spec.get("chapter", "04")
    chapter_title = spec.get("chapter_title", "Casino games")

    # The finished game: the page, its CSS and its JavaScript in one file.
    standalone = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n  <meta charset=\"utf-8\">\n"
                  "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
                  f"  <title>{title}</title>\n  <style>\n" + indent(css, 4) + "\n  </style>\n</head>\n<body>\n"
                  + indent(body, 2) + "\n\n  <script>\n" + indent(js, 4) + "\n  </script>\n</body>\n</html>\n")
    (ROOT / f"assets/tutorials/{slug}.html").write_text(standalone, encoding="utf-8")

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
    out += [f"  <p>{p}</p>" for p in spec["intro"]]
    out.append(f'  <p><a href="/assets/tutorials/{slug}.html">Open the finished game</a></p>')
    for heading, text in spec["steps"]:
        # Take the spec's 12 spaces of indent off every line that has them.
        text = "\n".join(line[12:] if line.startswith(" " * 12) else line for line in text.split("\n"))
        out.append("")
        out.append(f"  <h2>{heading}</h2>")
        out.append(fill(text.strip("\n")).replace("\n<p>", "\n  <p>").replace("\n<pre>", "\n  <pre>")
                   .replace("\n<ul>", "\n  <ul>").replace("\n<table", "\n  <table").replace("\n<h3>", "\n  <h3>"))
    out += ["", f"  <h2>Step {len(spec['steps']) + 1}: Test it</h2>", "  <ul>"]
    out += [f"    <li>{t}</li>" for t in spec["test"]]
    out += ["  </ul>", "", "  <h2>The complete page</h2>", f"  <p><strong>{slug}.html</strong></p>",
            '  <pre><code class="language-html">' + esc(standalone.rstrip("\n")) + "</code></pre>", "",
            "  <h2>Try this</h2>", "  <ul>"]
    out += [f"    <li>{t}</li>" for t in spec["try"]]
    out += ["  </ul>", "", "  <h2>Make it an app</h2>",
            f"  <p>{spec['app']} See <a href=\"/pwa/make-pwa/\">Many apps at once</a> to install it as a Progressive Web App, "
            "and <a href=\"/firefox-plugins/make-extension/\">the same for Firefox</a> to make it a browser extension.</p>",
            "  {% include chapter.html %}", "  <h2>Keywords</h2>", "  <p>{{ page.keywords | join: \", \" }}</p>",
            "  {% include trail.html %}", "</div>", ""]
    text = "\n".join(out)
    # The first line of a step's text starts without the two spaces.
    text = re.sub(r"(</h2>\n)<", r"\1  <", text)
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
