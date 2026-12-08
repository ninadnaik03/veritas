# VERITAS design

VERITAS checks claims relative to user supplied evidence. The default path is local and CPU based: deterministic clause extraction and source segmentation, BM25 plus MiniLM embeddings, a pretrained NLI cross encoder, conservative numeric and temporal guards, then conflict aware aggregation. Every decision keeps source spans and scores. A synthetic, grouped benchmark measures both verdicts and evidence retrieval. The API and static browser UI share one FastAPI process.

The alternative of an LLM judge would add nondeterminism and an external dependency. A lexical only verifier is cheap but cannot reliably distinguish contradiction from support. The selected hybrid path exposes both failure modes and can abstain.

The primary limitations are imperfect open domain clause extraction, NLI domain shift, synthetic benchmark coverage, and inability to establish source truthfulness. Model outputs are scores, not calibrated truth probabilities. Reproducibility is scoped to a fixed environment.
