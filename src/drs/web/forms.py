"""Reading the patient request form: typed answers (with the tappable number chips) and the
emergency-symptom question the patient must answer before sending (FR-1.3, FR-1.4)."""
from __future__ import annotations

from starlette.datastructures import FormData

from .. import red_flags, rules
from ..models import Patient

NO_SYMPTOMS = "no_symptoms"  # the "None of these" box


def answers(request_type: str, form: FormData) -> dict:
    """Structured answers, typed as rules/patient_chat.yaml says. Blank means unanswered. A number
    question can be answered by a chip (its value) or by "Other" plus a typed number."""
    out = {}
    for q in rules.patient_chat()["questions"].get(request_type) or []:
        value = str(form.get(f"a_{q['id']}", "")).strip()
        if q["type"] == "number" and value == "other":
            value = str(form.get(f"a_{q['id']}_other", "")).strip()
        if q["type"] == "number" and value.isdigit():
            out[q["id"]] = int(value)
        elif q["type"] == "yesno" and value in ("yes", "no"):
            out[q["id"]] = value == "yes"
        elif q["type"] == "choice" and value in q.get("options", {}):
            out[q["id"]] = value
    return out


def symptom_answer(patient: Patient, form: FormData) -> str:
    """'symptoms' when a red-flag symptom is ticked, 'none' when only "None of these" is ticked,
    'typed_red_flag' when neither is ticked but the typed message trips the red-flag screen (send it
    anyway: an emergency is never held back for a missing tick), and 'unanswered' otherwise."""
    if form.getlist("symptoms"):
        return "symptoms"
    if form.get(NO_SYMPTOMS):
        return "none"
    if red_flags.screen(patient, str(form.get("message", ""))):
        return "typed_red_flag"
    return "unanswered"


def kept(form: FormData) -> dict:
    """What the patient already entered, so a form sent back for a missing answer keeps it."""
    return {"symptoms": form.getlist("symptoms"), "none": bool(form.get(NO_SYMPTOMS)),
            "message": str(form.get("message", "")), "other_meds": form.getlist("other_meds"),
            "not_taking": form.getlist("not_taking"),
            "a": {k: str(v) for k, v in form.items() if k.startswith("a_")}}
