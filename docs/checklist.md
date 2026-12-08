# Execution checklist

- [x] Install Python and pinned dependencies
- [x] Acquire and smoke test pretrained models, including offline load
- [x] Implement extraction, indexing, retrieval, NLI, rules, aggregation, API
- [x] Build and validate 150-claim grouped synthetic benchmark
- [x] Run baselines, full evaluation, 11 metamorphic cases and cross-process repeatability
- [x] Build and test browser interface against live backend
- [x] Produce Markdown reports, lock file, and Docker configuration
- [x] Expand extraction review to 20 compound responses; retain all misses and spurious claims
- [x] Run six real-inference compound responses and inspect offsets, evidence spans, and serialization
- [x] Audit all 17 archived confirmation mistakes; add three general regression cases
- [x] Preserve 78.5%, 88.8%, and 95.0% artifacts; save the 93.5% same-set rerun separately
- [x] Recompute metrics from raw predictions; validate duplicates and family splits
- [x] Generate and visually inspect the PDF; capture four live website screenshots
- [x] Run final full tests (20 passed), offline startup, API and browser smoke checks, and package ZIP
- [x] Create clean local Git commits and verify archive integrity

Remaining limitations: independently annotated benchmarks, general open-domain claim extraction, calibrated confidence, public deployment, and verified Docker execution. Historical code revisions are unavailable; no result is an unbiased post-fix held-out estimate.
