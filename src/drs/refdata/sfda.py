"""Saudi trade names from the SFDA registered-drug list (sfda.gov.sa open data, Excel or CSV).

The file is downloaded by a person and passed to `drs refdata sfda <file>`. Columns are found by
their header text, so a reordered or renamed export still loads; if the needed columns are missing
the import stops with the headers it saw. Only single-ingredient products are mapped, so a
combination product (e.g. sitagliptin/metformin) is never shown as plain metformin."""
from __future__ import annotations

import csv
import re
from datetime import datetime, timezone
from pathlib import Path

# Salt and form words that may follow an ingredient in the "scientific name" column.
_SALTS = {"hydrochloride", "hcl", "sodium", "potassium", "calcium", "magnesium", "besylate", "besilate",
          "maleate", "mesylate", "succinate", "tartrate", "fumarate", "dihydrate", "monohydrate", "trihydrate",
          "anhydrous", "hemihydrate", "sesquihydrate", "medoxomil", "ditromethamine"}
_SEPARATORS = re.compile(r",|\+|/|&|;|\band\b|\bwith\b", re.I)


def _rows(path: Path) -> list[list[str]]:
    if path.suffix.lower() in (".xlsx", ".xlsm"):
        from openpyxl import load_workbook
        ws = load_workbook(path, read_only=True, data_only=True).active
        return [["" if c is None else str(c).strip() for c in row] for row in ws.iter_rows(values_only=True)]
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [[c.strip() for c in row] for row in csv.reader(f)]


def _find(headers: list[str], *words: str, exclude: str = "") -> int | None:
    for i, h in enumerate(headers):
        hl = h.lower()
        if all(w in hl for w in words) and not (exclude and exclude in hl):
            return i
    return None


def _columns(rows: list[list[str]]) -> tuple[int, dict]:
    for n, row in enumerate(rows[:20]):
        cols = {"scientific": _find(row, "scientific", exclude="arabic"), "trade": _find(row, "trade", exclude="arabic"),
                "trade_ar": _find(row, "trade", "arabic"), "strength": _find(row, "strength", exclude="unit"),
                "unit": _find(row, "strength", "unit"), "form": _find(row, "form"),
                "register": _find(row, "register"), "status": _find(row, "status")}
        if cols["scientific"] is not None and cols["trade"] is not None:
            return n, cols
    raise ValueError("No 'Scientific Name' and 'Trade Name' columns in the first 20 rows. "
                     f"Headers seen: {rows[0] if rows else '(empty file)'}")


def ingredient_of(scientific: str, ingredients: dict[str, str]) -> str | None:
    """The drug id whose ingredient this scientific name is, or None for combinations or unknowns."""
    s = scientific.lower().strip()
    if not s or _SEPARATORS.search(s):
        return None
    words = re.findall(r"[a-z]+", s)
    for name, drug_id in sorted(ingredients.items(), key=lambda kv: -len(kv[0])):
        n = name.lower().split()
        if words[:len(n)] == n and set(words[len(n):]) <= _SALTS:
            return drug_id
    return None


_FORM_WORDS = {"TAB", "TABS", "TABLET", "TABLETS", "F.C.", "F.C", "FC", "FILM", "COATED", "CAP", "CAPS", "CAPSULE",
               "CAPSULES", "SYRUP", "SYR", "INJ", "INJECTION", "SOLUTION", "SOL", "SUSP", "SUSPENSION", "CREAM", "GEL",
               "MG", "MCG", "ML", "IU", "U", "VIAL", "PEN", "SACHET", "SACHETS", "DROPS", "ORAL", "POWDER", "FOR",
               "EFFERVESCENT", "CHEWABLE", "PREFILLED", "CARTRIDGE", "UNITS", "SOLOSTAR", "KWIKPEN", "FLEXPEN"}
_KEEP_UPPER = {"XR", "SR", "MR", "ER", "XL", "CR", "LA", "HCT", "OD", "ODT"}


def brand_of(trade: str) -> str:
    """'METFOR 850 MG TAB' -> 'Metfor'; 'GLUCOPHAGE XR 500MG' -> 'Glucophage XR'. Falls back to the full name."""
    words = []
    for w in trade.replace("-", " ").split():
        u = w.upper().strip(",.()*")
        if not u or any(ch.isdigit() for ch in u) or u in _FORM_WORDS or "%" in u:
            break
        words.append(u if u in _KEEP_UPPER else u.capitalize())
    return " ".join(words) or trade.strip()


def records_from_file(path: Path) -> list[dict]:
    rows = _rows(path)
    start, c = _columns(rows)
    cell = lambda row, key: row[c[key]] if c[key] is not None and c[key] < len(row) else ""  # noqa: E731
    return [{"scientific": cell(r, "scientific"), "trade": cell(r, "trade"), "trade_ar": cell(r, "trade_ar"),
             "strength": " ".join(x for x in (cell(r, "strength"), cell(r, "unit")) if x), "form": cell(r, "form"),
             "register": cell(r, "register"), "status": cell(r, "status"), "price": ""} for r in rows[start + 1:]]


def summarise(records: list[dict], ingredients: dict[str, str], source: str) -> dict:
    """Group single-ingredient products by drug and brand. ingredients: lower-case name -> drug id."""
    out: dict[str, dict[str, dict]] = {}
    skipped = 0
    for rec in records:
        if any(w in rec.get("status", "").lower() for w in ("cancel", "withdraw", "suspend", "expired")):
            skipped += 1
            continue
        drug_id = ingredient_of(rec["scientific"], ingredients)
        if drug_id is None or not rec["trade"] or rec["trade"].strip()[:1].isdigit():
            continue  # e.g. "15% W/V POTASSIUM CHLORIDE FOR INJ.": an IV solution, not a brand
        entry = out.setdefault(drug_id, {}).setdefault(brand_of(rec["trade"]), {
            "trade_ar": rec.get("trade_ar") or None, "products": [], "strengths": [], "forms": [], "register_numbers": []})
        for key, val in (("products", rec["trade"]), ("strengths", rec["strength"]), ("forms", rec["form"]),
                         ("register_numbers", rec["register"])):
            if val and val not in entry[key]:
                entry[key].append(val)
    return {"retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source": source,
            "inactive_rows_skipped": skipped,
            "drugs": {k: dict(sorted(v.items())) for k, v in sorted(out.items())}}


def parse(path: Path, ingredients: dict[str, str]) -> dict:
    return summarise(records_from_file(path), ingredients, f"SFDA registered drug list ({path.name})")
