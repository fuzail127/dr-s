"""The Synthea (FHIR R4) importer: what it keeps, converts, refuses and leaves unknown. The fixture
is hand-written in Synthea's shape (tests/fixtures/synthea_patient.json); no real person."""
import copy
import json
from datetime import date
from pathlib import Path

import pytest

from drs import data, pipeline
from drs.fhir_import import Skip, bundle_patient, import_paths
from drs.models import PatientRequest

FIXTURE = Path(__file__).parents[1] / "fixtures" / "synthea_patient.json"


@pytest.fixture
def bundle():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_active_medicines_mapped_by_ingredient(bundle):
    rec = bundle_patient(bundle)
    meds = {m["drug"]: m for m in rec["medications"]}
    assert set(meds) == {"insulin_lispro", "losartan", "metformin"}  # ibuprofen is completed, so dropped
    assert meds["losartan"]["dose"] == "50 mg (combination product)"  # not read as potassium chloride
    assert meds["insulin_lispro"]["product"].startswith("Insulin Lispro")  # via a Medication resource
    assert rec["unrecognised_meds"] == ["canagliflozin", "hydrochlorothiazide"]


def test_what_synthea_lacks_stays_unknown(bundle):
    for m in bundle_patient(bundle)["medications"]:
        assert m["dispenses"] is None and m["prescription_expires"] is None and m["refills_remaining"] is None
        assert m["last_review"] == "2026-03-10"  # the newest medication reconciliation procedure


def test_labs_converted_to_si_and_unknown_units_skipped(bundle):
    rec = bundle_patient(bundle)
    labs = {(x["test"], x["date"]): x for x in rec["labs"]}
    assert labs[("creatinine", "2026-06-01")]["value"] == pytest.approx(114.92)
    assert labs[("creatinine", "2026-06-01")]["unit"] == "µmol/L"
    assert labs[("ldl", "2026-06-01")]["value"] == pytest.approx(3.10, abs=0.01)
    assert ("creatinine", "2026-01-01") not in labs  # mg/L is not a unit rules/labs.yaml converts
    assert rec["_skipped_units"] == {"creatinine in 'mg/L'": 1}
    assert [x["value"] for x in rec["labs"] if x["test"] == "egfr"] == [52, 61]
    assert {x["test"] for x in rec["labs"]} == {"egfr", "creatinine", "potassium", "hba1c", "ldl"}  # no body weight


def test_patient_details(bundle):
    assert bundle_patient(bundle)["patient"] == {
        "id": "SYN-b7d5c1e2", "name_en": "Layla Haddad", "name_ar": "Layla Haddad", "sex": "F",
        "birth_date": "1958-03-14", "language": "ar", "city": "Boston"}


def test_refuses_anything_synthea_did_not_generate(bundle):
    bundle["entry"][0]["resource"]["text"]["div"] = "<div>Exported from a hospital EHR</div>"
    with pytest.raises(Skip, match="synthetic data only"):
        bundle_patient(bundle)


def test_skips_deceased_and_ignores_hospital_bundles(bundle):
    bundle["entry"][0]["resource"]["deceasedDateTime"] = "2025-01-01T00:00:00Z"
    with pytest.raises(Skip, match="deceased"):
        bundle_patient(bundle)
    assert bundle_patient({"resourceType": "Bundle", "entry": [{"resource": {"resourceType": "Organization"}}]}) is None


def test_import_then_a_refill_request_end_to_end(bundle, tmp_path, monkeypatch, store):
    src = tmp_path / "fhir"
    src.mkdir()
    dead = copy.deepcopy(bundle)
    dead["entry"][0]["resource"]["deceasedDateTime"] = "2025-01-01T00:00:00Z"
    for name, b in [("patient.json", bundle), ("dead.json", dead), ("hospitalInformation1.json", {"resourceType": "Bundle"})]:
        (src / name).write_text(json.dumps(b), encoding="utf-8")
    monkeypatch.setenv("DRS_DATA_DIR", str(tmp_path / "data"))
    summary = import_paths([src], tmp_path / "data" / "patients")
    assert (summary["imported"], summary["skipped"], summary["as_of"]) == (1, {"deceased": 1}, date(2026, 11, 20))

    data.imported.cache_clear(), data.patients.cache_clear()
    try:
        p = data.get_patient("SYN-b7d5c1e2")
        assert (p.source, p.as_of, p.age()) == ("synthea", date(2026, 11, 20), 68)
        out = pipeline.submit_request(PatientRequest(patient_id=p.id, medication_id="M2", type="ran_out"), store)
        assert out["route"] == "physician" and out["one_click_approve"] is False
        msgs = [c["message"] for c in store.get("packets", out["packet_id"])["checks"]]
        assert any("hydrochlorothiazide is outside Wasl's rule set" in m for m in msgs)
        assert any("No dispensing record connected for Losartan" in m for m in msgs)
        assert any("No prescription expiry" in m for m in msgs)
    finally:
        data.imported.cache_clear(), data.patients.cache_clear()
