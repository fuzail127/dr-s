"""Presentation helpers for the templates: line icons, the printed strength on a medicine label,
the dosage-form glyph and the packet's one lab trend chart. Display only: the chart's threshold
lines are read from rules/monitoring.yaml, never written here."""
from __future__ import annotations

import math
import re
from datetime import date

from markupsafe import Markup

from .. import rules

# Paths from the lucide icon set (lucide.dev, ISC licence), drawn at 24x24 with a 1.5 stroke.
_ICONS = {
    "arrow-left": '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
    "chevron": '<path d="m9 18 6-6-6-6"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/>'
             '<path d="M12 9v4"/><path d="M12 17h.01"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "pill": '<path d="m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7Z"/><path d="m8.5 8.5 7 7"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
             '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "check-circle": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 '
             '19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 '
             '2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 '
             '2.81.7A2 2 0 0 1 22 16.92z"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "rotate": '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
    "send": '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    "smartphone": '<rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/>',
    "mark": '<ellipse cx="12" cy="9.5" rx="9" ry="5"/><path d="M3 9.5v4c0 2.8 4 5 9 5s9-2.2 9-5v-4"/>'
            '<path d="M7.5 9.5h9"/>',  # the Dr S mark: a scored tablet, not a lucide icon
    "calendar": '<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4"/><path d="M8 2v4"/><path d="M3 10h18"/>',
    "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "flask": '<path d="M10 2v7.31"/><path d="M14 9.3V1.99"/><path d="M8.5 2h7"/><path d="M14 9.3a6.5 6.5 0 1 1-4 0"/>'
             '<path d="M5.52 16h12.96"/>',
    "home": '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
    "monitor": '<rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>',
    "folder": '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    "inbox": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/>'
             '<path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24'
             'a2 2 0 0 0-1.79 1.11z"/>',
}
_DIRECTIONAL = {"arrow-left", "chevron", "send"}  # mirrored on right-to-left pages


def icon(name: str, size: int = 16) -> Markup:
    flip = " icon-dir" if name in _DIRECTIONAL else ""
    return Markup(f'<svg class="icon{flip}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
                  f'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" '
                  f'aria-hidden="true">{_ICONS[name]}</svg>')


# "10 mg once daily" -> ("10 mg", "once daily"); "70 units/mL / 30 units/mL" -> (all of it, "")
_STRENGTH = re.compile(r"^([\d.]+\s*[^\s\d(]+(?:\s*/\s*[\d.]+\s*[^\s\d(]+)*)\s*(.*)$")


def strength(dose: str) -> tuple[str, str]:
    m = _STRENGTH.match(dose.strip())
    return (m.group(1), m.group(2)) if m else ("", dose)


def dosage_form(drug_id: str | None) -> str:
    """Which glyph the medicine label draws. Only insulin comes as a pen in the rule set today."""
    if drug_id and drug_id in rules.drugs() and rules.drug(drug_id).drug_class == "insulin":
        return "pen"
    return "tablet"


def _ticks(lo: float, hi: float, n: int = 4) -> list[float]:
    raw = (hi - lo) / n or 1.0
    mag = 10 ** math.floor(math.log10(raw))
    step = next(s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw)
    start, end = math.floor(lo / step) * step, math.ceil(hi / step) * step
    return [round(start + i * step, 6) for i in range(int(round((end - start) / step)) + 1)]


W, H, LEFT, RIGHT, TOP, BOTTOM = 640, 220, 44, 24, 16, 28


