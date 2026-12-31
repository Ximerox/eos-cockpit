"""Setup dialog. Everything EOS needs is asked here and written to EOS; entities are picked, never typed.

First setup walks through all sections. "Configure" shows a menu of the same sections.
"""

from __future__ import annotations

import logging

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import drivers
from .const import (CONF_BATTERY_CHARGE_POSITIVE, CONF_BATTERY_POWER, CONF_GRID_IMPORT_POSITIVE, CONF_GRID_POWER,
                    CONF_LOAD_POWER, CONF_PV_POWER, CONF_DRIVER, CONF_DRIVER_OPTIONS, CONF_MAX_CHARGE_W, CONF_MAX_DISCHARGE_W,
                    CONF_MAX_PLAN_AGE_MIN, CONF_REASSERT_MIN, CONF_RESOURCE, CONF_SOC, CONF_URL,
                    DEFAULT_MAX_PLAN_AGE_MIN, DEFAULT_REASSERT_MIN, DEFAULT_URL, DOMAIN)
from .eos_client import EosClient, EosError
from .const import CONF_SOLCAST_KEY, CONF_SOLCAST_SITE
from .eos_config import (PV_SOLCAST, K_LOAD_SOURCE, LOAD_HISTORY, LOAD_PROFILE, K_CAPACITY_KWH, K_CHARGE_EFF, K_DISCHARGE_EFF, K_FEED_IN_CT, K_FIXED_CT, K_LAT, K_LON, K_MAX_SOC, K_MIN_SOC, K_PLANES,
                         K_PRICE, K_PV_PROVIDER, K_TOKEN, K_WEATHER, K_YEAR_KWH, PRICE_FIXED, PRICE_PROVIDERS,
                         PRICE_TIBBER, PV_PROVIDERS, TOKEN_PATH, WEATHER_PROVIDERS, plan_writes, read_values)

_LOGGER = logging.getLogger(__name__)

# The sections in the order of the first setup.
ORDER = ("location", "pv", "price", "energy", "battery", "measurements", "driver", "apply")
ADD_ANOTHER = "add_another"


def _number(minimum, maximum, step, unit=None) -> selector.NumberSelector:
    return selector.NumberSelector(selector.NumberSelectorConfig(
        min=minimum, max=maximum, step=step, unit_of_measurement=unit, mode=selector.NumberSelectorMode.BOX))


def _dropdown(options, key=None) -> selector.SelectSelector:
    extra = {"translation_key": key} if key else {}  # None is not a valid translation key
    return selector.SelectSelector(selector.SelectSelectorConfig(
        options=list(options), mode=selector.SelectSelectorMode.DROPDOWN, **extra))


