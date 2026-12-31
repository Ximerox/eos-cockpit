"""Tests for solcast.py. Run: python tests/test_solcast.py"""
import importlib.util, pathlib, sys
from datetime import datetime, timedelta, timezone

path = pathlib.Path(__file__).parent.parent / "custom_components/eos_cockpit/solcast.py"
spec = importlib.util.spec_from_file_location("solcast", path)
sc = importlib.util.module_from_spec(spec); sys.modules["solcast"] = sc; spec.loader.exec_module(sc)

ROWS = [{"pv_estimate": 0.0, "pv_estimate10": 0, "pv_estimate90": 0, "period_end": "2027-01-01T08:00:00.0000000Z", "period": "PT30M"},
        {"pv_estimate": 1.5, "period_end": "2027-01-01T08:30:00.0000000Z", "period": "PT30M"},
        {"pv_estimate": 3.25, "period_end": "2027-01-01T09:00:00.0000000Z", "period": "PT30M"}]


def test_parse():
    f = sc.parse({"forecasts": list(reversed(ROWS))})  # the order must not matter
    assert f == {"start": "2027-01-01T07:30:00+00:00", "minutes": 30, "watts": [0.0, 1500.0, 3250.0]}, f
    body = sc.eos_import(f)
    assert body["interval"] == "30 minutes" and body["pvforecast_ac_power"] == [0.0, 1500.0, 3250.0], body
    assert sc.kwh_by_day(f, timezone(timedelta(hours=1))) == {"2027-01-01": 2.4}


def test_gap_and_bad_rows():
    rows = ROWS + [{"pv_estimate": 9, "period_end": "2027-01-01T10:30:00.0000000Z", "period": "PT30M"},
                   {"pv_estimate": None, "period_end": "2027-01-01T11:00:00.0000000Z", "period": "PT30M"}]
    assert len(sc.parse({"forecasts": rows})["watts"]) == 3  # cut at the gap
    for bad in ({}, {"forecasts": []}, {"forecasts": [{"pv_estimate": 1}]}):
        try:
            sc.parse(bad)
        except ValueError:
            continue
        raise AssertionError(bad)


def test_due():
    now = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)
    assert sc.due(None, True, now)
    assert not sc.due(now - timedelta(hours=2, minutes=59), True, now)
    assert sc.due(now - timedelta(hours=3), True, now)
    assert not sc.due(now - timedelta(minutes=59), False, now) and sc.due(now - timedelta(hours=1), False, now)
    assert 24 / (sc.FETCH_EVERY.total_seconds() / 3600) <= 10  # the free plan


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test(); print("ok", name)
