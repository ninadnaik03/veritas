import pytest

from veritas.core import extract_claims, segment, numeric_rule, location_rule, aggregate, evidence_relation
from veritas.schemas import VerifyRequest


def test_validation_rejects_duplicate_sources():
    with pytest.raises(ValueError):
        VerifyRequest(response_id="r", response="Hello.", sources=[{"id":"a","text":"One."},{"id":"a","text":"Two."}])


def test_claim_spans_and_stability():
    text = "Acme reported €12 million in 2025, grew by 18%, and opened an office in Japan."
    one = extract_claims("r", text)
    assert len(one) == 3
    assert one == extract_claims("r", text)
    assert all(text[c["start"]:c["end"]] == c["span"] for c in one)


def test_compound_subject_inference():
    text = "Acme reported revenue of 12 million euros in 2025, grew by 18%, and opened an office in Japan."
    assert [c["text"] for c in extract_claims("r", text)] == [
        "Acme reported revenue of 12 million euros in 2025", "Acme grew by 18%", "Acme opened an office in Japan"]


def test_evidence_spans():
    s = "First sentence. Second sentence!"
    assert all(s[p["start"]:p["end"]] == p["text"] for p in segment("doc", s))


def test_decimal_does_not_split_sentence():
    assert len(segment("d", "Revenue was 12.4 million euros in 2025.")) == 1


def test_numeric_mismatch_needs_predicate_alignment():
    assert numeric_rule("Revenue increased by 18% in 2025.", "Revenue increased by 8% in 2025.")["kind"] == "CONTRADICTS"
    assert numeric_rule("Revenue increased by 18% in 2025.", "Costs increased by 8% in 2025.")["kind"] == "NONE"


def test_same_numbers_in_different_order_are_not_contradictory():
    claim = "Aster Clinic had 66 inpatient beds on 1 January 2021."
    evidence = "On 1 January 2021, Aster Clinic operated exactly 66 inpatient beds."
    assert numeric_rule(claim, evidence)["kind"] == "NONE"


def test_conflict_abstains():
    evidence = [{"relation":"SUPPORTS","score":.95},{"relation":"CONTRADICTS","score":.91}]
    assert aggregate(evidence)[0:2] == ("INSUFFICIENT", "CONFLICTING_EVIDENCE")


def test_irrelevant_passage_cannot_contradict():
    relation, _ = evidence_relation("Project 05 opened an office in Japan in 2024.",
                                    "The archive lists an unrelated reference code R104.",
                                    {"contradiction": .9, "entailment": .01, "neutral": .09},
                                    {"semantic": .3, "lexical": 0}, {"kind": "NONE"})
    assert relation == "INCONCLUSIVE"


def test_nonexclusive_office_location_is_insufficient():
    claim = "Project 09 opened a new office in Japan in 2022."
    source = "Project 09 opened a new office in Germany in 2022."
    rule = location_rule(claim, source)
    assert rule["kind"] == "INCONCLUSIVE"
    relation, _ = evidence_relation(claim, source, {"contradiction": .99, "entailment": .001, "neutral": .009},
                                    {"semantic": .8, "lexical": 4}, rule)
    assert relation == "INCONCLUSIVE"
def test_distinct_financial_metrics_and_swapped_values():
    from veritas.core import numeric_rule
    assert numeric_rule("Acme paid a dividend of 6 million euros in 2025.", "Acme reported revenue of 10 million euros in 2025.")["kind"] == "NONE"
    claim = "Acme reported revenue of 12 million euros and profit of 5 million euros in 2025."
    source = "Acme reported revenue of 5 million euros and profit of 12 million euros in 2025."
    assert numeric_rule(claim, source)["reason"] == "METRIC_VALUE_SWAP"


def test_nonexclusive_stations_do_not_contradict():
    from veritas.core import location_rule
    assert location_rule("Station B measured 5 mg.", "Station A measured 5 mg.")["reason"] == "NONEXCLUSIVE_STATION"
