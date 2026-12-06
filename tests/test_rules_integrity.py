"""The rule files are consistent: unique ids, every rule sourced, every referenced class exists,
every message is bilingual. This is what lets the clinical lead edit YAML safely."""
from drs import data, rules


def _all_rules():
    return (rules.red_flags() + rules.monitoring()["rules"] + rules.interactions()["pairs"]
            + rules.interactions()["duplication_groups"] + rules.side_effects())


def test_rule_ids_unique_sourced_and_sign_off_tracked():
    ids = [r["id"] for r in _all_rules()]
    assert len(ids) == len(set(ids))
    for r in _all_rules():
        assert r["source"] and "signed_off" in r, r["id"]


def test_referenced_drug_classes_exist():
    known = {d.drug_class for d in rules.drugs().values()}
    referenced = set()
    for r in rules.red_flags():
        referenced |= set(r["applies_to"]) - {"any"}
    for r in rules.interactions()["pairs"] + rules.interactions()["duplication_groups"]:
        referenced |= set(r["classes"])
    for r in rules.monitoring()["rules"] + rules.side_effects():
        if "drug_class" in r:
            referenced.add(r["drug_class"])
        if "drug" in r:
            rules.drug(r["drug"])
    assert referenced <= known, referenced - known


def test_monitored_tests_have_display_names():
    assert {r["test"] for r in rules.monitoring()["rules"]} <= set(rules.labs_meta())


def test_messages_are_bilingual():
    for key, text in rules.messages().items():
        assert text.get("en") and text.get("ar"), key


def test_scenarios_are_synthetic_and_use_known_drugs():
    for sc in data.scenarios().values():
        assert sc["synthetic"] is True
        for m in sc["medications"]:
            rules.drug(m["drug"])


def test_every_red_flag_symptom_can_be_tapped_in_the_chat():
    from drs import rules
    assert set(rules.patient_chat()["symptoms"]) == {s for r in rules.red_flags() for s in r["symptoms"]}
