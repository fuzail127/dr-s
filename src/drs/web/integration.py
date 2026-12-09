"""Integration mock-ups (D-29): the same engine shown inside an EHR-style physician workspace (/ehr) and
an EHR-tethered patient portal (/portal). Illustrative only, not a real EHR or portal product.
Every action goes through the same handlers as the Wasl app, so state, rules and audit are shared."""
from __future__ import annotations

from fastapi import FastAPI, Request

from .. import data, rules
from ..store import Store
from . import skins

EHR_FOLDERS = {  # folder id -> (label, queue key in queues())
    "rx": ("Rx requests (Wasl)", "pending"),
    "alerts": ("Urgent patient alerts", "alerts"),
    "pharmacy": ("Pharmacy pool", "pharmacy"),
    "scheduling": ("Care team and scheduling", "care_team"),
    "done": ("Completed by me", "decided"),
}


def _appointments(st: Store, patient_id: str) -> list[dict]:
    return [t for t in st.list("tickets") if t["patient_id"] == patient_id and t["request_type"] == "book_appointment"]


def register(app: FastAPI, st: Store, *, page, chat_ctx, queues, packet_page, request_form, send_request, decide) -> None:
    common = {"mockup_note": skins.MOCKUP_NOTE}

    # ---- physician: EHR-style workspace ------------------------------------------------
    @app.get("/ehr")
    def ehr_inbox(request: Request, folder: str = "rx"):
        folder = folder if folder in EHR_FOLDERS else "rx"
        return page(request, "ehr_inbox.html", q=queues(), folders=EHR_FOLDERS, folder=folder, **common)

    @app.get("/ehr/packet/{packet_id}")
    def ehr_packet(request: Request, packet_id: str):
        return packet_page(request, packet_id, template="ehr_packet.html", **common)

    @app.post("/ehr/packet/{packet_id}")
    async def ehr_decide(request: Request, packet_id: str):
        return await decide(request, packet_id, base="/ehr", template="ehr_packet.html")

    # ---- patient: EHR-tethered portal --------------------------------------------------
    def portal_ctx(patient_id: str, lang: str | None) -> dict:
        ctx = chat_ctx(patient_id, lang, skins.PORTAL)
        msgs = list(reversed(st.outbox(patient_id)))
        return {**ctx, **common, "messages": msgs, "appointments": _appointments(st, patient_id),
                "windows": rules.decisions()["appointment_windows"]}

    @app.get("/portal")
    def portal_choose(request: Request):
        titles = {sc["patient"]["id"]: sc["title"] for sc in data.scenarios().values()}
        demo = [p for p in data.patients().values() if p.id in titles]
        return page(request, "portal_choose.html", patients=demo, titles=titles, **common)

    @app.get("/portal/{patient_id}")
    def portal_home(request: Request, patient_id: str, lang: str | None = None):
        return page(request, "portal_home.html", section="home", **portal_ctx(patient_id, lang))

    @app.get("/portal/{patient_id}/{section}")
    def portal_section(request: Request, patient_id: str, section: str, lang: str | None = None):
        if section not in ("medications", "messages", "results", "appointments"):
            raise KeyError(f"No portal page {section!r}")
        ctx = portal_ctx(patient_id, lang)
        latest = {}
        for lab in sorted(ctx["p"].labs, key=lambda x: x.date, reverse=True):
            latest.setdefault(lab.test, lab)
        return page(request, f"portal_{section}.html", section=section, latest_labs=list(latest.values()), **ctx)

    @app.get("/portal/{patient_id}/med/{med_id}")
    def portal_request_form(request: Request, patient_id: str, med_id: str, lang: str | None = None, type: str = ""):
        return request_form(request, patient_id, med_id, lang, type, skins.PORTAL)

    @app.post("/portal/{patient_id}/med/{med_id}")
    async def portal_send_request(request: Request, patient_id: str, med_id: str):
        return await send_request(request, patient_id, med_id, skins.PORTAL)
