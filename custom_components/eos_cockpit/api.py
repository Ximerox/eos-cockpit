"""WebSocket command that gives the panel everything it shows, in one answer."""

from __future__ import annotations

import logging
from dataclasses import asdict
from datetime import datetime, timedelta

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util

from . import drivers
from .const import (CONF_DRIVER_OPTIONS, CONF_RESOURCE, CONF_SOLCAST_KEY, CONF_URL, MODES)
from .eos_client import EosClient, EosError
from .journal import short
from .eos_config import K_LAT, K_LON, K_TIMEZONE, K_TOKEN, TOKEN_PATH, get, plan_writes, read_values

from .const import (CONF_BATTERY_CHARGE_POSITIVE, CONF_BATTERY_POWER, CONF_DRIVER, CONF_GRID_IMPORT_POSITIVE,
                    CONF_GRID_POWER, CONF_LOAD_POWER, CONF_MAX_CHARGE_W, CONF_MAX_DISCHARGE_W, CONF_PV_POWER,
                    CONF_SOC, DOMAIN)
from .eos_config import K_CAPACITY_KWH, K_MAX_SOC, K_MIN_SOC

_LOGGER = logging.getLogger(__name__)
SECRETS = (K_TOKEN, CONF_SOLCAST_KEY)
REQUIRED = (CONF_URL, CONF_RESOURCE, CONF_SOC, K_CAPACITY_KWH, CONF_MAX_CHARGE_W, CONF_MAX_DISCHARGE_W)


def _plain(value):
    return value.isoformat() if isinstance(value, datetime) else value


def payload(hass: HomeAssistant, coordinator) -> dict:
    data = coordinator.data or {}
    cfg = coordinator.settings
    entry_id = coordinator.config_entry.entry_id
    registry = er.async_get(hass)
    command = data.get("command")
    solution = data.get("solution") or {}
    return {
        "ready": bool(coordinator.data),
        "problems": data.get("problems", []),
        "command": {key: _plain(value) for key, value in asdict(command).items()} if command else None,
        "generated_at": (data.get("plan") or {}).get("generated_at"),
        "control": coordinator.control,
        "dry_run": coordinator.dry_run,
        "driver": cfg.get(CONF_DRIVER, "none"),
        "last_action": coordinator.last_action,
        "last_action_at": _plain(coordinator.last_action_at),
        "series": data.get("series", []),
        "forecast": data.get("forecast", []),
        "costs": solution.get("total_costs_amt"),
        "revenues": solution.get("total_revenues_amt"),
        "load_info": coordinator.load_info,
        "sources": {"pv": coordinator.settings.get("pv_provider"), "load": coordinator.settings.get("load_source"),
                    "solcast": coordinator.solcast_info, "eos_url": coordinator.settings.get("eos_url")},
        "losses_wh": solution.get("total_losses_energy_wh"),
        "battery": {"capacity_kwh": cfg.get(K_CAPACITY_KWH), "min_soc": cfg.get(K_MIN_SOC), "max_soc": cfg.get(K_MAX_SOC),
                    "max_charge_w": cfg.get(CONF_MAX_CHARGE_W), "max_discharge_w": cfg.get(CONF_MAX_DISCHARGE_W)},
        "entities": {"soc": cfg.get(CONF_SOC), "pv": cfg.get(CONF_PV_POWER), "load": cfg.get(CONF_LOAD_POWER),
                     "grid": cfg.get(CONF_GRID_POWER), "battery": cfg.get(CONF_BATTERY_POWER),
                     "control": registry.async_get_entity_id("switch", DOMAIN, f"{entry_id}_control"),
                     "dry_run": registry.async_get_entity_id("switch", DOMAIN, f"{entry_id}_dry_run")},
        "signs": {"grid_import_positive": cfg.get(CONF_GRID_IMPORT_POSITIVE, True),
                  "battery_charge_positive": cfg.get(CONF_BATTERY_CHARGE_POSITIVE, True)},
        "entry_id": entry_id,
        "override": coordinator.override,
    }


def _coordinator(hass: HomeAssistant, connection, msg):
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is ConfigEntryState.LOADED:
            return entry.runtime_data
    connection.send_error(msg["id"], "not_loaded", "EOS Cockpit is not set up")
    return None


