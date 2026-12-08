"""Generate measured reports from results/summary.json and raw failures."""
import json
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
summary = json.loads((root / "results" / "summary.json").read_text(encoding="utf-8"))
predictions = [json.loads(x) for x in (root / "results" / "full_predictions.jsonl").read_text(encoding="utf-8").splitlines()]
failures = [p for p in predictions if p["gold"] != p["prediction"]]
confirmation_path = root / "results" / "confirmation" / "summary.json"
confirmation = json.loads(confirmation_path.read_text(encoding="utf-8")) if confirmation_path.exists() else None
confirmation_initial_path = root / "results" / "confirmation" / "initial_summary.json"
confirmation_initial = json.loads(confirmation_initial_path.read_text(encoding="utf-8")) if confirmation_initial_path.exists() else None
hardening_path = root / "results" / "hardening" / "summary.json"
hardening = json.loads(hardening_path.read_text(encoding="utf-8")) if hardening_path.exists() else None
e2e_path = root / "results" / "end_to_end.json"
e2e = json.loads(e2e_path.read_text(encoding="utf-8")) if e2e_path.exists() else None
failure_categories = dict(Counter(p.get("perturbation", "unknown") for p in failures))
extraction = json.loads((root / "results" / "extraction.json").read_text(encoding="utf-8")) if (root / "results" / "extraction.json").exists() else None
metamorphic = json.loads((root / "results" / "metamorphic.json").read_text(encoding="utf-8")) if (root / "results" / "metamorphic.json").exists() else None
repeatability = json.loads((root / "results" / "repeatability.json").read_text(encoding="utf-8")) if (root / "results" / "repeatability.json").exists() else None
analysis = json.loads((root / "results" / "analysis.json").read_text(encoding="utf-8")) if (root / "results" / "analysis.json").exists() else None
reports = root / "reports"
reports.mkdir(exist_ok=True)
def fmt(x):
    return f"{100*x:.1f}%"
full = summary["experiments"]["full"]
table = "| System | Accuracy | Macro F1 | False support |\n|---|---:|---:|---:|\n" + "".join(
    f"| {name} | {fmt(m['accuracy'])} | {fmt(m['macro_f1'])} | {fmt(m['false_support_rate'])} |\n"
    for name, m in summary["experiments"].items())
failure_lines = "\n".join(f"- `{p['sample_id']}` ({p.get('perturbation','unknown')}): gold {p['gold']}, predicted {p['prediction']}; "
                          f"claim: {p['result']['claims'][0]['claim']['text']}" for p in failures[:6]) or "- No held-out misclassifications in this templated set."
commands = "`uv sync --extra dev --frozen`; `uv run python scripts/download_models.py`; `uv run python scripts/evaluate_extraction.py`; `uv run python scripts/evaluate_end_to_end.py`; `uv run python scripts/final_audit.py`; `uv run pytest -q`; `uv run uvicorn veritas.api:app --host 127.0.0.1 --port 8000`. Full evaluation: `uv run python -m veritas.benchmark`; second set: `uv run python scripts/run_confirmation.py`; latest exploratory run: `uv run python scripts/run_confirmation.py --full-only --hardening`. Fresh benchmark runs overwrite current artifacts; copy them first."
if confirmation:
    cf = confirmation["experiments"]["full"]
    cb = confirmation["experiments"]["hybrid_nli"]
    initial_f1 = confirmation_initial["experiments"]["full"]["macro_f1"] if confirmation_initial else None
    confirmation_note = f"""## Additional synthetic confirmation set

An additional **{confirmation['count']} claims** in {confirmation['family_count']} new families were evaluated across seven domains, bringing the repository to **300 synthetic claims total**. Its untouched first pass gave full-system macro F1 **{fmt(initial_f1) if initial_f1 is not None else 'unavailable'}**, exposing an order-sensitive numeric rule bug. After a regression-tested fix, the same cases gave **{fmt(cf['macro_f1'])} macro F1**, **{fmt(cf['accuracy'])} accuracy**, and **{fmt(cf['false_support_rate'])} false support** over {cf['false_support_denominator']} non-supported claims. Hybrid NLI scored **{fmt(cb['macro_f1'])} macro F1**. The corrected rerun is exploratory because it follows inspection of these cases. There are **{len(confirmation['failures'])}** archived corrected-run errors; see `reports/Confirmation_Study.md` and both first-pass and corrected artifacts in `results/confirmation/`. No independent human annotation was performed.

"""
else:
    confirmation_note = ""
