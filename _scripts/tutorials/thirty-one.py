"""The tutorial for thirty-one. Build it with: python3 _scripts/make-tutorial.py thirty-one"""

SPEC = {
    "slug": "thirty-one", "number": "02", "title": "31 (Scat)",
    "chapter": "07", "chapter_title": "Card games",
    "keywords": ["javascript", "game", "cards", "31", "thirty-one", "scat", "blitz", "card game",
                 "computer player", "strategy", "CSS cards", "setTimeout", "Web Audio", "noise"],
    "intro": [
        "31 is a fast card game for two or more players. Other names for 31 are Scat and Blitz. Each player has three cards. The value of a hand is the sum of the cards in its best suit. An ace is 11, a picture card is 10, and the other cards are their number.",
        "On your turn, take a card, and then throw a card. When your hand is good, knock. The lower hand loses a life.",
        "The cards are the same CSS cards as in <a href=\"/tutorials/web/blackjack/\">Blackjack</a> and <a href=\"/tutorials/web/crazy-eights/\">Crazy Eights</a>. This tutorial adds three new parts:",
        "<ul><li>The value of a hand from its best suit.</li><li>A turn in two parts.</li><li>A computer player that knocks at the correct time.</li></ul>",
    ],
    "steps": [
        ("Step 1: The page", """
            <p>Make the file <code>thirty-one.html</code> from the <a href="/tutorials/web/utility-page/">skeleton</a>. The computer's cards are at the top. The deck and the pile are in the middle, and your cards are at the bottom. The deck and the pile are buttons. To take a card, you click one of them. This is the HTML:</p>
            <pre><code class="language-html">{{html}}</code></pre>
            <p>When you must throw a card, the cards that you can throw move up and have a gold edge. Add this CSS:</p>
            <pre><code class="language-css">{{css:.hand .playing-card.can}}</code></pre>
            <p>The cards that are not in your best suit do not count. This CSS makes them a little darker:</p>
            <pre><code class="language-css">{{css:.playing-card.dim .front}}</code></pre>
        """),
        ("Step 2: The value of a hand", """
            <p>An ace is 11. A king, a queen and a jack are 10. The other cards are their number. This function gives the points of a card:</p>
            <pre><code class="language-javascript">{{fn:cardPoints}}</code></pre>
            <p>Only the best suit counts. <code>suitPoints</code> adds the cards of one suit. <code>handValue</code> does this for all four suits, and keeps the highest value. Three of a kind is a special hand, with a value of 30½. These two functions count the points:</p>
            <pre><code class="language-javascript">{{fn:handValue}}

{{fn:suitPoints}}</code></pre>
            <p><code>Math.max.apply(null, list)</code> gives the highest number in a list. For example, A♥ K♥ 4♣ is 21 in hearts and 4 in clubs. The value of the hand is 21.</p>
        """),
        ("Step 3: A round", """
            <p>Each player receives three cards. The game turns one card face up to start the pile. In each new round, the other player deals, and the player after the dealer starts. Three cards with a value of 31 from the deal win immediately. This function starts a round:</p>
            <pre><code class="language-javascript">{{fn:newRound}}</code></pre>
            <p>When the deck is empty, the game shuffles the pile into a new deck. The top card of the pile stays on the pile. This function draws a card:</p>
            <pre><code class="language-javascript">{{fn:drawCard}}</code></pre>
        """),
        ("Step 4: Your turn, in two parts", """
            <p>A turn has two parts, and the variable <code>phase</code> keeps the current part. First you take a card (<code>"take"</code>), and then you throw a card (<code>"throw"</code>). When you take the top card of the pile, <code>taken</code> keeps that card. You cannot throw it back immediately. These functions take and throw a card:</p>
            <pre><code class="language-javascript">{{fn:takeFromPile}}

{{fn:throwCard}}</code></pre>
            <p>After the throw, a hand of 31 wins the round. If the hand is not 31, the turn goes to the other player. This function ends a turn:</p>
            <pre><code class="language-javascript">{{fn:endTurn}}</code></pre>
        """),
        ("Step 5: Knock", """
            <p>On a turn, a player can knock and not take a card. A player cannot knock on the first turn of a round. After a knock, the other player has one last turn. This function knocks:</p>
            <pre><code class="language-javascript">{{fn:knock}}</code></pre>
            <p>This last turn is easy to code. When the turn goes back to the player who knocked, the round ends, and the game shows the hands. This function starts a turn:</p>
            <pre><code class="language-javascript">{{fn:startTurn}}</code></pre>
            <p>The lower hand loses one life. If the player who knocked has the lower hand, that player loses two lives. If the two hands have the same value, the player who knocked is safe. This function compares the hands:</p>
            <pre><code class="language-javascript">{{fn:showdown}}</code></pre>
        """),
        ("Step 6: The computer player", """
            <p>For each of its four cards, the computer calculates the value of the hand without that card. Then it throws the card that gives the highest value. If two cards give the same value, the computer keeps more cards of one suit, because they can become a better hand. It also throws the card with fewer points. <code>keep</code> is the card from the pile, which the computer cannot throw. This function finds the card to throw:</p>
            <pre><code class="language-javascript">{{fn:bestThrow}}</code></pre>
            <p>The computer knocks when its hand is good. At the start of a round, it knocks at 27 or 28 points. After each turn, it knocks at a lower value, down to 22, because your hand can also become better. This function decides when to knock:</p>
            <pre><code class="language-javascript">{{fn:wantsToKnock}}</code></pre>
            <p>If the computer does not knock, it takes the top card of the pile when this card makes its hand better. If not, it draws a card from the deck. This is the turn of the computer:</p>
            <pre><code class="language-javascript">{{fn:computerTurn}}</code></pre>
            <p>The turn of the computer starts with a <code>setTimeout</code> in <code>startTurn</code>, so you can see what the computer does. In a test of 300 games against a simple player, all the games went to the end. Each hand had three cards between turns. All 52 cards were always in the deck, the pile or a hand.</p>
        """),
        ("Step 7: Show the cards that count", """
            <p>When the game shows the hands, the cards outside the best suit are darker. This shows how the game counted the points. In three of a kind, all three cards count, so no card is darker. These functions find the cards that count:</p>
            <pre><code class="language-javascript">{{fn:bestSuit}}

{{fn:markCounting}}</code></pre>
        """),
    ],
    "test": [
        "Take the top card of the pile, and throw it back. Make sure that the game shows a message and keeps the card in your hand.",
        "On your first turn, make sure that the Knock button is gray. On your second turn, knock. Make sure that the computer has one more turn before the game shows the hands.",
        "Knock with a bad hand. Make sure that you lose two lives.",
        "Collect three cards of one suit. Make sure that the points next to your name are correct.",
        "Play until a player has no lives, and then start a new game.",
    ],
    "try": [
        "Make three aces 32 points, the best hand in the game.",
        "Add more computer players, each with three lives. After a knock, the player who knocked has no more turns.",
        "Give a player with no lives one more round \"on the bike\" before the player is out.",
        "Make the computer record the cards that you take from the pile. Then make sure that it does not throw you cards of that suit.",
    ],
    "app": "In 31, you touch the cards to play, so the game works well on a phone.",
}
