"""FR-2.4: the physician's decision on a packet, the refill length, an optional appointment, and the
one combined reply to the patient. Every decision is audited."""
from __future__ import annotations

from . import rules
from .models import PHYSICIAN_ACTIONS
from .store import Store, _now

_NEEDS_NOTE = {"modify", "reject"}
# Recommendations whose approval issues medicine to the patient (so a supply length applies).
_ISSUES_SUPPLY = {"refill_as_is", "refill_and_order_labs", "change_dose", "switch_drug"}


def issues_supply(action: str, recommendation: str) -> bool:
    return action == "modify" or (action == "approve" and recommendation in _ISSUES_SUPPLY)


def books_visit(action: str, recommendation: str) -> bool:
    """These decisions always come with an appointment."""
    return action == "book_appointment" or (action == "approve" and recommendation == "hold_and_book_visit")


def suggested_window(pkt: dict) -> str | None:
    """Pre-tick "also book an appointment" when the packet already asks for a review or a visit."""
    rec, cfg = pkt["recommendation"], rules.decisions()
    if rec["action"] == "hold_and_book_visit" or set(rec["follow_ups"]) & set(cfg.get("suggest_when_follow_up", [])):
        return cfg["default_window"]
    return None


def _supply(action: str, recommendation: str, supply_days: int | None) -> int | None:
    s = rules.decisions()["supply"]
    if not issues_supply(action, recommendation):
        if supply_days:
            raise ValueError(f"'{action}' issues no medicine, so a refill length doesn't apply")
        return None
    days = s["default_days"] if supply_days in (None, "") else supply_days
    if isinstance(days, bool) or not isinstance(days, int) or not s["min_days"] <= days <= s["max_days"]:
        raise ValueError(f"Refill length must be a whole number of days from {s['min_days']} to {s['max_days']}")
    return days


def _window(action: str, recommendation: str, appointment: str | None) -> str | None:
    cfg = rules.decisions()
    if not appointment and books_visit(action, recommendation):
        appointment = cfg["default_window"]
    if appointment and appointment not in cfg["appointment_windows"]:
        raise ValueError(f"Unknown appointment window {appointment!r}; expected one of {list(cfg['appointment_windows'])}")
    return appointment or None


def quick_note_text(ids: list[str], lang: str) -> str:
    """Ticked ready-made notes (rules/decisions.yaml quick_notes) in one language, in the order given."""
    notes = rules.decisions().get("quick_notes") or {}
    unknown = [i for i in ids if i not in notes]
    if unknown:
        raise ValueError(f"Unknown quick note(s) {unknown}; expected some of {list(notes)}")
    return " ".join(notes[i][lang] for i in ids)


def record_decision(packet_id: str, action: str, physician: str, store: Store, note: str = "", critical_ack: str = "",
                    supply_days: int | None = None, appointment: str | None = None,
                    quick_notes: list[str] | None = None) -> dict:
    """Approving a packet with critical checks needs a documented acknowledgement. Approving a refill
    issues `supply_days` of medicine (default from rules/decisions.yaml). `appointment` is a window id
    from rules/decisions.yaml; it creates a booking task in the care-team queue. `quick_notes` are ids
    of ready-made notes: the patient gets them in their own language, ahead of any typed `note`."""
    if action not in PHYSICIAN_ACTIONS:
        raise ValueError(f"Unknown action {action!r}; expected one of {PHYSICIAN_ACTIONS}")
    pkt = store.get("packets", packet_id)
    if pkt["status"] != "pending":
        raise ValueError(f"{packet_id} was already decided ({pkt['decision']['action']})")
    rec = pkt["recommendation"]
    if action == "approve" and rec["has_critical"] and not critical_ack.strip():
        raise ValueError("This packet has critical checks: approving needs a documented acknowledgement (critical_ack)")
    quick = list(dict.fromkeys(quick_notes or []))
    lang = pkt["patient"]["language"]
    patient_note = " ".join(t for t in (quick_note_text(quick, lang), note.strip()) if t)
    record_note = " ".join(t for t in (quick_note_text(quick, "en"), note.strip()) if t)
    changes_med = action == "approve" and rec["action"] in ("change_dose", "switch_drug")
    if (action in _NEEDS_NOTE or changes_med) and not patient_note:
        raise ValueError(f"'{action}' needs a note: it is sent to the patient as the explanation")
    days = _supply(action, rec["action"], supply_days)
    window = _window(action, rec["action"], appointment)

    ticket_id = _book(pkt, packet_id, action, physician, window, store) if window else None
    key, text = _reply(pkt, action, physician, patient_note, days, window)
    pkt["status"] = "decided"
    pkt["decision"] = {"action": action, "physician": physician, "note": record_note, "quick_notes": quick,
                       "critical_ack": critical_ack,
                       "supply_days": days, "appointment": window, "appointment_ticket": ticket_id,
                       "reply_key": key, "at": _now()}
    store.put("packets", packet_id, pkt)
    store.send_to_patient(pkt["patient"]["id"], text, packet_id)
    store.audit("physician_decision", packet_id=packet_id, action=action, physician=physician,
                ai_recommendation=rec["action"], critical_ack=critical_ack, note=record_note, quick_notes=quick,
                supply_days=days, appointment=window, appointment_ticket=ticket_id)
    return {"packet_id": packet_id, "action": action, "reply_key": key, "patient_reply": text,
            "supply_days": days, "appointment": window, "appointment_ticket": ticket_id}


def _book(pkt: dict, packet_id: str, action: str, physician: str, window: str, store: Store) -> str:
    w = rules.decisions()["appointment_windows"][window]
    med = pkt["medication"]["name_en"]
    return store.add("tickets", {
        "status": "open", "queue": "care_team", "patient_id": pkt["patient"]["id"],
        "patient_name": pkt["patient"]["name_en"], "medication": med, "request_type": "book_appointment",
        "message": f"Book an appointment {w['en']} with {physician} ({action.replace('_', ' ')} on {packet_id}, {med})",
        "answers": {"window": window, "within_days": w["days"]}, "packet_id": packet_id})


def _reply(pkt: dict, action: str, physician: str, note: str, days: int | None, window: str | None) -> tuple[str, str]:
    lang = pkt["patient"]["language"]
    drug = pkt["medication"]["name_ar" if lang == "ar" else "name_en"]
    tests = ", ".join(rules.lab_name(f.split(":", 1)[1]) for f in pkt["recommendation"]["follow_ups"]
                      if f.startswith("order_labs:")) or "as advised"
    rec = pkt["recommendation"]["action"]
    if action == "approve":
        key = {"refill_as_is": "refill_sent", "refill_and_order_labs": "refill_sent_labs",
               "change_dose": "med_changed", "switch_drug": "med_changed", "hold_and_book_visit": "book_visit"}[rec]
    else:
        key = {"modify": "med_changed", "order_labs": "labs_ordered", "book_appointment": "book_visit",
               "reject": "request_declined"}[action]
    when = rules.decisions()["appointment_windows"][window][lang] if window else ""
    if key == "book_visit" and window:
        key = "book_visit_window"
    fmt = {"drug": drug, "physician": physician, "tests": tests, "note": note, "window": when}
    parts = [rules.message(key, lang, **fmt)]
    if days:
        parts.append(rules.message("supply_days", lang, days=str(days)))
    if window and key != "book_visit_window":
        parts.append(rules.message("appointment_added", lang, **fmt))
    return key, " ".join(parts)