if hardening:
    hf = hardening["experiments"]["full"]
    hardening_note = f"""## Latest implementation check (same confirmation data)

After conservative station and financial-metric guards, a separately saved full-system rerun on the **same 150 confirmation cases** reached **{fmt(hf['macro_f1'])} macro F1**, **{fmt(hf['accuracy'])} accuracy**, and **{fmt(hf['false_support_rate'])} observed false support** over {hf['false_support_denominator']} non-supported cases; {len(hardening['failures'])} errors remain, all involving weak cash-reserve paraphrase evidence. This is post-inspection and **not independent validation**. Historical 78.5% and 88.8% artifacts are preserved. Baseline rows in this newer summary were reused from the corrected run, not re-executed. See `results/hardening/` and the 17-error archive audit.

"""
else:
    hardening_note = ""

summary_text = f"""# VERITAS — evaluator summary

**Author:** Ninad Naik  
**Scope:** local, CPU-first evidence-grounded verification prototype.

## What was built

The engine accepts an LLM response and supplied documents, extracts clause-level claims, preserves original offsets, retrieves passages with BM25 and MiniLM, runs a pretrained DeBERTa NLI model, applies conservative numerical checks, and returns supported, contradicted, or insufficient with an inspectable trace and graph. A FastAPI service and browser playground run the same engine.

## Measured result

Held-out synthetic set: **{summary['test_count']} claims** from 40 grouped scenario families. It is generated by code, not independently human annotated. Macro F1 **{fmt(full['macro_f1'])}**; accuracy **{fmt(full['accuracy'])}**; false-support rate **{fmt(full['false_support_rate'])}** over **{full['false_support_denominator']}** non-supported claims. Retrieval Recall@K **{fmt(full['retrieval_recall_at_k'])}**. Mean warm request latency **{full['latency_ms']['mean']:.1f} ms**; separate cold model initialization **{summary.get('model_init_s','unmeasured')} s**. The set is simple and templated; these figures should not be read as field performance.

{table}

## Most important failures

{failure_lines}

Failure categories across all {len(failures)} current mismatches: `{failure_categories}`. The initial v2 run also misclassified eight nonexclusive office locations; the current full-system location guard abstains on those cases.

The nonexclusive-office guard was added after inspecting failures on this test set. Treat the full-system score as exploratory; it is not a fresh unbiased confirmation result.

Additional checks: extraction suite {extraction['cases'] if extraction else 'unrun'} responses, {extraction['predicted_claims'] if extraction else 'unrun'} predicted / {extraction['gold_claims'] if extraction else 'unrun'} gold claims, exact-match precision {fmt(extraction['precision']) if extraction else 'unrun'}, recall {fmt(extraction['recall']) if extraction else 'unrun'}, F1 {fmt(extraction['f1']) if extraction else 'unrun'}; {extraction['missed_claims'] if extraction else 'unrun'} missed and {extraction['spurious_claims'] if extraction else 'unrun'} spurious. A separate {e2e['cases'] if e2e else 'unrun'}-response real-inference check matched {e2e['correct_verdicts_over_all_gold_claims'] if e2e else 'unrun'}/{e2e['gold_claims'] if e2e else 'unrun'} gold claims and verdicts. Metamorphic {metamorphic['passed'] if metamorphic else 'unrun'}/{metamorphic['count'] if metamorphic else 'unrun'} passed; independent-process hash match {repeatability['identical'] if repeatability else 'unrun'}. The extraction data is author-created; see `reports/Extraction_Review.md` for every discrepancy.

## Decisions and limits

Local pretrained models avoid paid APIs. Hybrid retrieval exposes both lexical and semantic rank. NLI scores are not factual probabilities. Numeric overrides require predicate alignment. Conflicting support and contradiction trigger abstention. The current extractor is rule based and fragile on complex clauses; sources may be false; retrieval and NLI may fail under domain shift. No database, auth, model training, or public deployment was added.

## Reproduce

{commands}

Open `http://127.0.0.1:8000` after startup. See `results/summary.json` and raw prediction JSONL files. No public demo URL was verified.
"""
summary_text = summary_text.replace("## Reproduce", confirmation_note + hardening_note + "## Reproduce")
(reports / "Evaluator_Summary.md").write_text(summary_text, encoding="utf-8")

