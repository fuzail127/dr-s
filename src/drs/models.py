"""Plain data types shared by the engine. No logic beyond simple lookups."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

SEVERITY_ORDER = {"critical": 0, "major": 1, "minor": 2, "ok": 3}
# Recommendation actions, most cautious first (FR-2.3). The most cautious one any check asks for wins.
ACTIONS = ("hold_and_book_visit", "switch_drug", "change_dose", "refill_and_order_labs", "refill_as_is")
REQUEST_TYPES = ("ran_out", "side_effect", "not_received", "question")
PHYSICIAN_ACTIONS = ("approve", "modify", "order_labs", "book_appointment", "reject")
LANGUAGES = ("en", "ar")


@dataclass(frozen=True)
class Drug:
    id: str
    name_en: str
    name_ar: str
    drug_class: str
    otc: bool = False
    brands: tuple[str, ...] = ()
    match: tuple[str, ...] = ()  # extra names the FHIR importer recognises in product names
    label_name: str | None = None  # the name openFDA files the label under, when it differs

    def name(self, lang: str) -> str:
        return self.name_ar if lang == "ar" else self.name_en


@dataclass
class Medication:
    id: str
    drug: str
    dose: str
    status: str = "active"
    prescription_expires: date | None = None
    refills_remaining: int | None = None
    last_review: date | None = None
    dispenses: list[date] | None = field(default_factory=list)  # None: no dispensing record connected


@dataclass(frozen=True)
class Lab:
    test: str
    value: float
    unit: str
    date: date


@dataclass
class Patient:
    id: str
    name_en: str
    name_ar: str
    sex: str
    birth_date: date
    language: str
    city: str
    as_of: date  # the demo clock: every age and "days ago" is measured from this date
    medications: list[Medication]
    labs: list[Lab]
    # Active medicines on record that rules/drugs.yaml doesn't know (from an import). Never ignored:
    # reconciliation flags each one and the red-flag screen widens to every rule (fails closed).
    unrecognised_meds: list[str] = field(default_factory=list)
    source: str = "scenario"

    def age(self) -> int:
        b, t = self.birth_date, self.as_of
        return t.year - b.year - ((t.month, t.day) < (b.month, b.day))

    def med(self, med_id: str) -> Medication:
        for m in self.medications:
            if m.id == med_id:
                return m
        raise KeyError(f"Patient {self.id} has no medication {med_id!r}")

    def active_meds(self) -> list[Medication]:
        return [m for m in self.medications if m.status == "active"]

    def labs_for(self, test: str) -> list[Lab]:
        """Newest first."""
        return sorted((x for x in self.labs if x.test == test), key=lambda x: x.date, reverse=True)


@dataclass
class PatientRequest:
    patient_id: str
    medication_id: str
    type: str
    language: str = "en"
    message: str = ""
    symptoms: list[str] = field(default_factory=list)  # structured symptoms the patient tapped
    answers: dict = field(default_factory=dict)  # structured follow-up answers (FR-1.3)
    reported_other_meds: list[str] = field(default_factory=list)  # drug ids the patient takes that may not be on record
    reported_not_taking: list[str] = field(default_factory=list)  # medication ids the patient says they stopped

    def __post_init__(self) -> None:
        if self.type not in REQUEST_TYPES:
            raise ValueError(f"Unknown request type {self.type!r}; expected one of {REQUEST_TYPES}")
        if self.language not in LANGUAGES:
            raise ValueError(f"Unknown language {self.language!r}; expected one of {LANGUAGES}")


@dataclass(frozen=True)
class Check:
    id: str  # the rule id, or the name of a built-in check
    severity: str  # critical | major | minor | ok
    message: str
    action: str | None = None  # the recommendation this check pushes toward
    follow_up: str | None = None  # e.g. "order_labs:egfr", "book_review"
    source: str | None = None
    signed_off: bool = True  # False when the rule is a placeholder that no clinician has approved


@dataclass(frozen=True)
class RedFlagHit:
    rule_id: str
    label: str
    message_key: str  # which patient message to show (emergency | crisis)
    matched: tuple[str, ...]
    signed_off: bool
