#!/usr/bin/env python3
"""
Check the text of the tutorials against the rules of ASD-STE100, Simplified
Technical English, that a script can find:

  - sentence length: at most 20 words in an instruction, 25 in a description
  - verbs: no -ing forms, no contractions, and passive voice is a warning
  - words: words that are not in the STE dictionary, with what to use instead
  - punctuation: no semicolons, and a colon only at the end of a sentence,
    before a list or code
  - paragraphs: at most six sentences

The code (everything in <pre> and <code>) is not checked: an inline <code>
counts as one word, as a technical name. Words that STE has no word for, like
the names of cards and games, are allowed (see ALLOWED below).

    python3 _scripts/ste-check.py pages/tutorials/web/07-02-thirty-one.html
    python3 _scripts/ste-check.py pages/tutorials/web            every page in a folder
    python3 _scripts/ste-check.py --summary pages/tutorials      a count for every page

The word list is not the official STE dictionary (get the standard from
https://www.asd-ste100.org/). It holds the words that these tutorials used
most, which STE does not approve, and the approved words to use instead.

Needs: Python 3.
"""

import argparse
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Words STE does not approve, and what to write instead.
WORDS = {
    "get": "receive, become, go, move", "gets": "receives, becomes, goes", "got": "received, became",
    "getting": "receive, become",
    "want": "rewrite: 'if it is necessary', 'to ...'", "wants": "rewrite", "wanted": "rewrite",
    "need": "necessary, must", "needs": "is necessary, must", "needed": "necessary",
    "may": "can", "might": "can", "should": "must, or state the fact", "would": "will, or state the fact",
    "could": "can", "shall": "must, will",
    "try": "do, use, test", "tries": "does, uses", "tried": "did, used",
    "think": "rewrite", "thinks": "rewrite", "know": "rewrite", "knows": "rewrite",
    "tell": "show, give, say", "tells": "shows, gives, says", "told": "showed, gave",
    "begin": "start", "begins": "starts", "commence": "start", "ensure": "make sure",
    "utilize": "use", "big": "large", "bigger": "larger", "huge": "very large",
    "quick": "fast", "quickly": "fast", "lots": "many", "just": "only, or remove it",
    "really": "remove it", "pretty": "remove it", "simply": "remove it", "basically": "remove it",
    "let": "rewrite: 'make it possible', 'permit'", "lets": "rewrite", "letting": "rewrite",
    "since": "because", "via": "through", "etc": "remove it, or give the full list",
    "e.g.": "for example", "i.e.": "that is", "handy": "useful",
    "pick": "select", "picks": "selects", "picked": "selected",
    "grab": "hold, select", "grabs": "holds", "nice": "good", "neat": "good", "trick": "method",
    "whole": "all, full", "enough": "sufficient", "fine": "correct, good", "okay": "correct",
    "already": "rewrite", "yet": "rewrite", "though": "but", "although": "but", "whether": "if",
    "unless": "if ... not", "anyway": "remove it", "kind": "type", "kinds": "types",
    "goes on": "continues", "able": "can", "remaining": "other, or rewrite", "thus": "so, or two sentences", "therefore": "so, or two sentences",
}

# Phrasal verbs, which STE does not approve.
PHRASES = {
    "find out": "find", "set up": "prepare, make", "pick up": "lift, take", "go on": "continue",
    "goes on": "continues", "come back": "return", "comes back": "returns", "turn up": "show",
    "turns up": "shows", "run out": "become empty", "runs out": "becomes empty", "look up": "find",
    "make up": "make", "made up": "made", "give up": "stop", "fill in": "write in", "work out": "calculate",
    "works out": "calculates", "check out": "examine", "a lot": "many, much", "as well": "also",
    "in order to": "to", "so that": None,  # approved
}

