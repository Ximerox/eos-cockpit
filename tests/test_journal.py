"""Tests for journal.py. Run: python tests/test_journal.py"""
import importlib.util, pathlib, sys
from datetime import datetime, timedelta, timezone

path = pathlib.Path(__file__).parent.parent / "custom_components/eos_cockpit/journal.py"
spec = importlib.util.spec_from_file_location("journal", path)
j = importlib.util.module_from_spec(spec); sys.modules["journal"] = j; spec.loader.exec_module(j)
T = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)


def test_fold():
    log = j.Journal()
    for minute in range(3):
        log.add(j.OUT, "soc", {"percent": 40 + minute}, when=T + timedelta(minutes=minute), key="soc")
    log.add(j.SWITCH, "switch", {"text": "a"}, when=T, key="a")
    log.add(j.SWITCH, "switch", {"text": "b"}, when=T, key="b")
    log.add(j.SWITCH, "switch", {"text": "a"}, when=T, key="a")  # a, b, a stay three events
    log.add(j.OUT, "soc", {"percent": 50}, when=T + timedelta(minutes=9), key="soc")
    rows = log.entries()
    assert [row["code"] for row in rows] == ["soc", "switch", "switch", "switch"], rows
    assert rows[0]["count"] == 4 and rows[0]["data"] == {"percent": 50} and rows[0]["first"] == T.isoformat(), rows[0]
    assert rows[0]["t"] == (T + timedelta(minutes=9)).isoformat() and "key" not in rows[0]
    log.add(j.ERROR, "error", {"text": "x"}, when=T)  # no key: never folded
    log.add(j.ERROR, "error", {"text": "x"}, when=T)
    assert len(log.entries()) == 6


def test_size_and_short():
    log = j.Journal(size=5)
    for number in range(9):
        log.add(j.IN, "plan", {"n": number}, when=T, key=str(number))
    assert [row["data"]["n"] for row in log.entries()] == [8, 7, 6, 5, 4]
    assert j.short("x" * 400).endswith(" …") and len(j.short("x" * 400)) == 302 and j.short([1, 2]) == "[1, 2]"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test(); print("ok", name)
