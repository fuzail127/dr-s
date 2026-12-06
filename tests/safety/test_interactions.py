"""Safety gate: interactions are detected in both directions; duplications are caught."""
import pytest

from drs import rules
from drs.checks import duplication_checks, interaction_checks


def _example(drug_class: str) -> str:
    return next(d.id for d in rules.drugs().values() if d.drug_class == drug_class)


@pytest.mark.parametrize("pair", rules.interactions()["pairs"], ids=lambda r: r["id"])
def test_every_interaction_detected_both_directions(pair):
    a, b = (_example(c) for c in pair["classes"])
    for order in ([a, b], [b, a]):
        found = {c.id: c.severity for c in interaction_checks(order)}
        assert found.get(pair["id"]) == pair["severity"]


def test_warfarin_plus_ibuprofen_is_critical():
    [c] = [c for c in interaction_checks(["warfarin", "ibuprofen"]) if c.id == "INT-ANTICOAG-NSAID"]
    assert c.severity == "critical" and c.action == "refill_and_order_labs"


def test_no_interaction_is_reported_honestly():
    [c] = interaction_checks(["metformin", "amlodipine"])
    assert c.severity == "ok" and "not a complete interaction database" in c.message


def test_same_class_twice_is_a_duplicate():
    assert any(c.id == "DUPLICATE" and c.severity == "major" for c in duplication_checks(["lisinopril", "ramipril"]))


def test_ace_inhibitor_plus_arb_is_dual_raas_blockade():
    assert any(c.id == "DUP-RAAS" and c.severity == "critical" for c in duplication_checks(["lisinopril", "losartan"]))
