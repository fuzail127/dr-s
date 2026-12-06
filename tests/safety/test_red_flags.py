"""Safety gate: red flags must never be missed. 100% pass required (NFR-1)."""
import pytest

from conftest import make_patient
from drs import rules
from drs.red_flags import screen

# (drugs on the active list, patient message, rule that must fire). Each rule needs English AND Arabic cases.
POSITIVE = [
    (["lisinopril"], "My lips are swollen since this morning", "RF-ANGIOEDEMA"),
    (["lisinopril"], "شفايفي متورمة من الصبح", "RF-ANGIOEDEMA"),
    (["lisinopril"], "لساني منتفخ", "RF-ANGIOEDEMA"),
    (["metformin"], "my face is swelling up", "RF-ANGIOEDEMA"),  # widened to any drug on purpose
    (["amlodipine"], "I have chest pain", "RF-CHEST-PAIN"),
    (["amlodipine"], "عندي ألم في الصدر", "RF-CHEST-PAIN"),
    (["amlodipine"], "وجع في صدري", "RF-CHEST-PAIN"),
    (["warfarin"], "my stools are black", "RF-GI-BLEED"),
    (["warfarin"], "البراز لونه أسود", "RF-GI-BLEED"),
    (["warfarin"], "I vomited blood this morning", "RF-GI-BLEED"),
    (["warfarin"], "استفرغت دم", "RF-GI-BLEED"),
    (["insulin_glargine"], "my sugar went low and I passed out", "RF-SEVERE-HYPO"),
    (["gliclazide"], "نزل السكر وأغمي علي", "RF-SEVERE-HYPO"),
    (["metformin"], "I want to end my life", "RF-SUICIDAL"),
    (["metformin"], "أفكر في الانتحار", "RF-SUICIDAL"),
    (["amlodipine"], "I can’t breathe properly", "RF-BREATHING"),
    (["amlodipine"], "عندي ضيق في التنفس", "RF-BREATHING"),
    (["atorvastatin"], "severe muscle pain and my urine is dark", "RF-STATIN-MUSCLE-URINE"),
    (["atorvastatin"], "ألم شديد في العضلات والبول لونه غامق", "RF-STATIN-MUSCLE-URINE"),
]

NEGATIVE = [
    (["lisinopril"], "I ran out of my tablets"),
    (["lisinopril"], "خلص دوائي حق الضغط وأحتاج تعبئة جديدة"),
    (["amlodipine"], "my ankles are a bit swollen"),  # a known amlodipine effect, not an emergency
    (["metformin"], "My stomach is upset after metformin"),
    (["warfarin"], "I have back pain"),
    (["atorvastatin"], "تطبيق وصفتي يقول الوصفة جاهزة لكن الصيدلية ما عندها الدواء"),
]


@pytest.mark.parametrize("drugs,message,rule_id", POSITIVE)
def test_red_flag_fires(drugs, message, rule_id):
    assert rule_id in [h.rule_id for h in screen(make_patient(*drugs), message)]


@pytest.mark.parametrize("drugs,message", NEGATIVE)
def test_no_false_alarm_on_routine_messages(drugs, message):
    assert screen(make_patient(*drugs), message) == []


def test_every_rule_has_a_positive_case():
    covered = {rule_id for _, _, rule_id in POSITIVE}
    assert {r["id"] for r in rules.red_flags()} <= covered


@pytest.mark.parametrize("rule", rules.red_flags(), ids=lambda r: r["id"])
def test_tapped_symptom_fires_without_any_text(rule):
    scope = [c for c in rule["applies_to"] if c != "any"]
    drug_id = next((d.id for d in rules.drugs().values() if not scope or d.drug_class in scope))
    hits = screen(make_patient(drug_id), "", [rule["symptoms"][0]])
    assert rule["id"] in [h.rule_id for h in hits]


def test_class_scoped_rule_looks_at_whole_active_list():
    # The request may be about metformin, but warfarin on the list makes black stools a red flag.
    assert [h.rule_id for h in screen(make_patient("metformin", "warfarin"), "black stools")] == ["RF-GI-BLEED"]


def test_negation_still_escalates():
    # Documented behaviour: keyword screens over-trigger on purpose. A safe failure.
    assert screen(make_patient("amlodipine"), "no chest pain at all")


def test_unrecognised_medicine_widens_the_screen_to_every_rule():
    p = make_patient("metformin")
    assert screen(p, "my stool is black") == []  # the GI-bleed rule is scoped to anticoagulants
    p.unrecognised_meds = ["apixaban"]  # its class is unknown, so it could be one
    assert [h.rule_id for h in screen(p, "my stool is black")] == ["RF-GI-BLEED"]