def lab_chart(pkt: dict) -> dict | None:
    """The one trend chart in a packet: the first relevant lab with two or more results, plotted by
    date up to the packet's as-of date, with the monitoring rule's thresholds as bands."""
    lab = next((x for x in pkt["relevant_labs"] if len(x.get("history") or []) >= 2), None)
    if lab is None:
        return None
    hist = [(date.fromisoformat(h["date"]), h["value"]) for h in reversed(lab["history"])]  # oldest first
    as_of = date.fromisoformat(pkt["as_of"])
    drug = pkt["medication"]["drug"]
    limits = [t for r in rules.rules_for_drug(rules.monitoring()["rules"], rules.drug(drug))
              if r["test"] == lab["test"] for t in r["thresholds"]] if drug in rules.drugs() else []
    values = [v for _, v in hist] + [t.get("below", t.get("above")) for t in limits]
    span = (max(values) - min(values)) or abs(max(values)) or 1.0
    ticks = _ticks(min(values) - 0.12 * span, max(values) + 0.12 * span)
    lo, hi = ticks[0], ticks[-1]
    d0, d1 = hist[0][0], max(as_of, hist[-1][0])
    days = (d1 - d0).days or 1

    def x(d: date) -> float:
        return round(LEFT + (W - LEFT - RIGHT) * (d - d0).days / days, 1)

    def y(v: float) -> float:
        return round(TOP + (H - TOP - BOTTOM) * (hi - v) / (hi - lo), 1)

    def zone(v: float) -> str | None:
        hit = [t for t in limits if ("below" in t and v < t["below"]) or ("above" in t and v > t["above"])]
        return min((t["severity"] for t in hit), key=lambda s: ["critical", "major", "minor"].index(s), default=None)

    bands = []
    for t in sorted(limits, key=lambda t: ["minor", "major", "critical"].index(t["severity"])):
        edge = y(t.get("below", t.get("above")))
        top, bottom = (edge, H - BOTTOM) if "below" in t else (TOP, edge)
        bands.append({"y": top, "h": round(bottom - top, 1), "edge": edge, "severity": t["severity"],
                      "label": f"{'below' if 'below' in t else 'above'} {t.get('below', t.get('above')):g}"})
    points = [{"x": x(d), "y": y(v), "value": f"{v:g}", "date": d.strftime("%b %Y"), "zone": zone(v)} for d, v in hist]
    return {"lab": lab, "w": W, "h": H, "left": LEFT, "right": W - RIGHT, "bottom": H - BOTTOM, "top": TOP,
            "grid": [{"y": y(t), "label": f"{t:g}"} for t in ticks], "bands": bands, "points": points,
            "line": " ".join(f"{p['x']},{p['y']}" for p in points),
            "as_of": {"x": x(as_of), "label": as_of.strftime("%b %Y")} if as_of > hist[-1][0] else None}


# ---- clinic-local times -------------------------------------------------------------------
# The store keeps UTC. Screens show clinic time: Saudi Arabia is UTC+3 all year (no daylight saving),
# so a fixed offset is enough. Set DRS_UTC_OFFSET_HOURS and DRS_TZ_LABEL for another site.
def _clinic_tz():
    import os
    from datetime import timedelta, timezone
    return timezone(timedelta(hours=float(os.environ.get("DRS_UTC_OFFSET_HOURS", "3"))))


def local_time(iso: str, with_date: bool = False) -> str:
    """'2026-12-09T13:05:00+00:00' -> '16:05 Riyadh' (or '2026-12-09 16:05 Riyadh')."""
    import os
    from datetime import datetime
    t = datetime.fromisoformat(iso).astimezone(_clinic_tz())
    return t.strftime("%Y-%m-%d %H:%M" if with_date else "%H:%M") + " " + os.environ.get("DRS_TZ_LABEL", "Riyadh")


def waited(iso: str, now=None) -> str:
    """How long an item has been waiting: 'just now', '12 min', '3 h', '2 days'."""
    from datetime import datetime, timezone
    mins = int(((now or datetime.now(timezone.utc)) - datetime.fromisoformat(iso)).total_seconds() // 60)
    if mins < 1:
        return "just now"
    if mins < 60:
        return f"{mins} min"
    if mins < 48 * 60:
        return f"{mins // 60} h"
    return f"{mins // 1440} days"
