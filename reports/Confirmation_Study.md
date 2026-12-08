# VERITAS confirmation study

## Design and provenance

This second synthetic set was written after the original v2 evaluation and its location fix. It has 150 claims in 50 new families, balanced 50/50/50 across supported, contradicted, and insufficient. Each request includes fictional multi-sentence records and an unrelated distractor; some include conflicting revisions or citations. Gold labels, rationales, and perturbation fields are excluded from inference requests. The dataset hash is `4ab71970da1f7b11ff4e61ac4e07ee962877b37853510054ed961937b0162f40`. No human annotator or external data source was used.

The first full-system run was preserved before a code change. It gave macro F1 **78.5%**. Inspection showed that the numeric guard compared ordered lists of numbers, so a true claim and source with the same numbers in different order could be labeled contradicted. A failing regression test was added, then the guard was changed to compare value multisets. The corrected full system was rerun on the same set. Its score is **exploratory**, not an untouched confirmation estimate.

## Measured comparison

| System | Accuracy | Macro F1 | False support |
|---|---:|---:|---:|
| lexical_similarity | 33.3% | 16.7% | 100.0% |
| semantic_nli | 87.3% | 87.3% | 4.0% |
| hybrid_nli | 87.3% | 87.3% | 4.0% |
| full | 88.7% | 88.8% | 0.0% |

False-support denominator: 100 gold non-supported claims. Full-system confusion matrix (rows/columns supported, contradicted, insufficient): `[[45, 0, 5], [0, 45, 5], [0, 7, 43]]`. Mean warm inference latency: 406.5 ms; model initialization: 18.17 s. Retrieval Recall@K: 100.0%. Baseline and full predictions are saved as JSONL.

## Domain breakdown (corrected full system)

| Domain | Claims | Macro F1 | False support |
|---|---:|---:|---:|
| finance | 30 | 60.9% | 0.0% |
| healthcare | 15 | 100.0% | 0.0% |
| history | 15 | 100.0% | 0.0% |
| operations | 15 | 100.0% | 0.0% |
| policy | 30 | 100.0% | 0.0% |
| product | 15 | 100.0% | 0.0% |
| science | 30 | 82.2% | 0.0% |

## Representative remaining errors

- `confirm-07-I` (science, nonexclusive_station): INSUFFICIENT → CONTRADICTED (`CONTRADICTORY_EVIDENCE`).
- `confirm-09-S` (finance, conflicting_sources): SUPPORTED → INSUFFICIENT (`WEAK_OR_MISSING_EVIDENCE`).
- `confirm-09-C` (finance, conflicting_sources): CONTRADICTED → INSUFFICIENT (`WEAK_OR_MISSING_EVIDENCE`).
- `confirm-17-I` (science, nonexclusive_station): INSUFFICIENT → CONTRADICTED (`CONTRADICTORY_EVIDENCE`).
- `confirm-19-S` (finance, conflicting_sources): SUPPORTED → INSUFFICIENT (`WEAK_OR_MISSING_EVIDENCE`).
- `confirm-19-C` (finance, conflicting_sources): CONTRADICTED → INSUFFICIENT (`WEAK_OR_MISSING_EVIDENCE`).
- `confirm-20-I` (finance, numeric): INSUFFICIENT → CONTRADICTED (`CONTRADICTORY_EVIDENCE`).
- `confirm-27-I` (science, nonexclusive_station): INSUFFICIENT → CONTRADICTED (`CONTRADICTORY_EVIDENCE`).
- `confirm-29-S` (finance, conflicting_sources): SUPPORTED → INSUFFICIENT (`WEAK_OR_MISSING_EVIDENCE`).
- `confirm-29-C` (finance, conflicting_sources): CONTRADICTED → INSUFFICIENT (`WEAK_OR_MISSING_EVIDENCE`).

The station errors show that a reading at Station A does not exclude a separate reading at Station B, yet NLI sometimes returns contradiction. The cash-reserve family errors mainly affect supported or contradicted paraphrases even when the conflicting revision is absent from those variants. These are separate from the corrected numeric-order bug. All 17 errors are listed in `results/confirmation/summary.json` and traceable in `full_predictions.jsonl`.

## Limitations and reproduction

This is synthetic, author-created evidence with limited linguistic and domain variation. It is stronger than the first templated set but cannot establish performance on real LLM outputs. The first-pass score is the only score from this set before debugging. Further claims require new independently annotated data and adjudication of ambiguous cases.

The first-pass 78.5% code revision is unavailable and cannot be reproduced from the current fixed implementation. The archived `initial_summary.json` and `initial_full_predictions.jsonl` preserve its results. Running `uv run python scripts/run_confirmation.py --full-only --hardening` evaluates the current implementation on the same dataset and writes separately to `results/hardening/`; it remains exploratory. Copy saved artifacts before any other benchmark command that could overwrite them.
