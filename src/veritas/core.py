"""Deterministic preprocessing, retrieval, consistency guards, and aggregation."""
import hashlib
import math
import re
from collections import Counter


STOP = set("a an the is was were are in on at by for of to and or with from this that it its company reported".split())
TOKEN = re.compile(r"\w+(?:\.\d+)?", re.UNICODE)
SENTENCE = re.compile(r"[^\n]+?(?:[.!?]+(?=\s|$)|\n|$)")
NUMBER = re.compile(r"(?<!\w)(?:€|\$|£)?\s*\d+(?:[.,]\d+)?\s*(?:%|million|billion|thousand|percent|years?|kg|km|mg|gb)?", re.I)
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")
CITATION = re.compile(r"\[(?:source:)?([\w.-]+)\]", re.I)


def stable_id(*parts):
    return hashlib.sha256("\x1f".join(str(p) for p in parts).encode()).hexdigest()[:16]


def tokens(text):
    return [x.lower() for x in TOKEN.findall(text) if x.lower() not in STOP]


def segment(source_id, text, title=None, date=None):
    digest = hashlib.sha256(text.encode()).hexdigest()
    out = []
    for m in SENTENCE.finditer(text):
        raw = m.group()
        if not raw.strip():
            continue
        left = len(raw) - len(raw.lstrip())
        right = len(raw.rstrip())
        start, end = m.start() + left, m.start() + right
        out.append({"id": stable_id(source_id, digest, start, end), "source_id": source_id,
                    "text": text[start:end], "start": start, "end": end, "index": len(out),
                    "title": title, "date": date, "document_hash": digest})
    return out


def extract_claims(response_id, text):
    out = []
    for sentence in SENTENCE.finditer(text):
        raw = sentence.group().strip()
        if not raw or re.match(r"^(hello|thanks|thank you|sure|I think|perhaps)\b", raw, re.I):
            continue
        body = re.sub(r"[.!?]+$", "", raw)
        parts = list(re.finditer(r"[^,]+(?:,|$)", body))
        clauses = []
        for p in parts:
            fragment = p.group().strip(" ,")
            if re.search(r"\s+and\s+", fragment, re.I) and (len(parts) > 1 or re.search(r"\b(?:and)\s+(?:opened|launched|grew|increased|decreased|reported|closed)\b", fragment, re.I)):
                at = re.search(r"\s+and\s+", fragment, re.I)
                clauses += [(fragment[:at.start()], p.start()), (fragment[at.end():], p.start()+at.end())]
            else:
                clauses.append((fragment, p.start()))
        subject = re.match(r"^(.+?)\s+(?=(?:reported|grew|opened|launched|closed|measured|recruited|published|weighs|uses|increased|reduced|decreased|produced|built|released)\b)", body, re.I)
        subject_text = subject.group(1) if subject else ""
        for fragment, local in clauses:
            fragment = re.sub(r"^(?:and|or)\s+", "", fragment.strip(" ,"), flags=re.I)
            if not fragment or len(tokens(fragment)) < 2:
                continue
            # Preserve the original span; inferred subject is a visible warning.
            normalized = fragment
            warnings = []
            if local and not re.match(r"^(?:The |A |An )?[A-Z][\w-]+", fragment):
                normalized = f"{subject_text} {fragment}".strip()
                warnings.append("SUBJECT_INFERRED")
            start = text.find(fragment, sentence.start(), sentence.end())
            end = start + len(fragment)
            citations = CITATION.findall(fragment)
            normalized = CITATION.sub("", normalized).strip(" ,")
            kind = "NUMERIC" if NUMBER.search(normalized) else "TEMPORAL" if YEAR.search(normalized) else "FACTUAL"
            out.append({"id": stable_id(response_id, start, end, normalized), "response_id": response_id,
                        "span": text[start:end], "start": start, "end": end, "text": normalized,
                        "type": kind, "method": "deterministic-clause-v1", "warnings": warnings,
                        "citations": citations})
    return out


def lexical_ranking(claim, passages):
    query = tokens(claim)
    docs = [tokens(p["text"]) for p in passages]
    n = len(docs)
    lengths = [len(d) for d in docs]
    avg = sum(lengths) / max(n, 1)
    df = Counter(t for d in docs for t in set(d))
    scores = []
    for i, doc in enumerate(docs):
        counts = Counter(doc)
        score = 0.0
        for t in query:
            f = counts[t]
            if f:
                idf = math.log(1 + (n - df[t] + .5) / (df[t] + .5))
                score += idf * f * 2.2 / (f + 1.2 * (.25 + .75 * lengths[i] / max(avg, 1)))
        scores.append(score)
    return sorted(range(n), key=lambda i: (-scores[i], passages[i]["id"])), scores


