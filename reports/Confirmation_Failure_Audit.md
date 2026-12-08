# Audit of the 17 archived confirmation errors

These are errors in the preserved 88.8% corrected run, before final hardening. Labels agree with the author-created source scenarios on inspection; they have **not** been independently adjudicated. 'Valid' below means internally consistent with that scenario, not externally verified.

The 78.5% first pass and 88.8% corrected metrics remain unchanged. A later hardening run is saved separately.

## confirm-07-I — INSUFFICIENT → CONTRADICTED

- Claim: Station B measured 111 micrograms per cubic metre at noon on 5 April 2019.
- Label validity: valid by scenario construction; no independent review. Expected INSUFFICIENT because the supplied sources The supplied records omit the fact, give only a different nonexclusive context, or conflict..
- Leading evidence: `main-07` / `4df0125825043745` (lexical rank 1, semantic rank 1): At noon on 5 April 2019, the Aster Clinic sensor recorded 111 micrograms per cubic metre at Station A.
- NLI: contradiction=0.96, entailment=0.00, neutral=0.04; rule: `VALUES_COMPATIBLE_OR_UNCERTAIN`; relation: `CONTRADICTS`; final reason: `CONTRADICTORY_EVIDENCE`.
- Root cause: NLI treats a reading at Station A as excluding Station B; the locations are nonexclusive.
- Resolution: General nonexclusive-station guard added; regression tested.

## confirm-09-S — SUPPORTED → INSUFFICIENT

- Claim: At the end of 2021, Aster Works held €129 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected SUPPORTED because the supplied sources The source states the same fact..
- Leading evidence: `main-09` / `69683272d5a340fb` (lexical rank 1, semantic rank 2): The Aster Works filing states that cash reserves were €129 million at the end of 2021.
- NLI: contradiction=0.02, entailment=0.43, neutral=0.55; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `INCONCLUSIVE`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-09-C — CONTRADICTED → INSUFFICIENT

- Claim: At the end of 2021, Aster Works held €141 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected CONTRADICTED because the supplied sources A uniquely scoped fact has an incompatible value, date, or entity..
- Leading evidence: `main-09` / `69683272d5a340fb` (lexical rank 1, semantic rank 2): The Aster Works filing states that cash reserves were €129 million at the end of 2021.
- NLI: contradiction=0.02, entailment=0.43, neutral=0.55; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `INCONCLUSIVE`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-17-I — INSUFFICIENT → CONTRADICTED

- Claim: Station B measured 201 micrograms per cubic metre at noon on 5 April 2022.
- Label validity: valid by scenario construction; no independent review. Expected INSUFFICIENT because the supplied sources The supplied records omit the fact, give only a different nonexclusive context, or conflict..
- Leading evidence: `main-17` / `e8fd3c152a4e00d5` (lexical rank 1, semantic rank 1): At noon on 5 April 2022, the Beacon Clinic sensor recorded 201 micrograms per cubic metre at Station A.
- NLI: contradiction=0.96, entailment=0.00, neutral=0.03; rule: `VALUES_COMPATIBLE_OR_UNCERTAIN`; relation: `CONTRADICTS`; final reason: `CONTRADICTORY_EVIDENCE`.
- Root cause: NLI treats a reading at Station A as excluding Station B; the locations are nonexclusive.
- Resolution: General nonexclusive-station guard added; regression tested.

## confirm-19-S — SUPPORTED → INSUFFICIENT

- Claim: At the end of 2024, Beacon Works held €219 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected SUPPORTED because the supplied sources The source states the same fact..
- Leading evidence: `peer-19` / `69be8e7ed25857a8` (lexical rank 2, semantic rank 1): Another organization reported 250 units in 2024; this record concerns a different entity.
- NLI: contradiction=0.01, entailment=0.02, neutral=0.97; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `INCONCLUSIVE`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-19-C — CONTRADICTED → INSUFFICIENT

- Claim: At the end of 2024, Beacon Works held €231 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected CONTRADICTED because the supplied sources A uniquely scoped fact has an incompatible value, date, or entity..
- Leading evidence: `peer-19` / `69be8e7ed25857a8` (lexical rank 2, semantic rank 1): Another organization reported 250 units in 2024; this record concerns a different entity.
- NLI: contradiction=0.01, entailment=0.02, neutral=0.97; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `INCONCLUSIVE`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-20-I — INSUFFICIENT → CONTRADICTED

