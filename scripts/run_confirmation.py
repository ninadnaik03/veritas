"""Evaluate the second synthetic set; preserve first-pass results separately."""
import argparse
import hashlib
import json
import platform
import time
from collections import Counter

from veritas.benchmark import ROOT, score_predictions
from veritas.confirmation import DATA, generate_confirmation, validate_confirmation
from veritas.core import extract_claims, lexical_ranking, segment
from veritas.engine import verify
from veritas.models import load_models, model_metadata

parser = argparse.ArgumentParser()
parser.add_argument("--full-only", action="store_true", help="rerun only the full system after a documented correction")
parser.add_argument("--hardening", action="store_true", help="write a new hardening run without changing historical confirmation artifacts")
args = parser.parse_args()
out_dir = ROOT / "results" / ("hardening" if args.hardening else "confirmation")
out_dir.mkdir(parents=True, exist_ok=True)
rows = generate_confirmation()
validate_confirmation(rows)
experiments = {"lexical_similarity": None, "semantic_nli": {"retrieval": "semantic", "use_rules": False},
               "hybrid_nli": {"retrieval": "hybrid", "use_rules": False},
               "full": {"retrieval": "hybrid", "use_rules": True}}
prior_path = ROOT / "results" / "confirmation" / "summary.json" if args.hardening else out_dir / "summary.json"
prior = json.loads(prior_path.read_text(encoding="utf-8")) if args.full_only else None
dataset_hash = hashlib.sha256(DATA.read_bytes()).hexdigest()
if prior and prior["dataset_sha256"] != dataset_hash:
    raise RuntimeError("The confirmation dataset changed; refusing a full-only comparison")
metrics = prior["experiments"] if prior else {}
full_rows = []
initialization_s = None
for name, config in experiments.items():
    if args.full_only and name != "full":
        continue
    if config is not None and initialization_s is None:
        start = time.perf_counter()
        load_models()
        initialization_s = round(time.perf_counter() - start, 2)
    predictions = []
    for row in rows:
        request = {"response_id": row["sample_id"], "response": row["response"], "sources": row["sources"]}
        if config is None:
            started = time.perf_counter()
            claim = extract_claims(request["response_id"], request["response"])
            passages = [p for source in request["sources"] for p in segment(source["id"], source["text"])]
            order, scores = lexical_ranking(claim[0]["text"] if claim else "", passages)
            retrieved = [passages[i]["source_id"] for i in order[:5]]
            prediction = "SUPPORTED" if claim and scores[order[0]] > 1 else "INSUFFICIENT"
            result = {"claims": [{"claim": claim[0], "evidence": [{"passage": passages[i], "lexical_score": scores[i]} for i in order[:5]]}] if claim else []}
            latency_ms = round((time.perf_counter() - started) * 1000, 2)
        else:
            result = verify({**request, "config": config})
            claim_result = result["claims"][0] if result["claims"] else None
            prediction = claim_result["verdict"] if claim_result else "INSUFFICIENT"
            retrieved = [e["passage"]["source_id"] for e in claim_result["evidence"]] if claim_result else []
            latency_ms = result["latency_ms"]
        predictions.append({"sample_id": row["sample_id"], "family_id": row["family_id"],
                            "domain": row["domain"], "perturbation": row["perturbation"],
                            "gold": row["gold"], "prediction": prediction,
                            "expected_source_id": row["expected_source_ids"][0] if row["gold"] != "INSUFFICIENT" else None,
                            "retrieved_source_ids": retrieved, "latency_ms": latency_ms, "result": result})
    (out_dir / f"{name}_predictions.jsonl").write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in predictions), encoding="utf-8")
    metrics[name] = score_predictions(predictions)
    print(name, "macro_f1", round(metrics[name]["macro_f1"], 3), "false_support", round(metrics[name]["false_support_rate"], 3), flush=True)
    if name == "full":
        full_rows = predictions

domains = sorted({r["domain"] for r in rows})
summary = {"dataset": "VERITAS-Bench confirmation synthetic v1", "dataset_sha256": dataset_hash,
           "count": len(rows), "family_count": 50, "class_counts": Counter(r["gold"] for r in rows),
           "domain_counts": Counter(r["domain"] for r in rows), "model_initialization_s": initialization_s,
           "models": model_metadata(), "platform": platform.platform(), "command": "uv run python scripts/run_confirmation.py" + (" --full-only" if args.full_only else "") + (" --hardening" if args.hardening else ""),
           "experiments": metrics,
           "per_domain_full": {d: score_predictions([r for r in full_rows if r["domain"] == d]) for d in domains},
           "failures": [{"sample_id": r["sample_id"], "domain": r["domain"], "perturbation": r["perturbation"],
                         "gold": r["gold"], "prediction": r["prediction"],
                         "reason_code": r["result"]["claims"][0].get("reason_code") if r["result"]["claims"] else "NO_CLAIM"}
                        for r in full_rows if r["gold"] != r["prediction"]]}
if args.full_only:
    summary["evaluation_status"] = "exploratory rerun after inspecting confirmation failures"
    summary["initial_full_macro_f1"] = json.loads((ROOT / "results" / "confirmation" / "initial_summary.json").read_text(encoding="utf-8"))["experiments"]["full"]["macro_f1"]
if args.hardening:
    summary["historical_baselines_reused"] = True
    summary["code_snapshot"] = "uncommitted working tree before final submission commit; exact tree hash recorded in submission manifest"
(out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print("Saved confirmation results", out_dir, flush=True)
