"""Load patients and scripted requests from scenarios/*.yaml. A Synthea importer will be a second loader."""
from __future__ import annotations

import functools

import yaml

from .models import Lab, Medication, Patient, PatientRequest
from .paths import SCENARIOS_DIR
from .rules import drug


@functools.lru_cache
def scenarios() -> dict[str, dict]:
    out = {}
    for path in sorted(SCENARIOS_DIR.glob("*.yaml")):
        with path.open(encoding="utf-8") as f:
            sc = yaml.safe_load(f)
        if not sc.get("synthetic"):
            raise ValueError(f"{path.name} must be marked synthetic: true (no real patient data)")
        out[sc["id"]] = sc
    return out


def _patient(sc: dict) -> Patient:
    p = sc["patient"]
    meds = [Medication(id=m["id"], drug=drug(m["drug"]).id, dose=m["dose"], status=m.get("status", "active"),
                       prescription_expires=m.get("prescription_expires"), refills_remaining=m.get("refills_remaining"),
                       last_review=m.get("last_review"), dispenses=list(m.get("dispenses", [])))
            for m in sc["medications"]]
    labs = [Lab(test=x["test"], value=float(x["value"]), unit=x["unit"], date=x["date"]) for x in sc.get("labs", [])]
    return Patient(id=p["id"], name_en=p["name_en"], name_ar=p["name_ar"], sex=p["sex"], birth_date=p["birth_date"],
                   language=p["language"], city=p["city"], as_of=sc["as_of"], medications=meds, labs=labs)


@functools.lru_cache
def patients() -> dict[str, Patient]:
    return {sc["patient"]["id"]: _patient(sc) for sc in scenarios().values()}


def get_patient(patient_id: str) -> Patient:
    try:
        return patients()[patient_id]
    except KeyError:
        raise KeyError(f"Unknown patient {patient_id!r}; known: {sorted(patients())}") from None


def scenario_request(scenario_id: str) -> PatientRequest:
    sc = scenarios()[scenario_id]
    r = sc["request"]
    return PatientRequest(patient_id=sc["patient"]["id"], medication_id=r["medication_id"], type=r["type"],
                          language=r.get("language", "en"), message=r.get("message", ""),
                          symptoms=list(r.get("symptoms", [])), answers=dict(r.get("answers", {})),
                          reported_other_meds=list(r.get("reported_other_meds", [])),
                          reported_not_taking=list(r.get("reported_not_taking", [])))
