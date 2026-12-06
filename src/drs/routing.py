"""FR-1.6: decide where a request goes. Emergencies first; supply problems go to the pharmacy, not the doctor."""
from __future__ import annotations

from . import rules
from .models import Medication, Patient, PatientRequest, RedFlagHit


def prescribing_problem(patient: Patient, med: Medication) -> str | None:
    """A reason the physician must act even though the patient says "didn't receive it"."""
    if med.status != "active":
        return f"medication status is {med.status}"
    if med.prescription_expires and med.prescription_expires < patient.as_of:
        return f"prescription expired on {med.prescription_expires}"
    if med.refills_remaining == 0:
        return "no refills left"
    return None


def route(patient: Patient, request: PatientRequest, red_flag_hits: list[RedFlagHit]) -> str:
    if red_flag_hits:
        return "emergency"
    if request.type == "not_received":
        needs_doctor = (prescribing_problem(patient, patient.med(request.medication_id))
                        or rules.answer_routes_to_physician(request.type, request.answers))
        return "physician" if needs_doctor else "pharmacy"
    if request.type == "question":
        return "care_team"
    return "physician"
