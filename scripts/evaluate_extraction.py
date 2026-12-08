import json
import re
from pathlib import Path

from veritas.core import extract_claims

root = Path(__file__).resolve().parents[1]
rows = json.loads((root / "datasets/veritas_bench/compound.json").read_text(encoding="utf-8"))
def normalize(s):
    return re.sub(r"\s+", " ", s.lower().strip(" .!?"))
tp = predicted = gold = 0
details = []
review = ["# Automated extraction review", "", "These labels were author-created and have not been independently human adjudicated. Exact-match scoring is deliberately strict.", ""]
for row in rows:
    extracted = extract_claims(row["id"], row["response"])
    found = {normalize(x["text"]) for x in extracted}
    expected = {normalize(x) for x in row["gold"]}
    correct = len(found & expected)
    tp += correct
    predicted += len(found)
    gold += len(expected)
    offset_ok = all(row["response"][x["start"]:x["end"]] == x["span"] for x in extracted)
    missing, spurious = sorted(expected - found), sorted(found - expected)
    details.append({"id": row["id"], "predicted": sorted(found), "gold": sorted(expected), "matched": correct,
                    "missed": missing, "spurious": spurious, "offsets_valid": offset_ok,
                    "warnings": sorted({w for x in extracted for w in x["warnings"]})})
    review += [f"## {row['id']}", "", f"Response: {row['response']}", "", "Expected: " + "; ".join(row["gold"]), "Extracted: " + ("; ".join(x["text"] for x in extracted) or "(none)"),
               f"Discrepancy: missed {missing or 'none'}; spurious {spurious or 'none'}; offsets {'valid' if offset_ok else 'INVALID'}.", ""]
precision = tp / predicted if predicted else 0
recall = tp / gold if gold else 0
result = {"cases": len(rows), "gold_claims": gold, "predicted_claims": predicted,
          "precision": precision, "recall": recall, "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0,
          "missed_claims": gold - tp, "spurious_claims": predicted - tp,
          "offsets_valid": all(x["offsets_valid"] for x in details),
          "details": details, "matching": "case-insensitive exact string after whitespace and terminal punctuation normalization"}
(root / "results/extraction.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
(root / "reports/Extraction_Review.md").write_text("\n".join(review), encoding="utf-8")
print({k: result[k] for k in ("cases", "gold_claims", "predicted_claims", "precision", "recall", "f1", "missed_claims", "spurious_claims", "offsets_valid")})
