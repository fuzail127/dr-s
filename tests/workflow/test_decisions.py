"""The physician's decision options: how long an approved refill lasts, and booking an appointment in
the same step (rules/decisions.yaml). Synthetic scenario patients only."""
import pytest
from fastapi.testclient import TestClient

from drs import data, decide, pipeline, rules
from drs.web.app import create_app


def _packet(sid, store):
    return pipeline.submit_request(data.scenario_request(sid), store)["packet_id"]


def test_approve_uses_the_default_supply_and_tells_the_patient(store):
    res = pipeline.record_decision(_packet("S1", store), "approve", "Dr Test", store)
    default = rules.decisions()["supply"]["default_days"]
    assert res["supply_days"] == default and res["appointment"] is None
    assert rules.message("supply_days", "ar", days=str(default)) in res["patient_reply"]  # S1 is in Arabic


@pytest.mark.parametrize("days", [60, 45])
def test_physician_picks_the_refill_length(store, days):
    pid = _packet("S1", store)
    res = pipeline.record_decision(pid, "approve", "Dr Test", store, supply_days=days)
    assert store.get("packets", pid)["decision"]["supply_days"] == days and str(days) in res["patient_reply"]
    assert store.audit_log()[-1]["supply_days"] == days


@pytest.mark.parametrize("days", [0, 3, 1000, "30", True])
def test_refill_length_outside_the_allowed_range_is_refused(store, days):
    pid = _packet("S1", store)
    with pytest.raises(ValueError, match="Refill length"):
        pipeline.record_decision(pid, "approve", "Dr Test", store, supply_days=days)
    assert store.get("packets", pid)["status"] == "pending"


def test_no_supply_on_a_decision_that_issues_no_medicine(store):
    with pytest.raises(ValueError, match="issues no medicine"):
        pipeline.record_decision(_packet("S1", store), "reject", "Dr Test", store, note="see me first", supply_days=30)


def test_approve_and_book_an_appointment_in_one_step(store):
    pid = _packet("S1", store)
    res = pipeline.record_decision(pid, "approve", "Dr Test", store, supply_days=90, appointment="2_weeks")
    [ticket] = [t for t in store.list("tickets") if t["request_type"] == "book_appointment"]
    assert ticket["queue"] == "care_team" and ticket["packet_id"] == pid and ticket["answers"]["within_days"] == 14
    assert res["appointment_ticket"] == ticket["id"]
    window_ar = rules.decisions()["appointment_windows"]["2_weeks"]["ar"]
    assert window_ar in res["patient_reply"] and "90" in res["patient_reply"]  # one combined reply, in Arabic


def test_book_appointment_always_books_with_the_default_window(store):
    res = pipeline.record_decision(_packet("S1", store), "book_appointment", "Dr Test", store)
    assert res["appointment"] == rules.decisions()["default_window"] and res["supply_days"] is None
    assert res["reply_key"] == "book_visit_window"


def test_unknown_appointment_window_is_refused(store):
    with pytest.raises(ValueError, match="appointment window"):
        pipeline.record_decision(_packet("S1", store), "approve", "Dr Test", store, appointment="tomorrow")


def test_appointment_is_suggested_when_a_review_is_due(store):
    pkt = {"recommendation": {"action": "refill_as_is", "follow_ups": ["book_review"]}}
    assert decide.suggested_window(pkt) == rules.decisions()["default_window"]
    assert decide.suggested_window({"recommendation": {"action": "refill_as_is", "follow_ups": []}}) is None


def test_web_form_custom_length_and_appointment(store):
    client = TestClient(create_app(store))
    pid = _packet("S1", store)
    page = client.get(f"/inbox/packet/{pid}").text
    assert 'name="supply_choice"' in page and 'name="appointment_window"' in page
    done = client.post(f"/inbox/packet/{pid}", data={"action": "approve", "physician": "Dr. Test", "supply_choice": "custom",
                                                    "supply_custom": "45", "appointment_on": "1", "appointment_window": "1_month"})
    dec = store.get("packets", pid)["decision"]
    assert done.status_code == 200 and dec["supply_days"] == 45 and dec["appointment"] == "1_month"
    assert "45 days" in done.text and dec["appointment_ticket"] in done.text


def test_web_form_rejects_a_non_number_and_keeps_what_was_typed(store):
    client = TestClient(create_app(store))
    pid = _packet("S1", store)
    bad = client.post(f"/inbox/packet/{pid}", data={"action": "approve", "physician": "Dr. Test", "supply_choice": "custom",
                                                   "supply_custom": "two months", "note": "kept"})
    assert bad.status_code == 400 and "whole number" in bad.text and "kept" in bad.text
    assert store.get("packets", pid)["status"] == "pending"


def test_decision_options_file_is_consistent():
    cfg = rules.decisions()
    assert cfg["default_window"] in cfg["appointment_windows"]
    for w in cfg["appointment_windows"].values():
        assert w["en"] and w["ar"] and w["days"] > 0


def test_quick_notes_count_as_the_note_and_unknown_ids_are_refused(store):
    from drs import data, pipeline
    out = pipeline.submit_request(data.scenario_request("S1"), store)
    with pytest.raises(ValueError, match="Unknown quick note"):
        decide.record_decision(out["packet_id"], "reject", "Dr. T", store, quick_notes=["made_up"])
    res = decide.record_decision(out["packet_id"], "modify", "Dr. T", store,
                                 quick_notes=["take_every_day"], note="Extra words.")
    lang = store.get("packets", out["packet_id"])["patient"]["language"]
    assert rules.decisions()["quick_notes"]["take_every_day"][lang] in res["patient_reply"]
    assert "Extra words." in res["patient_reply"]


def test_clinic_time_and_waiting_labels():
    from datetime import datetime, timezone
    from drs.web import view
    assert view.local_time("2026-12-09T13:05:00+00:00") == "16:05 Riyadh"
    now = datetime(2026, 12, 9, 16, 5, tzinfo=timezone.utc)
    assert view.waited("2026-12-09T13:05:00+00:00", now) == "3 h"
    assert view.waited("2026-12-09T16:00:00+00:00", now) == "5 min"
