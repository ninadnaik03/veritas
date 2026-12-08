"""A second, varied synthetic set reserved for post-correction confirmation."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "datasets" / "veritas_bench" / "confirmation.jsonl"
NAMES = ["Aster", "Beacon", "Cedar", "Delta", "Elm"]


def scenario(index):
    kind, cycle = index % 10, index // 10
    name = f"{NAMES[cycle]} {['Group', 'Lab', 'Clinic', 'Council', 'Works'][kind % 5]}"
    year = 2019 + (index % 7)
    value = 48 + index * 9
    if kind == 0:
        domain = "finance"
        fact = f"The audited FY{year} statement for {name} lists net revenue of €{value} million."
        support = f"{name} had €{value} million in net revenue for FY{year}."
        contradict = f"{name} had €{value+11} million in net revenue for FY{year}."
        insufficient = f"{name} paid a dividend of €6 million in FY{year}."
        perturbation = "numeric"
    elif kind == 1:
        domain = "science"
        fact = f"The {name} trial enrolled exactly {value} volunteers before recruitment closed in {year}."
        support = f"Exactly {value} volunteers were enrolled in the {name} trial."
        contradict = f"Exactly {value+13} volunteers were enrolled in the {name} trial."
        insufficient = f"The {name} trial showed a statistically significant benefit."
        perturbation = "numeric_paraphrase"
    elif kind == 2:
        domain = "healthcare"
        fact = f"On 1 January {year}, {name} operated exactly {value} inpatient beds."
        support = f"{name} had {value} inpatient beds on 1 January {year}."
        contradict = f"{name} had {value+8} inpatient beds on 1 January {year}."
        insufficient = f"{name} offered cardiac surgery in {year}."
        perturbation = "dated_capacity"
    elif kind == 3:
        domain = "policy"
        fact = f"The {name} adopted Ordinance 14 by a vote of {value} to 3 on 16 May {year}."
        support = f"Ordinance 14 passed the {name} by {value} votes to 3 on 16 May {year}."
        contradict = f"Ordinance 14 passed the {name} by {value+2} votes to 3 on 16 May {year}."
        insufficient = f"The {name} allocated €2 million to enforce Ordinance 14."
        perturbation = "vote_count"
    elif kind == 4:
        domain = "product"
        fact = f"The {name} handset manual specifies a {value*60} mAh battery."
        support = f"The battery capacity of the {name} handset is {value*60} mAh."
        contradict = f"The battery capacity of the {name} handset is {(value+5)*60} mAh."
        insufficient = f"The {name} handset supports wireless charging [peer-{index:02d}]."
        perturbation = "citation_and_feature"
    elif kind == 5:
        domain = "history"
        fact = f"The {name} archive dates the first public opening of its East Wing to {year}."
        support = f"The East Wing of {name} first opened to the public in {year}."
        contradict = f"The East Wing of {name} first opened to the public in {year+2}."
        insufficient = f"Architect Elena Rao designed the East Wing of {name}."
        perturbation = "unique_first_event"
    elif kind == 6:
        domain = "operations"
        fact = f"At 17:00 on 12 March {year}, the {name} warehouse held exactly {value} sealed parcels."
        support = f"The {name} warehouse held {value} sealed parcels at 17:00 on 12 March {year}."
        contradict = f"The {name} warehouse held {value+20} sealed parcels at 17:00 on 12 March {year}."
        insufficient = f"The {name} warehouse employed {value} night-shift workers in {year}."
        perturbation = "timestamped_count"
    elif kind == 7:
        domain = "science"
        fact = f"At noon on 5 April {year}, the {name} sensor recorded {value} micrograms per cubic metre at Station A."
        support = f"Station A measured {value} micrograms per cubic metre at noon on 5 April {year} using the {name} sensor."
        contradict = f"Station A measured {value+6} micrograms per cubic metre at noon on 5 April {year} using the {name} sensor."
        insufficient = f"Station B measured {value} micrograms per cubic metre at noon on 5 April {year}."
        perturbation = "nonexclusive_station"
    elif kind == 8:
        domain = "policy"
        fact = f"In {year}, the {name} appointed exactly one chair, Elena Rao."
        support = f"Elena Rao was the sole chair appointed by the {name} in {year}."
        contradict = f"Marco Stein was the sole chair appointed by the {name} in {year}."
        insufficient = f"Elena Rao had served as mayor before joining the {name}."
        perturbation = "exclusive_entity"
    else:
        domain = "finance"
        fact = f"The {name} filing states that cash reserves were €{value} million at the end of {year}."
        support = f"At the end of {year}, {name} held €{value} million in cash reserves."
        contradict = f"At the end of {year}, {name} held €{value+12} million in cash reserves."
        insufficient = support
        perturbation = "conflicting_sources"
    return domain, name, year, value, fact, support, contradict, insufficient, perturbation


def generate_confirmation():
    rows = []
    for index in range(50):
        domain, name, year, value, fact, support, contradict, insufficient, perturbation = scenario(index)
        main_id = f"main-{index:02d}"
        main = {"id": main_id, "title": f"Synthetic {domain} record", "date": f"{year}-12-31",
                "text": fact + f" A separate administrative note for {name} was filed later."}
        peer = {"id": f"peer-{index:02d}", "title": "Synthetic unrelated record",
                "text": f"Another organization reported {value+31} units in {year}; this record concerns a different entity."}
        base = [main, peer]
        conflict = {"id": f"revision-{index:02d}", "title": "Synthetic conflicting revision",
                    "text": fact.replace(f"€{value} million", f"€{value+12} million")}
        variants = [
            ("SUPPORTED", support, base, [main_id], "The source states the same fact."),
            ("CONTRADICTED", contradict, base, [main_id], "A uniquely scoped fact has an incompatible value, date, or entity."),
            ("INSUFFICIENT", insufficient, base + [conflict] if index % 10 == 9 else base,
             [main_id, conflict["id"]] if index % 10 == 9 else [],
             "The supplied records omit the fact, give only a different nonexclusive context, or conflict."),
        ]
        for label, response, sources, expected_ids, rationale in variants:
            rows.append({"sample_id": f"confirm-{index:02d}-{label[0]}", "family_id": f"confirm-{index:02d}",
                         "split": "confirmation", "domain": domain, "difficulty": "challenge",
                         "perturbation": perturbation, "sources": sources, "response": response,
                         "gold": label, "expected_source_ids": expected_ids,
                         "expected_evidence_text": fact if expected_ids else None,
                         "rationale": rationale})
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return rows


def validate_confirmation(rows):
    if len(rows) != 150 or Counter(r["gold"] for r in rows) != {v: 50 for v in ("SUPPORTED", "CONTRADICTED", "INSUFFICIENT")}:
        raise ValueError("Confirmation set must have 150 balanced claims")
    if len({r["sample_id"] for r in rows}) != len(rows) or len({r["family_id"] for r in rows}) != 50:
        raise ValueError("Duplicate sample or family IDs")
    for row in rows:
        ids = [s["id"] for s in row["sources"]]
        if len(ids) != len(set(ids)) or not set(row["expected_source_ids"]) <= set(ids):
            raise ValueError(f"Invalid source IDs in {row['sample_id']}")
        if row["expected_evidence_text"] and not any(row["expected_evidence_text"] in s["text"] for s in row["sources"]):
            raise ValueError(f"Missing evidence text in {row['sample_id']}")
        if row["split"] != "confirmation" or not row["response"].strip():
            raise ValueError(f"Invalid split or response in {row['sample_id']}")
