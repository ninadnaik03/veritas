# VERITAS demonstration (about 5 minutes)

This is a recording-ready script. No video has been recorded.

## Exact opening input

Open `http://127.0.0.1:8000`, then **Playground**. Replace the response with:

`Acme reported revenue of 12 million euros in 2025, grew by 18%, and opened an office in Japan.`

Use one source, ID `annual`, title `2025 annual report`, text:

`Acme reported revenue of 12 million euros in 2025. Acme grew by 8% in 2025.`

Click **Verify**. The intended three claims illustrate support, a changed growth number, and missing office evidence. Read the *actual* verdicts and source spans on screen; avoid asserting a result if the local run differs. Expand the decision trace and graph. Point out that source offsets preserve the original text.

## Speaking sequence

1. **Problem and scope (40 seconds).** “The evaluator asked for claim extraction and three-way verification against supplied documents. VERITAS checks consistency with those documents, not real-world truth. It runs locally on CPU without a paid LLM judge.”
2. **Pipeline and multi-claim example (80 seconds).** Show the input above, three extracted claims, BM25 and MiniLM retrieval ranks, DeBERTa NLI scores, factual rules, and the cited passage for each verdict. The source says growth of 8%, while the claim says 18%; Japan is absent. Explain that unsupported evidence calls for abstention.
3. **Evidence sensitivity (50 seconds).** In Playground, change the source growth value from `8%` to `18%` and rerun. Then open **Reliability Lab** and run a numeric or evidence-removal transformation. Compare actual before/after verdicts; the lab calls the same backend rather than showing canned output.
4. **Conflict and citation (45 seconds).** Restore the source and add a second document saying `Acme grew by 18% in 2025.` Run again and inspect the conflict indication. Explain that contradictory sources trigger insufficient evidence when both clear the thresholds. For citation integrity, cite an unrelated or unknown source and show the warning.
5. **Benchmark and genuine error (70 seconds).** Open **Benchmark**. The original 120-test result is 95.0% macro F1, but it was revised after test inspection. The second set has 150 additional claims: preserved first pass 78.5%, corrected run 88.8%, and latest same-set hardening run 93.5%. All are synthetic; the latter runs are exploratory. Filter latest samples to **Incorrect** and show a cash-reserve paraphrase that remains insufficient despite an author-labeled supported or contradicted answer. The 17 archived errors are documented in `reports/Confirmation_Failure_Audit.md`.
6. **Extraction weakness and reproducibility (55 seconds).** The expanded 20-response extraction suite scores only 60.0% strict claim F1 (18 misses, 14 spurious). A separate six-response full-pipeline check matches 12/13 gold claims and verdicts. Open **Reproducibility** and show pinned models, saved predictions, dataset hashes, tests, and commands. Close by saying a new independently annotated benchmark is needed before any field-performance claim.

## Demo navigation

Overview → Playground (exact input above) → Reliability Lab → Benchmark (Latest rerun, Incorrect) → Failures → Reproducibility. The local startup command is `uv run uvicorn veritas.api:app --host 127.0.0.1 --port 8000` after `uv sync --extra dev --frozen` and `uv run python scripts/download_models.py`.
