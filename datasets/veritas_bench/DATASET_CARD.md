# VERITAS-Bench v2

Synthetic, programmatically generated claims and source excerpts. This set tests plumbing and selected evidence perturbations, not open-domain generalization. No human annotations were performed. Fifty scenario families each produce one supported, one contradicted, and one insufficient sample. Family IDs stay within the same split: 10 development families (30 claims) and 40 held-out families (120 claims). Variants include paraphrase, numeric substitution, changed year for a uniquely stated *first report*, negation, nonexclusive locations, and conflicting sources. The generator is `veritas.benchmark.generate`.

The identities and source statements are fictional. Do not interpret the healthcare or policy examples as real-world guidance. Expected source IDs identify attribution targets; verifier inputs exclude labels, rationales, and perturbation fields.

Limitations: highly templated language, mostly single-sentence evidence, limited paraphrase and negation variety, narrow contradiction types, and possible overestimation of performance. Further independently annotated, out-of-domain evaluation is needed.

The separate `compound.json` suite now contains 20 author-annotated responses and 42 gold claims. Strict normalized exact-match extraction scores 60.0% F1, with 18 misses and 14 spurious claims. Its generated `reports/Extraction_Review.md` shows each discrepancy; valid offsets do not imply semantic fidelity. Six additional compound responses in `end_to_end.json` test real inference, with 12/13 matched claims and verdicts. These are automated checks against author-created labels, not independent human review. The original 95.0% result predates later code changes and is preserved as a historical artifact.
