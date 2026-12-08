"""FR-2.1: the physician's ready-to-decide packet, built as data plus a plain-text rendering."""
from __future__ import annotations

from . import rules
from .refdata import lookup
from .models import PHYSICIAN_ACTIONS, SEVERITY_ORDER, Check, Medication, Patient, PatientRequest

_REQUEST_PHRASE = {
    "ran_out": "needs a refill of",
    "side_effect": "reports a side effect from",
    "not_received": "did not receive",
    "question": "has a question about",
}


def issue_summary(patient: Patient, request: PatientRequest, med: Medication, recon: list[dict]) -> str:
    """Two lines. Deterministic for now; a language model may polish the wording later but never adds facts."""
    d = rules.drug(med.drug)
    line1 = (f"{patient.name_en}, {patient.age()}{patient.sex}, {_REQUEST_PHRASE[request.type]} "
             f"{d.name_en} {med.dose}.")
    facts = [f"{k.replace('_', ' ')}: {({True: 'yes', False: 'no'}.get(v, v) if isinstance(v, bool) else v)}"
             for k, v in request.answers.items()]
    n = sum(len(i["discrepancies"]) for i in recon)
    if n:
        facts.append(f"{n} reconciliation discrepanc{'y' if n == 1 else 'ies'}")
    quote = f' Patient wrote: "{request.message}"' if request.message else ""
    return line1 + "\n" + ("; ".join(facts) or "No structured answers.") + "." + quote


def reference(drug_id: str) -> dict:
    """Reference data shown with the medicine: RxNorm id, Saudi trade names, the label used."""
    rx, label = lookup.rxnorm(drug_id), lookup.label(drug_id)
    return {"rxcui": rx["rxcui"] if rx else None,
            "saudi_brands": lookup.top_brands(drug_id, preferred=rules.drug(drug_id).brands),
            "label_url": ((label or {}).get("dailymed") or {}).get("url")}


def build_packet(patient: Patient, request: PatientRequest, med: Medication, *, checks: list[Check],
                 recon: list[dict], labs: list[dict], rec: dict) -> dict:
    d = rules.drug(med.drug)
    return {
        "status": "pending",
        "patient": {"id": patient.id, "name_en": patient.name_en, "name_ar": patient.name_ar,
                    "age": patient.age(), "sex": patient.sex, "language": request.language},
        "medication": {"id": med.id, "drug": d.id, "name_en": d.name_en, "name_ar": d.name_ar, "dose": med.dose,
                       **reference(d.id)},
        "request": {"type": request.type, "message": request.message, "answers": request.answers},
        "issue_summary": issue_summary(patient, request, med, recon),
        "current_meds": recon,
        "relevant_labs": labs,
        "checks": [c.__dict__ for c in sorted(checks, key=lambda c: SEVERITY_ORDER[c.severity])],
        "recommendation": rec,
        "allowed_actions": list(PHYSICIAN_ACTIONS),
        "as_of": patient.as_of.isoformat(),
    }


def _reference_lines(m: dict) -> list[str]:
    parts = [f"RxNorm {m['rxcui']}" if m.get("rxcui") else None,
             f"Saudi brands (SFDA): {', '.join(m['saudi_brands'])}" if m.get("saudi_brands") else None,
             f"label: {m['label_url']}" if m.get("label_url") else None]
    parts = [x for x in parts if x]
    return [f"Reference: {' · '.join(parts)}"] if parts else []


def render(packet_id: str, p: dict) -> str:
    """Plain text for the terminal, Claude Desktop or a quick mock inbox."""
    rec = p["recommendation"]
    lines = [f"== PACKET {packet_id} [{p['status']}] ==",
             f"Patient's issue:\n  " + p["issue_summary"].replace("\n", "\n  "),
             *_reference_lines(p["medication"]),
             "Current meds (reconciled):"]
    for m in p["current_meds"]:
        src = "on record" if m["on_record"] else "NOT on record"
        taking = "taking" if m["patient_taking"] else "NOT taking"
        disp = f", last dispensed {m['last_dispensed']}" if m["last_dispensed"] else ""
        lines.append(f"  - {m['name_en']} {m['dose']} ({src}, {taking}{disp})")
        lines += [f"      ! {x['message']}" for x in m["discrepancies"]]
    lines.append("Relevant labs:")
    for lab in p["relevant_labs"]:
        if lab["latest"] is None:
            lines.append(f"  - {lab['name']}: NO RESULT ON RECORD")
        else:
            hist = " <- ".join(f"{h['value']:g}" for h in lab["history"])
            lines.append(f"  - {lab['name']}: {hist} (latest {lab['latest']['date']}, "
                         f"{lab['latest']['days_ago']} days ago, {lab['trend']})")
    lines.append("Checks:")
    lines += [f"  [{c['severity'].upper():8}] {c['message']}" for c in p["checks"]]
    lines.append(f"AI recommendation: {rec['action'].replace('_', ' ').upper()}"
                 + (f"  + {', '.join(rec['follow_ups'])}" if rec["follow_ups"] else ""))
    lines.append(f"  One-click approve: {'yes' if rec['one_click_approve'] else 'no (review the checks first)'}"
                 + ("  |  CRITICAL: approval needs a documented acknowledgement" if rec["has_critical"] else ""))
    lines.append("Rationale:")
    lines += [f"  - {r}" for r in rec["rationale"]]
    if rec["unsigned_rules"]:
        lines.append(f"  NOTE: rules not yet clinically signed off: {', '.join(rec['unsigned_rules'])}")
    lines.append("Actions: " + " · ".join(p["allowed_actions"]))
    if p.get("decision"):
        dcs = p["decision"]
        extra = "".join([f", {dcs['supply_days']} days' supply" if dcs.get("supply_days") else "",
                         f", appointment {dcs['appointment'].replace('_', ' ')} ({dcs['appointment_ticket']})"
                         if dcs.get("appointment") else ""])
        lines.append(f"Decision: {dcs['action']} by {dcs['physician']} at {dcs['at']}{extra}")
    return "\n".join(lines)
