"""Run with python3 -m unittest discover -s benchmarks/kuhn-poker."""

import itertools
import unittest

from task.environment.kuhn import Hand, grade


def histories():
    yield ("check",) * 3
    for checks in range(3):
        for responses in itertools.product(("call", "fold"), repeat=2):
            yield ("check",) * checks + ("bet",) + responses


class TestKuhnPoker(unittest.TestCase):
    def test_every_terminal_history(self):
        # 24 ordered deals × 3 opening seats × 13 terminal betting lines.
        games = 0
        for cards in itertools.permutations("JQKA", 3):
            for number, order in enumerate(("abcab", "bcabc", "cabca"), 1):
                for line in histories():
                    with self.subTest(cards=cards, order=order, line=line):
                        self.play_hand(cards, number, order, line)
                        games += 1
        self.assertEqual(games, 936)

    def play_hand(self, cards, number, order, line):
        hand = Hand(number, cards)
        dealt = dict(zip("abc", cards))
        paid = {"a": 1, "b": 1, "c": 1}
        active = dict(dealt)
        history = []
        for i, action in enumerate(line):
            seat = order[i]
            legal = ["call", "fold"] if "bet" in line[:i] else ["check", "bet"]
            self.assertEqual(
                hand.observe(seat),
                {
                    "type": "turn",
                    "seat": seat,
                    "hand": number,
                    "card": dealt[seat],
                    "history": history,
                    "pot": sum(paid.values()),
                    "legal": legal,
                },
            )
            hand.act(seat, action)
            history.append({"seat": seat, "action": action})
            if action == "fold":
                del active[seat]
            if action in ("bet", "call"):
                paid[seat] += 1

        result = hand.result()
        best = next(rank for rank in "AKQJ" if rank in active.values())
        winner = "abc"[cards.index(best)]
        chips = {s: -n for s, n in paid.items()}
        chips[winner] += sum(paid.values())
        self.assertEqual(result["winner"], winner)
        self.assertEqual(result["net_chips"], chips)
        self.assertEqual(result["pot"], sum(paid.values()))
        self.assertEqual(result["showdown"], active if len(active) > 1 else {})
        self.assertEqual(result["history"], history)
        self.assertEqual(sum(chips.values()), 0)

    def test_hidden_cards_do_not_change_observations(self):
        hands = [Hand(1, deal) for deal in ("JQK", "JAK")]
        for hand in hands:
            hand.act("a", "check")
            hand.act("b", "bet")
        self.assertEqual(hands[0].observe("c"), hands[1].observe("c"))
        for hand in hands:
            hand.act("c", "fold")
            hand.act("a", "fold")
        self.assertEqual(hands[0].result(), hands[1].result())

    def test_rejects_invalid_actions_without_mutation(self):
        hand = Hand(1, "JQK")
        for seat, move in (("b", "check"), ("a", "fold"), ("a", "call"), ("a", "raise")):
            with self.assertRaises(ValueError):
                hand.act(seat, move)
        self.assertEqual(hand.observe("a")["history"], [])
        hand.act("a", "bet")
        with self.assertRaises(ValueError):
            hand.act("b", "bet")
        hand.act("b", "call")
        hand.act("c", "fold")
        with self.assertRaises(ValueError):
            hand.act("a", "check")
        self.assertEqual(hand.result()["pot"], 5)

    def test_incomplete_play_is_ungraded(self):
        with self.assertRaises(ValueError):
            Hand(1, "JQK").result()
        with self.assertRaises(ValueError):
            grade([])

    def test_rejects_bad_deals(self):
        for deal in ["JJQ", "QAX", "JQ", "JQKA"]:
            with self.assertRaises(ValueError):
                Hand(1, deal)
