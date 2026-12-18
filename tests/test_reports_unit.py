from datetime import date, datetime, timezone
from types import SimpleNamespace as NS

from app.reports import age_on, build_report, load_spec

SPEC = load_spec()
PATIENT = NS(dob=date(1990, 6, 15), sex="F")
T = datetime(2026, 12, 1, tzinfo=timezone.utc)


def m(marker, value, day=1):
    return NS(marker=marker, value=value, unit="", taken_at=T.replace(day=day))


def test_age_on_handles_birthday_not_yet_reached():
    assert age_on(date(1990, 6, 15), date(2026, 6, 14)) == 35
    assert age_on(date(1990, 6, 15), date(2026, 6, 15)) == 36


def test_status_low_normal_high():
    r = build_report(PATIENT, [m("glucose", 110), m("hdl", 55), m("vitamin_d", 12)], SPEC, date(2026, 12, 18))
    by = {i["marker"]: i["status"] for s in r["sections"].values() for i in s}
    assert by == {"glucose": "high", "hdl": "normal", "vitamin_d": "low"}
    assert len(r["flags"]) == 2


def test_latest_value_wins():
    r = build_report(PATIENT, [m("glucose", 130, day=1), m("glucose", 90, day=10)], SPEC, date(2026, 12, 18))
    item = r["sections"]["lab"][0]
    assert item["value"] == 90 and item["status"] == "normal"


def test_biological_age_delta_rule():
    r = build_report(PATIENT, [m("biological_age", 40)], SPEC, date(2026, 12, 18))  # chrono age 36
    item = r["sections"]["epigenetic"][0]
    assert item["age_delta"] == 4 and item["status"] == "high"


def test_missing_and_unknown_markers_and_no_name_leak():
    r = build_report(PATIENT, [m("glucose", 90), m("mystery", 1)], SPEC, date(2026, 12, 18))
    assert "mystery" in r["unknown_markers"] and "glucose" not in r["missing_markers"]
    assert "hdl" in r["missing_markers"]
    assert set(r["patient"]) == {"age", "sex"}
