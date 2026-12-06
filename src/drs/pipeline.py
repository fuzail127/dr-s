"""The end-to-end flow:
patient request -> red-flag screen -> routing -> checks -> packet -> physician decision -> patient reply.
Every step is written to the audit log."""
from __future__ import annotations

from . import checks as chk
from . import data, packet, reconcile, recommend, red_flags, routing, rules
from .models import PHYSICIAN_ACTIONS, Patient, PatientRequest
from .store import Store, _now


def submit_request(req: PatientRequest, store: Store, patient: Patient | None = None) -> dict:
    patient = patient or data.get_patient(req.patient_id)
    med = patient.med(req.medication_id)
    d = rules.drug(med.drug)
    drug_name, lang = d.name(req.language), req.language
    store.audit("request_received", patient_id=patient.id, medication=d.id, request_type=req.type, language=lang)

    hits = red_flags.screen(patient, req.message, req.symptoms)  # always first (FR-1.4)
    where = routing.route(patient, req, hits)

    if where == "emergency":
        key = "crisis" if any(h.message_key == "crisis" for h in hits) else "emergency"
        flags = [{"rule_id": h.rule_id, "label": h.label, "matched": list(h.matched), "signed_off": h.signed_off} for h in hits]
        alert_id = store.add("alerts", {"status": "open", "patient_id": patient.id, "patient_name": patient.name_en,
                                        "medication": d.name_en, "message": req.message, "red_flags": flags})
        text = rules.message(key, lang)
        store.send_to_patient(patient.id, text, alert_id)
        store.audit("red_flag_escalated", alert_id=alert_id, rules=[h.rule_id for h in hits])
        return {"route": "emergency", "alert_id": alert_id, "red_flags": flags, "patient_message": text}

    if where in ("pharmacy", "care_team"):
        ticket_id = store.add("tickets", {"status": "open", "queue": where, "patient_id": patient.id,
                                          "patient_name": patient.name_en, "medication": d.name_en,
                                          "request_type": req.type, "message": req.message, "answers": req.answers})
        text = rules.message(f"routed_{where}", lang, drug=drug_name)
        store.send_to_patient(patient.id, text, ticket_id)
        store.audit("routed", ticket_id=ticket_id, queue=where)
        return {"route": where, "ticket_id": ticket_id, "red_flags": [], "patient_message": text}

    recon = reconcile.reconcile(patient, req.reported_other_meds, req.reported_not_taking)
    checks = chk.run_refill_checks(patient, med, req, reconcile.taking_drug_ids(recon)) + reconcile.discrepancy_checks(recon)
    rec = recommend.recommend(checks)
    pkt = packet.build_packet(patient, req, med, checks=checks, recon=recon, labs=chk.relevant_labs(patient, med), rec=rec)
    packet_id = store.add("packets", pkt)
    text = rules.message("sent_to_doctor", lang, drug=drug_name)
    store.send_to_patient(patient.id, text, packet_id)
    store.audit("packet_created", packet_id=packet_id, recommendation=rec["action"], has_critical=rec["has_critical"])
    return {"route": "physician", "packet_id": packet_id, "red_flags": [], "recommendation": rec["action"],
            "one_click_approve": rec["one_click_approve"], "has_critical": rec["has_critical"], "patient_message": text}


_NEEDS_NOTE = {"modify", "reject"}


def record_decision(packet_id: str, action: str, physician: str, store: Store, note: str = "", critical_ack: str = "") -> dict:
    """FR-2.4. The physician decides. Approving a packet with critical checks needs a documented
    acknowledgement, which is stored in the audit trail."""
    if action not in PHYSICIAN_ACTIONS:
        raise ValueError(f"Unknown action {action!r}; expected one of {PHYSICIAN_ACTIONS}")
    pkt = store.get("packets", packet_id)
    if pkt["status"] != "pending":
        raise ValueError(f"{packet_id} was already decided ({pkt['decision']['action']})")
    rec = pkt["recommendation"]
    if action == "approve" and rec["has_critical"] and not critical_ack.strip():
        raise ValueError("This packet has critical checks: approving needs a documented acknowledgement (critical_ack)")
    changes_med = action == "approve" and rec["action"] in ("change_dose", "switch_drug")
    if (action in _NEEDS_NOTE or changes_med) and not note.strip():
        raise ValueError(f"'{action}' needs a note: it is sent to the patient as the explanation")

    key, text = _reply(pkt, action, physician, note)
    pkt["status"] = "decided"
    pkt["decision"] = {"action": action, "physician": physician, "note": note, "critical_ack": critical_ack,
                       "reply_key": key, "at": _now()}
    store.put("packets", packet_id, pkt)
    store.send_to_patient(pkt["patient"]["id"], text, packet_id)
    store.audit("physician_decision", packet_id=packet_id, action=action, physician=physician,
                ai_recommendation=rec["action"], critical_ack=critical_ack, note=note)
    return {"packet_id": packet_id, "action": action, "reply_key": key, "patient_reply": text}


def _reply(pkt: dict, action: str, physician: str, note: str) -> tuple[str, str]:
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
    return key, rules.message(key, lang, drug=drug, physician=physician, tests=tests, note=note)


def close_item(item_id: str, staff: str, store: Store, note: str = "") -> dict:
    """Mark an urgent alert handled, or a pharmacy or care-team ticket done. Audited."""
    kind = {"ALERT": "alerts", "TKT": "tickets"}.get(item_id.split("-", 1)[0])
    if kind is None:
        raise ValueError(f"{item_id!r} is not an alert or a ticket")
    if not staff.strip():
        raise ValueError("Closing needs the name of the person who handled it")
    item = store.get(kind, item_id)
    if item["status"] != "open":
        raise ValueError(f"{item_id} is already closed")
    item.update(status="closed", closed_by=staff, close_note=note, closed_at=_now())
    store.put(kind, item_id, item)
    store.audit("item_closed", item_id=item_id, staff=staff, note=note)
    return {"item_id": item_id, "status": "closed"}


def inbox(store: Store) -> dict:
    """The physician's view: urgent alerts first (FR-2.6), then pending packets, then the queues."""
    return {
        "urgent_alerts": [a for a in store.list("alerts") if a["status"] == "open"],
        "packets": [{"id": p["id"], "patient": p["patient"]["name_en"], "medication": p["medication"]["name_en"],
                     "recommendation": p["recommendation"]["action"], "has_critical": p["recommendation"]["has_critical"],
                     "one_click_approve": p["recommendation"]["one_click_approve"]}
                    for p in store.list("packets") if p["status"] == "pending"],
        "tickets": [t for t in store.list("tickets") if t["status"] == "open"],
    }
