"""FR-2.2: the refill checks, computed by code rather than the language model. These are pure
functions: patient data and rules in, Check objects out."""
from __future__ import annotations

from itertools import combinations

from . import rules
from .refdata import lookup
from .models import Check, Medication, Patient, PatientRequest
from .text import first_match


def _trend(values: list[float]) -> str:
    """values: newest first."""
    if len(values) < 2:
        return "single value"
    delta = values[0] - values[1]
    if abs(delta) <= 0.05 * max(abs(values[1]), 1e-9):
        return "stable"
    return "rising" if delta > 0 else "falling"


def relevant_labs(patient: Patient, med: Medication) -> list[dict]:
    """Only the labs that matter for this drug (FR-2.1), with dates and trend."""
    d = rules.drug(med.drug)
    out = []
    for test in dict.fromkeys(r["test"] for r in rules.rules_for_drug(rules.monitoring()["rules"], d)):
        history = patient.labs_for(test)
        latest = history[0] if history else None
        out.append({
            "test": test, "name": rules.lab_name(test),
            "latest": None if latest is None else {"value": latest.value, "unit": latest.unit, "date": latest.date.isoformat(),
                                                   "days_ago": (patient.as_of - latest.date).days},
            "history": [{"value": x.value, "date": x.date.isoformat()} for x in history[:3]],
            "trend": _trend([x.value for x in history[:3]]) if history else "no results",
        })
    return out


def _threshold_hit(value: float, thresholds: list[dict]) -> dict | None:
    for t in thresholds:
        if ("above" in t and value > t["above"]) or ("below" in t and value < t["below"]):
            return t
    return None


def lab_checks(patient: Patient, med: Medication) -> list[Check]:
    d = rules.drug(med.drug)
    out = []
    applicable = rules.rules_for_drug(rules.monitoring()["rules"], d)
    if not applicable and d.drug_class not in rules.policy().get("no_routine_labs", []):
        return [Check("MONITORING", "major", f"No lab monitoring rule for {d.name_en} ({d.drug_class}) in "
                      "rules/monitoring.yaml: the physician decides which labs it needs")]
    for r in applicable:
        name, src, ok = rules.lab_name(r["test"]), r["source"], bool(r["signed_off"])
        history = patient.labs_for(r["test"])
        if not history:  # missing data fails closed (never passes silently)
            out.append(Check(r["id"], "major", f"No {name} on record (needed for {d.name_en})",
                             action="refill_and_order_labs", follow_up=f"order_labs:{r['test']}", source=src, signed_off=ok))
            continue
        latest = history[0]
        age = (patient.as_of - latest.date).days
        hit = _threshold_hit(latest.value, r["thresholds"])
        if hit:
            out.append(Check(r["id"], hit["severity"], f"{name} {latest.value:g} on {latest.date}: {hit['note']}",
                             action=hit.get("action"), source=src, signed_off=ok))
        if age > r["max_age_days"]:
            out.append(Check(r["id"], "major", f"{name} overdue: last result {latest.date} ({age} days ago; "
                             f"due every {r['max_age_days']} days)", action="refill_and_order_labs",
                             follow_up=f"order_labs:{r['test']}", source=src, signed_off=ok))
        elif not hit:
            out.append(Check(r["id"], "ok", f"{name} {latest.value:g} on {latest.date} ({age} days ago): in date and in range",
                             source=src, signed_off=ok))
    return out


def review_check(patient: Patient, med: Medication) -> Check:
    interval = rules.policy()["review_interval_days"]
    if med.last_review is None:
        return Check("REVIEW", "major", "No medication review on record", follow_up="book_review")
    age = (patient.as_of - med.last_review).days
    if age > interval:
        return Check("REVIEW", "major", f"Medication review overdue: last {med.last_review} ({age} days ago)",
                     follow_up="book_review")
    return Check("REVIEW", "ok", f"Medication review in date (last {med.last_review})")


def prescription_check(patient: Patient, med: Medication) -> Check:
    if med.status != "active":
        return Check("RX", "critical", f"Medication is not active on record (status: {med.status})",
                     action="hold_and_book_visit")
    if med.prescription_expires is None:  # e.g. imported records: never report an unknown as valid
        return Check("RX", "minor", "No prescription expiry or refill count on record: approving issues a new prescription")
    if med.prescription_expires < patient.as_of:
        return Check("RX", "major", f"Prescription expired on {med.prescription_expires}: approving renews it")
    if med.refills_remaining == 0:
        return Check("RX", "minor", "No refills left: approving issues a new prescription")
    return Check("RX", "ok", f"Prescription valid until {med.prescription_expires}")


