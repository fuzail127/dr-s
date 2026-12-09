"""MCP server (D-3): exposes the deterministic engine as tools for any MCP client, such as
Claude Desktop. The model handles the conversation; these tools hold the logic. State lives in
var/ (override with DRS_VAR_DIR)."""
from __future__ import annotations

import functools

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError  # MCP Python SDK v2 (FastMCP was renamed)

from . import checks, data, pipeline, reconcile, red_flags, rules
from .models import PatientRequest
from .packet import reference, render
from .rules import RuleError
from .store import Store

INSTRUCTIONS = """You are the Dr S medication assistant (synthetic demo data only).
Hard rules:
1. On EVERY patient message, call screen_red_flags (or submit_request, which screens first) before
   anything else. If anything fires, tell the patient the emergency message exactly as returned and stop.
   You may escalate a case the screen missed, but you never decide that something is NOT an emergency.
2. You never make clinical decisions, change doses or promise refills. Only a physician decides,
   through record_decision.
3. Let the patient choose the medication from list_medications. Don't guess drug names.
4. Reply in the patient's language (Arabic or English). Quote tool messages; don't invent facts.
For physicians: list_inbox, then get_packet, then record_decision."""

mcp = MCPServer("drs", instructions=INSTRUCTIONS)
_store = Store()


def tool(fn):
    """Register a tool. Expected failures (unknown ids, missing note or acknowledgement) reach the
    model with their reason, so the assistant can tell the user what to fix."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (ValueError, KeyError, RuleError) as exc:
            raise ToolError(exc.args[0] if exc.args else str(exc)) from exc
    return mcp.tool()(wrapper)


@tool
def list_patients(query: str = "", limit: int = 25) -> list[dict]:
    """Synthetic patients: the demo scenarios first, then any imported from Synthea. query filters by
    id or name; limit caps the list (an import can hold thousands of patients)."""
    titles = {sc["patient"]["id"]: (sid, sc["title"]) for sid, sc in data.scenarios().items()}
    out = []
    for p in data.patients().values():
        if query and query.lower() not in f"{p.id} {p.name_en} {p.name_ar}".lower():
            continue
        sid, title = titles.get(p.id, (None, None))
        out.append({"patient_id": p.id, "name_en": p.name_en, "name_ar": p.name_ar, "language": p.language,
                    "source": p.source, "scenario": sid, "title": title, "active_meds": len(p.active_meds()),
                    "meds_outside_rule_set": len(p.unrecognised_meds)})
        if len(out) >= limit:
            break
    return out


@tool
def list_medications(patient_id: str) -> list[dict]:
    """The patient's active medication cards (FR-1.1): English and Arabic names, dose, brands."""
    p = data.get_patient(patient_id)
    out = []
    for m in p.active_meds():
        d = rules.drug(m.drug)
        out.append({"medication_id": m.id, "name_en": d.name_en, "name_ar": d.name_ar, "dose": m.dose,
                    "brands": list(d.brands), "class": d.drug_class, **reference(d.id)})
    return out


@tool
def screen_red_flags(patient_id: str, message: str = "", symptoms: list[str] | None = None) -> dict:
    """Deterministic emergency screen (FR-1.4). Run it on every patient message."""
    hits = red_flags.screen(data.get_patient(patient_id), message, symptoms or [])
    lang = data.get_patient(patient_id).language
    key = "crisis" if any(h.message_key == "crisis" for h in hits) else "emergency"
    return {"red_flag": bool(hits), "rules": [h.__dict__ for h in hits],
            "patient_message": rules.message(key, lang) if hits else None}


@tool
def get_relevant_labs(patient_id: str, medication_id: str) -> list[dict]:
    """Only the labs that matter for this drug, with dates and trend."""
    p = data.get_patient(patient_id)
    return checks.relevant_labs(p, p.med(medication_id))


@tool
def reconcile_medications(patient_id: str, reported_other_meds: list[str] | None = None,
                          reported_not_taking: list[str] | None = None) -> list[dict]:
    """Compare the record, the dispensing history and the patient's report. reported_other_meds are
    drug ids from rules/drugs.yaml; reported_not_taking are medication ids."""
    return reconcile.reconcile(data.get_patient(patient_id), reported_other_meds or [], reported_not_taking or [])


@tool
def submit_request(patient_id: str, medication_id: str, request_type: str, message: str = "",
                   language: str = "en", symptoms: list[str] | None = None, answers: dict | None = None,
                   reported_other_meds: list[str] | None = None, reported_not_taking: list[str] | None = None) -> dict:
    """Run the full flow for a patient request. request_type: ran_out | side_effect | not_received | question.
    Returns the route (emergency | physician | pharmacy | care_team) and the exact message to show the patient."""
    req = PatientRequest(patient_id=patient_id, medication_id=medication_id, type=request_type, language=language,
                         message=message, symptoms=symptoms or [], answers=answers or {},
                         reported_other_meds=reported_other_meds or [], reported_not_taking=reported_not_taking or [])
    return pipeline.submit_request(req, _store)


@tool
def list_inbox() -> dict:
    """The physician's inbox: urgent alerts first, then pending packets, then the pharmacy and care-team queues."""
    return pipeline.inbox(_store)


@tool
def get_packet(packet_id: str) -> dict:
    """A ready-to-decide packet, as data plus a plain-text rendering."""
    pkt = _store.get("packets", packet_id)
    return {"text": render(packet_id, pkt), "packet": pkt}


@tool
def record_decision(packet_id: str, action: str, physician: str, note: str = "", critical_ack: str = "",
                    supply_days: int | None = None, appointment: str | None = None,
                    quick_notes: list[str] | None = None) -> dict:
    """PHYSICIAN ONLY. action: approve | modify | order_labs | book_appointment | reject.
    Critical packets need critical_ack; modify and reject need a note (it is sent to the patient).
    quick_notes: ids of ready-made notes from rules/decisions.yaml (blood_test_first, dose_lowered_kidney,
    switched_side_effect, stop_ibuprofen, review_in_clinic, take_every_day, supply_enough). The patient gets
    them in their own language; a typed note is sent exactly as written. Either satisfies "needs a note".
    supply_days: how many days of medicine an approved refill covers (default and allowed range in
    rules/decisions.yaml; only for decisions that issue medicine).
    appointment: also book a visit, as a window id: 1_week | 2_weeks | 1_month | 3_months."""
    return pipeline.record_decision(packet_id, action, physician, _store, note=note, critical_ack=critical_ack,
                                    supply_days=supply_days, appointment=appointment, quick_notes=quick_notes)


@tool
def close_item(item_id: str, staff: str, note: str = "") -> dict:
    """CARE TEAM / PHARMACY. Mark an urgent alert (ALERT-…) handled or a queue ticket (TKT-…) done."""
    return pipeline.close_item(item_id, staff, _store, note=note)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
