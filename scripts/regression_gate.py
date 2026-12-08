"""Compare measured artifacts against a frozen measured baseline."""
import argparse
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "results"
parser = argparse.ArgumentParser()
parser.add_argument("--establish", action="store_true", help="write baseline from current measured artifacts")
args = parser.parse_args()
summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
meta = json.loads((root / "metamorphic.json").read_text(encoding="utf-8"))
repeat = json.loads((root / "repeatability.json").read_text(encoding="utf-8"))
current = {"dataset_sha256": summary["dataset_sha256"],
           "macro_f1": summary["experiments"]["full"]["macro_f1"],
           "false_support_rate": summary["experiments"]["full"]["false_support_rate"],
           "retrieval_recall_at_k": summary["experiments"]["full"]["retrieval_recall_at_k"],
           "metamorphic_pass_rate": meta["passed"] / meta["count"],
           "repeatable": repeat["identical"]}
baseline_path = root / "baseline.json"
if args.establish:
    baseline_path.write_text(json.dumps(current, indent=2), encoding="utf-8")
    print("Established measured baseline:", json.dumps(current))
else:
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    checks = {"same_dataset": current["dataset_sha256"] == baseline["dataset_sha256"],
              "macro_f1": current["macro_f1"] >= baseline["macro_f1"] - .02,
              "false_support": current["false_support_rate"] <= baseline["false_support_rate"] + .02,
              "retrieval": current["retrieval_recall_at_k"] >= baseline["retrieval_recall_at_k"] - .02,
              "metamorphic": current["metamorphic_pass_rate"] >= baseline["metamorphic_pass_rate"],
              "repeatability": current["repeatable"]}
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)
