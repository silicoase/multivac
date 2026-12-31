"""Compare the same six hands in the pinned Harbor and Valkyrie forks."""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORKS = HERE.parents[1] / "forks"
TRACKER = FORKS / "valkyrie/services/tracker"
DEALS = "KAQ KQA QKJ QAK AJQ KAJ"
EXPECTED = {
    "a": {"net_chips": -6, "hands_won": 1, "bets": 2, "folds": 1},
    "b": {"net_chips": 6, "hands_won": 3, "bets": 0, "folds": 3},
    "c": {"net_chips": 0, "hands_won": 2, "bets": 3, "folds": 2},
}


def harbor(output):
    subprocess.run(
        [
            "uv",
            "run",
            "--project",
            str(FORKS / "harbor"),
            "--frozen",
            "harbor",
            "run",
            "--quiet",
            "-c",
            "harbor.yaml",
            "--jobs-dir",
            str(output),
            "--job-name",
            "scripted",
        ],
        cwd=HERE,
        env={**os.environ, "KUHN_DEALS": DEALS},
        check=True,
    )
    (path,) = (output / "scripted").glob("*/result.json")
    trial = json.loads(path.read_text())
    if not trial["reward_valid"]:
        raise ValueError(f"Harbor did not grade the match: {trial['exception_info']}")
    scores = trial["verifier_result"]
    return {
        "hands": json.loads((path.parent / "verifier/match.json").read_text()),
        "slot_rewards": scores["slot_rewards"],
        "showdown_rate": scores["rewards"]["showdown_rate"],
    }


def valkyrie(output):
    # Supply fixed deals to Compose without exporting them to the agents' shells.
    (output / ".env").write_text(f'KUHN_DEALS="{DEALS}"\n')
    subprocess.run(
        ["uv", "run", "--frozen", "python", str(HERE / "valkyrie/local.py"), str(output)],
        cwd=TRACKER,
        env={**os.environ, "PYTHONPATH": os.pathsep.join(map(str, (TRACKER, HERE)))},
        check=True,
    )
    result = json.loads((output / "score.json").read_text())
    if result["score"] != result["metadata"]["showdown_rate"]:
        raise ValueError("Valkyrie's trial score disagrees with its record")
    return result["metadata"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runner", nargs="?", choices=("harbor", "valkyrie", "both"), default="both")
    runner = parser.parse_args().runner
    reference = None
    for run in (harbor, valkyrie):
        if runner not in ("both", run.__name__):
            continue
        with tempfile.TemporaryDirectory(prefix="kuhn-") as directory:
            result = run(Path(directory))
        hands = result["hands"]
        if ["".join(h["cards"][s] for s in "abc") for h in hands] != DEALS.split():
            raise ValueError("Unexpected deals")
        if "".join(h["history"][0]["seat"] for h in hands) != "abcabc":
            raise ValueError("Opening seat did not rotate")
        if result["slot_rewards"] != EXPECTED or result["showdown_rate"] != 4 / 6:
            raise ValueError(f"Incorrect {run.__name__} scores: {result}")
        if reference is not None and result != reference:
            raise ValueError("Different hand records across runners")
        reference = result
        print(f"{run.__name__} passed: six hands, four showdowns, net chips (-6, +6, 0)", flush=True)


if __name__ == "__main__":
    main()