def interaction_checks(drug_ids: list[str]) -> list[Check]:
    """Class-based and bidirectional, from the curated table in rules/interactions.yaml."""
    ids = sorted(set(drug_ids))
    drugs = {i: rules.drug(i) for i in ids}
    out = []
    for a, b in combinations(ids, 2):
        pair = {drugs[a].drug_class, drugs[b].drug_class}
        for r in rules.interactions()["pairs"]:
            if set(r["classes"]) == pair and len(pair) == 2:
                out.append(Check(r["id"], r["severity"], f"{drugs[a].name_en} + {drugs[b].name_en}: {r['effect']}; "
                                 f"{r.get('advice', '')}".rstrip("; "), action=r.get("action"),
                                 follow_up=r.get("follow_up"), source=r["source"], signed_off=bool(r["signed_off"])))
    if not out:
        out.append(Check("INTERACTIONS", "ok", f"No interactions among {len(ids)} medicines in the curated table "
                         "(not a complete interaction database)"))
    return out


def duplication_checks(drug_ids: list[str]) -> list[Check]:
    drugs = [rules.drug(i) for i in sorted(set(drug_ids))]
    out = []
    by_class: dict[str, list[str]] = {}
    for d in drugs:
        by_class.setdefault(d.drug_class, []).append(d.name_en)
    for cls, names in by_class.items():
        if len(names) > 1:
            out.append(Check("DUPLICATE", "major", f"Duplicate therapy: {' and '.join(names)} are both {cls}"))
    present = set(by_class)
    for r in rules.interactions()["duplication_groups"]:
        if set(r["classes"]) <= present:
            names = [d.name_en for d in drugs if d.drug_class in r["classes"]]
            out.append(Check(r["id"], r["severity"], f"{' + '.join(names)}: {r['effect']}",
                             source=r["source"], signed_off=bool(r["signed_off"])))
    if not out:
        out.append(Check("DUPLICATE", "ok", "No duplicate therapy"))
    return out


def label_checks(drug_id: str, message: str) -> list[Check]:
    """Is each recognised symptom listed in the official label? Information only (minor): it never
    lowers another check, and "not listed" doesn't rule the drug out."""
    vocab = rules.symptom_terms()
    found = [(k, t) for k, t in vocab["terms"].items() if first_match(message, t["patterns"])]
    if not found:
        return []
    d, ok, cite = rules.drug(drug_id), bool(vocab["signed_off"]), lookup.label_citation(drug_id)
    if cite is None:
        return [Check("LABEL", "minor", f"No official label on file for {d.name_en} (run `drs refdata fetch`): "
                      "label evidence not checked", signed_off=ok)]
    out = []
    for key, t in found:
        excerpt = lookup.find_in_label(drug_id, t["label"])
        msg = (f"{t['en'].capitalize()} is listed in the {d.name_en} label's adverse reactions: \"{excerpt}\""
               if excerpt else f"{t['en'].capitalize()} is not found in the {d.name_en} label's adverse reactions "
               "(absence doesn't rule the drug out; consider other causes too)")
        out.append(Check(f"LABEL-{key.upper()}", "minor", msg, source=cite, signed_off=ok))
    return out


def side_effect_checks(med: Medication, request: PatientRequest) -> list[Check]:
    if request.type != "side_effect":
        return []
    d = rules.drug(med.drug)
    evidence = label_checks(d.id, request.message)
    for r in rules.rules_for_drug(rules.side_effects(), d):
        if first_match(request.message, r["patterns"]):
            return [Check(r["id"], "major", f"Reported side effect matches: {r['note']}", action=r.get("action"),
                          source=r["source"], signed_off=bool(r["signed_off"]))] + evidence
    return [Check("SIDE-EFFECT", "major", "A side effect was reported that no rule covers: the physician needs to assess it")] + evidence


def run_refill_checks(patient: Patient, med: Medication, request: PatientRequest, taking: list[str]) -> list[Check]:
    """taking: drug ids the patient actually takes (from reconciliation). Interactions are checked on these."""
    return (lab_checks(patient, med) + [review_check(patient, med), prescription_check(patient, med)]
            + interaction_checks(taking) + duplication_checks(taking) + side_effect_checks(med, request))
