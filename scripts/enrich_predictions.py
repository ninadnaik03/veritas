"""Attach evaluation-only annotations to saved predictions."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
meta = {r["sample_id"]: r for r in (json.loads(x) for x in (root / "datasets/veritas_bench/claims.jsonl").read_text(encoding="utf-8").splitlines())}
for path in (root / "results").glob("*_predictions.jsonl"):
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
    for row in rows:
        row["perturbation"] = meta[row["sample_id"]]["perturbation"]
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
print("Enriched saved predictions with evaluation-only perturbation labels")
