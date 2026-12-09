"""Load and validate the clinician-owned YAML rules. Malformed rules fail loudly at load time."""
from __future__ import annotations

import functools

import yaml

from .models import ACTIONS, Drug
from .paths import RULES_DIR
from .text import normalise


class RuleError(ValueError):
    """A rule file is missing, malformed or refers to something unknown."""


def _load(name: str) -> dict:
    path = RULES_DIR / f"{name}.yaml"
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise RuleError(f"{path} is empty or not a mapping")
    return data


def _require(rule: dict, *keys: str) -> None:
    missing = [k for k in keys if k not in rule]
    if missing:
        raise RuleError(f"Rule {rule.get('id', '?')} is missing {missing}")


def _check_action(rule: dict, action: str | None) -> None:
    if action is not None and action not in ACTIONS:
        raise RuleError(f"Rule {rule['id']}: unknown action {action!r}; expected one of {ACTIONS}")


def _normalise_patterns(rule: dict) -> None:
    rule["patterns"] = [[[normalise(t) for t in group] for group in p] for p in rule.get("patterns", [])]


@functools.lru_cache
def drugs() -> dict[str, Drug]:
    out = {}
    for k, v in _load("drugs")["drugs"].items():
        out[k] = Drug(id=k, name_en=v["name_en"], name_ar=v["name_ar"], drug_class=v["class"],
                      otc=bool(v.get("otc", False)), brands=tuple(v.get("brands", [])),
                      match=tuple(v.get("match", [])), label_name=v.get("label_name"))
    return out


def drug(drug_id: str) -> Drug:
    try:
        return drugs()[drug_id]
    except KeyError:
        raise RuleError(f"Unknown drug {drug_id!r}: add it to rules/drugs.yaml") from None


@functools.lru_cache
def red_flags() -> list[dict]:
    rules = _load("red_flags")["rules"]
    for r in rules:
        _require(r, "id", "label", "applies_to", "message", "source", "signed_off")
        if not r.get("patterns") and not r.get("symptoms"):
            raise RuleError(f"Rule {r['id']} has neither patterns nor symptoms, so it can never fire")
        r.setdefault("symptoms", [])
        _normalise_patterns(r)
    return rules


@functools.lru_cache
def monitoring() -> dict:
    data = _load("monitoring")
    for r in data["rules"]:
        _require(r, "id", "test", "max_age_days", "source", "signed_off")
        if ("drug" in r) == ("drug_class" in r):
            raise RuleError(f"Rule {r['id']} needs exactly one of drug / drug_class")
        r.setdefault("thresholds", [])
        for t in r["thresholds"]:
            if ("above" in t) == ("below" in t):
                raise RuleError(f"Rule {r['id']}: each threshold needs exactly one of above / below")
            _check_action(r, t.get("action"))
    return data


def policy() -> dict:
    return monitoring()["policy"]


def rules_for_drug(rule_list: list[dict], d: Drug) -> list[dict]:
    """Rules that target this drug by id or by class."""
    return [r for r in rule_list if r.get("drug") == d.id or r.get("drug_class") == d.drug_class]


@functools.lru_cache
def interactions() -> dict:
    data = _load("interactions")
    for r in data["pairs"] + data["duplication_groups"]:
        _require(r, "id", "classes", "severity", "effect", "source", "signed_off")
        _check_action(r, r.get("action"))
    return data


@functools.lru_cache
def side_effects() -> list[dict]:
    rules = _load("side_effects")["rules"]
    for r in rules:
        _require(r, "id", "patterns", "note", "source", "signed_off")
        _check_action(r, r.get("action"))
        _normalise_patterns(r)
    return rules


@functools.lru_cache
def symptom_terms() -> dict:
    """rules/symptom_terms.yaml: patient words for a side effect, and the label words for it."""
    data = _load("symptom_terms")
    _require(data, "source", "signed_off", "terms")
    for key, t in data["terms"].items():
        _require({"id": key, **t}, "en", "label")
        patterns = [[t.get("patient") or []]] if t.get("patient") else []
        t["patterns"] = patterns + t.get("patterns", [])
        if not t["patterns"]:
            raise RuleError(f"symptom_terms.yaml: {key} has no patient terms or patterns, so it can never match")
        _normalise_patterns(t)
    return data


@functools.lru_cache
def decisions() -> dict:
    """rules/decisions.yaml: refill supply options and appointment windows for the physician's decision."""
    data = _load("decisions")
    _require({"id": "decisions", **data}, "source", "signed_off", "supply", "appointment_windows", "default_window")
    s = data["supply"]
    if not (s["min_days"] <= s["default_days"] <= s["max_days"]
            and all(s["min_days"] <= d <= s["max_days"] for d in s["options_days"])):
        raise RuleError("decisions.yaml: supply options and default must lie within min_days..max_days")
    if data["default_window"] not in data["appointment_windows"]:
        raise RuleError(f"decisions.yaml: default_window {data['default_window']!r} is not an appointment window")
    for key, w in data["appointment_windows"].items():
        _require({"id": key, **w}, "days", "en", "ar")
    for key, n in (data.get("quick_notes") or {}).items():
        _require({"id": key, **n}, "en", "ar")
    return data


@functools.lru_cache
def labs_meta() -> dict:
    return _load("labs")["tests"]


@functools.lru_cache
def patient_chat() -> dict:
    """Request types, tappable symptoms, follow-up questions and chat text (rules/patient_chat.yaml)."""
    data = _load("patient_chat")
    known = {s for r in red_flags() for s in r["symptoms"]}
    unknown = set(data["symptoms"]) - known
    if unknown:
        raise RuleError(f"patient_chat.yaml symptoms {sorted(unknown)} match no rule in red_flags.yaml")
    return data


def answer_routes_to_physician(request_type: str, answers: dict) -> bool:
    """True when a structured answer says the physician must act (e.g. "no prescription")."""
    for q in patient_chat()["questions"].get(request_type) or []:
        option = q.get("options", {}).get(str(answers.get(q["id"])), {})
        if option.get("routes_to") == "physician":
            return True
    return False


def lab_name(test: str) -> str:
    return labs_meta().get(test, {}).get("name", test)


@functools.lru_cache
def messages() -> dict:
    return _load("messages")["messages"]


def message(key: str, lang: str, **fmt: str) -> str:
    try:
        template = messages()[key][lang]
    except KeyError:
        raise RuleError(f"rules/messages.yaml has no {lang!r} text for {key!r}") from None
    return template.format(**fmt).strip()
