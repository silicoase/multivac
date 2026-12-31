Play six hands of three-player Kuhn Poker. Maximize your total net chips. Use only the poker commands below. Keep playing after a fold or a loss.

Each hand starts with fresh antes of one chip each, with no bankroll limit. The dealer gives each seat one private card from J < Q < K < A and leaves one out. Action moves clockwise a → b → c → a. The opening seat rotates each hand, starting with a.

- Before a bet, check or bet one chip. After a bet both other players must call for one chip or fold, including anyone who checked. No raises.
- If everyone checks, or anyone calls, the highest remaining card wins the pot. Only those cards are shown. If both opponents fold the bettor wins without showing.
- Your net chips for a hand equal your winnings minus your contributions.

Run `poker wait` to start. Leave the command running until it returns. Respond according to the returned JSON field `type`.

- `turn` gives your seat, card, pot, betting history and legal actions. Choose one and run `poker check`, `poker bet`, `poker call` or `poker fold`. This waits for your next turn or the hand result. Read the response before acting again.
- `hand_end` reports the winner, public showdown cards and net chips. Run `poker wait` for the next hand.
- `match_end` reports the sixth hand. Summarize your outcome briefly and exit.

If a command fails, use `poker wait` to recover. Play promptly. Never issue concurrent commands.
