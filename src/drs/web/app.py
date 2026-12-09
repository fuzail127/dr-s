"""Thin web UI, function first: the patient chat (FR-1) and the physician inbox (FR-2).

Every action calls the same pipeline as the MCP server, and both use var/state.json, so a request
made through Claude Desktop shows up in this inbox too. Local demo only: no login, synthetic data.
"""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .. import data, pipeline, rules
from .. import decide as decisions
from ..models import LANGUAGES, PHYSICIAN_ACTIONS, SEVERITY_ORDER, PatientRequest
from ..rules import RuleError
from ..store import Store
from . import forms, integration, skins, view
from .access import PasswordGate

HERE = Path(__file__).parent
TEMPLATES = Jinja2Templates(directory=HERE / "templates")
DEMO_PHYSICIAN = "Dr. Demo"


def _follow_up(code: str) -> str:
    """'order_labs:inr' -> 'order INR'; 'book_review' -> 'book review'."""
    kind, _, arg = code.partition(":")
    return f"order {rules.lab_name(arg)}" if kind == "order_labs" else kind.replace("_", " ")


TEMPLATES.env.globals.update(follow_up=_follow_up, icon=view.icon, strength=view.strength,
                             dosage_form=view.dosage_form, lab_chart=view.lab_chart, lab_name=rules.lab_name,
                             local_time=view.local_time, waited=view.waited)
PHYSICIAN_COOKIE = "drs_physician"  # remembers the name typed on the last decision (demo only, not auth)


def _supply_days(fields: dict) -> int | None:
    """30 / 60 / 90 from the radio buttons, or the physician's own number. Blank means the default."""
    raw = fields["supply_custom"] if fields["supply_choice"] == "custom" else fields["supply_choice"]
    raw = raw.strip()
    if not raw:
        return None
    if not raw.isdigit():
        raise ValueError("Refill length must be a whole number of days")
    return int(raw)


def _packet_order(p: dict) -> tuple:
    rec = p["recommendation"]
    return (not rec["has_critical"], rec["one_click_approve"], p["created_at"])


