"""The tutorial for thirty-one. Build it with: python3 _scripts/make-tutorial.py thirty-one"""

SPEC = {
    "slug": "thirty-one", "number": "02", "title": "31 (Scat)",
    "chapter": "07", "chapter_title": "Card games",
    "keywords": ["javascript", "game", "cards", "31", "thirty-one", "scat", "blitz", "card game",
                 "computer player", "strategy", "CSS cards", "setTimeout", "Web Audio", "noise"],
    "intro": [
        "31, also called Scat or Blitz, is a quick card game for two or more players. Everyone has three cards, and a hand is worth the points of its best suit: an ace 11, a picture card 10, and the rest their number. Take a card, throw a card, and knock when you think your hand is the best. The lower hand loses a life.",
        "The cards are the same CSS cards as in <a href=\"/tutorials/web/blackjack/\">Blackjack</a> and <a href=\"/tutorials/web/crazy-eights/\">Crazy Eights</a>. The new parts are counting a hand by its best suit, a turn in two halves, and a computer player that decides when to knock.",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Create <code>thirty-one.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The computer's cards are at the top, the deck and the pile in the middle, and your cards at the bottom. The deck and the pile are buttons, as you take a card by clicking one of them:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>When it's time to throw a card, the cards you may throw stand up, with a gold edge:</p>
            <pre><code class="language-css">{{css:.hand .playing-card.can}}</code></pre>
            <p>The cards that don't count, the ones outside your best suit, are a little darker:</p>
            <pre><code class="language-css">{{css:.playing-card.dim .front}}</code></pre>
        """),
        ("Step 2: Counting a hand", """
            <p>An ace is worth 11, a king, queen and jack 10, and the rest their number:</p>
            <pre><code class="language-javascript">{{fn:cardPoints}}</code></pre>
            <p>Only one suit counts: the best one. <code>suitPoints</code> adds up the cards of one suit, and <code>handValue</code> tries all four and keeps the highest. Three of a kind is a special hand, worth 30½:</p>
            <pre><code class="language-javascript">{{fn:handValue}}

{{fn:suitPoints}}</code></pre>
            <p><code>Math.max.apply(null, list)</code> gives the highest number in a list. A♥ K♥ 4♣ is 21 in hearts and 4 in clubs, so the hand is worth 21.</p>
        """),
        ("Step 3: A round", """
            <p>Each player gets three cards, and one card is turned up to start the pile. The deal goes to the other player every round, and the player after the dealer starts. Three cards that make 31 straight from the deal win at once:</p>
            <pre><code class="language-javascript">{{fn:newRound}}</code></pre>
            <p>When the deck runs out, the pile is shuffled into a new deck, all but its top card:</p>
            <pre><code class="language-javascript">{{fn:drawCard}}</code></pre>
        """),
        ("Step 4: Your turn, in two halves", """
            <p>A turn has two halves, kept in <code>phase</code>: first you take a card (<code>"take"</code>), then you throw one (<code>"throw"</code>). Taking the top of the pile remembers the card in <code>taken</code>, as it may not go straight back:</p>
            <pre><code class="language-javascript">{{fn:takeFromPile}}

{{fn:throwCard}}</code></pre>
            <p>After the throw, a hand of 31 wins the round. If not, it's the other player's turn:</p>
            <pre><code class="language-javascript">{{fn:endTurn}}</code></pre>
        """),
        ("Step 5: Knocking", """
            <p>Instead of taking a card, a player can knock, but not on their first turn of the round. The other player gets one last turn:</p>
            <pre><code class="language-javascript">{{fn:knock}}</code></pre>
            <p>That last turn is easy to code: when the turn comes back to the player who knocked, the round is over, and the hands are shown:</p>
            <pre><code class="language-javascript">{{fn:startTurn}}</code></pre>
            <p>The lower hand loses a life. Knocking with the lower hand costs two, and on a tie the knocker is safe:</p>
            <pre><code class="language-javascript">{{fn:showdown}}</code></pre>
        """),
        ("Step 6: The computer player", """
            <p>With four cards, the computer tries throwing each one, and keeps the three worth the most. When two choices are worth the same, it keeps more cards of one suit, as they can grow into a better hand, and throws the cheaper card. <code>keep</code> is the card taken from the pile, which it may not throw:</p>
            <pre><code class="language-javascript">{{fn:bestThrow}}</code></pre>
            <p>It knocks when its hand is good enough. Early in a round it waits for 27 or 28 points, and the longer the round goes on, the less it asks for, down to 22, as your hand has had time to grow too:</p>
            <pre><code class="language-javascript">{{fn:wantsToKnock}}</code></pre>
            <p>If it doesn't knock, it takes the top of the pile when that card makes its hand better, and otherwise draws from the deck:</p>
            <pre><code class="language-javascript">{{fn:computerTurn}}</code></pre>
            <p>The computer's turn starts with a <code>setTimeout</code> in <code>startTurn</code>, so you can see what it does. In 300 test games against a simple player, every game went to the end, every hand had three cards between turns, and the 52 cards were always all there: in the deck, the pile or a hand.</p>
        """),
        ("Step 7: Showing which cards count", """
            <p>When the hands are shown, the cards outside the best suit are dimmed, so you can see how the points were counted. Three of a kind counts all three cards, so nothing is dimmed then:</p>
            <pre><code class="language-javascript">{{fn:bestSuit}}

{{fn:markCounting}}</code></pre>
        """),
    ],
    "test": [
        "Take the top of the pile, and try to throw it straight back: it should say no.",
        "Try to knock on your first turn: the button should be grey. Knock on your second turn, and check that the computer gets one more turn before the hands are shown.",
        "Knock with a poor hand, and check that you lose two lives.",
        "Collect three cards of one suit, and check that the points under your hand are right.",
        "Play until someone is out of lives, and start again.",
    ],
    "try": [
        "Make three aces worth 32, the best hand there is.",
        "Add more computer players, each with three lives. The one who knocks still gets no more turns.",
        "Let a player with no lives left stay in once more, \"on the bike\", before they are out.",
        "Make the computer remember the cards you take from the pile, and stop throwing you cards of that suit.",
    ],
    "app": "31 is played by tapping the cards, so it works well on a phone.",
}
