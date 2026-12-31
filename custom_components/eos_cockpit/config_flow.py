"""Setup dialog: EOS address, battery, hardware module. Entities are picked, never typed."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import drivers
from .const import (CONF_DRIVER, CONF_DRIVER_OPTIONS, CONF_MAX_CHARGE_W, CONF_MAX_DISCHARGE_W,
                    CONF_MAX_PLAN_AGE_MIN, CONF_REASSERT_MIN, CONF_RESOURCE, CONF_SOC, CONF_URL,
                    DEFAULT_MAX_PLAN_AGE_MIN, DEFAULT_REASSERT_MIN, DEFAULT_URL, DOMAIN)
from .eos_client import EosClient, EosError


def _watts(maximum: int = 100000) -> selector.NumberSelector:
    return selector.NumberSelector(selector.NumberSelectorConfig(
        min=0, max=maximum, step=100, unit_of_measurement="W", mode=selector.NumberSelectorMode.BOX))


def _minutes() -> selector.NumberSelector:
    return selector.NumberSelector(selector.NumberSelectorConfig(
        min=5, max=240, step=5, unit_of_measurement="min", mode=selector.NumberSelectorMode.BOX))


class _Steps:
    """Steps shared by first setup and later changes."""

    _values: dict
    _batteries: dict

    async def _load_batteries(self, url: str) -> None:
        """Battery ids and power limits as EOS knows them."""
        config = await EosClient(async_get_clientsession(self.hass), url).config()
        found = (config.get("devices") or {}).get("batteries") or {}
        if isinstance(found, list):
            found = {row.get("device_id"): row for row in found if row.get("device_id")}
        self._batteries = found

    async def async_step_battery(self, user_input=None):
        if user_input is not None:
            self._values.update(user_input)
            return await self.async_step_driver()
        old = self._values
        ids = list(self._batteries) or [old.get(CONF_RESOURCE, "battery1")]
        first = old.get(CONF_RESOURCE, ids[0])
        limits = (self._batteries.get(first) or {}).get("profile_adjustment") or {}
        soc = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", device_class="battery"))
        schema = vol.Schema({
            vol.Required(CONF_RESOURCE, default=first): selector.SelectSelector(selector.SelectSelectorConfig(
                options=ids, mode=selector.SelectSelectorMode.DROPDOWN, custom_value=True)),
            vol.Required(CONF_SOC, description={"suggested_value": old.get(CONF_SOC)}): soc,
            vol.Required(CONF_MAX_CHARGE_W,
                         default=old.get(CONF_MAX_CHARGE_W, limits.get("max_charge_power_w") or 5000)): _watts(),
            vol.Required(CONF_MAX_DISCHARGE_W,
                         default=old.get(CONF_MAX_DISCHARGE_W, limits.get("max_discharge_power_w") or 5000)): _watts(),
            vol.Required(CONF_MAX_PLAN_AGE_MIN,
                         default=old.get(CONF_MAX_PLAN_AGE_MIN, DEFAULT_MAX_PLAN_AGE_MIN)): _minutes(),
            vol.Required(CONF_REASSERT_MIN, default=old.get(CONF_REASSERT_MIN, DEFAULT_REASSERT_MIN)): _minutes(),
        })
        return self.async_show_form(step_id="battery", data_schema=schema)

    async def async_step_driver(self, user_input=None):
        if user_input is not None:
            if user_input[CONF_DRIVER] != self._values.get(CONF_DRIVER):
                self._values[CONF_DRIVER_OPTIONS] = {}
            self._values.update(user_input)
            return await self.async_step_driver_options()
        schema = vol.Schema({vol.Required(CONF_DRIVER, default=self._values.get(CONF_DRIVER, "script")):
                             selector.SelectSelector(selector.SelectSelectorConfig(
                                 options=list(drivers.DRIVERS), translation_key="driver"))})
        return self.async_show_form(step_id="driver", data_schema=schema)

    async def async_step_driver_options(self, user_input=None):
        schema = drivers.DRIVERS[self._values[CONF_DRIVER]].schema(self._values.get(CONF_DRIVER_OPTIONS) or {})
        if user_input is None and schema.schema:
            return self.async_show_form(step_id="driver_options", data_schema=schema)
        # Replaced as a whole, so an entity the user cleared is really gone.
        self._values[CONF_DRIVER_OPTIONS] = dict(user_input or {})
        return self._finish()


class EosCockpitConfigFlow(_Steps, ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._values = {}
        self._batteries = {}

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            url = user_input[CONF_URL].strip().rstrip("/")
            try:
                await EosClient(async_get_clientsession(self.hass), url).health()
                await self._load_batteries(url)
            except EosError:
                errors["base"] = "cannot_connect"
            else:
                self._values[CONF_URL] = url
                return await self.async_step_battery()
        schema = vol.Schema({vol.Required(CONF_URL, default=(user_input or {}).get(CONF_URL, DEFAULT_URL)): str})
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    def _finish(self):
        return self.async_create_entry(title="EOS Cockpit", data=self._values)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return EosCockpitOptionsFlow()


class EosCockpitOptionsFlow(_Steps, OptionsFlow):
    def __init__(self) -> None:
        self._values = {}
        self._batteries = {}

    async def async_step_init(self, user_input=None):
        self._values = {**self.config_entry.data, **self.config_entry.options}
        try:
            await self._load_batteries(self._values[CONF_URL])
        except EosError:
            self._batteries = {}  # EOS is down: the stored battery id stays selectable
        return await self.async_step_battery()

    def _finish(self):
        return self.async_create_entry(title="", data=self._values)
