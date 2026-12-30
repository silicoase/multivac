"""Check the same two scripted Ultimatum rounds in the pinned forks."""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree

FORKS = Path(__file__).resolve().parents[2] / "forks"
HARBOR = FORKS / "harbor"
TRACKER = FORKS / "valkyrie" / "services" / "tracker"

# Both responders see a $3 offer. Only their acceptance threshold changes.
CASES = [(3, "accept", 7, 3), (4, "reject", 0, 0)]


def harbor(output):
    for minimum, decision, proposer, responder in CASES:
        subprocess.run(
            [
                "uv",
                "run",
                "--frozen",
                "harbor",
                "run",
                "--quiet",
                "-c",
                "examples/configs/features/ultimatum-game.yaml",
                "--jobs-dir",
                str(output),
                "--job-name",
                decision,
            ],
            cwd=HARBOR,
            env={**os.environ, "ULTIMATUM_OFFER": "3", "ULTIMATUM_MINIMUM": str(minimum)},
            check=True,
        )
        (trial,) = (output / decision).glob("*/result.json")
        outcome = json.loads((trial.parent / "verifier" / "round.json").read_text())
        score = json.loads(trial.read_text())["verifier_result"]
        expected = {
            "rewards": {"agreement": int(decision == "accept")},
            "slot_rewards": {"proposer": {"payoff": proposer}, "responder": {"payoff": responder}},
        }
        if outcome != {"offer": 3, "decision": decision} or score != expected:
            raise SystemExit(f"Unexpected Harbor result for minimum {minimum}: {outcome}, {score}")
        print(f"Harbor passed: {decision}, payoffs ({proposer}, {responder})", flush=True)


def valkyrie(output):
    # The native Docker test asserts the decision, both payoffs, and the final score.
    report = output / "valkyrie.xml"
    subprocess.run(
        [
            "uv",
            "run",
            "--frozen",
            "python",
            "-m",
            "pytest",
            "-q",
            "tests/integration/docker/test_ultimatum.py",
            "--junitxml",
            str(report),
        ],
        cwd=TRACKER,
        check=True,
    )
    passed = {
        case.get("name")
        for case in ElementTree.parse(report).iter("testcase")
        if case.find("skipped") is None
    }
    for minimum, decision, proposer, responder in CASES:
        if f"test_ultimatum[{minimum}]" not in passed:
            raise SystemExit(f"Valkyrie did not run the case with minimum {minimum}")
        print(f"Valkyrie passed: {decision}, payoffs ({proposer}, {responder})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runner", nargs="?", choices=("harbor", "valkyrie", "both"), default="both")
    runner = parser.parse_args().runner
    with tempfile.TemporaryDirectory(prefix="ultimatum-") as directory:
        for name, path, check in (("harbor", HARBOR, harbor), ("valkyrie", TRACKER, valkyrie)):
            if runner in (name, "both"):
                if not (path / "pyproject.toml").is_file():
                    raise SystemExit(
                        f"Run 'git submodule update --init forks/{name}' from the repo root."
                    )
                check(Path(directory))


if __name__ == "__main__":
    main()
