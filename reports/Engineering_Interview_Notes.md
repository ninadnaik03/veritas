# Engineering interview notes

## 1. Why NLI instead of an LLM judge?

Local DeBERTa inference is reproducible and avoids a paid service; it still has domain-shift errors.

## 2. What is deterministic?

Preprocessing, IDs, BM25, ranking ties, seed, eval mode, and canonical result hashes are controlled within a fixed environment.

## 3. Why hybrid retrieval?

BM25 retains exact factual terms while MiniLM recovers lexical variation; reciprocal rank fusion is inspectable.

## 4. Why these models?

MiniLM is compact; DeBERTa xsmall is a lightweight pretrained three-label NLI cross encoder. Both run locally on CPU.

## 5. What does supported mean?

A supplied passage cleared the support threshold with no credible contradiction.

## 6. Contradiction versus insufficiency?

Contradiction needs positive incompatible evidence; absence and weak evidence are insufficient.

## 7. How are numbers handled?

A rule checks values only after metric/predicate and period compatibility. A revenue-versus-dividend mismatch now abstains; swapped revenue and profit amounts with the same number multiset are flagged. This is a conservative heuristic, not full semantic alignment.

## 8. How are conflicts handled?

Strong support and contradiction yield insufficient with CONFLICTING_EVIDENCE.

## 9. How is extraction evaluated?

The original benchmark scores gold single claims. A separate 20-response, 42-claim suite gives 60.0% strict exact-match claim F1 (18 missed, 14 spurious), with every discrepancy in `reports/Extraction_Review.md`. Six compound responses run through real inference give 12/13 matched claims and correct verdicts. All labels are author-created.

## 10. Define false-support rate.

Wrongly supported among gold non-supported. The original denominator is 80 and the additional set's is 100. The latest exploratory run observed 0/100; this is not a zero-risk guarantee.

## 11. How were thresholds set?

The current defaults are conservative fixed values, not a calibrated optimization.

## 12. Was there data leakage?

Families are split together. However test observations during development make results exploratory.

## 13. What if retrieval fails?

The aggregator typically abstains; a retrieval miss can also admit a wrong verdict if another passage dominates.

## 14. What if a source is false?

VERITAS checks agreement with supplied text and cannot certify its truth.

## 15. What if a citation is wrong?

Unknown source IDs or unsupported cited sources produce citation warnings and insufficiency.

## 16. Can this do multi-hop reasoning?

No. Passage-level aggregation is not a general multi-hop proof procedure.

## 17. Are NLI scores probabilities?

They are softmax model scores, not calibrated probabilities of factual correctness.

## 18. What is the evidence graph?

A provenance and decision trace linking responses, claims, passages, and sources.

## 19. How large are inputs?

Pydantic bounds response, source lengths, source count, and batch size.

## 20. How is concurrency bounded?

One API inference request at a time via a semaphore, reducing CPU and RAM contention.

## 21. How does it run offline?

Download model files once, then set VERITAS_OFFLINE=1.

## 22. What was measured?

The original saved run scored 95.0% macro F1 on 120 synthetic test claims. On a separate synthetic set of 150, the first pass was 78.5%, corrected run 88.8%, and later same-set hardening run 93.5%. Post-inspection runs are exploratory, not unbiased held-out estimates.

## 23. Where does it fail?

Complex clause extraction, temporal alignment, paraphrases, source conflict, and domain shift are likely failure modes.

## 24. How would you scale it?

Move to a bounded worker pool, persisted content-hash embeddings, batching, and per-tenant limits.

## 25. What next?

Independently annotated benchmark, better extraction, retrieval diagnostics, and calibration on separate data.