def numeric_rule(claim, evidence):
    """Only override if lexical predicate context aligns closely."""
    cn = [m.group().strip().lower() for m in NUMBER.finditer(claim)]
    en = [m.group().strip().lower() for m in NUMBER.finditer(evidence)]
    if not cn or not en:
        return {"kind": "NONE", "reason": "NO_COMPARABLE_VALUES"}
    cwords = set(tokens(NUMBER.sub("", claim)))
    ewords = set(tokens(NUMBER.sub("", evidence)))
    metrics = {"revenue", "profit", "dividend", "reserves", "costs", "budget", "throughput", "capacity", "participants", "count"}
    cm, em = cwords & metrics, ewords & metrics
    if (cm or em) and cm != em:
        return {"kind": "NONE", "reason": "DIFFERENT_METRIC"}
    overlap = len(cwords & ewords) / max(len(cwords), 1)
    if overlap < .6 or len(cwords & ewords) < 2:
        return {"kind": "NONE", "reason": "UNCERTAIN_PREDICATE_ALIGNMENT"}
    cy, ey = YEAR.findall(claim), YEAR.findall(evidence)
    if cy and ey and cy != ey:
        return {"kind": "NONE", "reason": "DIFFERENT_PERIOD"}
    values_c = [x for x in cn if not YEAR.fullmatch(x)]
    values_e = [x for x in en if not YEAR.fullmatch(x)]
    if len(cm) > 1 and Counter(values_c) == Counter(values_e):
        def associated(text):
            found = {}
            for metric in cm:
                match = re.search(rf"\b{re.escape(metric)}\b[^.!?]*?{NUMBER.pattern}", text, re.I)
                if match:
                    number = NUMBER.search(match.group()[len(metric):])
                    if number:
                        found[metric] = number.group().strip().lower()
            return found
        ca, ea = associated(claim), associated(evidence)
        if ca.keys() == ea.keys() == cm and ca != ea:
            return {"kind": "CONTRADICTS", "reason": "METRIC_VALUE_SWAP", "claim_values": ca, "evidence_values": ea}
    if values_c and values_e and Counter(values_c) != Counter(values_e):
        matched = next((m for m in NUMBER.finditer(evidence) if m.group().strip().lower() == values_e[0]), None)
        return {"kind": "CONTRADICTS", "reason": "NUMERICAL_INCONSISTENCY", "claim_values": values_c,
                "evidence_values": values_e, "source_span": [matched.start(), matched.end()] if matched else None}
    return {"kind": "NONE", "reason": "VALUES_COMPATIBLE_OR_UNCERTAIN"}


def location_rule(claim, evidence):
    """A different office location does not exclude an additional office."""
    pattern = re.compile(r"\boffice\s+in\s+([A-Z][a-z]+)\b")
    station = re.compile(r"\bStation\s+([A-Z])\b")
    cs, es = station.search(claim), station.search(evidence)
    if cs and es and cs.group(1) != es.group(1) and not re.search(r"\b(?:only|sole|exclusively)\b", evidence, re.I):
        return {"kind": "INCONCLUSIVE", "reason": "NONEXCLUSIVE_STATION", "claim_location": cs.group(1), "evidence_location": es.group(1), "source_span": [es.start(1), es.end(1)]}
    c, e = pattern.search(claim), pattern.search(evidence)
    if not c or not e or c.group(1) == e.group(1):
        return {"kind": "NONE", "reason": "NO_LOCATION_SUBSTITUTION"}
    if re.search(r"\b(?:only|sole|exclusively)\b", evidence, re.I):
        return {"kind": "NONE", "reason": "EXCLUSIVE_LOCATION_QUALIFIER"}
    shared = set(tokens(claim)) & set(tokens(evidence))
    if not {"office", "opened"} <= shared or len(shared) < 4:
        return {"kind": "NONE", "reason": "UNCERTAIN_EVENT_ALIGNMENT"}
    return {"kind": "INCONCLUSIVE", "reason": "NONEXCLUSIVE_LOCATION",
            "claim_location": c.group(1), "evidence_location": e.group(1),
            "source_span": [e.start(1), e.end(1)]}


def evidence_relation(claim, passage, scores, retrieval, rule):
    strongest = max(scores, key=scores.get)
    relation = {"entailment": "SUPPORTS", "contradiction": "CONTRADICTS", "neutral": "INCONCLUSIVE"}[strongest]
    strength = scores[strongest]
    if rule["kind"] == "INCONCLUSIVE":
        return "INCONCLUSIVE", strength
    if rule["kind"] == "CONTRADICTS" and scores["neutral"] < .8:
        return "CONTRADICTS", max(strength, .9)
    if retrieval["semantic"] < .18 and retrieval["lexical"] == 0:
        return "INCONCLUSIVE", strength
    # An unrelated passage can receive a high contradiction score from NLI.
    # Require shared anchors before treating that score as contrary evidence.
    if relation == "CONTRADICTS" and len(set(tokens(claim)) & set(tokens(passage))) < 2:
        return "INCONCLUSIVE", strength
    return relation, strength


def aggregate(evidence, support_threshold=.72, contradict_threshold=.72, detect_conflicts=True):
    support = [e for e in evidence if e["relation"] == "SUPPORTS" and e["score"] >= support_threshold]
    contra = [e for e in evidence if e["relation"] == "CONTRADICTS" and e["score"] >= contradict_threshold]
    if support and contra and detect_conflicts:
        return "INSUFFICIENT", "CONFLICTING_EVIDENCE", "Credible evidence supports and contradicts this claim."
    if contra:
        return "CONTRADICTED", "CONTRADICTORY_EVIDENCE", "Retrieved evidence contradicts this claim."
    if support:
        return "SUPPORTED", "SUPPORTING_EVIDENCE", "Retrieved evidence supports this claim."
    return "INSUFFICIENT", "WEAK_OR_MISSING_EVIDENCE", "No retrieved passage met a verdict threshold."
