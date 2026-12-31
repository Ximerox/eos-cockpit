"""Generic module: one Home Assistant script per mode. Works with any inverter.

Every script is started with these variables:
    mode      normal | charge | hold | export
    power_w   wanted power in W (0 when the mode has none), also passed as power
    factor    share of the maximum power, 0..1
    eos_mode  the operation mode as EOS names it
    minutes   how long the mode is planned to last
"""

from __future__ import annotations

import voluptuous as vol
from homeassistant.helpers import selector
from homeassistant.util import dt as dt_util

from ..plan import MODE_CHARGE, MODE_EXPORT, MODE_HOLD, MODE_NORMAL, Command
from . import Driver, suggested

KEYS = {MODE_NORMAL: "script_normal", MODE_CHARGE: "script_charge", MODE_HOLD: "script_hold",
        MODE_EXPORT: "script_export"}


class ScriptDriver(Driver):
    id = "script"

    @staticmethod
    def schema(options: dict) -> vol.Schema:
        pick = selector.EntitySelector(selector.EntitySelectorConfig(domain="script"))
        return vol.Schema({
            vol.Required(KEYS[MODE_NORMAL], description=suggested(options, KEYS[MODE_NORMAL])): pick,
            vol.Optional(KEYS[MODE_CHARGE], description=suggested(options, KEYS[MODE_CHARGE])): pick,
            vol.Optional(KEYS[MODE_HOLD], description=suggested(options, KEYS[MODE_HOLD])): pick,
            vol.Optional(KEYS[MODE_EXPORT], description=suggested(options, KEYS[MODE_EXPORT])): pick,
        })

    async def apply(self, command: Command) -> str:
        mode = command.mode
        entity = self.options.get(KEYS[mode])
        if not entity:
            # No script for this mode: the inverter keeps working on its own.
            mode, entity = MODE_NORMAL, self.options.get(KEYS[MODE_NORMAL])
        if not entity:
            return "no script configured"
        power = round(command.power_w or 0)
        minutes = 720
        if command.until is not None:
            minutes = max(15, min(1440, int((command.until - dt_util.utcnow()).total_seconds() // 60) + 10))
        variables = {"mode": mode, "power_w": power, "power": power, "factor": command.factor,
                     "eos_mode": command.eos_mode, "minutes": minutes, "dauer": minutes}
        await self._call("script", "turn_on", entity, variables=variables)
        return f"{entity} (mode={mode}, power_w={power})"
