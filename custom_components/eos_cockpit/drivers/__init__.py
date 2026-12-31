"""Hardware modules. A module turns a Command into actions in Home Assistant.

To add hardware: create a module with a class deriving from Driver and list it in DRIVERS.
"""

from __future__ import annotations

import voluptuous as vol
from homeassistant.core import HomeAssistant

from ..plan import Command


class Driver:
    """Base of a hardware module."""

    id = "none"

    def __init__(self, hass: HomeAssistant, options: dict) -> None:
        self.hass = hass
        self.options = options

    @staticmethod
    def schema(options: dict) -> vol.Schema:
        """The form of the module, with entity selectors."""
        return vol.Schema({})

    async def apply(self, command: Command) -> str:
        """Carry out the command and return a short text of what was done."""
        return "display only"

    async def _call(self, domain: str, service: str, entity_id: str, **data) -> None:
        await self.hass.services.async_call(domain, service, {"entity_id": entity_id, **data}, blocking=True)


def suggested(options: dict, key: str) -> dict:
    """Show a stored value again when the form is reopened."""
    return {"suggested_value": options[key]} if options.get(key) not in (None, "") else {}


from .script import ScriptDriver  # noqa: E402
from .victron_gx import VictronGxDriver  # noqa: E402

DRIVERS: dict[str, type[Driver]] = {cls.id: cls for cls in (Driver, ScriptDriver, VictronGxDriver)}


def create(hass: HomeAssistant, driver_id: str, options: dict) -> Driver:
    return DRIVERS.get(driver_id, Driver)(hass, options or {})
