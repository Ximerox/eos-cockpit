"""Reading an EOS plan and solution. No Home Assistant imports, so it is testable on its own."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

MODE_NORMAL, MODE_CHARGE, MODE_HOLD, MODE_EXPORT = "normal", "charge", "hold", "export"

# EOS operation mode -> driver mode. An unknown EOS mode falls back to normal.
EOS_MODES = {
    "SELF_CONSUMPTION": MODE_NORMAL,
    "PEAK_SHAVING": MODE_NORMAL,
    "FORCED_CHARGE": MODE_CHARGE,
    "GRID_SUPPORT_IMPORT": MODE_CHARGE,
    "NON_EXPORT": MODE_HOLD,
    "IDLE": MODE_HOLD,
    "GRID_SUPPORT_EXPORT": MODE_EXPORT,
}


@dataclass(frozen=True)
class Command:
    """What the hardware should do now."""

    mode: str
    power_w: float | None  # None: no limit
    factor: float
    eos_mode: str
    since: datetime | None = None
    until: datetime | None = None
    next_mode: str | None = None
    reason: str = "plan"

    def key(self) -> tuple[str, int]:
        """Two commands with the same key need no second write (100 W steps)."""
        return self.mode, round((self.power_w or 0) / 100)


def forced(mode: str, power_w: float | None, limit_w: float, until: datetime) -> Command:
    """A mode the user forces for a while, in place of the plan."""
    power = None
    if mode in (MODE_CHARGE, MODE_EXPORT):
        power = max(0.0, min(float(power_w or limit_w), float(limit_w)))
    factor = power / limit_w if power is not None and limit_w else 1.0
    return Command(mode, power, round(factor, 3), "OVERRIDE", until=until, next_mode=None, reason="override")


def fallback(reason: str) -> Command:
    """The neutral state: the inverter works on its own."""
    return Command(MODE_NORMAL, None, 1.0, "FALLBACK", reason=reason)


def parse_time(value) -> datetime | None:
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def plan_problem(plan: dict | None, now: datetime, max_age: timedelta) -> str | None:
    """Why the plan must not be used, or None when it is usable."""
    if not plan or not plan.get("instructions"):
        return "no_plan"
    generated = parse_time(plan.get("generated_at"))
    if generated is None or now - generated > max_age:
        return "plan_stale"
    until = parse_time(plan.get("valid_until"))
    if until is not None and until <= now:
        return "plan_expired"
    return None


def current_command(plan: dict | None, resource_id: str, now: datetime, max_charge_w: float,
                    max_discharge_w: float, max_age: timedelta) -> Command:
    """The command of the plan for a resource at a point in time, else the fallback."""
    problem = plan_problem(plan, now, max_age)
    if problem:
        return fallback(problem)
    rows = []
    for row in plan["instructions"]:
        when = parse_time(row.get("execution_time"))
        if row.get("resource_id") == resource_id and when is not None and row.get("operation_mode_id"):
            rows.append((when, row))
    rows.sort(key=lambda item: item[0])
    past = [item for item in rows if item[0] <= now]
    if not past:
        return fallback("no_instruction")
    when, row = past[-1]
    upcoming = [item for item in rows if item[0] > now]
    eos_mode = str(row["operation_mode_id"]).upper()
    mode = EOS_MODES.get(eos_mode, MODE_NORMAL)
    try:
        factor = min(1.0, max(0.0, float(row.get("operation_mode_factor", 1.0))))
    except (TypeError, ValueError):
        factor = 1.0
    if mode == MODE_CHARGE:
        power = factor * max_charge_w
    elif mode == MODE_EXPORT:
        power = factor * max_discharge_w
    elif mode == MODE_HOLD:
        power = 0.0
    else:
        power = None if factor >= 1.0 else factor * max_discharge_w
    # A charge or export with no power is nothing to do: keep the battery where it is.
    if mode in (MODE_CHARGE, MODE_EXPORT) and power < 1:
        mode, power = MODE_HOLD, 0.0
    next_mode = None
    until = parse_time(plan.get("valid_until"))
    if upcoming:
        until = upcoming[0][0]
        next_mode = EOS_MODES.get(str(upcoming[0][1]["operation_mode_id"]).upper(), MODE_NORMAL)
    return Command(mode, power, factor, eos_mode, when, until, next_mode)


def series(solution: dict | None, resource_id: str) -> list[dict]:
    """One row per interval of the solution, for charts."""
    if not solution:
        return []
    prediction = (solution.get("prediction") or {}).get("data") or {}
    planned = (solution.get("solution") or {}).get("data") or {}
    suffix = "_op_mode"
    rows = []
    for stamp in sorted(planned):
        plan_row, forecast = planned[stamp], prediction.get(stamp, {})
        eos_mode = None
        for key, value in plan_row.items():
            if key.startswith(resource_id + "_") and key.endswith(suffix) and value:
                eos_mode = key[len(resource_id) + 1:-len(suffix)].upper()
                break
        soc = plan_row.get(resource_id + "_soc_factor")
        rows.append({
            "t": stamp,
            "pv_wh": forecast.get("pvforecast_ac_energy_wh"),
            "load_wh": plan_row.get("load_energy_wh", forecast.get("loadforecast_energy_wh")),
            "price": forecast.get("elec_price_amt_kwh"),
            "feed_in": forecast.get("feed_in_tariff_amt_kwh"),
            "grid_in_wh": plan_row.get("grid_consumption_energy_wh"),
            "grid_out_wh": plan_row.get("grid_feedin_energy_wh"),
            "soc": None if soc is None else round(soc * 100, 1),
            "mode": EOS_MODES.get(eos_mode, MODE_NORMAL) if eos_mode else None,
        })
    return rows
