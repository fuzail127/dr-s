"""FR-1.4 / NFR-1: the red-flag screen. Runs first, deterministic, and errs toward escalating."""
from __future__ import annotations

from collections.abc import Iterable

from . import rules
from .models import Patient, RedFlagHit
from .text import first_match


def screen(patient: Patient, message: str = "", symptoms: Iterable[str] = ()) -> list[RedFlagHit]:
    """Return every red-flag rule that fires. Rules scoped to drug classes look at the patient's
    whole active list, not just the medication the request is about. If any active medicine is
    outside the rule set, its class is unknown, so every rule applies (fails closed)."""
    classes = {rules.drug(m.drug).drug_class for m in patient.active_meds()}
    widen = bool(patient.unrecognised_meds)
    tapped = set(symptoms)
    hits = []
    for r in rules.red_flags():
        scope = set(r["applies_to"])
        if not widen and "any" not in scope and not (classes & scope):
            continue
        matched = [s for s in r["symptoms"] if s in tapped] or first_match(message, r["patterns"])
        if matched:
            hits.append(RedFlagHit(rule_id=r["id"], label=r["label"], message_key=r["message"],
                                   matched=tuple(matched), signed_off=bool(r["signed_off"])))
    return hits
