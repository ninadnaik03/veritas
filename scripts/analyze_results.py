"""Postprocess measured predictions; no model inference or label tuning."""
import json
import random
from pathlib import Path

from sklearn.metrics import f1_score

root = Path(__file__).resolve().parents[1]
results = root / "results"
rows = [json.loads(x) for x in (results / "full_predictions.jsonl").read_text(encoding="utf-8").splitlines()]
families = sorted({r["family_id"] for r in rows})
by_family = {f: [r for r in rows if r["family_id"] == f] for f in families}
labels = ["SUPPORTED", "CONTRADICTED", "INSUFFICIENT"]


def metrics(sample):
    non_support = [r for r in sample if r["gold"] != "SUPPORTED"]
    return (f1_score([r["gold"] for r in sample], [r["prediction"] for r in sample],
                     labels=labels, average="macro", zero_division=0),
            sum(r["prediction"] == "SUPPORTED" for r in non_support) / len(non_support))


rng = random.Random(17)
boot = [metrics([r for f in rng.choices(families, k=len(families)) for r in by_family[f]]) for _ in range(500)]
def interval(index):
    values = sorted(x[index] for x in boot)
    return [values[12], values[487]]


def claim_score(row):
    evidence = row["result"]["claims"][0]["evidence"]
    return max((max(e["nli"]["entailment"], e["nli"]["contradiction"]) for e in evidence), default=0)


curve = []
for threshold in [0, .5, .7, .8, .9, .95, .99]:
    accepted = [r for r in rows if r["prediction"] != "INSUFFICIENT" and claim_score(r) >= threshold]
    curve.append({"threshold": threshold, "coverage": len(accepted) / len(rows),
                  "selective_risk": sum(r["gold"] != r["prediction"] for r in accepted) / len(accepted) if accepted else None,
                  "accepted": len(accepted)})


relevant = [r for r in rows if r["expected_source_id"]]
mrr = sum(next((1 / (i + 1) for i, sid in enumerate(r["retrieved_source_ids"]) if sid == r["expected_source_id"]), 0)
          for r in relevant) / len(relevant)
analysis = {"bootstrap": {"resamples": 500, "unit": "scenario family", "seed": 17,
                          "macro_f1_95pct": interval(0), "false_support_95pct": interval(1)},
            "risk_coverage": curve, "retrieval_mrr": mrr,
            "caution": "NLI softmax scores are not calibrated correctness probabilities; risk-coverage is descriptive."}
(results / "analysis.json").write_text(json.dumps(analysis, indent=2), encoding="utf-8")
print(json.dumps(analysis, indent=2))
