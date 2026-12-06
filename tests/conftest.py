from datetime import date

import pytest

from drs.models import Lab, Medication, Patient
from drs.store import Store


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "state.json")


def make_patient(*drug_ids: str, labs: list[Lab] | None = None, **med_kwargs) -> Patient:
    """A synthetic test patient on the given drugs (M0, M1, …), as of 2026-12-06."""
    meds = [Medication(id=f"M{i}", drug=d, dose="1 tablet daily", prescription_expires=date(2027, 6, 1),
                       refills_remaining=2, last_review=date(2026, 6, 1), dispenses=[date(2026, 11, 20)], **med_kwargs)
            for i, d in enumerate(drug_ids)]
    return Patient(id="T1", name_en="Test Patient", name_ar="مريض تجريبي", sex="F", birth_date=date(1970, 1, 1),
                   language="en", city="Riyadh", as_of=date(2026, 12, 6), medications=meds, labs=labs or [])
