"""Where the rule files, scenario files and runtime state live."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULES_DIR = ROOT / "rules"
SCENARIOS_DIR = ROOT / "scenarios"


def var_dir() -> Path:
    """Runtime state (packets, alerts, audit log). Override with DRS_VAR_DIR."""
    d = Path(os.environ.get("DRS_VAR_DIR", ROOT / "var"))
    d.mkdir(parents=True, exist_ok=True)
    return d
