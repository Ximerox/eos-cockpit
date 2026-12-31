"""Switches: may EOS control the hardware, and is it only a dry run."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.restore_state import RestoreEntity

from .coordinator import EosCoordinator
from .entity import EosEntity


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities) -> None:
    coordinator = entry.runtime_data
    async_add_entities([EosSwitch(coordinator, "control", False), EosSwitch(coordinator, "dry_run", True)])


class EosSwitch(EosEntity, SwitchEntity, RestoreEntity):
    def __init__(self, coordinator: EosCoordinator, key: str, default: bool) -> None:
        super().__init__(coordinator, key)
        self._key = key
        setattr(coordinator, key, default)

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in (STATE_ON, STATE_OFF):
            setattr(self.coordinator, self._key, last.state == STATE_ON)

    @property
    def is_on(self) -> bool:
        return getattr(self.coordinator, self._key)

    async def _set(self, on: bool) -> None:
        coordinator = self.coordinator
        if self._key == "control" and not on:
            # Hand the hardware back before control ends, so nothing stays forced.
            await coordinator.release()
        setattr(coordinator, self._key, on)
        coordinator._applied = None  # the next poll writes the current command again
        self.async_write_ha_state()
        await coordinator.async_request_refresh()

    async def async_turn_on(self, **kwargs) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs) -> None:
        await self._set(False)
