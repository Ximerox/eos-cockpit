"""Load forecast from measured history: the average day of the house, hour by hour.

Half of each value is the mean of that hour on all days, half the mean of that hour on the same
weekday. No Home Assistant imports, so it runs in plain tests.
"""

from __future__ import annotations

MIN_SAMPLES = 48  # two days of hourly values; below that the forecast would be a guess


def _mean(values: list[float]) -> float:
    """Mean without the single highest value once there are five: one party is not a habit."""
    if len(values) >= 5:
        values = sorted(values)[:-1]
    return sum(values) / len(values)


def forecast(samples, slots) -> list[float] | None:
    """samples: (weekday 0-6, hour 0-23, watts). slots: (weekday, hour) to forecast. Watts per slot."""
    by_hour: dict[int, list[float]] = {}
    by_slot: dict[tuple[int, int], list[float]] = {}
    count = 0
    for weekday, hour, watts in samples:
        if watts is None or watts != watts or watts < 0:
            continue
        by_hour.setdefault(hour, []).append(watts)
        by_slot.setdefault((weekday, hour), []).append(watts)
        count += 1
    if count < MIN_SAMPLES:
        return None
    overall = sum(sum(v) for v in by_hour.values()) / count
    out = []
    for weekday, hour in slots:
        general = _mean(by_hour[hour]) if hour in by_hour else overall
        same_day = by_slot.get((weekday, hour)) or []
        value = (general + _mean(same_day)) / 2 if len(same_day) >= 2 else general
        out.append(round(value, 1))
    return out
