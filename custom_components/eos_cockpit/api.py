"""WebSocket command that gives the panel everything it shows, in one answer."""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import (CONF_BATTERY_CHARGE_POSITIVE, CONF_BATTERY_POWER, CONF_DRIVER, CONF_GRID_IMPORT_POSITIVE,
                    CONF_GRID_POWER, CONF_LOAD_POWER, CONF_MAX_CHARGE_W, CONF_MAX_DISCHARGE_W, CONF_PV_POWER,
                    CONF_SOC, DOMAIN)
from .eos_config import K_CAPACITY_KWH, K_MAX_SOC, K_MIN_SOC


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
    }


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
    websocket_api.async_register_command(hass, ws_data)
