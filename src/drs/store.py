"""Tiny JSON-file store for packets, alerts, tickets and the patient outbox, plus an append-only
audit log (NFR-4). Good enough for a demo; swap it for a database later."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from .paths import var_dir

_KINDS = {"packets": "PKT", "alerts": "ALERT", "tickets": "TKT"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, path: Path | None = None):
        self.path = Path(path) if path else var_dir() / "state.json"
        self.audit_path = self.path.parent / "audit.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _read(self) -> dict:
        if not self.path.exists():
            return {"counter": 0, "packets": {}, "alerts": {}, "tickets": {}, "outbox": []}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data: dict) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, self.path)

    def add(self, kind: str, record: dict) -> str:
        data = self._read()
        data["counter"] += 1
        rid = f"{_KINDS[kind]}-{data['counter']:04d}"
        data[kind][rid] = {**record, "id": rid, "created_at": _now()}
        self._write(data)
        return rid

    def get(self, kind: str, rid: str) -> dict:
        try:
            return self._read()[kind][rid]
        except KeyError:
            raise KeyError(f"No {kind[:-1]} {rid!r}") from None

    def put(self, kind: str, rid: str, record: dict) -> None:
        data = self._read()
        data[kind][rid] = record
        self._write(data)

    def list(self, kind: str) -> list[dict]:
        return list(self._read()[kind].values())

    def send_to_patient(self, patient_id: str, text: str, ref: str) -> None:
        data = self._read()
        data["outbox"].append({"patient_id": patient_id, "text": text, "ref": ref, "at": _now()})
        self._write(data)

    def outbox(self, patient_id: str | None = None) -> list[dict]:
        return [m for m in self._read()["outbox"] if patient_id in (None, m["patient_id"])]

    def archive(self) -> Path | None:
        """Start a fresh demo: move the current state aside (kept, never deleted)."""
        if not self.path.exists():
            return None
        dest = self.path.with_name(f"state-{datetime.now():%Y%m%d-%H%M%S}.json")
        os.replace(self.path, dest)
        self.audit("demo_reset", archived_to=dest.name)
        return dest

    def audit(self, event: str, **details) -> None:
        with self.audit_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": _now(), "event": event, **details}, ensure_ascii=False, default=str) + "\n")

    def audit_log(self) -> list[dict]:
        if not self.audit_path.exists():
            return []
        return [json.loads(line) for line in self.audit_path.read_text(encoding="utf-8").splitlines() if line]