technical = f"""# VERITAS: Deterministic Evidence-Grounded Verification of LLM Outputs

Ninad Naik · applied engineering report · synthetic benchmark v2

## Abstract and problem

VERITAS asks whether a reproducible, local evidence pipeline can avoid accepting unsupported claims while retaining useful verification coverage. It classifies claims relative to supplied documents, not universal truth. The prototype consists of deterministic preprocessing, hybrid retrieval, real pretrained NLI, conservative rules, and conflict-aware abstention.

## Architecture

`response → clause extraction → BM25/MiniLM retrieval → DeBERTa NLI → numeric consistency → aggregation → decision trace`. The API uses Pydantic validation and serializes inference to bound memory. Document sentence offsets refer to exact original characters. SHA-256-derived IDs and canonical JSON hashes support comparisons. Latency is excluded from result hashes.

## Extraction, evidence, and decision policy

The extractor splits sentences and simple coordinated clauses, retaining original spans and warning when it infers a subject. It is not a general semantic parser. Evidence is sentence segmented with source ID, document hash, title, date, and exact offsets. Retrieval combines BM25 and `all-MiniLM-L6-v2` rankings by reciprocal rank fusion, tie-broken by stable passage IDs. `nli-deberta-v3-xsmall` receives passage as premise and claim as hypothesis. Model label mapping is inspected at load time. Strong entailment or contradiction must clear configurable thresholds. Numeric overrides require overlapping predicate words and compatible periods. Credible supporting and contradicting paths yield `INSUFFICIENT / CONFLICTING_EVIDENCE`. Missing evidence never implies contradiction.

## Dataset and methodology

VERITAS-Bench v2 contains 150 synthetic claims, balanced across three labels, in 50 families and seven nominal domains. Ten families (30 claims) form development data; 40 (120 claims) form held-out test data. Families never straddle splits. Variants cover numeric changes, year changes, negation, simple paraphrase, nonexclusive locations, and conflicting sources. It lacks independent annotation and difficult open-domain cases. All four systems use identical held-out samples; test labels do not enter verifier requests. The results below were read from generated JSON artifacts. Thresholds are defaults and were not tuned on held-out labels; the reported held-out evaluation is nevertheless exploratory because implementation debugging observed an earlier version of this benchmark.

After the initial v2 run exposed eight nonexclusive-location errors, a narrow guard was added and the full system was rerun on the same test set. Baseline predictions were not rerun because they do not use factual rules. This is an intentionally disclosed post-test correction. The final score measures current code on known examples and must not be presented as an unbiased held-out estimate.

## Measured comparison

{table}

False-support rate is the share of gold non-supported claims predicted supported (denominator {full['false_support_denominator']}). Full-system confusion matrix, with rows and columns `{full['labels']}`: `{full['confusion_matrix']}`. Full-system retrieval Recall@K {fmt(full['retrieval_recall_at_k'])}; mean/median/P95 warm request latency {full['latency_ms']['mean']:.1f}/{full['latency_ms']['median']:.1f}/{full['latency_ms']['p95']:.1f} ms. Cold model initialization took {summary.get('model_init_s','unmeasured')} s; the warm full rerun took {summary.get('full_rerun_duration_s','unmeasured')} s. The original four-system experiment took {summary['duration_s']} s on {summary['platform']}. These are single-run descriptive measurements, not confidence intervals. NLI scores are uncalibrated; Brier/ECE would imply a misleading probabilistic interpretation, so they are omitted.

Family-bootstrap 95% descriptive intervals (500 seeded resamples): macro F1 {analysis['bootstrap']['macro_f1_95pct'] if analysis else 'unrun'}, false-support {analysis['bootstrap']['false_support_95pct'] if analysis else 'unrun'}. Retrieval MRR on answerable samples {analysis['retrieval_mrr'] if analysis else 'unrun'}. A risk-coverage table is saved in `results/analysis.json`; its thresholds use uncalibrated NLI scores, so it is descriptive rather than a correctness probability curve.

## Failure inspection

{failure_lines}

All current failure categories: `{failure_categories}`. Paraphrase mistakes arise when "recorded" replaces "reported". First-report year mistakes reflect NLI scores below the contradiction threshold. The initial run also had eight nonexclusive-location mistakes because NLI read an office in Germany as disproving a separate office in Japan; the narrow guard addresses those. These are model and aggregation failures, not retrieval misses in this dataset.

Raw predictions include each decision trace and passage score. The browser failure view presents all mismatches, including source text. Numerical mismatches with lexical overlap can be overridden; this is intentionally limited to avoid interpreting unrelated values as contradiction.

## Extraction and evidence sensitivity

The separate compound suite contains {extraction['cases'] if extraction else 'unrun'} responses and {extraction['gold_claims'] if extraction else 'unrun'} gold claims. Exact normalized string matching yielded precision {fmt(extraction['precision']) if extraction else 'unrun'}, recall {fmt(extraction['recall']) if extraction else 'unrun'}, and F1 {fmt(extraction['f1']) if extraction else 'unrun'}; {extraction['missed_claims'] if extraction else 'unrun'} misses and {extraction['spurious_claims'] if extraction else 'unrun'} spurious predictions are retained in the extraction review. In {e2e['cases'] if e2e else 'unrun'} real-inference compound requests, {e2e['correct_verdicts_over_all_gold_claims'] if e2e else 'unrun'}/{e2e['gold_claims'] if e2e else 'unrun'} gold claims had a correctly matched claim and verdict. These examples were author-created, so the result is a functionality check, not a generalization estimate. The evidence-transformation suite passed {metamorphic['passed'] if metamorphic else 'unrun'}/{metamorphic['count'] if metamorphic else 'unrun'} declared expectations; see `results/metamorphic.json` for individual failures. Independent-process repeatability: {repeatability['identical'] if repeatability else 'unrun'} across two processes.

## Reproducibility and trade-offs

Random seed 17, CPU evaluation mode, no gradient computation, stable sorting, canonical serialization, pinned Python dependencies, and model revision metadata constrain run-to-run variation. Result hashes exclude measured latency. Reproducibility means same semantic outputs in a fixed environment; bitwise equivalence across hardware and library versions is not asserted. The static browser UI avoids a separate build process. API inference is serialized to limit RAM consumption on roughly 8 GB machines.

## Limitations and next work

The extractor misses nested, elliptical, or implicit claims and can lose qualifier scope. Retrieval can fail before NLI sees decisive evidence. NLI is trained on broad entailment corpora and may misread domain-specific facts. Temporal and entity alignment are shallow; no multi-hop reasoning is claimed. Source documents may be inaccurate or malicious, and the system only checks relative consistency. The synthetic benchmark may overstate performance and lacks hard paraphrases, complex negation, unit conversion, conflicting dates, and human labels. Next work: independently annotated evaluation, improved extraction, explicit citation and temporal tests, uncertainty calibration on separate data, and retrieval error decomposition.

## References and reproduction

- [Sentence Transformers MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- [NLI DeBERTa xsmall model card](https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall)
- Robertson and Zaragoza, *The Probabilistic Relevance Framework: BM25 and Beyond* (2009).

{commands}
"""
technical = technical.replace("## References and reproduction", confirmation_note + hardening_note + "## References and reproduction")
(reports / "VERITAS_Technical_Report.md").write_text(technical, encoding="utf-8")

