from collections import Counter

from veritas.confirmation import generate_confirmation, validate_confirmation


def test_confirmation_set_is_balanced_and_distinct():
    rows = generate_confirmation()
    validate_confirmation(rows)
    assert len(rows) == 150
    assert Counter(r["gold"] for r in rows) == {"SUPPORTED": 50, "CONTRADICTED": 50, "INSUFFICIENT": 50}
    assert len({r["family_id"] for r in rows}) == 50
    assert all(r["split"] == "confirmation" for r in rows)
