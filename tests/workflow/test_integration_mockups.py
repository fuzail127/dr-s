"""The integration mock-ups (D-29): the EHR-tethered patient portal (/portal) and the EHR-style physician
workspace (/ehr) drive the same pipeline as the Wasl app. Synthetic scenario patients only."""
import pytest
from fastapi.testclient import TestClient

from drs import rules
from drs.web.app import create_app
from drs.web.skins import PORTAL

MOCKUP = "Illustrative only"


@pytest.fixture
def client(store):
    return TestClient(create_app(store))


@pytest.mark.parametrize("path", ["/portal", "/portal/P001", "/portal/P001/medications", "/portal/P001/messages",
                                  "/portal/P001/results", "/portal/P001/appointments", "/portal/P001/med/M1?type=ran_out",
                                  "/ehr", "/ehr?folder=alerts", "/ehr?folder=pharmacy", "/ehr?folder=scheduling",
                                  "/ehr?folder=done"])
def test_every_mockup_page_loads_and_says_it_is_a_mockup(client, path):
    r = client.get(path)
    assert r.status_code == 200 and MOCKUP in r.text


def test_unknown_portal_page_is_a_404(client):
    assert client.get("/portal/P001/billing").status_code == 404


def test_portal_to_ehr_to_portal(client, store):
    sent = client.post("/portal/P001/med/M1", data={"type": "ran_out", "lang": "ar", "a_doses_left": "0",
                                                    "no_symptoms": "1"})
    assert sent.status_code == 200 and MOCKUP in sent.text  # the confirmation renders inside the portal
    [pkt] = store.list("packets")
    assert pkt["id"] in client.get("/ehr").text
    chart = client.get(f"/ehr/packet/{pkt['id']}").text
    assert "SMART on FHIR" in chart and "MRN" in chart and 'name="supply_choice"' in chart
    done = client.post(f"/ehr/packet/{pkt['id']}", data={"action": "approve", "physician": "Dr. Test", "supply_choice": "90",
                                                         "appointment_on": "1", "appointment_window": "1_month"},
                       follow_redirects=False)
    assert done.status_code == 303 and done.headers["location"] == f"/ehr/packet/{pkt['id']}"
    dec = store.get("packets", pkt["id"])["decision"]
    assert dec["supply_days"] == 90 and dec["appointment"] == "1_month"
    home = client.get("/portal/P001?lang=ar").text
    assert rules.decisions()["appointment_windows"]["1_month"]["ar"] in home and PORTAL["text"]["appt_requested"]["ar"] in home
    assert "90" in client.get("/portal/P001/messages?lang=ar").text


def test_ehr_decision_error_stays_in_the_ehr_view(client, store):
    client.post("/portal/P001/med/M1", data={"type": "ran_out", "lang": "en", "a_doses_left": "0", "no_symptoms": "1"})
    [pkt] = store.list("packets")
    bad = client.post(f"/ehr/packet/{pkt['id']}", data={"action": "reject", "physician": "Dr. Test"})
    assert bad.status_code == 400 and "SMART on FHIR" in bad.text and store.get("packets", pkt["id"])["status"] == "pending"


def test_red_flag_in_the_portal_shows_the_emergency_screen_and_an_ehr_alert(client, store):
    sent = client.post("/portal/P002/med/M1", data={"type": "ran_out", "lang": "en", "symptoms": ["chest_pain"]})
    assert "tel:997" in sent.text and MOCKUP in sent.text
    [alert] = store.list("alerts")
    assert alert["patient_name"] in client.get("/ehr?folder=alerts").text
    closed = client.post(f"/inbox/close/{alert['id']}", data={"note": "called", "next": "/ehr?folder=alerts"},
                         follow_redirects=False)
    assert closed.headers["location"] == "/ehr?folder=alerts"


def test_close_never_redirects_off_site(client, store):
    client.post("/portal/P002/med/M1", data={"type": "ran_out", "lang": "en", "symptoms": ["chest_pain"]})
    [alert] = store.list("alerts")
    out = client.post(f"/inbox/close/{alert['id']}", data={"note": "x", "next": "//evil.example"}, follow_redirects=False)
    assert out.headers["location"] == "/inbox"


def test_portal_text_has_both_languages():
    for key, text in PORTAL["text"].items():
        assert text["en"] and text["ar"], key