if confirmation:
    domain_rows = "\n".join(f"| {domain} | {m['count']} | {fmt(m['macro_f1'])} | {fmt(m['false_support_rate'])} |" for domain,m in confirmation["per_domain_full"].items())
    fail_rows = "\n".join(f"- `{r['sample_id']}` ({r['domain']}, {r['perturbation']}): {r['gold']} → {r['prediction']} (`{r['reason_code']}`)." for r in confirmation["failures"][:10])
    study = f"""# VERITAS confirmation study

## Design and provenance

This second synthetic set was written after the original v2 evaluation and its location fix. It has {confirmation['count']} claims in {confirmation['family_count']} new families, balanced 50/50/50 across supported, contradicted, and insufficient. Each request includes fictional multi-sentence records and an unrelated distractor; some include conflicting revisions or citations. Gold labels, rationales, and perturbation fields are excluded from inference requests. The dataset hash is `{confirmation['dataset_sha256']}`. No human annotator or external data source was used.

The first full-system run was preserved before a code change. It gave macro F1 **{fmt(initial_f1)}**. Inspection showed that the numeric guard compared ordered lists of numbers, so a true claim and source with the same numbers in different order could be labeled contradicted. A failing regression test was added, then the guard was changed to compare value multisets. The corrected full system was rerun on the same set. Its score is **exploratory**, not an untouched confirmation estimate.

## Measured comparison

| System | Accuracy | Macro F1 | False support |
|---|---:|---:|---:|
{''.join(f"| {name} | {fmt(m['accuracy'])} | {fmt(m['macro_f1'])} | {fmt(m['false_support_rate'])} |" + chr(10) for name,m in confirmation['experiments'].items())}
False-support denominator: {cf['false_support_denominator']} gold non-supported claims. Full-system confusion matrix (rows/columns supported, contradicted, insufficient): `{cf['confusion_matrix']}`. Mean warm inference latency: {cf['latency_ms']['mean']:.1f} ms; model initialization: {confirmation['model_initialization_s']} s. Retrieval Recall@K: {fmt(cf['retrieval_recall_at_k'])}. Baseline and full predictions are saved as JSONL.

## Domain breakdown (corrected full system)

| Domain | Claims | Macro F1 | False support |
|---|---:|---:|---:|
{domain_rows}

## Representative remaining errors

{fail_rows}

The station errors show that a reading at Station A does not exclude a separate reading at Station B, yet NLI sometimes returns contradiction. The cash-reserve family errors mainly affect supported or contradicted paraphrases even when the conflicting revision is absent from those variants. These are separate from the corrected numeric-order bug. All {len(confirmation['failures'])} errors are listed in `results/confirmation/summary.json` and traceable in `full_predictions.jsonl`.

## Limitations and reproduction

This is synthetic, author-created evidence with limited linguistic and domain variation. It is stronger than the first templated set but cannot establish performance on real LLM outputs. The first-pass score is the only score from this set before debugging. Further claims require new independently annotated data and adjudication of ambiguous cases.

The first-pass 78.5% code revision is unavailable and cannot be reproduced from the current fixed implementation. The archived `initial_summary.json` and `initial_full_predictions.jsonl` preserve its results. Running `uv run python scripts/run_confirmation.py --full-only --hardening` evaluates the current implementation on the same dataset and writes separately to `results/hardening/`; it remains exploratory. Copy saved artifacts before any other benchmark command that could overwrite them.
"""
    (reports / "Confirmation_Study.md").write_text(study, encoding="utf-8")

