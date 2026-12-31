"""Tests for load_forecast.py. Run: python tests/test_load_forecast.py"""
import importlib.util, pathlib, sys

path = pathlib.Path(__file__).parent.parent / "custom_components/eos_cockpit/load_forecast.py"
spec = importlib.util.spec_from_file_location("load_forecast", path)
lf = importlib.util.module_from_spec(spec); sys.modules["load_forecast"] = lf; spec.loader.exec_module(lf)


def test_too_little_history():
    assert lf.forecast([(0, h, 100.0) for h in range(24)], [(0, 0)]) is None


def test_hour_and_weekday():
    # 4 weeks: 200 W at night, 600 W by day, Sundays (6) 1000 W by day.
    samples = [(d % 7, h, (1000.0 if d % 7 == 6 else 600.0) if 8 <= h < 20 else 200.0) for d in range(28) for h in range(24)]
    night, weekday, sunday = lf.forecast(samples, [(2, 3), (2, 12), (6, 12)])
    assert night == 200.0, night
    assert 600 <= weekday < 660, weekday          # pulled up a little by the Sundays
    assert 800 < sunday < 1000, sunday            # between the general hour and the Sunday


def test_outlier_and_gaps():
    samples = [(d % 7, h, 300.0) for d in range(14) for h in range(24) if h != 5]
    samples.append((0, 12, 9000.0))               # one party
    samples += [(0, 1, None), (0, 2, -5.0), (0, 2, float("nan"))]
    noon, missing_hour = lf.forecast(samples, [(3, 12), (3, 5)])
    assert noon == 300.0, noon
    assert 300 <= missing_hour < 340, missing_hour  # no data for 05:00: the overall mean


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test(); print("ok", name)
