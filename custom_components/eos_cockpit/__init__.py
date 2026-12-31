"""EOS Cockpit: configures Akkudoktor EOS, shows its plan and carries it out through a hardware module."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from . import api
from .const import DOMAIN, PANEL_URL, STATIC_URL
from .coordinator import EosCoordinator

PLATFORMS = [Platform.SENSOR, Platform.SWITCH]


async def _register_frontend(hass: HomeAssistant) -> None:
    """The static files and the WebSocket command are registered once per start of Home Assistant."""
    if not hass.data.get(DOMAIN):
        hass.data[DOMAIN] = True
        folder = str(Path(__file__).parent / "frontend")
        await hass.http.async_register_static_paths([StaticPathConfig(STATIC_URL, folder, False)])
        api.async_register(hass)
    if PANEL_URL not in hass.data.get(frontend.DATA_PANELS, {}):
        version = (await async_get_integration(hass, DOMAIN)).version
        await panel_custom.async_register_panel(
            hass, webcomponent_name="eos-cockpit-panel", frontend_url_path=PANEL_URL,
            module_url=f"{STATIC_URL}/panel.js?v={version}", sidebar_title="EOS Cockpit",
            sidebar_icon="mdi:solar-power-variant", require_admin=False, config={})


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = EosCoordinator(hass, entry)
    entry.runtime_data = coordinator
    # The switches restore "control" and "dry run" before the first poll may write anything.
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await coordinator.async_refresh()
    await _register_frontend(hass)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    frontend.async_remove_panel(hass, PANEL_URL)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