- Claim: Cedar Group paid a dividend of €6 million in FY2025.
- Label validity: valid by scenario construction; no independent review. Expected INSUFFICIENT because the supplied sources The supplied records omit the fact, give only a different nonexclusive context, or conflict..
- Leading evidence: `main-20` / `7ba5f7aec8d034f8` (lexical rank 1, semantic rank 1): The audited FY2025 statement for Cedar Group lists net revenue of €228 million.
- NLI: contradiction=0.22, entailment=0.00, neutral=0.78; rule: `NUMERICAL_INCONSISTENCY`; relation: `CONTRADICTS`; final reason: `CONTRADICTORY_EVIDENCE`.
- Root cause: Numeric guard compares dividend with revenue for the same entity and year, despite different financial metrics.
- Resolution: Require compatible metric labels before numeric override; regression tested.

## confirm-27-I — INSUFFICIENT → CONTRADICTED

- Claim: Station B measured 291 micrograms per cubic metre at noon on 5 April 2025.
- Label validity: valid by scenario construction; no independent review. Expected INSUFFICIENT because the supplied sources The supplied records omit the fact, give only a different nonexclusive context, or conflict..
- Leading evidence: `main-27` / `5c798b10333ca091` (lexical rank 1, semantic rank 1): At noon on 5 April 2025, the Cedar Clinic sensor recorded 291 micrograms per cubic metre at Station A.
- NLI: contradiction=0.97, entailment=0.00, neutral=0.03; rule: `VALUES_COMPATIBLE_OR_UNCERTAIN`; relation: `CONTRADICTS`; final reason: `CONTRADICTORY_EVIDENCE`.
- Root cause: NLI treats a reading at Station A as excluding Station B; the locations are nonexclusive.
- Resolution: General nonexclusive-station guard added; regression tested.

## confirm-29-S — SUPPORTED → INSUFFICIENT

- Claim: At the end of 2020, Cedar Works held €309 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected SUPPORTED because the supplied sources The source states the same fact..
- Leading evidence: `peer-29` / `dc3262f5b66e39b2` (lexical rank 2, semantic rank 1): Another organization reported 340 units in 2020; this record concerns a different entity.
- NLI: contradiction=0.01, entailment=0.02, neutral=0.98; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `INCONCLUSIVE`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-29-C — CONTRADICTED → INSUFFICIENT

- Claim: At the end of 2020, Cedar Works held €321 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected CONTRADICTED because the supplied sources A uniquely scoped fact has an incompatible value, date, or entity..
- Leading evidence: `peer-29` / `dc3262f5b66e39b2` (lexical rank 2, semantic rank 1): Another organization reported 340 units in 2020; this record concerns a different entity.
- NLI: contradiction=0.01, entailment=0.02, neutral=0.98; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `INCONCLUSIVE`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-37-I — INSUFFICIENT → CONTRADICTED

- Claim: Station B measured 381 micrograms per cubic metre at noon on 5 April 2021.
- Label validity: valid by scenario construction; no independent review. Expected INSUFFICIENT because the supplied sources The supplied records omit the fact, give only a different nonexclusive context, or conflict..
- Leading evidence: `main-37` / `42073eb7a71e9a9f` (lexical rank 1, semantic rank 1): At noon on 5 April 2021, the Delta Clinic sensor recorded 381 micrograms per cubic metre at Station A.
- NLI: contradiction=0.97, entailment=0.00, neutral=0.03; rule: `VALUES_COMPATIBLE_OR_UNCERTAIN`; relation: `CONTRADICTS`; final reason: `CONTRADICTORY_EVIDENCE`.
- Root cause: NLI treats a reading at Station A as excluding Station B; the locations are nonexclusive.
- Resolution: General nonexclusive-station guard added; regression tested.

## confirm-39-S — SUPPORTED → INSUFFICIENT

