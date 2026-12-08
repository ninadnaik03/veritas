"""Recompute saved metrics and check benchmark integrity without inference."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from veritas.benchmark import score_predictions, validate
from veritas.confirmation import validate_confirmation

root = Path(__file__).resolve().parents[1]
checks = {}
for name, dataset, result_dir in [
    ("original", root / "datasets/veritas_bench/claims.jsonl", root / "results"),
    ("confirmation", root / "datasets/veritas_bench/confirmation.jsonl", root / "results/confirmation"),
    ("hardening", root / "datasets/veritas_bench/confirmation.jsonl", root / "results/hardening"),
]:
    data = [json.loads(x) for x in dataset.read_text(encoding="utf-8").splitlines()]
    (validate if name == "original" else validate_confirmation)(data)
    ids = [x["sample_id"] for x in data]
    assert len(ids) == len(set(ids))
    if name == "original":
        family_splits = defaultdict(set)
        for row in data:
            family_splits[row["family_id"]].add(row["split"])
        assert all(len(x) == 1 for x in family_splits.values())
    summary = json.loads((result_dir / "summary.json").read_text(encoding="utf-8"))
    assert summary["dataset_sha256"] == hashlib.sha256(dataset.read_bytes()).hexdigest()
    experiment_checks = {}
    for experiment, saved in summary["experiments"].items():
        if name == "hardening" and experiment != "full":
            continue  # historical baselines are intentionally reused
        rows = [json.loads(x) for x in (result_dir / f"{experiment}_predictions.jsonl").read_text(encoding="utf-8").splitlines()]
        expected = len(data) if name != "original" else sum(x["split"] == "test" for x in data)
        assert len(rows) == expected
        actual = score_predictions(rows)
        for metric in ("accuracy", "macro_f1", "false_support_rate", "false_support_denominator", "confusion_matrix", "per_class"):
            assert actual[metric] == saved[metric], (name, experiment, metric)
        experiment_checks[experiment] = {"count": len(rows), "macro_f1": actual["macro_f1"], "false_support_denominator": actual["false_support_denominator"]}
    checks[name] = {"dataset_hash_verified": True, "duplicates": len(ids)-len(set(ids)), "label_counts": Counter(x["gold"] for x in data), "experiments": experiment_checks}
(root / "results/final_integrity_audit.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
print("Integrity audit passed:", {k: len(v["experiments"]) for k, v in checks.items()})
