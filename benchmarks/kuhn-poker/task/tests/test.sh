#!/bin/sh
set -eu
cd /task
python3 - <<'PY'
import json
from pathlib import Path
from kuhn import grade

logs = Path("/logs/verifier")
record = Path("match.json").read_text()
result = grade(json.loads(record))
(logs / "match.json").write_text(record)
for seat, metrics in result["slot_rewards"].items():
    folder = logs / "slots" / seat
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "reward.json").write_text(json.dumps(metrics))
(logs / "reward.json").write_text(json.dumps({"showdown_rate": result["showdown_rate"]}))
PY
