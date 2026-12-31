"""Solcast rooftop forecast: what to ask and how to read the answer. No Home Assistant imports.

The free plan allows 10 calls a day, so the caller asks every 3 hours (8 a day) and keeps the answer.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

URL = "https://api.solcast.com.au/rooftop_sites/{site}/forecasts"
PARAMS = {"format": "json", "hours": "72"}
FETCH_EVERY = timedelta(hours=3)
RETRY_AFTER_ERROR = timedelta(hours=1)
MAX_AGE = timedelta(hours=24)  # an older forecast is not handed to EOS any more


def _when(text: str) -> datetime:
    """Solcast writes seven decimals of a second; Python reads six."""
    text = re.sub(r"\.\d+", "", text.strip()).replace("Z", "+00:00")
    stamp = datetime.fromisoformat(text)
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)


def _minutes(period: str) -> int:
    match = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?", period or "")
    if not match or not (match.group(1) or match.group(2)):
        raise ValueError(f"period {period!r}")
    return int(match.group(1) or 0) * 60 + int(match.group(2) or 0)


def parse(payload: dict) -> dict:
    """{"start": ISO time, "minutes": step, "watts": [...]}: mean AC power per period, without gaps."""
    rows = []
    for entry in payload.get("forecasts") or []:
        kw = entry.get("pv_estimate")
        if kw is None or entry.get("period_end") is None:
            continue
        rows.append((_when(entry["period_end"]), _minutes(entry.get("period") or "PT30M"), float(kw)))
    if not rows:
        raise ValueError("no forecast rows")
    rows.sort()
    minutes = rows[0][1]
    step = timedelta(minutes=minutes)
    watts, expected = [], rows[0][0]
    for end, length, kw in rows:
        if length != minutes or end != expected:
            break  # a gap or a change of step: keep the part before it
        watts.append(round(max(kw, 0.0) * 1000, 1))
        expected = end + step
    return {"start": (rows[0][0] - step).isoformat(), "minutes": minutes, "watts": watts}


def due(last_attempt: datetime | None, last_ok: bool, now: datetime) -> bool:
    if last_attempt is None:
        return True
    return now - last_attempt >= (FETCH_EVERY if last_ok else RETRY_AFTER_ERROR)


def eos_import(forecast: dict) -> dict:
    """The body for PUT /v1/prediction/import/PVForecastImport."""
    return {"start_datetime": forecast["start"], "interval": f"{forecast['minutes']} minutes",
            "pvforecast_ac_power": forecast["watts"]}


def kwh_by_day(forecast: dict, tz) -> dict[str, float]:
    start, step = datetime.fromisoformat(forecast["start"]), timedelta(minutes=forecast["minutes"])
    days: dict[str, float] = {}
    for index, watts in enumerate(forecast["watts"]):
        day = (start + index * step).astimezone(tz).date().isoformat()
        days[day] = days.get(day, 0.0) + watts * forecast["minutes"] / 60000
    return {day: round(value, 1) for day, value in days.items()}
