"""Polls EOS, feeds it the state of charge and carries the plan out."""

from __future__ import annotations

import logging

import aiohttp
from datetime import timedelta

from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from . import drivers, solcast
from .const import (CONF_SOLCAST_KEY, CONF_SOLCAST_SITE, CONF_LOAD_POWER, CONF_DRIVER, CONF_DRIVER_OPTIONS, CONF_MAX_CHARGE_W, CONF_MAX_DISCHARGE_W,
                    CONF_MAX_PLAN_AGE_MIN, CONF_REASSERT_MIN, CONF_RESOURCE, CONF_SOC, CONF_URL,
                    DEFAULT_MAX_PLAN_AGE_MIN, DEFAULT_REASSERT_MIN, DOMAIN, FORECAST_KEYS, UPDATE_INTERVAL_S)
from .eos_client import EosClient, EosError
from .journal import ERROR, IN, OUT, SWITCH, Journal, short
from .eos_config import K_LOAD_SOURCE, K_PV_PROVIDER, LOAD_HISTORY, PV_SOLCAST
from .load_forecast import forecast as load_forecast
from .plan import MODE_EXPORT, Command, current_command, fallback, forced, series

_LOGGER = logging.getLogger(__name__)


class EosCoordinator(DataUpdateCoordinator[dict]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry,
                         update_interval=timedelta(seconds=UPDATE_INTERVAL_S))
        self.settings = {**entry.data, **entry.options}
        self.client = EosClient(async_get_clientsession(hass), self.settings[CONF_URL])
        self.driver = drivers.create(hass, self.settings.get(CONF_DRIVER, "none"),
                                     self.settings.get(CONF_DRIVER_OPTIONS))
        # The journal outlives a reload of the entry (every save reloads), not a restart.
        self.journal: Journal = hass.data.setdefault(f"{DOMAIN}_journal", {}).setdefault(entry.entry_id, Journal())
        self.control = False  # set by the switch entities
        self.dry_run = True
        self.last_action = "none"
        self.last_action_at = None
        self._applied = None
        self._applied_at = None
        self._solution = None
        self._solution_id = None
        self._forecast = []
        self._load_pushed_at = None
        self._solcast_store = Store(hass, 1, f"{DOMAIN}.solcast")
        self._solcast = None  # the last answer of Solcast; kept over restarts to save calls
        self._solcast_sent = False
        self.load_info = None  # what the last own load forecast was built from
        self._override_store = Store(hass, 1, f"{DOMAIN}.override")
        self.override = None  # {"mode", "power_w", "until"}: a mode the user forces; kept over restarts
        self._override_loaded = False

    def log(self, kind: str, code: str, data: dict | None = None, key: str | None = None) -> None:
        self.journal.add(kind, code, data, when=dt_util.utcnow(), key=key)

    async def _push_soc(self) -> str | None:
        """Give EOS the state of charge; EOS plans with an empty battery without it."""
        state = self.hass.states.get(self.settings.get(CONF_SOC, ""))
        if state is None:
            return "soc_missing"
        try:
            percent = float(state.state)
        except ValueError:
            return "soc_invalid"  # also unknown and unavailable
        if not 0 <= percent <= 100:
            return "soc_invalid"
        # Stamped with now: a sensor that reports only changes (a full battery) is still current.
        await self.client.put_measurement(f"{self.settings[CONF_RESOURCE]}-soc-factor",
                                          round(percent / 100, 4), dt_util.now())
        self.log(OUT, "soc", {"percent": percent, "key": f"{self.settings[CONF_RESOURCE]}-soc-factor"}, key="soc")
        return None

    async def _async_update_data(self) -> dict:
        now = dt_util.utcnow()
        cfg = self.settings
        problems, plan, health = [], None, {}
        try:
            soc_problem = await self._push_soc()
            if soc_problem:
                problems.append(soc_problem)
            health = await self.client.health()
            load_problem = await self._push_load() or await self._push_solcast()
            if load_problem:
                problems.append(load_problem)
            plan = await self.client.plan()
            if plan.get("id") != self._solution_id:
                self._solution = await self.client.solution()
                self._solution_id = plan.get("id")
                await self._load_forecast()
                self._log_plan(plan)
        except EosError as error:
            _LOGGER.warning("EOS: %s", error)
            problems.append("eos_unreachable")
            self.log(ERROR, "eos_error", {"text": short(str(error))}, key=str(error)[:80])
        command = current_command(
            plan, cfg[CONF_RESOURCE], now, cfg[CONF_MAX_CHARGE_W], cfg[CONF_MAX_DISCHARGE_W],
            timedelta(minutes=cfg.get(CONF_MAX_PLAN_AGE_MIN, DEFAULT_MAX_PLAN_AGE_MIN)))
        if command.reason != "plan":
            problems.append(command.reason)
        for problem in problems:
            if problem != "eos_unreachable":
                self.log(ERROR, "problem", {"problem": problem}, key=problem)
        command = await self._overridden(command, now)
        await self._execute(command)
        return {"command": command, "plan": plan or {}, "health": health, "problems": problems,
                "solution": self._solution or {}, "forecast": self._forecast,
                "series": series(self._solution, cfg[CONF_RESOURCE])}

    def _log_plan(self, plan: dict) -> None:
        """A new plan: its mode changes for the battery, and what the solution costs."""
        steps, last = [], None
        for row in plan.get("instructions") or []:
            if row.get("resource_id") != self.settings[CONF_RESOURCE] or row.get("operation_mode_id") == last:
                continue
            last = row.get("operation_mode_id")
            steps.append({"t": row.get("execution_time"), "mode": last, "factor": row.get("operation_mode_factor")})
        solution = self._solution or {}
        self.log(IN, "plan", {
            "generated": plan.get("generated_at"), "steps": steps, "costs": solution.get("total_costs_amt"),
            "revenues": solution.get("total_revenues_amt"), "losses_wh": solution.get("total_losses_energy_wh"),
        }, key="|".join(f"{step['t']}{step['mode']}" for step in steps[1:]) or "steady")

    @property
    def solcast_info(self) -> dict | None:
        state = self._solcast
        if self.settings.get(K_PV_PROVIDER) != PV_SOLCAST or not state:
            return None
        forecast = state.get("forecast")
        return {"fetched": state.get("fetched"), "error": None if state.get("ok", True) else state.get("error"),
                "days": solcast.kwh_by_day(forecast, dt_util.DEFAULT_TIME_ZONE) if forecast else {}}

    async def _push_solcast(self) -> str | None:
        """Every 3 hours: the PV forecast from Solcast, handed to EOS. The answer is kept over restarts."""
        cfg = self.settings
        if cfg.get(K_PV_PROVIDER) != PV_SOLCAST:
            return None
        key, site = cfg.get(CONF_SOLCAST_KEY), cfg.get(CONF_SOLCAST_SITE)
        if not key or not site:
            return "solcast_setup"
        if self._solcast is None:
            self._solcast = await self._solcast_store.async_load() or {}
        state, now = self._solcast, dt_util.utcnow()
        attempt = dt_util.parse_datetime(state["attempt"]) if state.get("attempt") else None
        if solcast.due(attempt, state.get("ok", True), now):
            state["attempt"] = now.isoformat()
            try:
                async with async_get_clientsession(self.hass).get(
                        solcast.URL.format(site=site), params=solcast.PARAMS,
                        headers={"Authorization": f"Bearer {key}"}, timeout=aiohttp.ClientTimeout(total=30)) as answer:
                    if answer.status == 429:
                        raise PermissionError("limit")
                    answer.raise_for_status()
                    state["forecast"] = solcast.parse(await answer.json(content_type=None))
                state.update(ok=True, error=None, fetched=now.isoformat())
                self._solcast_sent = False
                self.log(IN, "solcast", {"days": solcast.kwh_by_day(state["forecast"], dt_util.DEFAULT_TIME_ZONE),
                                         "values": len(state["forecast"]["watts"])})
            except PermissionError:
                state.update(ok=False, error="limit")
                self.log(ERROR, "problem", {"problem": "solcast_limit"})
            except (aiohttp.ClientError, TimeoutError, ValueError) as error:
                state.update(ok=False, error="failed")
                self.log(ERROR, "solcast_error", {"text": type(error).__name__})
                _LOGGER.warning("Solcast: %s", type(error).__name__ if isinstance(error, aiohttp.ClientResponseError)
                                else error)
            await self._solcast_store.async_save(state)
        fetched = dt_util.parse_datetime(state["fetched"]) if state.get("fetched") else None
        if state.get("forecast") and fetched and not self._solcast_sent and now - fetched < solcast.MAX_AGE:
            await self.client.import_prediction(PV_SOLCAST, solcast.eos_import(state["forecast"]))
            self._solcast_sent = True
            self.log(OUT, "pv_import", {"provider": PV_SOLCAST, "values": len(state["forecast"]["watts"]),
                                        "start": state["forecast"]["start"], "minutes": state["forecast"]["minutes"]})
        if state.get("ok", True):
            return None
        return "solcast_limit" if state.get("error") == "limit" else "solcast_failed"

    async def _push_load(self) -> str | None:
        """Once an hour: the load forecast from the measured history of the house, for three days."""
        entity = self.settings.get(CONF_LOAD_POWER)
        if self.settings.get(K_LOAD_SOURCE) != LOAD_HISTORY:
            return None
        if not entity:
            return "load_history_missing"
        now = dt_util.now()
        if self._load_pushed_at and now - self._load_pushed_at < timedelta(hours=1):
            return None
        start = dt_util.start_of_local_day()
        stats = await get_instance(self.hass).async_add_executor_job(
            statistics_during_period, self.hass, dt_util.as_utc(start - timedelta(days=28)), None,
            {entity}, "hour", None, {"mean"})
        state = self.hass.states.get(entity)
        unit = state.attributes.get("unit_of_measurement") if state else None
        factor = {"kW": 1000.0, "MW": 1e6}.get(unit, 1.0)
        samples = []
        for row in stats.get(entity) or []:
            when = row["start"]
            when = dt_util.as_local(dt_util.utc_from_timestamp(when) if isinstance(when, (int, float)) else when)
            if row.get("mean") is not None:
                samples.append((when.weekday(), when.hour, abs(row["mean"]) * factor))
        slots = [start + timedelta(hours=hour) for hour in range(72)]
        values = load_forecast(samples, [(slot.weekday(), slot.hour) for slot in slots])
        if values is None:
            return "load_history_missing"
        await self.client.import_prediction("LoadImport", {
            "start_datetime": start.isoformat(), "interval": "1 hour", "loadforecast_power_w": values})
        self._load_pushed_at = now
        self.log(OUT, "load_import", {"provider": "LoadImport", "values": len(values), "start": start.isoformat(),
                                      "hours_of_history": len(samples), "kwh_today": round(sum(values[:24]) / 1000, 1),
                                      "first_day_w": [round(value) for value in values[:24]]})
        self.load_info = {"hours": len(samples), "kwh_per_day": round(sum(values[:24]) / 1000, 1)}
        _LOGGER.info("EOS Cockpit load forecast from %s hours of history: %s kWh today",
                     len(samples), self.load_info["kwh_per_day"])
        return None

    async def _load_forecast(self) -> None:
        """Prices and forecasts from local midnight for two days, for the charts. Optional."""
        start = dt_util.start_of_local_day()
        try:
            rows = await self.client.forecast(FORECAST_KEYS, start, start + timedelta(days=2))
        except EosError as error:
            _LOGGER.debug("EOS forecast not available: %s", error)
            return
        self._forecast = [{"t": stamp, "price": row.get(FORECAST_KEYS[0]), "pv_w": row.get(FORECAST_KEYS[1]),
                           "load_w": row.get(FORECAST_KEYS[2])} for stamp, row in sorted(rows.items())]

    async def _overridden(self, command: Command, now) -> Command:
        """The forced mode while it lasts. When it ends, the hardware goes back to the plan or to neutral."""
        if not self._override_loaded:
            self._override_loaded = True
            self.override = await self._override_store.async_load() or None
        if not self.override:
            return command
        until = dt_util.parse_datetime(self.override["until"])
        if until and now < until:
            cfg = self.settings
            limit = cfg[CONF_MAX_DISCHARGE_W] if self.override["mode"] == MODE_EXPORT else cfg[CONF_MAX_CHARGE_W]
            return forced(self.override["mode"], self.override.get("power_w"), limit, until)
        await self.set_override(None, refresh=False)
        return command

    async def set_override(self, override: dict | None, refresh: bool = True) -> None:
        had = self.override
        self.override = override
        if override or had:
            self.log(SWITCH, "override", override or {"ended": True})
        self._override_loaded = True
        await self._override_store.async_save(override or {})
        self._applied = None
        if had and not override and not self.control:
            await self.release()  # nobody else would take the forced mode back
        if refresh:
            await self.async_request_refresh()

    async def _execute(self, command: Command, force: bool = False) -> None:
        """Write to the hardware only on a change, and again after the re-assert time."""
        if not self.control and command.reason != "override":
            return
        now = dt_util.utcnow()
        reassert = timedelta(minutes=self.settings.get(CONF_REASSERT_MIN, DEFAULT_REASSERT_MIN))
        unchanged = self._applied == command.key() and self._applied_at and now - self._applied_at < reassert
        if unchanged and not force:
            return
        text = f"{command.mode} {'' if command.power_w is None else round(command.power_w)} ({command.reason})"
        if self.dry_run:
            self.last_action = "dry run: " + text
            _LOGGER.info("EOS Cockpit dry run: would apply %s", text)
            self.log(SWITCH, "dry_run", {"mode": command.mode, "power_w": command.power_w, "reason": command.reason,
                                         "eos_mode": command.eos_mode}, key=text)
        else:
            try:
                self.last_action = await self.driver.apply(command)
                _LOGGER.info("EOS Cockpit applied %s: %s", text, self.last_action)
                self.log(SWITCH, "applied", {"mode": command.mode, "power_w": command.power_w, "reason": command.reason,
                                             "eos_mode": command.eos_mode, "done": self.last_action}, key=text)
            except Exception as error:  # noqa: BLE001 - a hardware error must not stop the polling
                self.last_action = f"error: {error}"
                _LOGGER.error("EOS Cockpit could not apply %s: %s", text, error)
                self.log(ERROR, "switch_error", {"mode": command.mode, "text": short(str(error))}, key=text)
                return  # not marked as applied: the next cycle tries again
        self._applied, self._applied_at, self.last_action_at = command.key(), now, now

    async def release(self) -> None:
        """Hand the hardware back: neutral state, written once even when nothing changed."""
        was = self.control
        self.control = True
        await self._execute(fallback("released"), force=True)
        self.control = was
        self._applied = None