# -ing words that are names, not verbs.
ING_NOUNS = {
    "string", "strings", "thing", "things", "nothing", "something", "anything", "everything", "king",
    "kings", "ring", "rings", "during", "ceiling", "padding", "spacing", "heading", "headings", "wing",
    "spring", "bring", "sing", "swing", "ping", "morning", "evening", "building", "ceiling", "pudding",
    "darling", "sibling", "shilling", "earring", "viking", "vikings", "bowling", "curling", "mahjong",
    "hold'em", "luffarschack", "setting", "settings", "drawing", "encoding", "decoding", "destructuring", "closing", "opening", "string", "loading", "scripting", "easing", "ranking", "pruning", "deepening", "backtracking", "memoization", "doubling", "programming", "boing", "tunneling", "casting", "greeting", "role-playing", "damping", "steering", "landing", "landings", "anti-aliasing", "aliasing", "matching", "debouncing", "smoothing", "tuning", "tunings", "zxing", "meaning", "culling", "shooting", "bearing", "bearings",
}

# Imperative verbs that start an instruction: those sentences may have 20 words, not 25.
COMMANDS = {
    "add", "change", "click", "collect", "copy", "create", "do", "drag", "draw", "give", "hold", "keep",
    "knock", "make", "move", "open", "play", "press", "put", "remove", "replace", "run", "save", "select",
    "set", "show", "start", "stop", "take", "tap", "test", "throw", "turn", "type", "use", "write", "find",
    "examine", "install", "build", "compile", "deal", "flip", "roll", "drop", "send", "read", "look",
}

PARTICIPLES = r"(?:\w+ed|shown|done|made|given|taken|thrown|drawn|dealt|kept|set|put|held|written|known|seen|" \
              r"found|built|sent|read|left|lost|won|hidden|chosen|run|cut|beaten|broken|spent|told|hit|shut)"
PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?" + PARTICIPLES + r"\b", re.I)
CONTRACTION = re.compile(r"\b\w+(?:n't|'re|'ll|'ve|'d|'m)\b|\b(?:it|that|there|here|what|who|let)'s\b", re.I)


def prose(page):
    """The text of a page, without front matter, code and Liquid, as paragraphs and list items."""
    text = re.sub(r"\A---.*?---", "", page, flags=re.S)
    text = re.sub(r"<pre.*?</pre>", "\n\n", text, flags=re.S)
    text = re.sub(r"\{%.*?%\}|\{\{.*?\}\}", "", text, flags=re.S)
    text = re.sub(r"<code>.*?</code>", "CODE", text, flags=re.S)
    text = re.sub(r'<code class="[^"]*">.*?</code>', "CODE", text, flags=re.S)
    blocks = []
    for kind, body in re.findall(r"<(p|li|h2)(?:\s[^>]*)?>(.*?)</\1>", text, flags=re.S):
        if kind == "h2" and body.strip() == "Keywords":
            break
        plain = html.unescape(re.sub(r"<[^>]+>", "", body))
        plain = re.sub(r"\s+", " ", plain).strip()
        if plain and kind != "h2":
            blocks.append((kind, plain))
    return blocks


def sentences(block):
    """Split a paragraph into sentences: at . ! ? and at a colon that ends it."""
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(])", block)
    return [p.strip() for p in parts if p.strip()]


def word_count(sentence):
    # A number, a code, a card like A♥ or a name like 30½ is one word, as in STE.
    return len(re.findall(r"[\w♠♥♦♣½'’.-]+", sentence.replace("CODE", "x")))


