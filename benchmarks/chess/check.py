"""Run deterministic games through the two pinned frameworks."""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORKS = HERE.parents[1] / "forks"
TRACKER = FORKS / "valkyrie/services/tracker"
# UCI moves in order, reason, White's score.
CASES = [
    ("f2f3 e7e5 g2g4 d8h4", "checkmate", 0),
    ("e2e4 e7e5 f1c4 b8c6 d1h5 g8f6 h5f7", "checkmate", 1),
    ("g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8", "threefold repetition", 0.5),
]


def harbor(output, white, black):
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
        env={**os.environ, "WHITE_MOVES": white, "BLACK_MOVES": black, "CHESS_MAX_MOVES": "0"},
        check=True,
    )
    (trial,) = (output / "scripted").glob("*/result.json")
    result = json.loads(trial.read_text())
    if not result["reward_valid"]:
        raise ValueError(f"Harbor did not grade the game: {result['exception_info']}")
    record = json.loads((trial.parent / "verifier/game.json").read_text())
    expected = {
        "rewards": {"checkmate": int(record["reason"] == "checkmate")},
        "slot_rewards": {slot: {"score": record[slot]} for slot in ("white", "black")},
    }
    if result["verifier_result"] != expected:
        raise ValueError(f"Incorrect Harbor rewards: {result['verifier_result']}")
    return record


def valkyrie(output, white, black):
    subprocess.run(
        ["uv", "run", "--frozen", "python", str(HERE / "valkyrie/local.py"), str(output), white, black],
        cwd=TRACKER,
        env={**os.environ, "PYTHONPATH": str(TRACKER), "CHESS_MAX_MOVES": "0"},
        check=True,
    )
    score = json.loads((output / "score.json").read_text())
    record = score["metadata"]
    if score["score"] != float(record["reason"] == "checkmate"):
        raise ValueError(f"Incorrect Valkyrie trial score: {score}")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runner", nargs="?", choices=("harbor", "valkyrie", "both"), default="both")
    runner = parser.parse_args().runner
    for line, reason, white in CASES:
        moves = line.split()
        reference = None
        for run in (harbor, valkyrie):
            if runner not in ("both", run.__name__):
                continue
            with tempfile.TemporaryDirectory(prefix="chess-") as directory:
                record = run(Path(directory), " ".join(moves[::2]), " ".join(moves[1::2]))
            if (record["moves"], record["reason"], record["white"], record["black"]) != (
                moves,
                reason,
                white,
                1 - white,
            ):
                raise ValueError(f"Unexpected {run.__name__} game: {record}")
            if reference is not None and reference != record:
                raise ValueError(f"Different final positions: {reference} vs {record}")
            reference = record
            print(f"{run.__name__} passed: {reason}, White {white}, Black {1 - white}", flush=True)


if __name__ == "__main__":
    main()
