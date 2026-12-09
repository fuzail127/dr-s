"""Medication reconciliation (README §2): compare the EHR list, the dispensing record and what
the patient reports taking. Every mismatch becomes a discrepancy shown to the physician."""
from __future__ import annotations

from . import rules
from .models import Check, Patient, SEVERITY_ORDER


def reconcile(patient: Patient, reported_other_meds: list[str] = (), reported_not_taking: list[str] = ()) -> list[dict]:
    gap = rules.policy()["dispense_gap_days"]
    items, on_record = [], set()
    for m in patient.active_meds():
        d = rules.drug(m.drug)
        on_record.add(d.id)
        taking = m.id not in reported_not_taking
        issues: list[tuple[str, str]] = []
        if not taking:
            issues.append(("major", f"Patient reports NOT taking {d.name_en} (active on record)"))
        last = max(m.dispenses) if m.dispenses else None
        if m.dispenses is None:
            issues.append(("minor", f"No dispensing record connected for {d.name_en}"))
        elif last is None:
            issues.append(("minor", f"{d.name_en} has never been dispensed"))
        elif (patient.as_of - last).days > gap:
            issues.append(("minor", f"{d.name_en} last dispensed {last} ({(patient.as_of - last).days} days ago)"))
        items.append(_item(d, m.id, m.dose, True, taking, last, issues))
    for drug_id in reported_other_meds:
        if drug_id in on_record:
            continue
        d = rules.drug(drug_id)
        kind = " (over the counter)" if d.otc else ""
        items.append(_item(d, None, "dose unknown", False, True, None,
                           [("major", f"Not on record: patient reports taking {d.name_en}{kind}")]))
    for name in patient.unrecognised_meds:  # fails closed: an unknown medicine is never silently dropped
        items.append({"medication_id": None, "drug": None, "name_en": name, "name_ar": name, "dose": "(dose on record)",
                      "on_record": True, "patient_taking": True, "last_dispensed": None, "severity": "major",
                      "discrepancies": [{"severity": "major", "message": f"{name} is outside Wasl's rule set: its "
                                         "interactions, monitoring and drug-specific red flags were NOT checked"}]})
    return items


def _item(d, med_id, dose, on_record, taking, last, issues) -> dict:
    return {
        "medication_id": med_id, "drug": d.id, "name_en": d.name_en, "name_ar": d.name_ar, "dose": dose,
        "on_record": on_record, "patient_taking": taking,
        "last_dispensed": last.isoformat() if last else None,
        "severity": min((s for s, _ in issues), key=SEVERITY_ORDER.get, default="ok"),
        "discrepancies": [{"severity": s, "message": msg} for s, msg in issues],
    }


def taking_drug_ids(items: list[dict]) -> list[str]:
    return [i["drug"] for i in items if i["patient_taking"] and i["drug"]]


def discrepancy_checks(items: list[dict]) -> list[Check]:
    checks = [Check("RECONCILE", x["severity"], x["message"]) for i in items for x in i["discrepancies"]]
    return checks or [Check("RECONCILE", "ok", "Medication list matches the dispensing record and the patient's report")]
