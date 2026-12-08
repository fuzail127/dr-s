"""Fetch RxNorm concepts (NLM RxNav), openFDA drug labels and DailyMed versions for every drug in
rules/drugs.yaml. Each function takes `get(url) -> dict | None` (None = not found) so tests run
offline. A drug that can't be fetched is recorded with its error, never silently skipped."""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Callable

RXNAV = "https://rxnav.nlm.nih.gov/REST"
OPENFDA = "https://api.fda.gov/drug/label.json"
DAILYMED = "https://dailymed.nlm.nih.gov/dailymed"
Get = Callable[[str], "dict | None"]
_COMBO = (" AND ", ",", "/", "+", ";")


def http_get(url: str, timeout: float = 30) -> dict | None:
    req = urllib.request.Request(url, headers={"User-Agent": "dr-s refdata (synthetic demo)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:  # openFDA answers "no matches" with a 404
            return None
        raise


def _q(s: str) -> str:
    return urllib.parse.quote(s, safe="")


def rxnorm(names: list[str], get: Get) -> dict:
    """The RxNorm concept for the first name RxNorm recognises, with its ingredients and US brands."""
    rxcui, used = None, None
    for name in names:
        ids = ((get(f"{RXNAV}/rxcui.json?name={_q(name)}&search=2") or {}).get("idGroup") or {}).get("rxnormId")
        if ids:
            rxcui, used = ids[0], name
            break
    if rxcui is None:
        for name in names:
            cand = ((get(f"{RXNAV}/approximateTerm.json?term={_q(name)}&maxEntries=1") or {})
                    .get("approximateGroup") or {}).get("candidate") or []
            if cand:
                rxcui, used = cand[0]["rxcui"], name
                break
    if rxcui is None:
        raise LookupError(f"RxNorm has no concept for {names}")
    props = (get(f"{RXNAV}/rxcui/{rxcui}/properties.json") or {}).get("properties") or {}
    groups = ((get(f"{RXNAV}/rxcui/{rxcui}/related.json?tty=IN+BN") or {}).get("relatedGroup") or {}).get("conceptGroup") or []
    by_tty = {g["tty"]: g.get("conceptProperties") or [] for g in groups}
    ingredients = [{"rxcui": c["rxcui"], "name": c["name"]} for c in by_tty.get("IN", [])]
    if not ingredients and props.get("tty") == "IN":
        ingredients = [{"rxcui": rxcui, "name": props.get("name", used)}]
    return {"rxcui": rxcui, "name": props.get("name", used), "tty": props.get("tty"), "searched": used,
            "ingredients": ingredients, "us_brands": sorted({c["name"] for c in by_tty.get("BN", [])})}


def _single_ingredient(result: dict) -> bool:
    names = (result.get("openfda") or {}).get("generic_name") or []
    return bool(names) and not any(sep in n.upper() for n in names for sep in _COMBO)


def _brand_rank(result: dict, brands: tuple[str, ...]) -> int:
    names = [n.lower() for n in (result.get("openfda") or {}).get("brand_name") or []]
    return int(any(n.startswith(b.lower()) for n in names for b in brands))


def openfda_label(ingredient: str, get: Get, brands: tuple[str, ...] = ()) -> dict:
    """A single-ingredient label for this ingredient with an Adverse Reactions section: one of our
    known brands if there is one (so injected Humulin, not an inhaled insulin), else the newest."""
    search = f'openfda.generic_name:"{ingredient}" AND _exists_:adverse_reactions'
    data = get(f"{OPENFDA}?search={_q(search)}&limit=50") or {}
    results = [r for r in data.get("results", []) if _single_ingredient(r)]
    if not results:
        raise LookupError(f"openFDA has no single-ingredient label with adverse reactions for {ingredient!r}")
    best = max(results, key=lambda r: (_brand_rank(r, brands), r.get("effective_time", "")))
    fda = best.get("openfda") or {}
    return {"set_id": best.get("set_id"), "effective_time": best.get("effective_time"),
            "generic_name": (fda.get("generic_name") or [None])[0], "brand_name": (fda.get("brand_name") or [None])[0],
            "manufacturer": (fda.get("manufacturer_name") or [None])[0],
            "adverse_reactions": "\n".join(best.get("adverse_reactions") or [])}


def dailymed_version(set_id: str, get: Get) -> dict:
    """The current DailyMed version of this label (the set id is shared with openFDA)."""
    out = {"url": f"{DAILYMED}/drugInfo.cfm?setid={set_id}"}
    hist = (get(f"{DAILYMED}/services/v2/spls/{set_id}/history.json") or {}).get("data") or []
    if hist:
        newest = max(hist, key=lambda h: int(h.get("spl_version", 0)))
        out.update(version=newest.get("spl_version"), published_date=newest.get("published_date"))
    return out


def _first_label(names: list[str], brands: tuple[str, ...], get: Get) -> dict:
    for name in names[:-1]:
        try:
            return {**openfda_label(name, get, brands), "searched": name}
        except LookupError:
            pass
    return {**openfda_label(names[-1], get, brands), "searched": names[-1]}


def build(drugs: dict, get: Get = http_get) -> tuple[dict, dict]:
    """Return (rxnorm snapshot, label snapshot) for every drug in the catalogue."""
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rx = {"retrieved_at": now, "source": RXNAV, "drugs": {}}
    labels = {"retrieved_at": now, "source": f"{OPENFDA} + {DAILYMED}",
              "note": "US labels (public domain). Adverse Reactions section only.", "drugs": {}}
    for d in drugs.values():
        try:
            rx["drugs"][d.id] = rxnorm([d.name_en, *d.match], get)
        except Exception as e:  # recorded, shown by the CLI, never silently skipped
            rx["drugs"][d.id] = {"error": f"{type(e).__name__}: {e}"}
            labels["drugs"][d.id] = {"error": "no RxNorm concept, so no label search"}
            continue
        names = [n for n in (d.label_name, *[i["name"] for i in rx["drugs"][d.id]["ingredients"]], d.name_en) if n]
        try:
            label = _first_label(list(dict.fromkeys(names)), d.brands, get)
            try:
                label["dailymed"] = dailymed_version(label["set_id"], get)
            except Exception as e:
                label["dailymed"] = {"url": f"{DAILYMED}/drugInfo.cfm?setid={label['set_id']}",
                                     "error": f"{type(e).__name__}: {e}"}
            labels["drugs"][d.id] = label
        except Exception as e:
            labels["drugs"][d.id] = {"error": f"{type(e).__name__}: {e}"}
    return rx, labels
