"""The tutorial for wardens. Build it with: python3 _scripts/make-tutorial.py wardens"""

SPEC = {
    "slug": "wardens", "number": "15", "title": "Wardens",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "tower defence", "tower defense", "grid", "path", "waves",
                 "targeting", "projectiles", "splash damage", "upgrades", "game balance", "Set", "localStorage"],
    "intro": [
        "Wardens is a tower defence game: blobs march along a winding path, and you build towers beside it to stop them. Every blob that gets through costs a life. Each blob you stop gives gold, to build more towers and upgrade the ones you have. Hold out for 20 waves to win.",
        "A tower defence game is many small, simple things at once: blobs that only know how far along the path they are, towers that each pick a target, darts and shells in flight, and waves that slowly get harder. This tutorial builds each of them, and then shows how the game was balanced, by letting the computer play it.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>wardens.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Under the field is the shop, filled by the JavaScript, and a panel for the tower you tap:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>Like <a href="/tutorials/web/bowling/">Bowling</a>, the field never gets taller than the screen, so on a phone you see all of it and the shop at once:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: The path", """
            <p>The field is a grid of 40-pixel squares, and a path is just its corner squares. From them, the game works out the path in pixels, how long it is, and every square it goes through, so towers can't be built there. A <code>Set</code> of <code>"column,row"</code> texts makes that check quick:</p>
            <pre><code class="language-javascript">{{fn:setUpPath}}</code></pre>
            <p>A blob only needs to know how far along the path it is, <code>d</code>. Where that is on the field is found by walking the path, part by part:</p>
            <pre><code class="language-javascript">{{fn:pointAt}}</code></pre>
            <p>That makes moving a blob one line, <code>b.d += b.speed</code>, and the furthest blob is simply the one with the biggest <code>d</code>.</p>
        """),
        ("Step 3: Waves of blobs", """
            <p>The four kinds of blob are kept in one table, with their health, speed, armor and the gold they give. A wave is a list of kinds: more blobs every wave, runners from wave 3, armored tanks from wave 5, and a boss in waves 10 and 20:</p>
            <pre><code class="language-javascript">{{fn:makeWave}}

{{fn:toughness}}</code></pre>
            <p>Every wave the blobs also get tougher: by wave 20, 9.5 times as much health as in wave 1. The blobs of a wave come out one at a time, closer together for the fast runners.</p>
        """),
        ("Step 4: Towers that pick a target", """
            <p>Each tower's stats, at each of its three levels, are in a table too, so the shop, the upgrades and the shooting all read from one place. A tower aims at the blob in reach that is furthest along the path, the one closest to getting through:</p>
            <pre><code class="language-javascript">{{fn:target}}</code></pre>
            <p>Then each kind shoots in its own way. A dart follows its blob. A shell flies to where its blob will be when it lands, and hurts every blob nearby. A sniper hits at once. A frost tower doesn't aim at all: it sends out a pulse that slows every blob in reach:</p>
            <pre><code class="language-javascript">{{fn:fire}}</code></pre>
        """),
        ("Step 5: Darts, shells and armor", """
            <p>Shots move a little every update. When one gets there, it hurts its blob, or for a shell, every blob within its splash:</p>
            <pre><code class="language-javascript">{{fn:moveShots}}</code></pre>
            <p>Armor takes a few points off every hit, but never all of it. That makes the many small hits of a dart tower weak against a tank, and the sniper, which goes straight through, strong:</p>
            <pre><code class="language-javascript">{{fn:hurt}}</code></pre>
        """),
        ("Step 6: Building and upgrading", """
            <p>You pick a tower in the shop, then tap a square. A tower can only go on grass, not on the path or on another tower:</p>
            <pre><code class="language-javascript">{{fn:canBuild}}

{{fn:build}}

{{fn:upgrade}}</code></pre>
            <p>Each tower remembers the gold spent on it, so selling it gives back 70% of everything, upgrades too.</p>
        """),
        ("Step 7: One update", """
            <p>Everything comes together in one update: new blobs come out, blobs move, towers fire, shots fly, and the wave is over when every blob is stopped or through:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>The speed button simply runs <code>update</code> twice for every frame.</p>
        """),
        ("Step 8: Balancing the game", """
            <p>How tough should the blobs get? Too easy and the game is boring, too hard and nobody wins. To find out, a test let the computer play whole games with two strategies. A sensible one built a mix of towers on the squares that cover the most path, and upgraded them. A weak one built only darts, on random squares.</p>
            <p>With the first numbers, the sensible player won every game without losing a single life. With tougher blobs and a stronger boss, it still won, but the boss in wave 20 got through every time, costing 10 lives. The weak player now lost by wave 3 to 7. A test like that is quick to run again after every change.</p>
        """),
    ],
    "test": [
        "Try to build on the path, and on another tower: it should say you can't.",
        "Build a dart tower and start the first wave: it should hit the blob furthest along.",
        "Put a frost tower by the path: the blobs in its reach should turn blue and slow down.",
        "Tap a tower, upgrade it, and sell it: the gold should go up by 70% of everything spent on it.",
        "Let blobs through on purpose: each should cost a life, and a tank two.",
        "Play with the speed at ×2.",
    ],
    "try": [
        "Add a third map, or let the player draw their own path.",
        "Add a choice of target for each tower: the first blob, the strongest, or the closest.",
        "Add a flying blob that ignores the path and goes straight for the end.",
        "Let the game go on after wave 20, as long as you last, and save the best wave.",
    ],
    "app": "Wardens is played by tapping, and the field fits on a phone screen, so it works well as an app.",
}
