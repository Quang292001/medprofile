"""Turn raw measurements into a structured report, driven by specs/reference_ranges.yaml."""
from datetime import date
from pathlib import Path

import yaml

SPEC_PATH = Path(__file__).resolve().parent.parent / "specs" / "reference_ranges.yaml"


def load_spec(path: Path = SPEC_PATH) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def age_on(dob: date, today: date) -> int:
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def _status(rule: dict, value: float, age: int) -> str:
    if rule.get("rule") == "age_delta":
        return "high" if value - age > rule["max_delta"] else "normal"
    if value < rule["low"]:
        return "low"
    if value > rule["high"]:
        return "high"
    return "normal"


def build_report(patient, measurements, spec: dict, today: date | None = None) -> dict:
    """Latest value per marker, grouped by source, with status and flags."""
    today = today or date.today()
    age = age_on(patient.dob, today)
    latest: dict[str, object] = {}
    for m in sorted(measurements, key=lambda x: x.taken_at):
        latest[m.marker] = m

    sections: dict[str, list[dict]] = {}
    flags: list[str] = []
    unknown: list[str] = []
    for marker, m in latest.items():
        rule = spec["markers"].get(marker)
        if rule is None:
            unknown.append(marker)
            continue
        status = _status(rule, m.value, age)
        item = {"marker": marker, "label": rule["label"], "value": m.value,
                "unit": m.unit or rule["unit"], "status": status,
                "taken_at": m.taken_at.isoformat()}
        if rule.get("rule") == "age_delta":
            item["age_delta"] = round(m.value - age, 1)
        sections.setdefault(rule["source"], []).append(item)
        if status != "normal":
            flags.append(f'{rule["label"]}: {m.value:g} {item["unit"]} ({status})')

    missing = sorted(set(spec["markers"]) - set(latest))
    return {
        "spec_version": spec.get("version"),
        "patient": {"age": age, "sex": patient.sex},  # no name: report is LLM-safe
        "sections": sections,
        "flags": flags,
        "missing_markers": missing,
        "unknown_markers": unknown,
    }
