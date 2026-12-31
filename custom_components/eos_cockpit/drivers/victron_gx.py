"""Victron GX in ESS mode, through the entities of a Victron integration in Home Assistant.

hold    discharge limit 0 W, scheduled charge off
normal  discharge limit released (or limited to power_w), scheduled charge off
charge  charge current limited to power_w / battery voltage, then a scheduled charge is started
export  not supported, treated as normal

The order of the writes follows scripts that run on a real MultiPlus-II system: the current
limit is set and confirmed before the scheduled charge starts.
"""

from __future__ import annotations

import asyncio
from datetime import timedelta

import voluptuous as vol
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import selector
from homeassistant.util import dt as dt_util

from ..plan import MODE_CHARGE, MODE_HOLD, Command
from . import Driver, suggested

ENTITIES = (  # key, domain, required
    ("discharge_limit", "number", True),
    ("charge_current", "number", False),
    ("battery_voltage", "sensor", False),
    ("schedule_days", "select", False),
    ("schedule_start", "time", False),
    ("schedule_duration", "number", False),
    ("schedule_soc", "number", False),
)
NUMBERS = (("release_discharge_w", -1), ("release_charge_a", 100), ("charge_target_soc", 100))


class VictronGxDriver(Driver):
    id = "victron_gx"

    @staticmethod
    def schema(options: dict) -> vol.Schema:
        fields = {}
        for key, domain, required in ENTITIES:
            marker = (vol.Required if required else vol.Optional)(key, description=suggested(options, key))
            fields[marker] = selector.EntitySelector(selector.EntitySelectorConfig(domain=domain))
        for key, default in NUMBERS:
            fields[vol.Required(key, default=options.get(key, default))] = selector.NumberSelector(
                selector.NumberSelectorConfig(min=-1, max=100000, step=1, mode=selector.NumberSelectorMode.BOX))
        return vol.Schema(fields)

    def _number(self, entity_id: str, fallback: float) -> float:
        state = self.hass.states.get(entity_id) if entity_id else None
        try:
            return float(state.state)
        except (AttributeError, TypeError, ValueError):
            return fallback

    async def _set(self, key: str, value: float) -> None:
        entity = self.options.get(key)
        if entity:
            await self._call("number", "set_value", entity, value=value)

    async def _schedule(self, on: bool) -> None:
        entity = self.options.get("schedule_days")
        if entity:
            await self._call("select", "select_option", entity, option="every_day" if on else "disabled_every_day")

    async def apply(self, command: Command) -> str:
        opt = self.options
        release_w, release_a = opt.get("release_discharge_w", -1), opt.get("release_charge_a", 100)
        if command.mode == MODE_CHARGE and opt.get("schedule_days"):
            power = command.power_w or 0
            amps = None
            if opt.get("charge_current"):
                volts = self._number(opt.get("battery_voltage"), 52.0)
                amps = max(1, min(release_a, round(power / max(volts, 1))))
                await self._set("charge_current", amps)
                # The scheduled charge must not start before the GX holds the limit.
                for _ in range(12):
                    if abs(self._number(opt["charge_current"], -99) - amps) < 0.5:
                        break
                    await asyncio.sleep(0.5)
                else:
                    raise HomeAssistantError("Victron: charge current limit was not confirmed")
            await self._set("discharge_limit", release_w)
            await self._set("schedule_soc", opt.get("charge_target_soc", 100))
            minutes = 720
            if command.until is not None:
                minutes = max(15, min(1440, int((command.until - dt_util.utcnow()).total_seconds() // 60) + 10))
            # The GX takes the duration in the unit of its entity; the scripts this follows used minutes.
            await self._set("schedule_duration", minutes)
            if opt.get("schedule_start"):
                start = (dt_util.now() - timedelta(minutes=1)).strftime("%H:%M:00")
                await self._call("time", "set_value", opt["schedule_start"], time=start)
            await self._schedule(True)
            return f"grid charge {round(power)} W" + (f" ({amps} A)" if amps else "")
        await self._schedule(False)
        await self._set("charge_current", release_a)
        if command.mode == MODE_HOLD:
            await self._set("discharge_limit", 0)
            return "discharge blocked"
        limit = release_w if command.power_w is None else round(command.power_w)
        await self._set("discharge_limit", limit)
        return "normal operation" + ("" if command.power_w is None else f", discharge up to {limit} W")