def _driver_forms(options_by_driver: dict) -> dict:
    """The form of every hardware module, in the shape the panel can draw."""
    forms = {}
    for name, cls in drivers.DRIVERS.items():
        fields = []
        for marker, field in cls.schema(options_by_driver.get(name) or {}).schema.items():
            default = None if marker.default is vol.UNDEFINED else marker.default()
            fields.append({"name": str(marker), "required": isinstance(marker, vol.Required), "default": default,
                           "selector": field.serialize()["selector"]})
        forms[name] = fields
    return forms


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/log"})
@callback
def ws_log(hass: HomeAssistant, connection, msg) -> None:
    coordinator = _coordinator(hass, connection, msg)
    if coordinator:
        connection.send_result(msg["id"], {"entries": coordinator.journal.entries()})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/settings"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_settings(hass: HomeAssistant, connection, msg) -> None:
    """Everything the settings tab shows: stored values, filled up with what EOS has. Never a secret."""
    coordinator = _coordinator(hass, connection, msg)
    if not coordinator:
        return
    stored = dict(coordinator.settings)
    values, batteries, error, has_token = stored, [], None, False
    try:
        config = await coordinator.client.config()
        values = {**read_values(config, stored.get(CONF_RESOURCE)), **stored}
        batteries = list(get(config, "devices/batteries") or {})
        has_token = bool(get(config, TOKEN_PATH))
    except EosError as err:
        error = str(err)[:200]
    values.setdefault(K_LAT, hass.config.latitude)
    values.setdefault(K_LON, hass.config.longitude)
    values.setdefault(K_TIMEZONE, hass.config.time_zone)
    has = {K_TOKEN: has_token, CONF_SOLCAST_KEY: bool(stored.get(CONF_SOLCAST_KEY))}
    for key in SECRETS:
        values.pop(key, None)
    connection.send_result(msg["id"], {
        "values": values, "has": has, "batteries": batteries, "eos_error": error,
        "driver_forms": _driver_forms({stored.get(CONF_DRIVER, "none"): stored.get(CONF_DRIVER_OPTIONS)})})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/save", vol.Required("values"): dict})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save(hass: HomeAssistant, connection, msg) -> None:
    """Write what differs to EOS, then store the settings. An empty secret keeps the one that is there."""
    coordinator = _coordinator(hass, connection, msg)
    if not coordinator:
        return
    incoming = dict(msg["values"])
    token = (incoming.pop(K_TOKEN, None) or "").strip() or None
    if not (incoming.get(CONF_SOLCAST_KEY) or "").strip():
        incoming.pop(CONF_SOLCAST_KEY, None)
    values = {**coordinator.settings, **incoming}
    for key, value in list(values.items()):  # a cleared field must not keep its old value
        if value is None or value == "":
            del values[key]
    if isinstance(values.get(CONF_URL), str):
        values[CONF_URL] = values[CONF_URL].strip().rstrip("/")
    missing = [key for key in REQUIRED if values.get(key) is None]
    if missing:
        connection.send_error(msg["id"], "missing", ",".join(missing))
        return
    client = EosClient(async_get_clientsession(hass), values[CONF_URL])
    try:
        writes = plan_writes({**values, K_TOKEN: token}, await client.config())
        for path, value in writes:
            await client.put_config(path, value, secret=path == TOKEN_PATH)
        if writes:
            await client.save_config()
    except EosError as err:
        _LOGGER.warning("EOS Cockpit could not write to EOS: %s", err)
        coordinator.log("error", "eos_error", {"text": short(str(err))})
        connection.send_error(msg["id"], "eos_rejected", str(err)[:300])
        return
    except (KeyError, TypeError, ValueError) as err:  # a value the form let through but EOS cannot take
        connection.send_error(msg["id"], "invalid", f"{type(err).__name__}: {err}"[:300])
        return
    paths = [path for path, _ in writes]
    if writes:
        coordinator.log("out", "config", {"writes": [[path, "***" if path == TOKEN_PATH else short(value, 200)]
                                                     for path, value in writes]})
    _LOGGER.info("EOS Cockpit wrote to EOS: %s", ", ".join(paths) or "nothing")
    connection.send_result(msg["id"], {"written": paths})
    hass.config_entries.async_update_entry(coordinator.config_entry, options=values)  # reloads the entry


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/override",
    vol.Optional("mode"): vol.Any(None, vol.In(MODES)),
    vol.Optional("power_w"): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(min=0, max=1000000))),
    vol.Optional("minutes"): vol.All(vol.Coerce(int), vol.Range(min=5, max=1440)),
})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_override(hass: HomeAssistant, connection, msg) -> None:
    """Force a mode for a while, or end it (no mode)."""
    coordinator = _coordinator(hass, connection, msg)
    if not coordinator:
        return
    override = None
    if msg.get("mode"):
        until = dt_util.utcnow() + timedelta(minutes=msg.get("minutes", 60))
        override = {"mode": msg["mode"], "power_w": msg.get("power_w"), "until": until.isoformat()}
    await coordinator.set_override(override)
    connection.send_result(msg["id"], {"override": override})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/data"})
@callback
def ws_data(hass: HomeAssistant, connection, msg) -> None:
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is ConfigEntryState.LOADED:
            connection.send_result(msg["id"], payload(hass, entry.runtime_data))
            return
    connection.send_error(msg["id"], "not_loaded", "EOS Cockpit is not set up")


@callback
def async_register(hass: HomeAssistant) -> None:
    for command in (ws_data, ws_log, ws_settings, ws_save, ws_override):
        websocket_api.async_register_command(hass, command)
