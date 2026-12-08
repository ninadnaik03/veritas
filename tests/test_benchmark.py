from collections import Counter

from veritas.benchmark import generate, validate


def test_grouped_balanced_dataset():
    rows = generate()
    validate(rows)
    assert Counter(r["split"] for r in rows) == {"test": 120, "dev": 30}
    assert all("first reported" in r["sources"][0]["text"] for r in rows if r["perturbation"] == "year")
