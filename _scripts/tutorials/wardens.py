"""The tutorial for wardens. Build it with: python3 _scripts/make-tutorial.py wardens"""

SPEC = {
    "slug": "wardens", "number": "15", "title": "Wardens",
    "chapter": "10", "chapter_title": "Classic arcade",
    "keywords": ["javascript", "game", "canvas", "tower defence", "tower defense", "grid", "path", "waves",
                 "targeting", "projectiles", "splash damage", "upgrades", "game balance", "Set", "localStorage"],
    "intro": [
        "Wardens is a tower defence game. Blobs march along a path that turns, and you build towers near it to stop them. Each blob that goes through costs a life. Each blob that you stop gives gold. With the gold, you build more towers and upgrade your towers. To win, stay alive for 20 waves.",
        "A tower defence game is many small, simple parts at the same time:",
        "<ul><li>Blobs that only have their distance along the path.</li><li>Towers that each select a target.</li><li>Darts and shells that fly.</li><li>Waves that slowly become more difficult.</li></ul>",
        "This tutorial builds each part. Then it shows how the computer played the game to find good values.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make <code>wardens.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. Below the field is the shop, which the JavaScript fills. There is also a panel for the tower that you tap. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>As in <a href="/tutorials/web/bowling/">Bowling</a>, the field never becomes taller than the screen. For this reason, on a phone, you see all the field and the shop at the same time:</p>
            <pre><code class="language-css">{{css:canvas}}</code></pre>
        """),
        ("Step 2: The path", """
            <p>The field is a grid of 40-pixel squares, and a path is only its corner squares. From them, the game calculates the path in pixels and its length. It also finds each square on the path, because you cannot build towers there. A <code>Set</code> of <code>"column,row"</code> texts makes that test fast:</p>
            <pre><code class="language-javascript">{{fn:setUpPath}}</code></pre>
            <p>A blob only has its distance along the path, <code>d</code>. To find the position on the field, the code goes along the path, part by part:</p>
            <pre><code class="language-javascript">{{fn:pointAt}}</code></pre>
            <p>For this reason, the movement of a blob is one line, <code>b.d += b.speed</code>. The blob that is furthest along is the blob with the largest <code>d</code>.</p>
        """),
        ("Step 3: Waves of blobs", """
            <p>One table keeps the four types of blob, with their health, speed, armor and the gold that they give. A wave is a list of types. Each wave has more blobs. Runners come from wave 3, and armored tanks from wave 5. There is a boss in waves 10 and 20:</p>
            <pre><code class="language-javascript">{{fn:makeWave}}

{{fn:toughness}}</code></pre>
            <p>In each wave, the blobs also become stronger. In wave 20, they have 9.5 times the health of wave 1. The blobs of a wave come out one at a time. The fast runners come out nearer together.</p>
        """),
        ("Step 4: Towers that select a target", """
            <p>A table also keeps the values of each tower, at each of its three levels. For this reason, the shop, the upgrades and the shots all read from one place. A tower aims at the blob in its range that is furthest along the path. This blob is nearest to the end:</p>
            <pre><code class="language-javascript">{{fn:target}}</code></pre>
            <p>Then each type shoots in its own way.</p>
            <p>A dart follows its blob. A shell flies to the position of its blob at the time when it lands. It hurts all the blobs near it. A sniper hits immediately. A frost tower does not aim. It sends out a pulse that slows all the blobs in its range:</p>
            <pre><code class="language-javascript">{{fn:fire}}</code></pre>
        """),
        ("Step 5: Darts, shells and armor", """
            <p>Shots move a little in each update. When a shot arrives, it hurts its blob. A shell hurts all the blobs in its splash:</p>
            <pre><code class="language-javascript">{{fn:moveShots}}</code></pre>
            <p>Armor removes some points from each hit, but never all the points. For this reason, the many small hits of a dart tower are weak against a tank. The sniper goes straight through armor, so it is strong:</p>
            <pre><code class="language-javascript">{{fn:hurt}}</code></pre>
        """),
        ("Step 6: Build and upgrade", """
            <p>Select a tower in the shop, and then tap a square. You can put a tower only on grass, not on the path or on a different tower:</p>
            <pre><code class="language-javascript">{{fn:canBuild}}

{{fn:build}}

{{fn:upgrade}}</code></pre>
            <p>Each tower keeps the gold that you paid for it. When you sell it, you receive 70% of all the gold back, also for the upgrades.</p>
        """),
        ("Step 7: One update", """
            <p>One update puts all the parts together. New blobs come out, blobs move, towers fire, and shots fly. When each blob is dead or through, the wave is over:</p>
            <pre><code class="language-javascript">{{fn:update}}</code></pre>
            <p>The speed button runs <code>update</code> two times for each frame.</p>
        """),
        ("Step 8: The balance of the game", """
            <p>How strong must the blobs become? If the game is too easy, it is dull. If it is too difficult, nobody wins. To find the answer, the computer played full games in a test, with two strategies. A good strategy built a mix of towers on the squares near the most path, and upgraded them. A weak strategy built only darts, on random squares.</p>
            <p>With the first numbers, the good player won all the games, and lost no lives. With stronger blobs and a stronger boss, it also won. But the boss in wave 20 went through each time, and cost 10 lives. The weak player now lost in wave 3 to 7. It is fast to do such a test again after each change.</p>
        """),
    ],
    "test": [
        "Build on the path, and on a different tower. Make sure that the game shows that you cannot.",
        "Build a dart tower and start the first wave. Make sure that it hits the blob that is furthest along.",
        "Put a frost tower near the path. Make sure that the blobs in its range become blue and slow down.",
        "Tap a tower, upgrade it, and sell it. Make sure that the gold increases by 70% of the gold that you paid.",
        "Do not stop some blobs. Make sure that each blob costs a life, and a tank costs two.",
        "Play with the speed at ×2.",
    ],
    "try": [
        "Add a third map, or make it possible for the player to draw a path.",
        "Add a choice of target for each tower. This is the first blob, the strongest, or the nearest.",
        "Add a blob that flies. It does not follow the path, and goes straight to the end.",
        "Make the game continue after wave 20, until you lose, and save the best wave.",
    ],
    "app": "You play Wardens with taps, and the field fits on a phone screen, so it works well as an app.",
}
