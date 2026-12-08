"""Strict author-annotated compound response evaluation with real inference."""
import json
import re
from pathlib import Path

from veritas.engine import verify

root = Path(__file__).resolve().parents[1]
cases = json.loads((root / "datasets/veritas_bench/end_to_end.json").read_text(encoding="utf-8"))

def norm(text):
    return re.sub(r"\s+", " ", text.lower().strip(" .!?"))

rows = []
matched = correct = expected_total = predicted_total = 0
for case in cases:
    result = verify({"response_id": case["id"], "response": case["response"], "sources": case["sources"]})
    gold = {norm(text): label for text, label in case["gold"]}
    predictions = {norm(x["claim"]["text"]): x for x in result["claims"]}
    expected_total += len(gold)
    predicted_total += len(predictions)
    offset_ok = all(case["response"][x["claim"]["start"]:x["claim"]["end"]] == x["claim"]["span"] for x in result["claims"])
    evidence_ok = all(all(next(s["text"] for s in case["sources"] if s["id"] == e["passage"]["source_id"])[e["passage"]["start"]:e["passage"]["end"]] == e["passage"]["text"] for e in x["evidence"]) for x in result["claims"])
    for text, label in gold.items():
        got = predictions.get(text)
        matched += got is not None
        correct += got is not None and got["verdict"] == label
    rows.append({"id": case["id"], "gold": gold, "predictions": {k: {"verdict": v["verdict"], "reason_code": v["reason_code"], "evidence_sources": [e["passage"]["source_id"] for e in v["evidence"]]} for k, v in predictions.items()}, "offsets_valid": offset_ok, "evidence_spans_valid": evidence_ok, "serialized_json": bool(json.dumps(result)), "result_hash": result["result_hash"]})
precision = matched / predicted_total if predicted_total else 0
recall = matched / expected_total if expected_total else 0
summary = {"cases": len(cases), "gold_claims": expected_total, "predicted_claims": predicted_total, "claim_precision": precision, "claim_recall": recall, "claim_f1": 2*precision*recall/(precision+recall) if precision+recall else 0, "correct_verdicts_over_all_gold_claims": correct, "verdict_accuracy_over_all_gold_claims": correct/expected_total, "offsets_valid": all(r["offsets_valid"] for r in rows), "evidence_spans_valid": all(r["evidence_spans_valid"] for r in rows), "rows": rows, "annotation": "author-created, no independent human review; exact normalized claim matching"}
(root / "results/end_to_end.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print({k:v for k,v in summary.items() if k != "rows"})
