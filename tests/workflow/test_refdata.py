"""Reference data: RxNorm, openFDA and DailyMed parsing (offline, with responses shaped like the real
APIs), the SFDA list import, and the label evidence in side-effect packets. Not real patients."""
import json
from pathlib import Path

import pytest

from drs import checks, rules
from drs.models import Medication, PatientRequest
from drs.refdata import fetch, lookup, sfda

RX = "https://rxnav.nlm.nih.gov/REST"
LISINOPRIL_AR = ("6 ADVERSE REACTIONS 6.1 Clinical Trials Experience Hypertension: the most common adverse reactions "
                 "were headache (4.4%), dizziness (3.5%), cough (2.5%) and hyperkalemia.")

RESPONSES = {
    f"{RX}/rxcui.json?name=Lisinopril&search=2": {"idGroup": {"rxnormId": ["29046"]}},
    f"{RX}/rxcui/29046/properties.json": {"properties": {"rxcui": "29046", "name": "lisinopril", "tty": "IN"}},
    f"{RX}/rxcui/29046/related.json?tty=IN+BN": {"relatedGroup": {"conceptGroup": [
        {"tty": "IN"}, {"tty": "BN", "conceptProperties": [{"rxcui": "1", "name": "Zestril"}, {"rxcui": "2", "name": "Prinivil"}]}]}},
}
OPENFDA = {"results": [
    {"set_id": "combo", "effective_time": "20250101", "adverse_reactions": ["x"],
     "openfda": {"generic_name": ["LISINOPRIL AND HYDROCHLOROTHIAZIDE"]}},
    {"set_id": "old", "effective_time": "20200101", "adverse_reactions": ["old text"],
     "openfda": {"generic_name": ["LISINOPRIL"]}},
    {"set_id": "abc-123", "effective_time": "20240501", "adverse_reactions": [LISINOPRIL_AR],
     "openfda": {"generic_name": ["LISINOPRIL"], "brand_name": ["Zestril"], "manufacturer_name": ["X"]}},
]}


def fake_get(url: str):
    if url.startswith("https://api.fda.gov"):
        return OPENFDA if "lisinopril" in url.lower() else None
    if "dailymed" in url:
        return {"data": [{"spl_version": "7", "published_date": "May 01, 2024"},
                         {"spl_version": "12", "published_date": "Jun 10, 2025"}]}
    return RESPONSES.get(url)


def test_rxnorm_concept_with_ingredient_and_us_brands():
    rx = fetch.rxnorm(["Lisinopril"], fake_get)
    assert rx["rxcui"] == "29046" and rx["ingredients"] == [{"rxcui": "29046", "name": "lisinopril"}]
    assert rx["us_brands"] == ["Prinivil", "Zestril"]


def test_rxnorm_unknown_name_is_an_error_not_a_guess():
    with pytest.raises(LookupError):
        fetch.rxnorm(["Notadrug"], fake_get)


def test_openfda_takes_the_newest_single_ingredient_label():
    lb = fetch.openfda_label("lisinopril", fake_get)
    assert lb["set_id"] == "abc-123" and "cough" in lb["adverse_reactions"]
    assert fetch.dailymed_version("abc-123", fake_get)["version"] == "12"


def test_build_records_gaps_instead_of_skipping():
    drugs = {k: v for k, v in rules.drugs().items() if k in ("lisinopril", "metformin")}
    rx, labels = fetch.build(drugs, fake_get)
    assert labels["drugs"]["lisinopril"]["dailymed"]["url"].endswith("setid=abc-123")
    assert "error" in rx["drugs"]["metformin"] and "error" in labels["drugs"]["metformin"]


def test_sfda_maps_single_ingredient_products_only(tmp_path: Path):
    f = tmp_path / "sfda.csv"
    f.write_text("RegisterNumber,Scientific Name,Trade Name,Trade Name Arabic,Strength,StrengthUnit,PharmaceuticalForm,Authorization Status\n"
                 "1,METFORMIN HYDROCHLORIDE,GLUCOPHAGE,جلوكوفاج,500,mg,Tablet,Valid\n"
                 "2,Metformin Hydrochloride,Glucophage,جلوكوفاج,1000,mg,Tablet,Valid\n"
                 "3,\"Sitagliptin, Metformin Hydrochloride\",Janumet,,50/1000,mg,Tablet,Valid\n"
                 "4,Lisinopril dihydrate,Zestril,زستريل,10,mg,Tablet,Valid\n"
                 "5,Lisinopril,Oldbrand,,5,mg,Tablet,Cancelled\n", encoding="utf-8")
    snap = sfda.parse(f, {"metformin": "metformin", "lisinopril": "lisinopril"})
    assert list(snap["drugs"]["metformin"]) == ["Glucophage"]  # Janumet (a combination) is not plain metformin
    assert snap["drugs"]["metformin"]["Glucophage"]["strengths"] == ["500 mg", "1000 mg"]
    assert list(snap["drugs"]["lisinopril"]) == ["Zestril"] and snap["inactive_rows_skipped"] == 1


def test_sfda_file_without_the_needed_columns_fails_loudly(tmp_path: Path):
    f = tmp_path / "bad.csv"
    f.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Scientific Name"):
        sfda.parse(f, {})


@pytest.fixture
def snapshot(tmp_path, monkeypatch):
    rx, labels = fetch.build({"lisinopril": rules.drug("lisinopril")}, fake_get)
    (tmp_path / "rxnorm.json").write_text(json.dumps(rx), encoding="utf-8")
    (tmp_path / "labels.json").write_text(json.dumps(labels), encoding="utf-8")
    monkeypatch.setenv("DRS_SOURCES_DIR", str(tmp_path))
    lookup.clear_cache()
    yield
    lookup.clear_cache()


def _side_effect(message: str, drug: str = "lisinopril"):
    req = PatientRequest(patient_id="X", medication_id="M1", type="side_effect", message=message)
    return checks.side_effect_checks(Medication(id="M1", drug=drug, dose="10 mg"), req)


def test_label_evidence_is_added_but_never_lowers_the_curated_rule(snapshot):
    out = _side_effect("I have a dry cough since starting it")
    assert out[0].id == "SE-ACEI-COUGH" and out[0].severity == "major"
    label = [c for c in out if c.id == "LABEL-COUGH"][0]
    assert label.severity == "minor" and "cough (2.5%)" in label.message and "setid=abc-123" in label.source


def test_symptom_not_in_label_still_goes_to_the_physician(snapshot):
    out = _side_effect("عندي حكة")  # itching, in Arabic
    assert out[0].id == "SIDE-EFFECT" and out[0].severity == "major"
    assert "not found" in [c for c in out if c.id == "LABEL-ITCHING"][0].message


def test_no_label_on_file_is_reported_not_hidden(snapshot):
    out = _side_effect("I feel dizzy", drug="metformin")
    assert any(c.id == "LABEL" and "No official label on file" in c.message for c in out)


def test_symptom_vocabulary_is_well_formed():
    vocab = rules.symptom_terms()
    assert vocab["signed_off"] is False or vocab["signed_off"] is True
    for key, t in vocab["terms"].items():
        assert t["label"] and t["patterns"], key
