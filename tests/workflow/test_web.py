"""The web UI drives the same pipeline as the MCP server: patient request -> packet or alert ->
physician decision -> reply in the patient's language. Each test gets its own state file."""
import pytest
from fastapi.testclient import TestClient

from drs import rules
from drs.web.app import create_app


@pytest.fixture
def client(store):
    return TestClient(create_app(store))


def test_arabic_refill_reaches_the_physician_and_the_reply_comes_back_in_arabic(client, store):
    page = client.get("/patient/P001")
    assert page.status_code == 200 and "ليسينوبريل" in page.text and 'dir="rtl"' in page.text
    sent = client.post("/patient/P001/med/M1", data={"type": "ran_out", "lang": "ar", "a_doses_left": "0",
                                                     "a_still_taking": "yes", "message": "خلص دوائي"})
    assert rules.message("sent_to_doctor", "ar", drug="ليسينوبريل") in sent.text
    [pkt] = store.list("packets")
    assert pkt["request"]["answers"] == {"doses_left": 0, "still_taking": True}
    assert pkt["recommendation"]["one_click_approve"] is True
    assert pkt["id"] in client.get("/inbox").text
    done = client.post(f"/inbox/packet/{pkt['id']}", data={"action": "approve", "physician": "Dr. Test"})
    assert done.status_code == 200 and "Dr. Test" in done.text
    assert rules.message("refill_sent", "ar", drug="ليسينوبريل", physician="Dr. Test") in client.get("/patient/P001").text


def test_tapped_symptom_is_an_emergency_without_any_text(client, store):
    sent = client.post("/patient/P002/med/M1", data={"type": "ran_out", "lang": "en", "symptoms": ["chest_pain"]})
    assert "tel:997" in sent.text and store.list("packets") == []
    [alert] = store.list("alerts")
    assert alert["id"] in client.get("/inbox").text
    client.post(f"/inbox/close/{alert['id']}", data={"note": "called the patient"})
    assert store.get("alerts", alert["id"])["status"] == "closed"
    assert alert["id"] not in client.get("/inbox").text


def test_critical_packet_refuses_approval_without_acknowledgement(client, store):
    client.post("/demo/S5")
    [pkt] = store.list("packets")
    refused = client.post(f"/inbox/packet/{pkt['id']}", data={"action": "approve", "physician": "Dr. Test",
                                                                "note": "keep what I typed"})
    assert refused.status_code == 400 and "acknowledgement" in refused.text and "keep what I typed" in refused.text
    assert store.get("packets", pkt["id"])["status"] == "pending"
    client.post(f"/inbox/packet/{pkt['id']}", data={"action": "approve", "physician": "Dr. Test",
                                                    "critical_ack": "INR ordered; stop ibuprofen"})
    assert store.get("packets", pkt["id"])["decision"]["critical_ack"] == "INR ordered; stop ibuprofen"


def test_supply_problem_goes_to_pharmacy_unless_there_is_no_prescription(client, store):
    client.post("/patient/P004/med/M1", data={"type": "not_received", "lang": "ar", "a_pharmacy_said": "out_of_stock"})
    [ticket] = store.list("tickets")
    assert ticket["queue"] == "pharmacy" and store.list("packets") == []
    client.post("/patient/P004/med/M1", data={"type": "not_received", "lang": "ar", "a_pharmacy_said": "no_prescription"})
    assert len(store.list("packets")) == 1  # the physician has to renew it


def test_reconciliation_answers_reach_the_packet(client, store):
    client.post("/patient/P005/med/M1", data={"type": "ran_out", "lang": "en", "other_meds": ["ibuprofen"],
                                              "not_taking": ["M2"]})
    [pkt] = store.list("packets")
    assert pkt["recommendation"]["has_critical"] is True  # warfarin + ibuprofen


def test_bad_input_is_an_error_page_not_a_crash(client):
    assert client.get("/patient/NOPE").status_code == 404
    assert client.get("/inbox/packet/PKT-9999").status_code == 404
    assert client.post("/patient/P001/med/M1", data={"type": "made_up"}).status_code == 400
    assert client.post("/inbox/close/PKT-0001", data={}).status_code == 400


def test_reset_keeps_the_old_state(client, store):
    client.post("/demo/S1")
    client.post("/reset")
    assert store.list("packets") == []
    assert list(store.path.parent.glob("state-*.json"))


def test_hosted_copy_needs_the_shared_password(store, monkeypatch):
    monkeypatch.setenv("DRS_DEMO_PASSWORD", "s3cret")
    hosted = TestClient(create_app(store))
    assert hosted.get("/").status_code == 401
    assert hosted.get("/inbox", auth=("anyone", "wrong")).status_code == 401
    assert hosted.get("/inbox", auth=("anyone", "s3cret")).status_code == 200
    assert hosted.get("/static/app.css").status_code == 401
    assert hosted.get("/healthz").status_code == 200  # the host's health check stays open
