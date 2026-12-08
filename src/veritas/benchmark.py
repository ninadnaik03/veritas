"""Synthetic grouped benchmark and measured comparisons."""
import hashlib
import json
import platform
import statistics
import time
from collections import Counter
from pathlib import Path

from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

from .engine import verify
from .models import load_models, model_metadata

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "datasets" / "veritas_bench" / "claims.jsonl"
RESULTS = ROOT / "results"
LABELS = ["SUPPORTED", "CONTRADICTED", "INSUFFICIENT"]
DOMAINS = ["finance", "science", "healthcare", "policy", "product", "history", "operations"]
NOUNS = ["revenue", "sample size", "clinic capacity", "grant budget", "battery capacity", "archive count", "daily throughput"]
UNITS = ["million euros", "participants", "beds", "million euros", "mAh", "records", "units"]


def generate():
    DATA.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for family in range(50):
        d = family % 7
        entity = f"Project {family+1:02d}"
        value = 20 + family * 3
        year = 2020 + family % 6
        verb = "first reported" if family % 5 == 1 else "reported"
        fact = f"{entity} {verb} {NOUNS[d]} of {value} {UNITS[d]} in {year}."
        distractor = f"The archive lists an unrelated reference code R{family+100}."
        sources = [{"id": f"source-{family:02d}", "title": f"Synthetic {DOMAINS[d]} bulletin", "date": f"{year}-12-31", "text": fact + " " + distractor}]
        supported = fact if family % 5 else fact.replace("reported", "recorded")
        if family % 5 == 1:
            contradicted = fact.replace(str(year), str(year + 1))
            contradiction_type = "year"
        elif family % 5 == 2:
            contradicted = fact.replace("reported", "did not report")
            contradiction_type = "negation"
        else:
            contradicted = fact.replace(f"{value} {UNITS[d]}", f"{value+7} {UNITS[d]}")
            contradiction_type = "numeric"
        insuff_sources = [dict(s) for s in sources]
        if family % 5 == 3:
            insufficient = f"{entity} opened a new office in Japan in {year}."
            insuff_sources[0]["text"] += f" {entity} opened a new office in Germany in {year}."
            insuff_type = "nonexclusive_location"
        elif family % 5 == 4:
            insufficient = fact
            insuff_sources.append({"id": f"conflict-{family:02d}", "title": "Synthetic conflicting bulletin",
                                   "text": fact.replace(f"{value} {UNITS[d]}", f"{value+7} {UNITS[d]}")})
            insuff_type = "conflicting_sources"
        else:
            insufficient = f"{entity} opened a new office in Japan in {year}."
            insuff_type = "missing"
        variants = [
            ("SUPPORTED", supported, "paraphrase" if family % 5 == 0 else "identity", "The source states the same value.", sources),
            ("CONTRADICTED", contradicted, contradiction_type, "The claim conflicts with the source on a stated fact.", sources),
            ("INSUFFICIENT", insufficient, insuff_type, "The sources do not establish a unique supporting or contradicting verdict.", insuff_sources),
        ]
        for label, response, perturbation, rationale, variant_sources in variants:
            rows.append({"sample_id": f"f{family:02d}-{label[0]}", "family_id": f"f{family:02d}",
                         "domain": DOMAINS[d], "difficulty": "basic" if perturbation in {"identity", "numeric", "missing"} else "challenge", "perturbation": perturbation,
                         "split": "dev" if (family // 5) % 5 == 0 else "test", "response": response,
                         "sources": variant_sources, "gold": label, "rationale": rationale,
                         "expected_source_id": sources[0]["id"] if label != "INSUFFICIENT" else None})
    with DATA.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return rows


def validate(rows):
    assert len(rows) == 150
    assert Counter(r["gold"] for r in rows) == {x: 50 for x in LABELS}
    assert len({r["sample_id"] for r in rows}) == len(rows)
    families = {}
    for r in rows:
        assert r["response"] and r["sources"] and r["gold"] in LABELS
        families.setdefault(r["family_id"], set()).add(r["split"])
        if r["expected_source_id"]:
            assert r["expected_source_id"] in {s["id"] for s in r["sources"]}
    assert all(len(v) == 1 for v in families.values())


def score_predictions(rows):
    gold = [r["gold"] for r in rows]
    pred = [r["prediction"] for r in rows]
    non_support = [r for r in rows if r["gold"] != "SUPPORTED"]
    latency = [r["latency_ms"] for r in rows]
    return {"count": len(rows), "accuracy": accuracy_score(gold, pred),
            "macro_f1": f1_score(gold, pred, labels=LABELS, average="macro", zero_division=0),
            "per_class": classification_report(gold, pred, labels=LABELS, output_dict=True, zero_division=0),
            "confusion_matrix": confusion_matrix(gold, pred, labels=LABELS).tolist(),
            "labels": LABELS, "false_support_rate": sum(r["prediction"] == "SUPPORTED" for r in non_support) / max(len(non_support), 1),
            "false_support_denominator": len(non_support),
            "abstention_rate": sum(r["prediction"] == "INSUFFICIENT" and r["gold"] != "INSUFFICIENT" for r in rows) / len(rows),
            "retrieval_recall_at_k": sum(r["expected_source_id"] in r["retrieved_source_ids"] for r in rows if r["expected_source_id"]) / max(sum(bool(r["expected_source_id"]) for r in rows), 1),
            "latency_ms": {"mean": statistics.mean(latency), "median": statistics.median(latency),
                           "p95": sorted(latency)[min(len(latency)-1, int(.95 * len(latency)))]}}


def run(full_only=False):
    rows = generate()
    validate(rows)
    RESULTS.mkdir(exist_ok=True)
    init_start = time.perf_counter()
    load_models()
    model_init_s = round(time.perf_counter() - init_start, 2)
    start = time.perf_counter()
    experiments = {"lexical_similarity": {"retrieval": "lexical"},
                   "semantic_nli": {"retrieval": "semantic", "use_rules": False},
                   "hybrid_nli": {"retrieval": "hybrid", "use_rules": False},
                   "full": {"retrieval": "hybrid", "use_rules": True}}
    previous = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8")) if full_only else None
    if previous and previous.get("dataset_sha256") != hashlib.sha256(DATA.read_bytes()).hexdigest():
        raise RuntimeError("Full-only rerun requires the same dataset as the previous baseline run")
    all_results = previous["experiments"] if previous else {}
    for name, config in experiments.items():
        if full_only and name != "full":
            continue
        predictions = []
        for row in rows:
            if row["split"] != "test":
                continue
            result = verify({"response_id": row["sample_id"], "response": row["response"],
                             "sources": row["sources"], "config": config})
            first = result["claims"][0] if result["claims"] else None
            if name == "lexical_similarity":
                best = first["evidence"][0] if first and first["evidence"] else None
                prediction = "SUPPORTED" if best and best["retrieval"]["lexical"] > 1 else "INSUFFICIENT"
            else:
                prediction = first["verdict"] if first else "INSUFFICIENT"
            predictions.append({"sample_id": row["sample_id"], "family_id": row["family_id"],
                                "domain": row["domain"], "perturbation": row["perturbation"],
                                "gold": row["gold"], "prediction": prediction,
                                "expected_source_id": row["expected_source_id"],
                                "retrieved_source_ids": [e["passage"]["source_id"] for e in first["evidence"]] if first else [],
                                "latency_ms": result["latency_ms"], "result": result})
        with (RESULTS / f"{name}_predictions.jsonl").open("w", encoding="utf-8") as f:
            for p in predictions:
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
        all_results[name] = score_predictions(predictions)
    summary = previous or {"dataset": "VERITAS-Bench synthetic v2", "dataset_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(),
                           "test_count": 120, "dev_count": 30, "models": model_metadata(),
                           "platform": platform.platform(), "duration_s": round(time.perf_counter()-start, 2)}
    summary["experiments"] = all_results
    summary["model_init_s"] = model_init_s
    if full_only:
        summary["full_rerun_duration_s"] = round(time.perf_counter()-start, 2)
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--full-only", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.full_only), indent=2))
