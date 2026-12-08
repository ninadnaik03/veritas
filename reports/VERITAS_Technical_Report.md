# VERITAS: Deterministic Evidence-Grounded Verification of LLM Outputs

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

| System | Accuracy | Macro F1 | False support |
|---|---:|---:|---:|
| lexical_similarity | 33.3% | 16.7% | 100.0% |
| semantic_nli | 88.3% | 88.4% | 0.0% |
| hybrid_nli | 88.3% | 88.4% | 0.0% |
| full | 95.0% | 95.0% | 0.0% |


False-support rate is the share of gold non-supported claims predicted supported (denominator 80). Full-system confusion matrix, with rows and columns `['SUPPORTED', 'CONTRADICTED', 'INSUFFICIENT']`: `[[38, 1, 1], [0, 36, 4], [0, 0, 40]]`. Full-system retrieval Recall@K 100.0%; mean/median/P95 warm request latency 278.2/272.2/320.7 ms. Cold model initialization took 17.03 s; the warm full rerun took 33.47 s. The original four-system experiment took 155.87 s on Windows-11-10.0.26300-SP0. These are single-run descriptive measurements, not confidence intervals. NLI scores are uncalibrated; Brier/ECE would imply a misleading probabilistic interpretation, so they are omitted.

Family-bootstrap 95% descriptive intervals (500 seeded resamples): macro F1 [0.9166492358734932, 0.9834311001337861], false-support [0.0, 0.0]. Retrieval MRR on answerable samples 1.0. A risk-coverage table is saved in `results/analysis.json`; its thresholds use uncalibrated NLI scores, so it is descriptive rather than a correctness probability curve.

## Failure inspection

- `f05-S` (paraphrase): gold SUPPORTED, predicted CONTRADICTED; claim: Project 06 recorded archive count of 35 records in 2025
- `f16-C` (year): gold CONTRADICTED, predicted INSUFFICIENT; claim: Project 17 first reported clinic capacity of 68 beds in 2025
- `f31-C` (year): gold CONTRADICTED, predicted INSUFFICIENT; claim: Project 32 first reported grant budget of 113 million euros in 2022
- `f36-C` (year): gold CONTRADICTED, predicted INSUFFICIENT; claim: Project 37 first reported sample size of 128 participants in 2021
- `f40-S` (paraphrase): gold SUPPORTED, predicted INSUFFICIENT; claim: Project 41 recorded archive count of 140 records in 2024
- `f41-C` (year): gold CONTRADICTED, predicted INSUFFICIENT; claim: Project 42 first reported daily throughput of 143 units in 2026

All current failure categories: `{'paraphrase': 2, 'year': 4}`. Paraphrase mistakes arise when "recorded" replaces "reported". First-report year mistakes reflect NLI scores below the contradiction threshold. The initial run also had eight nonexclusive-location mistakes because NLI read an office in Germany as disproving a separate office in Japan; the narrow guard addresses those. These are model and aggregation failures, not retrieval misses in this dataset.

Raw predictions include each decision trace and passage score. The browser failure view presents all mismatches, including source text. Numerical mismatches with lexical overlap can be overridden; this is intentionally limited to avoid interpreting unrelated values as contradiction.

## Extraction and evidence sensitivity

The separate compound suite contains 20 responses and 42 gold claims. Exact normalized string matching yielded precision 63.2%, recall 57.1%, and F1 60.0%; 18 misses and 14 spurious predictions are retained in the extraction review. In 6 real-inference compound requests, 12/13 gold claims had a correctly matched claim and verdict. These examples were author-created, so the result is a functionality check, not a generalization estimate. The evidence-transformation suite passed 11/11 declared expectations; see `results/metamorphic.json` for individual failures. Independent-process repeatability: True across two processes.

## Reproducibility and trade-offs

Random seed 17, CPU evaluation mode, no gradient computation, stable sorting, canonical serialization, pinned Python dependencies, and model revision metadata constrain run-to-run variation. Result hashes exclude measured latency. Reproducibility means same semantic outputs in a fixed environment; bitwise equivalence across hardware and library versions is not asserted. The static browser UI avoids a separate build process. API inference is serialized to limit RAM consumption on roughly 8 GB machines.

## Limitations and next work

The extractor misses nested, elliptical, or implicit claims and can lose qualifier scope. Retrieval can fail before NLI sees decisive evidence. NLI is trained on broad entailment corpora and may misread domain-specific facts. Temporal and entity alignment are shallow; no multi-hop reasoning is claimed. Source documents may be inaccurate or malicious, and the system only checks relative consistency. The synthetic benchmark may overstate performance and lacks hard paraphrases, complex negation, unit conversion, conflicting dates, and human labels. Next work: independently annotated evaluation, improved extraction, explicit citation and temporal tests, uncertainty calibration on separate data, and retrieval error decomposition.

## Additional synthetic confirmation set

An additional **150 claims** in 50 new families were evaluated across seven domains, bringing the repository to **300 synthetic claims total**. Its untouched first pass gave full-system macro F1 **78.5%**, exposing an order-sensitive numeric rule bug. After a regression-tested fix, the same cases gave **88.8% macro F1**, **88.7% accuracy**, and **0.0% false support** over 100 non-supported claims. Hybrid NLI scored **87.3% macro F1**. The corrected rerun is exploratory because it follows inspection of these cases. There are **17** archived corrected-run errors; see `reports/Confirmation_Study.md` and both first-pass and corrected artifacts in `results/confirmation/`. No independent human annotation was performed.

## Latest implementation check (same confirmation data)

After conservative station and financial-metric guards, a separately saved full-system rerun on the **same 150 confirmation cases** reached **93.5% macro F1**, **93.3% accuracy**, and **0.0% observed false support** over 100 non-supported cases; 10 errors remain, all involving weak cash-reserve paraphrase evidence. This is post-inspection and **not independent validation**. Historical 78.5% and 88.8% artifacts are preserved. Baseline rows in this newer summary were reused from the corrected run, not re-executed. See `results/hardening/` and the 17-error archive audit.

## References and reproduction

- [Sentence Transformers MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
- [NLI DeBERTa xsmall model card](https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall)
- Robertson and Zaragoza, *The Probabilistic Relevance Framework: BM25 and Beyond* (2009).

`uv sync --extra dev --frozen`; `uv run python scripts/download_models.py`; `uv run python scripts/evaluate_extraction.py`; `uv run python scripts/evaluate_end_to_end.py`; `uv run python scripts/final_audit.py`; `uv run pytest -q`; `uv run uvicorn veritas.api:app --host 127.0.0.1 --port 8000`. Full evaluation: `uv run python -m veritas.benchmark`; second set: `uv run python scripts/run_confirmation.py`; latest exploratory run: `uv run python scripts/run_confirmation.py --full-only --hardening`. Fresh benchmark runs overwrite current artifacts; copy them first.
