"""Scripted agents for the deterministic comparison."""

import json
import os
import subprocess
import sys
from pathlib import Path

# Ranks to bet when checked to, ranks to call with when facing a bet.
POLICIES = {"value": ("KA", "KA"), "tight": ("", "A"), "bluff": ("JA", "KA")}


def choose(view, policy):
    bet, call = POLICIES[policy]
    if "bet" in view["legal"]:
        return "bet" if view["card"] in bet else "check"
    return "call" if view["card"] in call else "fold"


def play(policy):
    if "KUHN_DEALS" in os.environ or any(Path(f"/{seat}/table").exists() for seat in "abc"):
        raise RuntimeError("Dealer state or sockets visible in the player container")
    command = "wait"
    while True:
        view = json.loads(subprocess.check_output(["poker", command]))
        if "cards" in view or ("card" in view and view["type"] != "turn"):
            raise RuntimeError("Dealer disclosed a private deal")
        if view["type"] == "match_end":
            return
        command = "wait" if view["type"] == "hand_end" else choose(view, policy)


if __name__ == "__main__":
    play(sys.argv[1])
