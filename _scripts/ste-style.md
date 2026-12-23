# Writing the tutorials in Simplified Technical English

The tutorials (web, Java and Android) follow ASD-STE100, Simplified Technical
English, as closely as we can. Check a page with:

```bash
$ python3 _scripts/ste-check.py pages/tutorials/web/07-02-thirty-one.html
$ python3 _scripts/ste-check.py --summary pages/tutorials
```

The script finds what a script can find. Read the text too: one topic in each
sentence, and no words left out to make a sentence shorter.

## The rules we use most

- An instruction has at most 20 words, a description at most 25.
- A paragraph has at most six sentences. Use a vertical list for more items.
- Use the imperative in instructions: "Make the file", "Click the deck".
- Use the active voice: "The game shuffles the pile", not "The pile is shuffled".
  Use the passive only when the actor is not important, and not often.
- Use only the simple tenses. Do not use -ing forms: "When you take the card",
  not "Taking the card".
- Do not use contractions: "do not", "it is", "cannot".
- Do not use semicolons.
- Use a colon only at the end of a sentence, before a vertical list or a
  block of code. Do not use a colon to join two parts of a sentence: "Only
  the best suit counts.", not "Only one suit counts: the best suit."
- The sentence before a block of code names that code: "This function draws
  a card:", "Add this CSS:". Not a sentence about something else, which the
  reader can think is the code.
- Give a condition before the instruction: "If the hand is not 31, ...".

## Words

Names of things in the code (`handValue`, `setTimeout`), in the games
(deck, pile, knock, three of a kind, picture card) and in programming (CSS,
variable, function, class) are technical names and verbs. We use them.

| Do not write | Write |
|---|---|
| get, gets | receive, become, go |
| need | necessary, must |
| may | can |
| should | must, or give the fact |
| try | do, use, test |
| want | rewrite the sentence |
| let, lets | rewrite: "make it possible", "permit" |
| tell | show, give |
| create | make |
| check that | make sure that |
| quick | fast |
| big | large |
| enough | sufficient, or rewrite ("good") |
| since (because) | because |
| run out | become empty |
| come back | return, go back |
| finished (game) | complete |
| "Try this" (heading) | "More tasks" |

All the text of the site (tutorials, notes, pages, and the comments and texts
of the apps and ports) uses American spelling, as ASD-STE100 permits:

| Do not write | Write |
|---|---|
| colour, grey, centre, metre | color, gray, center, meter |
| neighbour, behaviour, favourite | neighbor, behavior, favorite |
| organise, optimise, recognise | organize, optimize, recognize |
| cancelled, labelled, travelled | canceled, labeled, traveled |
| defence, licence (noun) | defense, license |
| maths, programme, catalogue | math, program, catalog |

Names in the code are American too (`neighbors()`, `GRAY`, `analyzer`), and so
are saved settings and stored values (`"canceled"` in the history of Make
Request). These stay as they are: names that others gave (`createAnalyser` and
`AnalyserNode` of the Web Audio API), CSS color names (`grey`, `lightgrey`) and
CSS class names (`.maths`), URLs, proper names (Earl Grey, Greyhound) and
program names (Calibre, Ardour). Words in data, such as the word list of
Wordsmith, and copied text, such as the man pages, stay too.

## Where the text is

- Web: the specs in `_scripts/tutorials/*.py` (build with `_scripts/make-tutorial.py`).
  Mini Golf is the exception: edit `pages/tutorials/web/11-02-mini-golf.html`
  itself, because its template is out of date.
- Java: the drafts in `_ports/java/scripts/tutorials/*.html` (build with
  `_ports/java/scripts/tutorials.py`). The common text (Step 1, the complete code,
  the link to the web tutorial) is in `tutorials.py`.
- Android: the drafts in `_ports/android/scripts/tutorials/*.html` (build with
  `_ports/android/scripts/tutorials.py`), for the 18 tutorials that have one.
  The others, and the toolkit (01-02), are the pages in
  `pages/tutorials/android/` themselves.

Never change the code blocks. Only the text between them.

## Names the checker accepts

Some -ing words and phrases are names, not verbs: "pattern matching", "ray
casting", "hill climbing", "running count", "bearing off", "landing", "tuning",
"smoothing". They are in `ING_NOUNS` and in the `NAME` pattern of
`ste-check.py`. Add a name there only when it is a real technical name, not to
get past the checker.

## Headings

Step headings are a noun phrase or an instruction: "Step 2: The value of a
hand", "Step 5: Knock". Not an -ing form ("Knocking").
