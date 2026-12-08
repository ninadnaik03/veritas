"""End-to-end verification and inspectable decision trace."""
import hashlib
import json
import time

from .core import aggregate, evidence_relation, extract_claims, lexical_ranking, location_rule, numeric_rule, segment
from .models import model_metadata, nli_scores, semantic_scores
from .schemas import VerifyRequest


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def rank(claim, passages, mode="hybrid"):
    lex_order, lex_scores = lexical_ranking(claim, passages)
    sem_scores = semantic_scores(claim, passages)
    sem_order = sorted(range(len(passages)), key=lambda i: (-sem_scores[i], passages[i]["id"]))
    lrank = {i: r + 1 for r, i in enumerate(lex_order)}
    srank = {i: r + 1 for r, i in enumerate(sem_order)}
    def score(i):
        if mode == "lexical":
            return 1 / (60 + lrank[i])
        if mode == "semantic":
            return 1 / (60 + srank[i])
        return 1 / (60 + lrank[i]) + 1 / (60 + srank[i])
    order = sorted(range(len(passages)), key=lambda i: (-score(i), passages[i]["id"]))
    return order, [{"lexical": lex_scores[i], "semantic": sem_scores[i], "fusion": score(i),
                    "lexical_rank": lrank[i], "semantic_rank": srank[i]} for i in range(len(passages))]


def verify(request: VerifyRequest | dict):
    if not isinstance(request, VerifyRequest):
        request = VerifyRequest.model_validate(request)
    started = time.perf_counter()
    passages = [p for s in request.sources for p in segment(s.id, s.text, s.title, s.date)]
    claims = extract_claims(request.response_id, request.response)
    graph = {"nodes": [], "edges": []}
    graph["nodes"].append({"id": request.response_id, "type": "response"})
    for s in request.sources:
        graph["nodes"].append({"id": s.id, "type": "source", "title": s.title})
    for p in passages:
        graph["nodes"].append({"id": p["id"], "type": "passage", "source_id": p["source_id"]})
        graph["edges"].append({"from": p["id"], "to": p["source_id"], "type": "RETRIEVED_FROM"})
    results = []
    for claim in claims:
        graph["nodes"].append({"id": claim["id"], "type": "claim", "text": claim["text"]})
        graph["edges"].append({"from": claim["id"], "to": request.response_id, "type": "EXTRACTED_FROM"})
        order, rankings = rank(claim["text"], passages, request.config.retrieval)
        selected = order[:request.config.top_k]
        scored = nli_scores(claim["text"], [passages[i] for i in selected])
        evidence = []
        for i, scores in zip(selected, scored):
            p = passages[i]
            rule = numeric_rule(claim["text"], p["text"]) if request.config.use_rules else {"kind": "NONE", "reason": "DISABLED"}
            if request.config.use_rules and rule["kind"] == "NONE":
                place = location_rule(claim["text"], p["text"])
                if place["kind"] != "NONE":
                    rule = place
            if rule.get("source_span") is not None:
                rule["source_span"] = [p["start"] + x for x in rule["source_span"]]
            relation, strength = evidence_relation(claim["text"], p["text"], scores, rankings[i], rule)
            row = {"passage": p, "retrieval": rankings[i], "nli": scores,
                   "rule": rule, "relation": relation, "score": strength}
            evidence.append(row)
            graph["edges"].append({"from": claim["id"], "to": p["id"], "type": relation})
        verdict, reason, explanation = aggregate(evidence, request.config.support_threshold,
                                                  request.config.contradict_threshold, request.config.detect_conflicts)
        invalid = sorted(set(claim["citations"]) - {s.id for s in request.sources})
        if invalid:
            claim["warnings"].append("INVALID_CITATION")
            verdict, reason, explanation = "INSUFFICIENT", "INVALID_CITATION", "The claim cites an unknown source."
        elif claim["citations"] and verdict == "SUPPORTED":
            cited_support = any(e["relation"] == "SUPPORTS" and e["passage"]["source_id"] in claim["citations"] for e in evidence)
            if not cited_support:
                claim["warnings"].append("CITATION_MISMATCH")
                verdict, reason, explanation = "INSUFFICIENT", "CITATION_MISMATCH", "The cited source did not support the claim."
        results.append({"claim": claim, "verdict": verdict, "reason_code": reason,
                        "explanation": explanation, "evidence": evidence,
                        "decision_trace": [f"Retrieved {len(evidence)} passages", reason]})
    counts = {v: sum(r["verdict"] == v for r in results) for v in ("SUPPORTED", "CONTRADICTED", "INSUFFICIENT")}
    deterministic = {"response_id": request.response_id, "claims": results, "graph": graph,
                     "counts": counts, "grounding_rate": counts["SUPPORTED"] / max(len(results), 1),
                     "input_hash": canonical_hash(request.model_dump()), "models": model_metadata()}
    return {**deterministic, "result_hash": canonical_hash(deterministic),
            "latency_ms": round((time.perf_counter() - started) * 1000, 2)}