def check(path):
    problems = []
    for kind, block in prose(path.read_text(encoding="utf-8")):
        # A list of file names, like "a.png, b.png", is data, not a sentence.
        if re.fullmatch(r"[\w.-]+(?:, [\w.-]+)+", block):
            continue
        found = sentences(block)
        if kind == "p" and len(found) > 6:
            problems.append(("paragraph", f"{len(found)} sentences (at most 6)", block[:70]))
        for s in found:
            # Short text in quotes is text on the page, like a button: a name.
            s = re.sub(r'"[^"]{1,40}"|“[^”]{1,40}”', "QUOTE", s)
            # A title in quotes, with a capital in each long word, is one name.
            s = re.sub(r'"([^"]{41,160})"', lambda m: "QUOTE" if all(w[0].isupper() for w in m.group(1).split() if len(w) > 3) else m.group(0), s)
            # Names of things in the games that look like normal words.
            s = re.sub(r"Don't (?:pass|come)|Texas Hold'em|Hold'em|big blind|small blind|try-with-resources|running count|true count|betting table|move ordering|bearing off|USB debugging|hill climbing|playing cards?|Shut the Box", "NAME", s)
            # A file name, like flying-blenders.html, is a name.
            s = re.sub(r"[\w-]+\.(?:html|css|js|java|kt|xml|py)\b", "NAME", s)
            # Names from the games, like "three of a kind", are technical names.
            words = re.findall(r"[A-Za-z][A-Za-z'’.]*[A-Za-z]|[A-Za-z]", re.sub(r"(?i)of a kind", "", s.replace("CODE", "").replace("QUOTE", "").replace("NAME", "")))
            first = words[0].lower() if words else ""
            limit = 20 if kind == "li" or first in COMMANDS else 25
            n = word_count(s)
            if n > limit:
                problems.append(("length", f"{n} words (at most {limit})", s))
            # A colon introduces a list or a block of code, at the end of a sentence.
            # A list item can be data: a short label, a colon and values ("minute: 0-59").
            label = kind == "li" and re.match(r"^[^:.]{1,30}:\s", s) and len(s.split(":")[0].split()) <= 4
            if re.search(r":\s+\S", s) and not label:
                problems.append(("colon", "colon in a sentence: make two sentences", s))
            if ";" in s:
                problems.append(("semicolon", "no semicolons", s))
            for c in CONTRACTION.findall(s):
                problems.append(("contraction", c, s))
            for i, w in enumerate(words):
                lw = w.lower().strip("'’.")
                # Names: a word in capitals (GET), or with a capital in the middle of a sentence.
                if (len(w) > 1 and w.isupper()) or (i > 0 and w[0].isupper()):
                    continue
                if lw in WORDS:
                    problems.append(("word", f"{w}: {WORDS[lw]}", s))
                elif lw.endswith("ing") and len(lw) > 4 and lw not in ING_NOUNS:
                    problems.append(("ing", w, s))
            low = s.lower()
            for phrase, use in PHRASES.items():
                if use and re.search(r"\b" + phrase + r"\b", low):
                    problems.append(("phrase", f"{phrase}: {use}", s))
            for m in PASSIVE.findall(s):
                if m.split()[-1].lower() in ("red", "speed", "hundred", "indeed", "embed", "bed", "need", "seed"):
                    continue
                problems.append(("passive", m, s))
    return problems


def main():
    parser = argparse.ArgumentParser(description="Check tutorials against the rules of ASD-STE100.")
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--summary", action="store_true", help="only the number of problems on each page")
    args = parser.parse_args()
    files = []
    for p in args.paths:
        p = Path(p)
        files += sorted(f for f in p.rglob("*.html") if f.name != "index.html") if p.is_dir() else [p]
    total = 0
    for f in files:
        problems = check(f)
        total += len(problems)
        if args.summary:
            kinds = {}
            for k, _, _ in problems:
                kinds[k] = kinds.get(k, 0) + 1
            print(f"{len(problems):4}  {f.relative_to(ROOT) if f.is_absolute() else f}  " +
                  " ".join(f"{k}:{v}" for k, v in sorted(kinds.items())))
            continue
        if problems:
            print(f"== {f}")
            for kind, what, s in problems:
                print(f"  {kind:11} {what}\n              {s}")
    print(f"{total} problems in {len(files)} pages", file=sys.stderr)


if __name__ == "__main__":
    main()
