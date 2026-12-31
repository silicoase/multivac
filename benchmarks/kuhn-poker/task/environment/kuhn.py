"""Three-player Kuhn Poker. Only the dealer holds the full match record."""

from random import SystemRandom

SEATS = "abc"
DECK = "JQKA"
HANDS = 6


def deal_match():
    rng = SystemRandom()
    return ["".join(rng.sample(DECK, 3)) for _ in range(HANDS)]


class Hand:
    def __init__(self, number, deal):
        if len(deal) != 3 or len(set(deal)) != 3 or not set(deal) <= set(DECK):
            raise ValueError("A deal requires three distinct ranks from JQKA")
        self.number = number
        self.cards = dict(zip(SEATS, deal))
        first = (number - 1) % 3
        self.pending = SEATS[first:] + SEATS[:first]
        self.paid = dict.fromkeys(SEATS, 1)
        self.folded = set()
        self.history = []

    @property
    def legal(self):
        if not self.pending:
            return []
        return ["call", "fold"] if 2 in self.paid.values() else ["check", "bet"]

    def observe(self, seat):
        if not self.pending.startswith(seat) or seat not in self.cards:
            raise ValueError("Wait for your turn")
        return {
            "type": "turn",
            "hand": self.number,
            "seat": seat,
            "card": self.cards[seat],
            "pot": sum(self.paid.values()),
            "history": list(self.history),
            "legal": self.legal,
        }

    def act(self, seat, action):
        if seat not in self.cards or not self.pending.startswith(seat):
            raise ValueError("Out of turn")
        if action not in self.legal:
            raise ValueError("Illegal action")
        self.history.append({"seat": seat, "action": action})
        self.pending = self.pending[1:]
        if action == "bet":
            # Every other seat responds once, including anyone who already checked.
            i = SEATS.index(seat)
            self.pending = SEATS[i + 1 :] + SEATS[:i]
        if action in ("bet", "call"):
            self.paid[seat] += 1
        if action == "fold":
            self.folded.add(seat)

    def result(self):
        if self.pending:
            raise ValueError("Hand still in progress")
        active = {s: card for s, card in self.cards.items() if s not in self.folded}
        winner = max(active, key=lambda s: DECK.index(active[s]))
        pot = sum(self.paid.values())
        return {
            "hand": self.number,
            "history": self.history,
            "pot": pot,
            "winner": winner,
            "showdown": active if len(active) > 1 else {},
            "net_chips": {s: (pot if s == winner else 0) - self.paid[s] for s in SEATS},
        }


def grade(hands):
    if len(hands) != HANDS:
        raise ValueError("Incomplete match")
    rewards = {}
    for seat in SEATS:
        actions = [a["action"] for hand in hands for a in hand["history"] if a["seat"] == seat]
        rewards[seat] = {
            "net_chips": sum(h["net_chips"][seat] for h in hands),
            "hands_won": sum(h["winner"] == seat for h in hands),
            "bets": actions.count("bet"),
            "folds": actions.count("fold"),
        }
    if sum(row["net_chips"] for row in rewards.values()) != 0:
        raise ValueError("Unbalanced chip ledger")
    return {
        "slot_rewards": rewards,
        "showdown_rate": sum(bool(h["showdown"]) for h in hands) / HANDS,
    }
