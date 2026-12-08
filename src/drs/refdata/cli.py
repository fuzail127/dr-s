"""`drs refdata fetch | sfda <file> | show [drug]`: build and inspect the snapshots in sources/."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .. import rules
from ..paths import sources_dir
from . import fetch, lookup, sfda, sfda_web


def add_parser(sub) -> None:
    r = sub.add_parser("refdata", help="reference data: RxNorm, SFDA brands, openFDA/DailyMed labels")
    rs = r.add_subparsers(dest="refcmd", required=True)
    rs.add_parser("fetch", help="fetch RxNorm and the openFDA/DailyMed labels for every drug in rules/drugs.yaml")
    s = rs.add_parser("sfda", help="Saudi trade names: from SFDA's public Drugs List page, or from a downloaded .xlsx/.csv")
    s.add_argument("file", type=Path, nargs="?", help="optional: a downloaded list instead of the web page")
    sh = rs.add_parser("show", help="what the snapshots hold, for one drug or all")
    sh.add_argument("drug", nargs="?")


def _write(name: str, data: dict) -> Path:
    path = sources_dir() / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lookup.clear_cache()
    return path


def _ingredients() -> dict[str, str]:
    """Lower-case ingredient names -> drug id, from drugs.yaml and (when fetched) RxNorm."""
    out = {}
    for d in rules.drugs().values():
        for name in (d.name_en, *d.match, *([d.label_name] if d.label_name else []), *[i["name"] for i in (lookup.rxnorm(d.id) or {}).get("ingredients", [])]):
            out.setdefault(name.lower(), d.id)
    return out


def _show(drug_ids: list[str]) -> None:
    for i in drug_ids:
        d, rx, lb, br = rules.drug(i), lookup.rxnorm(i), lookup.label(i), lookup.saudi_brands(i)
        print(f"{d.name_en}: RxNorm {rx['rxcui'] + ' ' + rx['name'] if rx else '—'}")
        print(f"   Saudi brands: {', '.join(br) or '—'}")
        print(f"   label: {lookup.label_citation(i) or '—'}" + (f" ({len(lb['adverse_reactions'])} chars)" if lb else ""))


def _sfda_web(drugs: dict) -> dict:
    records = []
    for d in drugs.values():
        term = d.label_name or d.name_en
        found = sfda_web.search(term)
        print(f"  {d.name_en}: searched {term!r}, {len(found)} rows")
        records += found
    return sfda.summarise(records, _ingredients(), f"SFDA Drugs List web page ({sfda_web.URL})")


def run(args: argparse.Namespace) -> int:
    drugs = rules.drugs()
    if args.refcmd == "fetch":
        rx, labels = fetch.build(drugs)
        if all("error" in v for v in rx["drugs"].values()):  # e.g. offline: keep the last good snapshot
            print(f"Nothing fetched, so sources/ was left unchanged. First error: {next(iter(rx['drugs'].values()))['error']}")
            return 1
        print(f"wrote {_write('rxnorm.json', rx)} and {_write('labels.json', labels)}")
        errors = [(k, v["error"]) for snap in (rx, labels) for k, v in snap["drugs"].items() if "error" in v]
        for k, e in errors:
            print(f"  NOT FOUND {k}: {e}")
        print(f"  {len(drugs)} drugs, {len(errors)} gaps (a gap means 'no data on file', never 'no problem')")
        return 0
    if args.refcmd == "sfda":
        snap = sfda.parse(args.file, _ingredients()) if args.file else _sfda_web(drugs)
        print(f"wrote {_write('sfda_brands.json', snap)}: Saudi trade names for {len(snap['drugs'])} of {len(drugs)} drugs "
              f"({snap['inactive_rows_skipped']} inactive rows skipped)")
        missing = sorted(set(drugs) - set(snap["drugs"]))
        if missing:
            print(f"  no single-ingredient SFDA product found for: {', '.join(missing)}")
        return 0
    _show([args.drug] if args.drug else sorted(drugs))
    return 0