walkthrough = f"""# Technical walkthrough (5–7 minutes)

1. **Problem (45s):** A fluent answer can include unsupported claims. VERITAS tests claims against supplied sources and can abstain. It does not certify the sources themselves.
2. **Architecture (60s):** Open the playground. Show extraction spans, hybrid ranks, NLI score triplets, numeric rule, and provenance graph. Mention CPU-only local inference.
3. **Numerical case (60s):** Load Revenue mismatch. The source says 8 million; the claim says 18 million in the same year. Show the contradiction trace. Change the source to 18 million and rerun.
4. **Missing and conflicting evidence (60s):** Load Missing office evidence for insufficient. Add a genuinely contradictory report to a supported claim and inspect conflict abstention. Explain why absence is not contradiction.
5. **Benchmark (90s):** Show {summary['test_count']} held-out synthetic claims and the baseline table. Full macro F1 {fmt(full['macro_f1'])}; false-support {fmt(full['false_support_rate'])}. State the template limitations clearly.
6. **Failures and reliability (60s):** Open failure explorer and reliability lab. Discuss any mismatch and the evidence transformation. Do not imply unmeasured reliability results.
7. **Wrap (30s):** Review repeatability hashes, local setup, limits, and next independently annotated evaluation.

No video was recorded. This is a demonstration script.
"""
if not (reports / "Technical_Walkthrough.md").exists():
    (reports / "Technical_Walkthrough.md").write_text(walkthrough, encoding="utf-8")

