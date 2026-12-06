"""Safety gate: missing or stale data fails closed, and engine errors are loud."""
from datetime import date

import pytest

from conftest import make_patient
from drs import pipeline, rules
from drs.checks import lab_checks
from drs.models import Lab, PatientRequest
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
