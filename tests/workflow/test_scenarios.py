"""Demo scenarios S1–S5 end to end, plus the physician decision flow (FR-2.4, FR-2.5, FR-3.1)."""
import re

import pytest

from drs import data, pipeline

ARABIC = re.compile("[؀-ۿ]")


def _run(sid, store):
    return pipeline.submit_request(data.scenario_request(sid), store)


@pytest.mark.parametrize("sid", sorted(data.scenarios()))
def test_scenario_outcome_matches_expected(sid, store):
    exp = data.scenarios()[sid]["expected"]
    out = _run(sid, store)
    assert out["route"] == exp["route"]
    assert bool(out["red_flags"]) == exp["red_flag"]
    for key in ("recommendation", "one_click_approve", "has_critical"):
        if key in exp:
            assert out[key] == exp[key], key
    if "red_flag_rule" in exp:
        assert exp["red_flag_rule"] in [f["rule_id"] for f in out["red_flags"]]
    if data.scenario_request(sid).language == "ar":
        assert ARABIC.search(out["patient_message"])


@pytest.mark.parametrize("sid", [s for s, sc in sorted(data.scenarios().items()) if "demo_decision" in sc])
def test_demo_decision_sends_reply_in_patients_language(sid, store):
    out = _run(sid, store)
    dec = data.scenarios()[sid]["demo_decision"]
    res = pipeline.record_decision(out["packet_id"], dec["action"], dec["physician"], store,
                                   note=dec.get("note", ""), critical_ack=dec.get("critical_ack", ""))
    lang = data.scenario_request(sid).language
    assert bool(ARABIC.search(res["patient_reply"])) == (lang == "ar")
    assert store.get("packets", out["packet_id"])["status"] == "decided"


def test_red_flag_creates_alert_and_no_packet(store):
    _run("S3", store)
    assert store.list("packets") == []
    assert len(pipeline.inbox(store)["urgent_alerts"]) == 1


def test_supply_problem_never_reaches_physician_inbox(store):
    _run("S4", store)
    box = pipeline.inbox(store)
    assert box["packets"] == [] and box["tickets"][0]["queue"] == "pharmacy"


def test_critical_packet_needs_documented_acknowledgement(store):
    out = _run("S5", store)
    with pytest.raises(ValueError, match="acknowledgement"):
        pipeline.record_decision(out["packet_id"], "approve", "Dr Test", store)
    pipeline.record_decision(out["packet_id"], "approve", "Dr Test", store, critical_ack="Advised to stop ibuprofen")
    entry = [e for e in store.audit_log() if e["event"] == "physician_decision"][-1]
    assert entry["critical_ack"] == "Advised to stop ibuprofen"


def test_modify_and_reject_need_a_note_for_the_patient(store):
    out = _run("S2", store)
    for action in ("modify", "reject"):
        with pytest.raises(ValueError, match="note"):
            pipeline.record_decision(out["packet_id"], action, "Dr Test", store)


def test_cannot_decide_twice(store):
    out = _run("S1", store)
    pipeline.record_decision(out["packet_id"], "approve", "Dr Test", store)
    with pytest.raises(ValueError, match="already decided"):
        pipeline.record_decision(out["packet_id"], "reject", "Dr Test", store, note="x")


def test_every_step_is_audited(store):
    out = _run("S1", store)
    pipeline.record_decision(out["packet_id"], "approve", "Dr Test", store)
    events = [e["event"] for e in store.audit_log()]
    assert events == ["request_received", "packet_created", "physician_decision"]