- Claim: At the end of 2023, Delta Works held €399 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected SUPPORTED because the supplied sources The source states the same fact..
- Leading evidence: `peer-39` / `287c221aac63af3f` (lexical rank 2, semantic rank 1): Another organization reported 430 units in 2023; this record concerns a different entity.
- NLI: contradiction=0.00, entailment=0.01, neutral=0.98; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `INCONCLUSIVE`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-39-C — CONTRADICTED → INSUFFICIENT

- Claim: At the end of 2023, Delta Works held €411 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected CONTRADICTED because the supplied sources A uniquely scoped fact has an incompatible value, date, or entity..
- Leading evidence: `peer-39` / `287c221aac63af3f` (lexical rank 2, semantic rank 1): Another organization reported 430 units in 2023; this record concerns a different entity.
- NLI: contradiction=0.00, entailment=0.01, neutral=0.98; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `INCONCLUSIVE`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-40-I — INSUFFICIENT → CONTRADICTED

- Claim: Elm Group paid a dividend of €6 million in FY2024.
- Label validity: valid by scenario construction; no independent review. Expected INSUFFICIENT because the supplied sources The supplied records omit the fact, give only a different nonexclusive context, or conflict..
- Leading evidence: `main-40` / `a2027a3a5f399bbb` (lexical rank 1, semantic rank 1): The audited FY2024 statement for Elm Group lists net revenue of €408 million.
- NLI: contradiction=0.54, entailment=0.00, neutral=0.46; rule: `NUMERICAL_INCONSISTENCY`; relation: `CONTRADICTS`; final reason: `CONTRADICTORY_EVIDENCE`.
- Root cause: Numeric guard compares dividend with revenue for the same entity and year, despite different financial metrics.
- Resolution: Require compatible metric labels before numeric override; regression tested.

## confirm-47-I — INSUFFICIENT → CONTRADICTED

- Claim: Station B measured 471 micrograms per cubic metre at noon on 5 April 2024.
- Label validity: valid by scenario construction; no independent review. Expected INSUFFICIENT because the supplied sources The supplied records omit the fact, give only a different nonexclusive context, or conflict..
- Leading evidence: `main-47` / `048692f212855a30` (lexical rank 1, semantic rank 1): At noon on 5 April 2024, the Elm Clinic sensor recorded 471 micrograms per cubic metre at Station A.
- NLI: contradiction=0.97, entailment=0.00, neutral=0.03; rule: `VALUES_COMPATIBLE_OR_UNCERTAIN`; relation: `CONTRADICTS`; final reason: `CONTRADICTORY_EVIDENCE`.
- Root cause: NLI treats a reading at Station A as excluding Station B; the locations are nonexclusive.
- Resolution: General nonexclusive-station guard added; regression tested.

## confirm-49-S — SUPPORTED → INSUFFICIENT

- Claim: At the end of 2019, Elm Works held €489 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected SUPPORTED because the supplied sources The source states the same fact..
- Leading evidence: `main-49` / `04c5ea76470b8975` (lexical rank 1, semantic rank 1): The Elm Works filing states that cash reserves were €489 million at the end of 2019.
- NLI: contradiction=0.02, entailment=0.50, neutral=0.48; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `SUPPORTS`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.

## confirm-49-C — CONTRADICTED → INSUFFICIENT

- Claim: At the end of 2019, Elm Works held €501 million in cash reserves.
- Label validity: valid by scenario construction; no independent review. Expected CONTRADICTED because the supplied sources A uniquely scoped fact has an incompatible value, date, or entity..
- Leading evidence: `main-49` / `04c5ea76470b8975` (lexical rank 1, semantic rank 1): The Elm Works filing states that cash reserves were €489 million at the end of 2019.
- NLI: contradiction=0.02, entailment=0.50, neutral=0.48; rule: `UNCERTAIN_PREDICATE_ALIGNMENT`; relation: `SUPPORTS`; final reason: `WEAK_OR_MISSING_EVIDENCE`.
- Root cause: Cash-reserve paraphrase receives weak or neutral NLI despite matching entity, metric, period, and (for support) value.
- Resolution: Retain abstention rather than lower a global threshold; seek independently labeled paraphrases and a safer metric-alignment method.