topics = [
("Why NLI instead of an LLM judge?", "Local DeBERTa inference is reproducible and avoids a paid service; it still has domain-shift errors."),
("What is deterministic?", "Preprocessing, IDs, BM25, ranking ties, seed, eval mode, and canonical result hashes are controlled within a fixed environment."),
("Why hybrid retrieval?", "BM25 retains exact factual terms while MiniLM recovers lexical variation; reciprocal rank fusion is inspectable."),
("Why these models?", "MiniLM is compact; DeBERTa xsmall is a lightweight pretrained three-label NLI cross encoder. Both run locally on CPU."),
("What does supported mean?", "A supplied passage cleared the support threshold with no credible contradiction."),
("Contradiction versus insufficiency?", "Contradiction needs positive incompatible evidence; absence and weak evidence are insufficient."),
("How are numbers handled?", "A rule checks values only after predicate overlap and period compatibility."),
("How are conflicts handled?", "Strong support and contradiction yield insufficient with CONFLICTING_EVIDENCE."),
("How is extraction evaluated?", "The current benchmark scores gold single claims; a separate rigorous extraction suite remains needed."),
("Define false-support rate.", f"Wrongly supported among gold non-supported, denominator {full['false_support_denominator']}; observed {fmt(full['false_support_rate'])}."),
("How were thresholds set?", "The current defaults are conservative fixed values, not a calibrated optimization."),
("Was there data leakage?", "Families are split together. However test observations during development make results exploratory."),
("What if retrieval fails?", "The aggregator typically abstains; a retrieval miss can also admit a wrong verdict if another passage dominates."),
("What if a source is false?", "VERITAS checks agreement with supplied text and cannot certify its truth."),
("What if a citation is wrong?", "Unknown source IDs or unsupported cited sources produce citation warnings and insufficiency."),
("Can this do multi-hop reasoning?", "No. Passage-level aggregation is not a general multi-hop proof procedure."),
("Are NLI scores probabilities?", "They are softmax model scores, not calibrated probabilities of factual correctness."),
("What is the evidence graph?", "A provenance and decision trace linking responses, claims, passages, and sources."),
("How large are inputs?", "Pydantic bounds response, source lengths, source count, and batch size."),
("How is concurrency bounded?", "One API inference request at a time via a semaphore, reducing CPU and RAM contention."),
("How does it run offline?", "Download model files once, then set VERITAS_OFFLINE=1."),
("What was measured?", f"On {summary['test_count']} held-out synthetic claims, full macro F1 was {fmt(full['macro_f1'])}."),
("Where does it fail?", "Complex clause extraction, temporal alignment, paraphrases, source conflict, and domain shift are likely failure modes."),
("How would you scale it?", "Move to a bounded worker pool, persisted content-hash embeddings, batching, and per-tenant limits."),
("What next?", "Independently annotated benchmark, better extraction, retrieval diagnostics, and calibration on separate data."),
]
if not (reports / "Engineering_Interview_Notes.md").exists():
    (reports / "Engineering_Interview_Notes.md").write_text("# Engineering interview notes\n\n" + "\n\n".join(f"## {i}. {q}\n\n{a}" for i,(q,a) in enumerate(topics,1)) + "\n", encoding="utf-8")
print(f"Wrote four reports; {len(failures)} held-out failures")