def create_app(store: Store | None = None) -> FastAPI:
    app = FastAPI(title="Dr S (synthetic demo)", docs_url=None, redoc_url=None, openapi_url=None)
    st = store or Store()
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    if password := os.environ.get("DRS_DEMO_PASSWORD"):  # hosted copy: one shared password
        app.add_middleware(PasswordGate, password=password)

    def page(request: Request, name: str, status: int = 200, **ctx) -> HTMLResponse:
        return TEMPLATES.TemplateResponse(request, name, ctx, status_code=status)

    def chat_ctx(patient_id: str, lang: str | None, skin: dict = skins.APP) -> dict:
        p = data.get_patient(patient_id)
        lang = lang if lang in LANGUAGES else p.language
        chat = rules.patient_chat()
        return {"p": p, "lang": lang, "chat": chat, "t": {k: v[lang] for k, v in chat["ui"].items()},
                "drug": lambda m: rules.drug(m.drug), "skin": skin}

    @app.exception_handler(KeyError)
    async def not_found(request: Request, exc: KeyError):
        return page(request, "error.html", 404, message=exc.args[0] if exc.args else "Not found")

    @app.exception_handler(ValueError)
    async def bad_request(request: Request, exc: ValueError):
        return page(request, "error.html", 400, message=str(exc))

    @app.get("/healthz")
    def healthz() -> dict:
        return {"ok": True}

    @app.get("/")
    def home(request: Request):
        return page(request, "home.html", scenarios=sorted(data.scenarios().items()))

    @app.post("/demo/{scenario_id}")
    def play_scenario(scenario_id: str):
        out = pipeline.submit_request(data.scenario_request(scenario_id), st)
        target = f"/inbox/packet/{out['packet_id']}" if out["route"] == "physician" else "/inbox"
        return RedirectResponse(target, status_code=303)

    @app.post("/reset")
    def reset():
        st.archive()
        return RedirectResponse("/", status_code=303)

    # ---- patient side --------------------------------------------------------------------
    @app.get("/patient")
    def patient_list(request: Request, q: str = ""):
        titles = {sc["patient"]["id"]: sc["title"] for sc in data.scenarios().values()}
        found = [p for p in data.patients().values() if q.lower() in f"{p.id} {p.name_en} {p.name_ar}".lower()]
        return page(request, "patients.html", q=q, patients=found[:40], total=len(found), titles=titles)

    @app.get("/patient/{patient_id}")
    def patient_home(request: Request, patient_id: str, lang: str | None = None):
        ctx = chat_ctx(patient_id, lang)
        messages = list(reversed(st.outbox(patient_id)))
        return page(request, "patient.html", messages=messages, **ctx)

    def request_form(request: Request, patient_id: str, med_id: str, lang: str | None, rtype: str, skin: dict):
        ctx = chat_ctx(patient_id, lang, skin)
        med = ctx["p"].med(med_id)
        others = [d for d in rules.drugs().values() if d.otc and d.id not in {m.drug for m in ctx["p"].active_meds()}]
        rtype = rtype if rtype in ctx["chat"]["request_types"] else ""
        return page(request, "request.html", med=med, rtype=rtype, others=others, f={}, **ctx)

    async def send_request(request: Request, patient_id: str, med_id: str, skin: dict):
        form = await request.form()
        ctx = chat_ctx(patient_id, str(form.get("lang", "")), skin)
        rtype = str(form.get("type", ""))
        med = ctx["p"].med(med_id)
        if rtype not in ctx["chat"]["request_types"]:
            raise ValueError(f"Unknown request type {rtype!r}")
        screened = forms.symptom_answer(ctx["p"], form)
        if screened == "unanswered":  # FR-1.4: the patient answers the emergency question before sending
            others = [d for d in rules.drugs().values() if d.otc and d.id not in {m.drug for m in ctx["p"].active_meds()}]
            return page(request, "request.html", 400, med=med, rtype=rtype, others=others, f=forms.kept(form),
                        error=ctx["t"]["answer_symptoms"], **ctx)
        answers = forms.answers(rtype, form)
        if screened == "none":
            answers["emergency_symptoms"] = "none (patient ticked None of these)"
        req = PatientRequest(patient_id=patient_id, medication_id=med_id, type=rtype, language=ctx["lang"],
                             message=str(form.get("message", "")).strip(), symptoms=form.getlist("symptoms"),
                             answers=answers, reported_other_meds=form.getlist("other_meds"),
                             reported_not_taking=form.getlist("not_taking"))
        out = pipeline.submit_request(req, st)
        return page(request, "sent.html", out=out, med=med, **ctx)

    @app.get("/patient/{patient_id}/med/{med_id}")
    def app_request_form(request: Request, patient_id: str, med_id: str, lang: str | None = None, type: str = ""):
        return request_form(request, patient_id, med_id, lang, type, skins.APP)

    @app.post("/patient/{patient_id}/med/{med_id}")
    async def app_send_request(request: Request, patient_id: str, med_id: str):
        return await send_request(request, patient_id, med_id, skins.APP)

    # ---- physician side ------------------------------------------------------------------
    def queues() -> dict:
        """Everything the inbox rail counts: open alerts, pending packets, open tickets per queue, decided."""
        packets = st.list("packets")
        tickets = [t for t in st.list("tickets") if t["status"] == "open"]
        return {"alerts": [a for a in st.list("alerts") if a["status"] == "open"],
                "pending": sorted((p for p in packets if p["status"] == "pending"), key=_packet_order),
                "decided": sorted((p for p in packets if p["status"] != "pending"),
                                  key=lambda p: p["decision"]["at"], reverse=True)[:10],
                "pharmacy": [t for t in tickets if t["queue"] == "pharmacy"],
                "care_team": [t for t in tickets if t["queue"] != "pharmacy"]}

    @app.get("/inbox")
    def inbox(request: Request):
        return page(request, "inbox.html", q=queues())

    def packet_page(request: Request, packet_id: str, status: int = 200, template: str = "packet.html",
                    **extra) -> HTMLResponse:
        pkt = st.get("packets", packet_id)
        reply = next((m["text"] for m in reversed(st.outbox(pkt["patient"]["id"])) if m["ref"] == packet_id), None)
        q = queues()
        next_pkt = next((p for p in q["pending"] if p["id"] != packet_id), None)  # same order as the inbox
        return page(request, template, status, pkt=pkt, actions=PHYSICIAN_ACTIONS, reply=reply,
                    decision_cfg=rules.decisions(), suggested_window=decisions.suggested_window(pkt),
                    issues_supply=decisions.issues_supply("approve", pkt["recommendation"]["action"]),
                    severity_order=SEVERITY_ORDER, q=q, next_pkt=next_pkt,
                    physician=request.cookies.get(PHYSICIAN_COOKIE) or DEMO_PHYSICIAN, **extra)

    @app.get("/inbox/packet/{packet_id}")
    def show_packet(request: Request, packet_id: str):
        return packet_page(request, packet_id)

    async def decide(request: Request, packet_id: str, base: str = "/inbox", template: str = "packet.html"):
        form = await request.form()
        fields = {k: str(form.get(k, "")) for k in ("action", "physician", "note", "critical_ack", "supply_choice",
                                                    "supply_custom", "appointment_on", "appointment_window")}
        try:
            pipeline.record_decision(packet_id, fields["action"], fields["physician"] or DEMO_PHYSICIAN, st,
                                     note=fields["note"], critical_ack=fields["critical_ack"],
                                     supply_days=_supply_days(fields) if decisions.issues_supply(
                                         fields["action"], st.get("packets", packet_id)["recommendation"]["action"]) else None,
                                     appointment=fields["appointment_window"] if fields["appointment_on"] else None,
                                     quick_notes=form.getlist("quick_notes"))
        except ValueError as exc:  # missing note or acknowledgement: show it, keep what was typed
            fields["quick_notes"] = form.getlist("quick_notes")
            return packet_page(request, packet_id, 400, template=template, error=str(exc), form=fields)
        done = RedirectResponse(f"{base}/packet/{packet_id}", status_code=303)
        if fields["physician"].strip():
            done.set_cookie(PHYSICIAN_COOKIE, fields["physician"].strip()[:80], max_age=30 * 86400,
                            httponly=True, samesite="lax")
        return done

    @app.post("/inbox/packet/{packet_id}")
    async def inbox_decide(request: Request, packet_id: str):
        return await decide(request, packet_id)

    @app.post("/inbox/close/{item_id}")
    async def close(request: Request, item_id: str):
        form = await request.form()
        try:
            pipeline.close_item(item_id, str(form.get("staff", "")) or DEMO_PHYSICIAN, st, note=str(form.get("note", "")))
        except ValueError as exc:
            return page(request, "error.html", 400, message=str(exc))
        back = str(form.get("next", ""))
        return RedirectResponse(back if back.startswith("/") and not back.startswith("//") else "/inbox", status_code=303)

    integration.register(app, st, page=page, chat_ctx=chat_ctx, queues=queues, packet_page=packet_page,
                         request_form=request_form, send_request=send_request, decide=decide)
    rules.patient_chat()  # fail at startup, not mid-demo, if the chat file doesn't match the rules
    return app


def main() -> None:
    import uvicorn
    try:
        app = create_app()
    except RuleError as exc:
        raise SystemExit(f"Rule files are inconsistent: {exc}") from exc
    host = os.environ.get("DRS_HOST", "127.0.0.1")  # a host sets 0.0.0.0; PORT is the usual hosting variable
    if host not in ("127.0.0.1", "localhost") and not os.environ.get("DRS_DEMO_PASSWORD"):
        print("Warning: serving beyond this machine with no DRS_DEMO_PASSWORD: anyone with the link can use it")
    uvicorn.run(app, host=host, port=int(os.environ.get("DRS_PORT") or os.environ.get("PORT") or "8000"))
