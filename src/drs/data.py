"""Load patients: the scripted demo scenarios (scenarios/*.yaml) and any synthetic patients
imported with `drs import` (data/patients/*.json, see fhir_import.py). Both share one shape."""
from __future__ import annotations

import functools
import json
from datetime import date

import yaml

from .models import Lab, Medication, Patient, PatientRequest
from .paths import SCENARIOS_DIR, patients_dir
from .rules import drug


def _synthetic(rec: dict, name: str) -> dict:
    if not rec.get("synthetic"):
        raise ValueError(f"{name} must be marked synthetic: true (no real patient data)")
    return rec


@functools.lru_cache
def scenarios() -> dict[str, dict]:
    out = {}
    for path in sorted(SCENARIOS_DIR.glob("*.yaml")):
        with path.open(encoding="utf-8") as f:
            sc = _synthetic(yaml.safe_load(f), path.name)
        out[sc["id"]] = sc
    return out


@functools.lru_cache
def imported() -> dict[str, dict]:
    d = patients_dir()
    recs = [_synthetic(json.loads(p.read_text(encoding="utf-8")), p.name) for p in sorted(d.glob("*.json"))] if d.is_dir() else []
    return {r["patient"]["id"]: r for r in recs}


def _d(x):
    """Dates arrive as date objects from YAML and as ISO strings from JSON."""
    return date.fromisoformat(x) if isinstance(x, str) else x


def _med(m: dict) -> Medication:
    disp = m.get("dispenses", [])  # null means no dispensing record is connected (an import)
    return Medication(id=m["id"], drug=drug(m["drug"]).id, dose=m["dose"], status=m.get("status", "active"),
                      prescription_expires=_d(m.get("prescription_expires")), refills_remaining=m.get("refills_remaining"),
                      last_review=_d(m.get("last_review")), dispenses=None if disp is None else [_d(x) for x in disp])


def _patient(sc: dict) -> Patient:
    p = sc["patient"]
    labs = [Lab(test=x["test"], value=float(x["value"]), unit=x["unit"], date=_d(x["date"])) for x in sc.get("labs", [])]
    return Patient(id=p["id"], name_en=p["name_en"], name_ar=p["name_ar"], sex=p["sex"], birth_date=_d(p["birth_date"]),
                   language=p["language"], city=p["city"], as_of=_d(sc["as_of"]),
                   medications=[_med(m) for m in sc["medications"]], labs=labs,
                   unrecognised_meds=list(sc.get("unrecognised_meds", [])), source=sc.get("source", "scenario"))


@functools.lru_cache
def patients() -> dict[str, Patient]:
    out = {sc["patient"]["id"]: _patient(sc) for sc in scenarios().values()}
    for pid, rec in imported().items():
        if pid in out:
            raise ValueError(f"Imported patient {pid} has the same id as a scenario patient")
        out[pid] = _patient(rec)
    return out


def get_patient(patient_id: str) -> Patient:
    try:
        return patients()[patient_id]
    except KeyError:
        raise KeyError(f"Unknown patient {patient_id!r}; call list_patients for the ids") from None


def scenario_request(scenario_id: str) -> PatientRequest:
    sc = scenarios()[scenario_id]
    r = sc["request"]
    return PatientRequest(patient_id=sc["patient"]["id"], medication_id=r["medication_id"], type=r["type"],
                          language=r.get("language", "en"), message=r.get("message", ""),
                          symptoms=list(r.get("symptoms", [])), answers=dict(r.get("answers", {})),
                          reported_other_meds=list(r.get("reported_other_meds", [])),
                          reported_not_taking=list(r.get("reported_not_taking", [])))
