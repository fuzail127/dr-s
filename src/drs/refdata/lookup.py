"""Offline lookups over the saved snapshots in sources/. A missing file or a drug with an `error`
entry returns None: callers report "no data on file" rather than guessing."""
from __future__ import annotations

import functools
import json
import re

from ..paths import sources_dir

FILES = {"rxnorm": "rxnorm.json", "labels": "labels.json", "sfda": "sfda_brands.json"}


@functools.lru_cache
def snapshot(kind: str) -> dict:
    path = sources_dir() / FILES[kind]
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def _entry(kind: str, drug_id: str) -> dict | None:
    e = snapshot(kind).get("drugs", {}).get(drug_id)
    return None if not e or "error" in e else e


def rxnorm(drug_id: str) -> dict | None:
    return _entry("rxnorm", drug_id)


def label(drug_id: str) -> dict | None:
    e = _entry("labels", drug_id)
    return e if e and e.get("adverse_reactions") else None


def saudi_brands(drug_id: str) -> dict:
    """Trade name -> {trade_ar, strengths, forms, register_numbers}; empty when none are on file."""
    return snapshot("sfda").get("drugs", {}).get(drug_id) or {}


def top_brands(drug_id: str, n: int = 6, preferred: tuple[str, ...] = ()) -> list[str]:
    """Brands named in rules/drugs.yaml first, then those with the most registered products (a rough
    proxy for the best-known names)."""
    brands = saudi_brands(drug_id)
    pref = {p.lower() for p in preferred}
    return sorted(brands, key=lambda b: (b.split()[0].lower() not in pref,
                                         -len(brands[b].get("products", [])), b))[:n]


def label_citation(drug_id: str) -> str | None:
    lb = label(drug_id)
    if not lb:
        return None
    dm = lb.get("dailymed") or {}
    ver = f", version {dm['version']}" if dm.get("version") else ""
    date = dm.get("published_date") or lb.get("effective_time") or "undated"
    return f"US label ({lb.get('brand_name') or lb.get('generic_name')}{ver}, {date}): {dm.get('url', 'openFDA')}"


def find_in_label(drug_id: str, terms: list[str], width: int = 90) -> str | None:
    """A short excerpt around the first label term found in the Adverse Reactions section."""
    lb = label(drug_id)
    if not lb:
        return None
    text = " ".join(lb["adverse_reactions"].split())
    for term in terms:
        m = re.search(r"\b" + re.escape(term), text, re.I)
        if m:
            a, b = max(0, m.start() - width), min(len(text), m.end() + width)
            return ("…" if a else "") + text[a:b].strip() + ("…" if b < len(text) else "")
    return None


def clear_cache() -> None:
    snapshot.cache_clear()
