# VERITAS

**Deterministic Evidence-Grounded Verification of LLM Outputs**  
Ninad Naik · independent applied AI engineering prototype

[Project page and saved-prediction replay](https://ninadnaik.dev/veritas) · [Live online lab](https://veritas-live-ninadnaik03s-projects.vercel.app/) · [Technical report](https://ninadnaik.dev/veritas/report.pdf) · [Evaluator summary](reports/Evaluator_Summary.md)

![VERITAS benchmark interface](submission/screenshots/03-benchmark.jpg)

VERITAS takes an LLM response and supplied source documents, extracts claims, retrieves evidence, and returns **SUPPORTED**, **CONTRADICTED**, or **INSUFFICIENT** with inspectable source spans. It checks claims against the supplied texts; it does not establish real-world truth.

The repository contains **300 synthetic claims**: 30 development, 120 original test, and 150 additional test claims. On the original 120, a saved full-system run reached **95.0% macro F1** and **0/80 observed false supports**. On the additional set, its preserved first pass reached **78.5% macro F1**, an initial corrected run **88.8%** (17 errors), and a later hardening run **93.5%** (10 errors; **0/100 observed false supports**). The later runs reuse inspected data and are exploratory; zero observed false supports does not mean zero risk. All cases are author-created and lack independent annotation. See the [confirmation study](reports/Confirmation_Study.md) and [17-error audit](reports/Confirmation_Failure_Audit.md).

```mermaid
flowchart LR
  A[Response] --> B[Clause extraction]
  C[Source documents] --> D[Exact-span segmentation]
  B --> E[BM25 + MiniLM retrieval]
  D --> E
  E --> F[DeBERTa NLI + numeric guard]
  F --> G[Conflict-aware verdict]
  G --> H[Trace + provenance graph]
```

## Quick start

Requires Windows, macOS, or Linux with Python 3.11–3.12, about 8 GB RAM, and internet for the initial model download. [uv](https://docs.astral.sh/uv/) is recommended.

```sh
uv sync --extra dev
uv run python scripts/download_models.py
uv run uvicorn veritas.api:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. To run offline after downloads, set `VERITAS_OFFLINE=1`. Models are stored in the Hugging Face user cache, not this repository. `Makefile` exposes `make setup`, `make models`, `make run`, `make test`, `make benchmark`, and `make report` where Make is available.

## API

OpenAPI: <http://127.0.0.1:8000/docs>. Key endpoints: `GET /health`, `GET /api/v1/config`, `POST /api/v1/verify`, `POST /api/v1/verify/batch`, `GET /api/v1/examples`, and benchmark summary, results, and failures under `/api/v1/benchmark/`.

```sh
curl -X POST http://127.0.0.1:8000/api/v1/verify -H "Content-Type: application/json" -d '{"response_id":"demo","response":"Acme reported revenue of 18 million euros in 2025.","sources":[{"id":"annual","text":"Acme reported revenue of 8 million euros in 2025."}]}'
```

`uv run python scripts/client.py` provides a Python example. Output includes claim offsets, source passage offsets, retrieval ranks, NLI scores, factual rules, verdict reason, graph, input hash, result hash, and measured latency.

## Evaluation and tests

```sh
uv run python -m veritas.benchmark
uv run python scripts/run_confirmation.py
uv run python scripts/evaluate_extraction.py
uv run python scripts/evaluate_end_to_end.py
uv run python scripts/final_audit.py
uv run python scripts/reliability.py
uv run python scripts/repeatability.py
uv run python scripts/analyze_results.py
uv run pytest -q -m "not integration"
uv run pytest -q -m integration
uv run python scripts/generate_report.py
uv run --with reportlab python scripts/render_report_pdf.py
uv run python scripts/regression_gate.py
```

The extraction suite has **20 author-annotated compound responses** and 42 gold claims. Strict exact-match claim F1 is **60.0%** (18 missed, 14 spurious); all extracted offsets are valid. The separate six-response real-inference check matches **12/13** gold claims and verdicts. See [extraction review](reports/Extraction_Review.md) and `results/end_to_end.json`. Historical results are retained in `results/confirmation/`; the later run is in `results/hardening/`. Running benchmark scripts again may overwrite saved artifacts, so copy them first. Historical code revisions are unavailable; `results/experiment_provenance.json` records this and a source hash for the later run.

The original benchmark contains 150 synthetic claims in 50 grouped families: 30 development and 120 test claims. A [second synthetic confirmation set](datasets/veritas_bench/CONFIRMATION_CARD.md) adds 150 further claims in 50 new families; its artifacts are saved separately in `results/confirmation/`. See the [original dataset card](datasets/veritas_bench/DATASET_CARD.md). The report generator reads measured artifacts. Eleven evidence transformations passed their declared expectations; two independent processes produced identical result hashes. Both sets are synthetic and author-created, so their scores do not establish open-domain performance.

## Design notes

- Stable IDs hash response or document identity, content, and offsets. Canonical result hashes exclude latency.
- Lexical BM25 and semantic MiniLM rankings use reciprocal rank fusion, with passage ID tie-breaking.
- NLI uses evidence as premise and claim as hypothesis. The model's actual label mapping is checked at load time. NLI scores are not calibrated factual probabilities.
- Numeric overrides require predicate overlap and compatible periods. Unknown facts and conflicting evidence cause abstention.
- Inference is local, CPU-only, and serialized at the API boundary to bound memory use.

## Limits

Rule-based extraction can mishandle clauses, pronouns, negation scope, and complex syntax. Evidence may be incomplete, contradictory, or false. NLI can fail under domain shift or long passages. Retrieval misses can cause abstention or wrong verdicts. The current dataset has template leakage risk and weak coverage of paraphrase, multi-hop, and temporal ambiguity. Identical hashes indicate repeatability within a fixed environment; bitwise equivalence across hardware is not claimed.

The PDF report is generated from the Markdown report. Docker configuration is supplied but has not been verified where Docker is unavailable. The portfolio page replays saved predictions; the separate live lab runs the same FastAPI verification engine on Vercel CPU functions. Cold starts may take longer. The local instructions above remain available for reproducibility.

## Layout

`src/veritas/` core and API · `frontend/` browser UI · `datasets/` synthetic benchmark · `results/` measured artifacts · `reports/` handover · `tests/` unit and integration tests · `scripts/` utilities.

Model references: [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and [nli-deberta-v3-xsmall](https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall), both separately licensed model artifacts. Review their cards and licenses before redistribution. Application code is MIT licensed; model weights are not included.
