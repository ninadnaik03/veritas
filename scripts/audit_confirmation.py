"""Preserve a compact audit of all 17 historical corrected-run mistakes."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
data = {r["sample_id"]: r for r in map(json.loads, (root / "datasets/veritas_bench/confirmation.jsonl").read_text(encoding="utf-8").splitlines())}
pred = [json.loads(line) for line in (root / "results/confirmation/full_predictions.jsonl").read_text(encoding="utf-8").splitlines()]
errors = [r for r in pred if r["gold"] != r["prediction"]]
assert len(errors) == 17
lines = ["# Audit of the 17 archived confirmation errors", "", "These are errors in the preserved 88.8% corrected run, before final hardening. Labels agree with the author-created source scenarios on inspection; they have **not** been independently adjudicated. 'Valid' below means internally consistent with that scenario, not externally verified.", "", "The 78.5% first pass and 88.8% corrected metrics remain unchanged. A later hardening run is saved separately.", ""]
for r in errors:
    sample = data[r["sample_id"]]
    claim = r["result"]["claims"][0]
    evidence = claim["evidence"][0]
    case = r["perturbation"]
    if case == "nonexclusive_station":
        cause = "NLI treats a reading at Station A as excluding Station B; the locations are nonexclusive."
        action = "General nonexclusive-station guard added; regression tested."
    elif case == "conflicting_sources":
        cause = "Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value."
        action = "Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method."
    else:
        cause = "Numeric guard compares dividend with revenue for the same entity and year, despite different financial metrics."
        action = "Require compatible metric labels before numeric override; regression tested."
    nli = ", ".join(f"{k}={v:.2f}" for k, v in evidence["nli"].items())
    lines += [f"## {r['sample_id']} — {r['gold']} → {r['prediction']}", "",
              f"- Claim: {sample['response']}",
              f"- Label validity: valid by scenario construction; no independent review. Expected {r['gold']} because the supplied sources {sample['rationale'] if 'rationale' in sample else 'contain or omit the relevant fact' }.",
              f"- Leading evidence: `{evidence['passage']['source_id']}` / `{evidence['passage']['id']}` (lexical rank {evidence['retrieval']['lexical_rank']}, semantic rank {evidence['retrieval']['semantic_rank']}): {evidence['passage']['text']}",
              f"- NLI: {nli}; rule: `{evidence['rule']['reason']}`; relation: `{evidence['relation']}`; final reason: `{claim['reason_code']}`.",
              f"- Root cause: {cause}", f"- Resolution: {action}", ""]
(root / "reports/Confirmation_Failure_Audit.md").write_text("\n".join(lines), encoding="utf-8")
print(f"Audited {len(errors)} archived errors")
