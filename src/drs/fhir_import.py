"""Import FHIR R4 patient bundles into Dr S patient files (data/patients/*.json).

Built for Synthea's default output, and it refuses any patient that Synthea didn't generate
(synthetic data only). The same mapping is the seam for a hospital's FHIR API later.

Only what the engine reads is kept:
- active MedicationRequests, matched to rules/drugs.yaml by ingredient name. Ingredients the
  catalogue doesn't know go to `unrecognised_meds`, which the packet flags (fails closed);
- the lab tests in rules/labs.yaml, matched by LOINC and converted to SI units;
- the last "Medication reconciliation" procedure (Synthea's med_rec module) as the review date.

Synthea writes no dispensing records and no prescription expiry or refill counts, so those stay
unknown (null) and are never invented. Checked against Synthea's exporter (FhirR4.java) and its
module files on 2026-12-06.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

from . import rules

MED_REC = "430193006"  # SNOMED CT: Medication reconciliation (procedure)
LOINC = "http://loinc.org"
KEEP_LABS = 5  # newest results kept per test (the packet shows three)
_STRENGTH = re.compile(r"\d+(?:\.\d+)?\s*(?:MG|MCG|UNT|ML|G)(?:/ML)?\b", re.I)


class Skip(Exception):
    """This bundle is not imported; the message says why."""


def _day(value: str | None) -> date | None:
    return date.fromisoformat(value[:10]) if value else None


def _first(items: list | None) -> dict:
    return (items or [{}])[0]


def _aliases() -> list[tuple[re.Pattern, str]]:
    pairs = [(a.lower(), d.id) for d in rules.drugs().values() for a in (d.name_en, *d.match)]
    pairs.sort(key=lambda x: -len(x[0]))  # the longest name wins ("insulin lispro" before "insulin")
    return [(re.compile(rf"\b{re.escape(a)}\b"), drug_id) for a, drug_id in pairs]


def _ingredient(part: str) -> str:
    """'24 HR Metformin hydrochloride 500 MG Extended Release Oral Tablet' -> 'metformin hydrochloride'."""
    name = re.sub(r"^\d+\s+\S+\s+", "", part.strip())
    return re.split(r"\s+\d", name)[0].strip().lower()


def _units(strength: str) -> str:
    """'100 UNT/ML' -> '100 units/mL'; '50 MG' -> '50 mg'."""
    words = {"MG": "mg", "MCG": "mcg", "UNT": "units", "ML": "mL", "G": "g"}
    return re.sub(r"[A-Za-z]+", lambda m: words.get(m.group(0).upper(), m.group(0)), strength)


def map_product(display: str, aliases: list[tuple[re.Pattern, str]]) -> list[tuple[str | None, str, str]]:
    """Split a product name into its ingredients: (drug id or None, ingredient, strength).
    'hydrochlorothiazide 12.5 MG / losartan potassium 50 MG Oral Tablet' has two."""
    out = []
    for part in display.split(" / "):
        low = " ".join(part.lower().split())
        drug_id = next((i for rx, i in aliases if rx.search(low)), None)
        strength = _STRENGTH.search(part)
        out.append((drug_id, _ingredient(part), _units(strength.group(0)) if strength else ""))
    return out


def _medications(requests: list[dict], by_url: dict, review: date | None) -> tuple[list[dict], set[str]]:
    aliases, found, unrecognised = _aliases(), {}, set()
    for r in requests:
        if r.get("status") != "active":
            continue
        ref = by_url.get(r.get("medicationReference", {}).get("reference"), {})
        concept = r.get("medicationCodeableConcept") or ref.get("code", {})
        display = concept.get("text") or _first(concept.get("coding")).get("display", "")
        if not display:
            unrecognised.add("unnamed medicine")
            continue
        parts = map_product(display, aliases)
        strengths: dict[str, list[str]] = {}  # premixed insulin 70/30 is two ingredients of one drug
        for drug_id, ingredient, strength in parts:
            if drug_id is None:
                unrecognised.add(ingredient or display.lower())
            else:
                strengths.setdefault(drug_id, []).append(strength or "dose not stated")
        authored = (r.get("authoredOn") or "")[:10]
        for drug_id, s in strengths.items():
            if drug_id not in found or authored > found[drug_id]["prescribed"]:
                dose = " / ".join(s) + (" (combination product)" if len(parts) > len(s) else "")
                found[drug_id] = {"drug": drug_id, "dose": dose, "prescribed": authored, "product": display}
    meds = []
    for i, m in enumerate(sorted(found.values(), key=lambda m: m["drug"]), start=1):
        meds.append({"id": f"M{i}", **m, "status": "active", "prescription_expires": None, "refills_remaining": None,
                     "last_review": review.isoformat() if review else None, "dispenses": None})
    return meds, unrecognised


def _labs(observations: list[dict]) -> tuple[list[dict], Counter]:
    meta = rules.labs_meta()
    codes = {c: test for test, m in meta.items() for c in m["loinc"]}
    by_test: dict[str, list[dict]] = {}
    skipped: Counter = Counter()
    for o in observations:
        if o.get("status") in ("entered-in-error", "cancelled"):
            continue
        test = next((codes[c["code"]] for c in o.get("code", {}).get("coding", [])
                     if c.get("system") == LOINC and c.get("code") in codes), None)
        q, when = o.get("valueQuantity") or {}, _day(o.get("effectiveDateTime"))
        if test is None or "value" not in q or when is None:
            continue
        unit = q.get("code", q.get("unit", ""))
        factor = meta[test].get("convert", {}).get(unit)
        if factor is None:  # an unknown unit is never guessed: the test then reads as missing
            skipped[f"{test} in {unit!r}"] += 1
            continue
        by_test.setdefault(test, []).append({"test": test, "value": round(q["value"] * factor, 2),
                                             "unit": meta[test]["unit"], "date": when.isoformat()})
    labs = [x for rows in by_test.values() for x in sorted(rows, key=lambda x: x["date"], reverse=True)[:KEEP_LABS]]
    return labs, skipped


def _review_date(procedures: list[dict]) -> date | None:
    days = [_day(p.get("performedDateTime") or p.get("performedPeriod", {}).get("start")) for p in procedures
            if any(c.get("code") == MED_REC for c in p.get("code", {}).get("coding", []))]
    return max((d for d in days if d), default=None)


def bundle_patient(bundle: dict) -> dict | None:
    """One Synthea patient bundle -> one patient record (the same shape as a scenario file).
    None when the bundle holds no Patient: Synthea also writes hospital and practitioner bundles."""
    entries = bundle.get("entry", [])
    by_url = {e.get("fullUrl"): e.get("resource", {}) for e in entries}
    res: dict[str, list[dict]] = {}
    for e in entries:
        r = e.get("resource", {})
        res.setdefault(r.get("resourceType"), []).append(r)
    if not res.get("Patient"):
        return None
    p = res["Patient"][0]
    if "synthetichealth/synthea" not in p.get("text", {}).get("div", ""):
        raise Skip("not generated by Synthea (synthetic data only)")
    if p.get("deceasedDateTime") or p.get("deceasedBoolean"):
        raise Skip("deceased")
    meds, unrecognised = _medications(res.get("MedicationRequest", []), by_url, _review_date(res.get("Procedure", [])))
    if not meds:
        raise Skip("no active medicine from rules/drugs.yaml")
    labs, skipped_units = _labs(res.get("Observation", []))
    seen = [_day(e.get("period", {}).get("start")) for e in res.get("Encounter", [])] + [_day(x["date"]) for x in labs]
    n = _first(p.get("name"))
    name = " ".join(re.sub(r"\d+$", "", x) for x in [*n.get("given", []), n.get("family", "")] if x) or "Unknown"
    lang = _first(_first(p.get("communication")).get("language", {}).get("coding")).get("code", "en")
    return {
        "synthetic": True, "source": "synthea", "source_id": p["id"],
        "patient": {"id": "SYN-" + p["id"][:8], "name_en": name, "name_ar": name,  # Synthea has no Arabic names
                    "sex": {"male": "M", "female": "F"}.get(p.get("gender"), "U"), "birth_date": p["birthDate"],
                    "language": "ar" if lang.lower().startswith("ar") else "en",
                    "city": _first(p.get("address")).get("city", "")},
        "medications": meds, "labs": labs, "unrecognised_meds": sorted(unrecognised),
        "_latest": max((d for d in seen if d), default=None), "_skipped_units": skipped_units,
    }


def import_paths(paths: list[Path], out_dir: Path, as_of: date | None = None) -> dict:
    """Convert every bundle under `paths` and write one JSON file per patient to out_dir.
    as_of is the demo clock; by default it's the latest date in the data (the end of the simulation)."""
    files = [f for p in paths for f in (sorted(p.glob("*.json")) if p.is_dir() else [p])]
    records, skipped, unrecognised, units = [], Counter(), Counter(), Counter()
    for f in files:
        try:
            bundle = json.loads(f.read_text(encoding="utf-8"))
            if bundle.get("resourceType") != "Bundle":
                raise Skip("not a FHIR Bundle")
            rec = bundle_patient(bundle)
        except Skip as s:
            skipped[str(s)] += 1
            continue
        except (ValueError, KeyError) as exc:
            skipped[f"unreadable ({type(exc).__name__})"] += 1
            continue
        if rec is not None:
            records.append(rec)
            unrecognised.update(rec["unrecognised_meds"])
            units.update(rec.pop("_skipped_units"))
    latest = [r.pop("_latest") for r in records]
    clock = as_of or max((d for d in latest if d), default=None)
    if records and clock is None:
        raise ValueError("No dates found in the data: pass --as-of")
    ids = [r["patient"]["id"] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError("Two patients share an id prefix: import them in separate folders")
    out_dir.mkdir(parents=True, exist_ok=True)
    for r in records:
        r["as_of"] = clock.isoformat()
        r["labs"] = [x for x in r["labs"] if x["date"] <= r["as_of"]]
        (out_dir / f"{r['patient']['id']}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"files": len(files), "imported": len(records), "skipped": dict(skipped), "as_of": clock,
            "out_dir": str(out_dir), "unrecognised": unrecognised.most_common(10), "lab_units_skipped": dict(units)}
