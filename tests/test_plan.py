"""Tests of the plan logic. Run: python tests/test_plan.py [EOS url]"""

import importlib.util
import json
import pathlib
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

path = pathlib.Path(__file__).parent.parent / "custom_components" / "eos_cockpit" / "plan.py"
spec = importlib.util.spec_from_file_location("plan", path)
plan = importlib.util.module_from_spec(spec)
sys.modules["plan"] = plan
spec.loader.exec_module(plan)

T0 = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)
AGE = timedelta(minutes=30)


def make(rows, generated=T0, until=T0 + timedelta(hours=24)):
    return {"generated_at": generated.isoformat(), "valid_until": until.isoformat(),
            "instructions": [{"resource_id": r, "execution_time": (T0 + timedelta(minutes=m)).isoformat(),
                              "operation_mode_id": mode, "operation_mode_factor": f} for r, m, mode, f in rows]}


def cmd(p, minutes=5, **kw):
    return plan.current_command(p, "battery1", T0 + timedelta(minutes=minutes), 11000, 8000, kw.get("age", AGE))


def test_modes():
    p = make([("battery1", 0, "SELF_CONSUMPTION", 1.0), ("battery1", 10, "FORCED_CHARGE", 0.5),
              ("battery1", 20, "NON_EXPORT", 1.0), ("battery1", 25, "GRID_SUPPORT_EXPORT", 0.25),
              ("ev1", 1, "FORCED_CHARGE", 1.0)])
    c = cmd(p, 5)
    assert (c.mode, c.power_w, c.next_mode) == ("normal", None, "charge"), c
    assert c.until == T0 + timedelta(minutes=10)
    c = cmd(p, 15)
    assert (c.mode, c.power_w) == ("charge", 5500), c
    c = cmd(p, 22)
    assert (c.mode, c.power_w) == ("hold", 0), c
    c = cmd(p, 27)
    assert (c.mode, c.power_w) == ("export", 2000), c
    assert c.until == T0 + timedelta(hours=24)


def test_fallbacks():
    assert cmd(None).reason == "no_plan"
    assert cmd({"instructions": []}).reason == "no_plan"
    assert cmd(make([("battery1", 0, "FORCED_CHARGE", 1.0)]), 45).reason == "plan_stale"
    assert cmd(make([("battery1", 0, "FORCED_CHARGE", 1.0)], until=T0 + timedelta(minutes=2)), 5).reason == "plan_expired"
    assert cmd(make([("battery1", 10, "FORCED_CHARGE", 1.0)]), 5).reason == "no_instruction"
    assert cmd(make([("other", 0, "FORCED_CHARGE", 1.0)]), 5).reason == "no_instruction"
    c = cmd({"generated_at": "nonsense", "instructions": [{}]})
    assert (c.mode, c.power_w, c.reason) == ("normal", None, "plan_stale"), c


def test_odd_values():
    assert cmd(make([("battery1", 0, "FORCED_CHARGE", 0.0)])).mode == "hold"
    assert cmd(make([("battery1", 0, "SOMETHING_NEW", 1.0)])).mode == "normal"
    assert cmd(make([("battery1", 0, "FORCED_CHARGE", 7)])).power_w == 11000
    assert cmd(make([("battery1", 0, "FORCED_CHARGE", None)])).power_w == 11000
    assert cmd(make([("battery1", 0, "SELF_CONSUMPTION", 0.5)])).power_w == 4000
    a, b = cmd(make([("battery1", 0, "FORCED_CHARGE", 0.5)])), cmd(make([("battery1", 0, "FORCED_CHARGE", 0.503)]))
    assert a.key() == b.key()


def live(url):
    get = lambda p: json.load(urllib.request.urlopen(url + p, timeout=30))
    p, s = get("/v1/energy-management/plan"), get("/v1/energy-management/optimization/solution")
    now = datetime.now(timezone.utc)
    print("plan generated", p["generated_at"], "age min", round((now - plan.parse_time(p["generated_at"])).total_seconds() / 60))
    print("command", plan.current_command(p, "battery1", now, 11000, 11000, timedelta(minutes=30)))
    rows = plan.series(s, "battery1")
    assert rows and all(r["mode"] for r in rows), rows[:1]
    print(len(rows), "rows;", rows[0])
    print("modes", sorted({r["mode"] for r in rows}))


def test_forced():
    until = T0 + timedelta(hours=1)
    c = plan.forced("charge", 3000, 11000, until)
    assert (c.mode, c.power_w, c.reason, c.until) == ("charge", 3000.0, "override", until) and c.factor == 0.273, c
    assert plan.forced("charge", 50000, 11000, until).power_w == 11000  # never above the limit
    assert plan.forced("charge", None, 11000, until).power_w == 11000  # no power given: the maximum
    assert plan.forced("hold", 3000, 11000, until).power_w is None and plan.forced("normal", None, 11000, until).factor == 1.0


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
    if len(sys.argv) > 1:
        live(sys.argv[1].rstrip("/"))
