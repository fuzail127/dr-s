"""The end-to-end flow:
patient request -> red-flag screen -> routing -> checks -> packet -> physician decision -> patient reply.
Every step is written to the audit log."""
from __future__ import annotations

from . import checks as chk
from . import data, packet, reconcile, recommend, red_flags, routing, rules
from .decide import record_decision  # noqa: F401  (re-exported: MCP, web and CLI call pipeline.record_decision)
from .models import Patient, PatientRequest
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
