"""FR-2.3 and FR-2.5: turn the checks into one recommendation. The most cautious action wins.
One-click approval is offered only when every check is clean."""
from __future__ import annotations

from .models import ACTIONS, SEVERITY_ORDER, Check

_CAUTION = {a: i for i, a in enumerate(ACTIONS)}


def recommend(checks: list[Check]) -> dict:
    actions = [c.action for c in checks if c.action]
    action = min(actions, key=_CAUTION.__getitem__) if actions else "refill_as_is"
    problems = sorted((c for c in checks if c.severity != "ok"), key=lambda c: SEVERITY_ORDER[c.severity])
    blocking = [c for c in problems if c.severity in ("critical", "major")]
    rationale = [_line(c) for c in problems] or ["All checks passed:"] + [_line(c) for c in checks]
    return {
        "action": action,
        "follow_ups": sorted({c.follow_up for c in checks if c.follow_up}),
        "has_critical": any(c.severity == "critical" for c in checks),
        "one_click_approve": action == "refill_as_is" and not blocking,
        "unsigned_rules": sorted({c.id for c in checks if not c.signed_off}),
        "rationale": rationale,
    }


def _line(c: Check) -> str:
    src = f"; source: {c.source}" if c.source else ""
    return f"[{c.severity.upper()}] {c.message} ({c.id}{src})"