class _Steps:
    """The sections, shared by first setup and later changes."""

    _values: dict
    _batteries: dict
    _token: str | None = None  # kept only until it is written to EOS, never stored
    _planes: list
    _error: str = ""

    def _client(self) -> EosClient:
        return EosClient(async_get_clientsession(self.hass), self._values[CONF_URL])

    async def _load(self) -> None:
        """What EOS has now fills every setting the dialog does not know yet."""
        config = await self._client().config()
        found = (config.get("devices") or {}).get("batteries") or {}
        self._batteries = found if isinstance(found, dict) else {}
        defaults = read_values(config, self._values.get(CONF_RESOURCE))
        defaults.setdefault(K_LAT, self.hass.config.latitude)
        defaults.setdefault(K_LON, self.hass.config.longitude)
        self._values = {**defaults, **self._values}

    def _default(self, key, fallback=None):
        value = self._values.get(key)
        return fallback if value is None else value

    async def _next(self, done: str):
        """First setup: the following section. Later changes: back to the menu."""
        return await getattr(self, "async_step_" + ORDER[ORDER.index(done) + 1])()

    async def async_step_location(self, user_input=None):
        if user_input is not None:
            self._values.update(user_input)
            return await self._next("location")
        schema = vol.Schema({
            vol.Required(K_LAT, default=self._default(K_LAT, 0)): _number(-90, 90, "any"),
            vol.Required(K_LON, default=self._default(K_LON, 0)): _number(-180, 180, "any"),
        })
        return self.async_show_form(step_id="location", data_schema=schema)

    async def async_step_pv(self, user_input=None):
        """One form per PV plane, repeated while "add another" is ticked."""
        if user_input is None:
            self._planes = []
        else:
            more = user_input.pop(ADD_ANOTHER, False)
            provider = user_input.pop(K_PV_PROVIDER, None)
            if provider:
                self._values[K_PV_PROVIDER] = provider
            self._planes.append(user_input)
            if not more:
                self._values[K_PLANES] = self._planes
                if self._values.get(K_PV_PROVIDER) == PV_SOLCAST:
                    return await self.async_step_pv_solcast()
                return await self._next("pv")
        index = len(self._planes)
        stored = self._values.get(K_PLANES) or []
        old = stored[index] if index < len(stored) else {}
        fields = {
            vol.Required("name", default=old.get("name", f"PV {index + 1}")): str,
            vol.Required("kwp", **({"default": old["kwp"]} if "kwp" in old else {})): _number(0.1, 1000, "any", "kWp"),
            vol.Required("tilt", default=old.get("tilt", 30)): _number(0, 90, "any", "°"),
            vol.Required("azimuth", default=old.get("azimuth", 180)): _number(0, 360, "any", "°"),
            vol.Optional("inverter_w", description={"suggested_value": old.get("inverter_w")}): _number(0, 1000000, 1, "W"),
        }
        if index == 0:
            fields[vol.Required(K_PV_PROVIDER, default=self._default(K_PV_PROVIDER, PV_PROVIDERS[0]))] = \
                _dropdown(PV_PROVIDERS, "pv_provider")
        fields[vol.Required(ADD_ANOTHER, default=index + 1 < len(stored))] = bool
        return self.async_show_form(step_id="pv", data_schema=vol.Schema(fields),
                                    description_placeholders={"number": str(index + 1)})

    async def async_step_pv_solcast(self, user_input=None):
        """Solcast is fetched by this integration, so the key is stored in Home Assistant."""
        if user_input is not None:
            key = (user_input.get(CONF_SOLCAST_KEY) or "").strip()
            if key:  # empty keeps the stored key
                self._values[CONF_SOLCAST_KEY] = key
            self._values[CONF_SOLCAST_SITE] = user_input[CONF_SOLCAST_SITE].strip()
            return await self._next("pv")
        secret = selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))
        key_field = vol.Optional if self._values.get(CONF_SOLCAST_KEY) else vol.Required
        schema = vol.Schema({
            key_field(CONF_SOLCAST_KEY): secret,
            vol.Required(CONF_SOLCAST_SITE, **({"default": self._values[CONF_SOLCAST_SITE]}
                                               if self._values.get(CONF_SOLCAST_SITE) else {})): str})
        return self.async_show_form(step_id="pv_solcast", data_schema=schema)

    async def async_step_price(self, user_input=None):
        if user_input is not None:
            self._values.update(user_input)
            return await getattr(self, "async_step_price_" + user_input[K_PRICE])()
        schema = vol.Schema({vol.Required(K_PRICE, default=self._default(K_PRICE, PRICE_TIBBER)):
                             _dropdown(PRICE_PROVIDERS, "price_provider")})
        return self.async_show_form(step_id="price", data_schema=schema)

    async def async_step_price_tibber(self, user_input=None):
        if user_input is not None:
            self._token = (user_input.get(K_TOKEN) or "").strip() or None
            return await self._next("price")
        secret = selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))
        return self.async_show_form(step_id="price_tibber", data_schema=vol.Schema({vol.Optional(K_TOKEN): secret}))

    async def async_step_price_fixed(self, user_input=None):
        if user_input is not None:
            self._values.update(user_input)
            return await self._next("price")
        schema = vol.Schema({vol.Required(K_FIXED_CT, default=self._default(K_FIXED_CT, 30)):
                             _number(0, 200, "any", "ct/kWh")})
        return self.async_show_form(step_id="price_fixed", data_schema=schema)

    async def async_step_energy(self, user_input=None):
        if user_input is not None:
            self._values.update(user_input)
            return await self._next("energy")
        schema = vol.Schema({
            vol.Required(K_FEED_IN_CT, default=self._default(K_FEED_IN_CT, 0)): _number(0, 100, "any", "ct/kWh"),
            vol.Required(K_LOAD_SOURCE, default=self._default(K_LOAD_SOURCE, LOAD_PROFILE)): selector.SelectSelector(
                selector.SelectSelectorConfig(options=[LOAD_PROFILE, LOAD_HISTORY], translation_key="load_source")),
            vol.Required(K_YEAR_KWH, default=self._default(K_YEAR_KWH, 3500)): _number(100, 1000000, 1, "kWh"),
            vol.Required(K_WEATHER, default=self._default(K_WEATHER, WEATHER_PROVIDERS[0])):
                _dropdown(WEATHER_PROVIDERS),
        })
        return self.async_show_form(step_id="energy", data_schema=schema)

    async def async_step_battery(self, user_input=None):
        if user_input is not None:
            self._values.update(user_input)
            return await self._next("battery")
        ids = list(self._batteries) or [self._default(CONF_RESOURCE, "battery1")]
        soc = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", device_class="battery"))
        percent = _number(0, 100, 1, "%")
        watts = _number(0, 1000000, 100, "W")
        minutes = _number(5, 240, 5, "min")
        schema = vol.Schema({
            vol.Required(CONF_RESOURCE, default=self._default(CONF_RESOURCE, ids[0])): selector.SelectSelector(
                selector.SelectSelectorConfig(options=ids, mode=selector.SelectSelectorMode.DROPDOWN, custom_value=True)),
            vol.Required(CONF_SOC, description={"suggested_value": self._values.get(CONF_SOC)}): soc,
            vol.Required(K_CAPACITY_KWH, **({"default": self._values[K_CAPACITY_KWH]}
                                            if self._values.get(K_CAPACITY_KWH) else {})): _number(0.1, 10000, "any", "kWh"),
            vol.Required(CONF_MAX_CHARGE_W, default=self._default(CONF_MAX_CHARGE_W, 5000)): watts,
            vol.Required(CONF_MAX_DISCHARGE_W, default=self._default(CONF_MAX_DISCHARGE_W, 5000)): watts,
            vol.Required(K_CHARGE_EFF, default=self._default(K_CHARGE_EFF, 97)): _number(50, 100, 0.1, "%"),
            vol.Required(K_DISCHARGE_EFF, default=self._default(K_DISCHARGE_EFF, 97)): _number(50, 100, 0.1, "%"),
            vol.Required(K_MIN_SOC, default=self._default(K_MIN_SOC, 10)): percent,
            vol.Required(K_MAX_SOC, default=self._default(K_MAX_SOC, 100)): percent,
            vol.Required(CONF_MAX_PLAN_AGE_MIN, default=self._default(CONF_MAX_PLAN_AGE_MIN, DEFAULT_MAX_PLAN_AGE_MIN)): minutes,
            vol.Required(CONF_REASSERT_MIN, default=self._default(CONF_REASSERT_MIN, DEFAULT_REASSERT_MIN)): minutes,
        })
        return self.async_show_form(step_id="battery", data_schema=schema)

    async def async_step_measurements(self, user_input=None):
        """Live power sensors for the panel. All optional."""
        keys = (CONF_PV_POWER, CONF_LOAD_POWER, CONF_GRID_POWER, CONF_BATTERY_POWER)
        if user_input is not None:
            for key in keys:  # a cleared field must not keep its old entity
                self._values.pop(key, None)
            self._values.update(user_input)
            return await self._next("measurements")
        power = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", device_class="power"))
        fields = {vol.Optional(key, description={"suggested_value": self._values.get(key)}): power for key in keys}
        fields[vol.Required(CONF_GRID_IMPORT_POSITIVE, default=self._default(CONF_GRID_IMPORT_POSITIVE, True))] = bool
        fields[vol.Required(CONF_BATTERY_CHARGE_POSITIVE, default=self._default(CONF_BATTERY_CHARGE_POSITIVE, True))] = bool
        return self.async_show_form(step_id="measurements", data_schema=vol.Schema(fields))

    async def async_step_driver(self, user_input=None):
        if user_input is not None:
            if user_input[CONF_DRIVER] != self._values.get(CONF_DRIVER):
                self._values[CONF_DRIVER_OPTIONS] = {}
            self._values.update(user_input)
            return await self.async_step_driver_options()
        schema = vol.Schema({vol.Required(CONF_DRIVER, default=self._default(CONF_DRIVER, "script")):
                             selector.SelectSelector(selector.SelectSelectorConfig(
                                 options=list(drivers.DRIVERS), translation_key="driver"))})
        return self.async_show_form(step_id="driver", data_schema=schema)

    async def async_step_driver_options(self, user_input=None):
        schema = drivers.DRIVERS[self._values[CONF_DRIVER]].schema(self._values.get(CONF_DRIVER_OPTIONS) or {})
        if user_input is None and schema.schema:
            return self.async_show_form(step_id="driver_options", data_schema=schema)
        # Replaced as a whole, so an entity the user cleared is really gone.
        self._values[CONF_DRIVER_OPTIONS] = dict(user_input or {})
        return await self._next("driver")

    async def async_step_apply(self, user_input=None):
        """Write what differs to EOS, then store the settings. A refusal by EOS can be retried."""
        client = self._client()
        try:
            writes = plan_writes({**self._values, K_TOKEN: self._token}, await client.config())
            for path, value in writes:
                await client.put_config(path, value, secret=path == TOKEN_PATH)
            if writes:
                await client.save_config()
            _LOGGER.info("EOS Cockpit wrote to EOS: %s", ", ".join(path for path, _ in writes) or "nothing")
        except EosError as error:
            _LOGGER.warning("EOS Cockpit could not write to EOS: %s", error)
            return self.async_show_form(step_id="apply", data_schema=vol.Schema({}), errors={"base": "eos_rejected"},
                                        description_placeholders={"detail": str(error)[:200]})
        self._token = None
        return self._finish()


class EosCockpitConfigFlow(_Steps, ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._values, self._batteries, self._planes = {}, {}, []

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            self._values[CONF_URL] = user_input[CONF_URL].strip().rstrip("/")
            try:
                await self._client().health()
                await self._load()
            except EosError:
                errors["base"] = "cannot_connect"
            else:
                return await self.async_step_location()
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
        self._values, self._batteries, self._planes = {}, {}, []

    async def async_step_init(self, user_input=None):
        if not self._values:
            self._values = {**self.config_entry.data, **self.config_entry.options}
            try:
                await self._load()
            except EosError:
                self._batteries = {}  # EOS is down: the stored values stay editable
        return self.async_show_menu(step_id="init", menu_options=list(ORDER))

    async def _next(self, done: str):
        return await self.async_step_init()

    def _finish(self):
        return self.async_create_entry(title="", data=self._values)
