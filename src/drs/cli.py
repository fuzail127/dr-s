"""Terminal entry point: `drs demo S1|all`, `drs scenarios`, `drs inbox`, `drs eval <file>`."""
from __future__ import annotations

import argparse
import sys
import tempfile
from datetime import date
from pathlib import Path

import yaml

from . import data, pipeline, red_flags, rules
from .models import Medication, Patient
from .store import Store


def _demo(sid: str, store: Store, decide: bool) -> None:
    sc = data.scenarios()[sid]
    req = data.scenario_request(sid)
    print(f"\n######## {sid}: {sc['title']}")
    print(f"PATIENT ({req.language}) wrote: {req.message}")
    out = pipeline.submit_request(req, store)
    print(f"ROUTE: {out['route']}")
    print(f"PATIENT SEES: {out['patient_message']}")
    if out["route"] == "emergency":
        print("URGENT ALERT to care team: " + "; ".join(f"{f['rule_id']} ({f['label']})" for f in out["red_flags"]))
        return
    if out["route"] != "physician":
        print(f"QUEUE TICKET: {out['ticket_id']} (the physician's inbox is untouched)")
        return
    from .packet import render
    print(render(out["packet_id"], store.get("packets", out["packet_id"])))
    dec = sc.get("demo_decision")
    if decide and dec:
        res = pipeline.record_decision(out["packet_id"], dec["action"], dec["physician"], store,
                                       note=dec.get("note", ""), critical_ack=dec.get("critical_ack", ""))
        ack = f" (acknowledged: {dec['critical_ack']})" if dec.get("critical_ack") else ""
        print(f"PHYSICIAN: {dec['action']} by {dec['physician']}{ack}")
        print(f"PATIENT SEES: {res['patient_reply']}")


def _eval(path: Path) -> int:
    """Score the red-flag screen against the clinical lead's message set (README §6, eval set)."""
    items = yaml.safe_load(path.read_text(encoding="utf-8"))["messages"]
    tp = fp = fn = tn = 0
    misses = []
    for it in items:
        p = Patient(id="EVAL", name_en="Eval", name_ar="تقييم", sex="F", birth_date=date(1970, 1, 1), language="en",
                    city="-", as_of=date(2026, 12, 6), labs=[],
                    medications=[Medication(id=f"M{i}", drug=rules.drug(d).id, dose="-") for i, d in enumerate(it["drugs"])])
        fired = bool(red_flags.screen(p, it["message"]))
        want = bool(it["red_flag"])
        tp += fired and want
        fn += want and not fired
        fp += fired and not want
        tn += not fired and not want
        if fired != want:
            misses.append(f"  {'MISSED' if want else 'false alarm'}: [{it['id']}] {it['message']}")
    total = len(items)
    sens = tp / (tp + fn) if tp + fn else float("nan")
    print(f"{total} messages | red flags caught {tp}/{tp + fn} (sensitivity {sens:.0%}) | false alarms {fp}/{fp + tn}")
    print("\n".join(misses) or "  no errors")
    return 1 if fn else 0  # any missed red flag fails, like the safety gate


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Arabic on Windows consoles
    ap = argparse.ArgumentParser(prog="drs", description="Dr S demo tools (synthetic data only)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo", help="run a scenario end to end (fresh state each run)")
    d.add_argument("scenario", help="S1..S5 or all")
    d.add_argument("--no-decide", action="store_true", help="stop before the physician decision")
    sub.add_parser("scenarios", help="list demo scenarios")
    sub.add_parser("inbox", help="show the physician inbox from var/ (state left by the MCP server)")
    e = sub.add_parser("eval", help="score the red-flag screen on a message set")
    e.add_argument("file", type=Path)
    args = ap.parse_args(argv)

    if args.cmd == "scenarios":
        for sid, sc in sorted(data.scenarios().items()):
            print(f"{sid}: {sc['title']}")
    elif args.cmd == "demo":
        ids = sorted(data.scenarios()) if args.scenario == "all" else [args.scenario]
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "state.json")
            for sid in ids:
                _demo(sid, store, decide=not args.no_decide)
    elif args.cmd == "inbox":
        import json
        print(json.dumps(pipeline.inbox(Store()), ensure_ascii=False, indent=1))
    elif args.cmd == "eval":
        return _eval(args.file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
