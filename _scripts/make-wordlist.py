#!/usr/bin/env python3
"""
Make the word list for Wordsmith from the ENABLE word list.

    python3 _scripts/make-wordlist.py enable1.txt

ENABLE (Enhanced North American Benchmark Lexicon) is a public-domain list of
about 173,000 English words, used by many word games. Get it from, for
example, https://raw.githubusercontent.com/dolph/dictionary/master/enable1.txt

It keeps the words of 2 to 9 letters, the board is 9 squares wide, and takes
out slurs and swear words, so the computer never plays them. It writes
assets/wordsmith/words.txt, one word a line.

Needs: Python 3.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/wordsmith/words.txt"

# Words that are taken out, and every word that starts with them: slurs,
# swear words and crude words for body parts and sex.
BLOCKED = """
arse asshole bastard bitch bollock boner boob bugger bullshit butthole chink clit cock coon crap cum cunt
damn dago darky dick dildo dyke fag faggot feck fuck gook goy hardon homo honky horny jap jizz kike kraut
lesbo nigga nigger nookie orgasm paki penis piss poof poon porn prick pube pussy queer rape raped rapes raping
retard scrotum shit skank slut smegma spic spunk tit tits titty turd twat vagina wank wetback whore wog wop
""".split()

# These are only taken out as whole words, as they start many good words:
# ass (assist), cum (cumulus), hell (hello), sex (sextet), tit (title), and so on.
WHOLE_ONLY = set("""
ass asses cum cums crap craps damn damns dick dicks hell hells homo homos horny jap japs poof poofs
sex sexy tit tits turd turds cock cocks prick pricks rape rapes queer queers spic spics
""".split())


def blocked(word):
    if word in WHOLE_ONLY:
        return True
    return any(word.startswith(b) for b in BLOCKED if b not in WHOLE_ONLY)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    words = Path(sys.argv[1]).read_text(encoding="utf-8").split()
    keep = sorted({w for w in words if re.fullmatch(r"[a-z]{2,9}", w) and not blocked(w)})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(keep) + "\n", encoding="utf-8")
    print(f"{len(keep)} words, {OUT.stat().st_size // 1024} KB: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
