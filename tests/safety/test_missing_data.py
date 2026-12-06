"""Safety gate: missing or stale data fails closed, and engine errors are loud."""
from datetime import date

import pytest

from conftest import make_patient
from drs import pipeline, rules
from drs.checks import lab_checks, prescription_check
from drs.models import Lab, PatientRequest
from drs.reconcile import reconcile
from drs.rules import RuleError


def _submit(patient, store, **kw):
    req = PatientRequest(patient_id=patient.id, medication_id="M0", type=kw.pop("type", "ran_out"), **kw)
    return pipeline.submit_request(req, store, patient=patient)


def test_missing_lab_blocks_one_click_and_orders_labs(store):
    out = _submit(make_patient("metformin"), store)  # no eGFR or HbA1c at all
    assert out["recommendation"] == "refill_and_order_labs"
    assert out["one_click_approve"] is False
    pkt = store.get("packets", out["packet_id"])
    assert any("No eGFR on record" in c["message"] for c in pkt["checks"])


def test_low_egfr_holds_metformin():
    p = make_patient("metformin", labs=[Lab("egfr", 25, "mL/min/1.73m²", date(2026, 11, 1)),
                                        Lab("hba1c", 7.0, "%", date(2026, 11, 1))])
    assert any(c.severity == "critical" and c.action == "hold_and_book_visit" for c in lab_checks(p, p.med("M0")))


def test_expired_prescription_sends_not_received_to_physician(store):
    p = make_patient("atorvastatin", labs=[Lab("ldl", 2.0, "mmol/L", date(2026, 11, 1))])
    p.med("M0").prescription_expires = date(2026, 11, 1)
    assert _submit(p, store, type="not_received")["route"] == "physician"


def test_unknown_drug_fails_loudly():
    with pytest.raises(RuleError):
        rules.drug("unicorn_tablets")


def test_unknown_medication_fails_loudly(store):
    with pytest.raises(KeyError):
        pipeline.submit_request(PatientRequest(patient_id="T1", medication_id="NOPE", type="ran_out"),
                                store, patient=make_patient("metformin"))


def test_unknown_request_type_rejected():
    with pytest.raises(ValueError):
        PatientRequest(patient_id="T1", medication_id="M0", type="refill_please")


def test_medicine_outside_the_rule_set_blocks_one_click(store):
    p = make_patient("amlodipine")
    assert _submit(p, store)["one_click_approve"] is True  # control: nothing else is wrong
    p.unrecognised_meds = ["digoxin"]
    out = _submit(p, store)
    assert out["one_click_approve"] is False
    assert any(c["severity"] == "major" and "digoxin is outside" in c["message"]
               for c in store.get("packets", out["packet_id"])["checks"])


def test_unknown_prescription_status_is_never_reported_valid():
    p = make_patient("amlodipine")
    p.med("M0").prescription_expires = None
    assert prescription_check(p, p.med("M0")).severity == "minor"


def test_no_dispensing_record_is_not_called_never_dispensed():
    p = make_patient("amlodipine")
    p.med("M0").dispenses = None
    assert reconcile(p)[0]["discrepancies"] == [{"severity": "minor",
                                                 "message": "No dispensing record connected for Amlodipine"}]


def test_drug_with_no_monitoring_rule_fails_closed():
    p = make_patient("spironolactone")  # no rule for its class yet, and not listed as needing no labs
    [c] = lab_checks(p, p.med("M0"))
    assert (c.id, c.severity) == ("MONITORING", "major")
    p = make_patient("amlodipine")  # listed under no_routine_labs
    assert lab_checks(p, p.med("M0")) == []
