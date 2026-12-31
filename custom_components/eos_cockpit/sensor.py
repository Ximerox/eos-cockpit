"""Sensors: what the plan wants now, when it changes, and the series for charts."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription
from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant

from .const import MODES
from .coordinator import EosCoordinator
from .entity import EosEntity
from .plan import parse_time


@dataclass(frozen=True, kw_only=True)
class EosSensor(SensorEntityDescription):
    value: Callable[[EosCoordinator], object]
    attributes: Callable[[EosCoordinator], dict] | None = None


def _power(c: EosCoordinator):
    power = c.data["command"].power_w
    return None if power is None else round(power)


def _status(c: EosCoordinator) -> str:
    return c.data["problems"][0] if c.data["problems"] else "ok"


SENSORS = (
    EosSensor(key="mode", device_class=SensorDeviceClass.ENUM, options=list(MODES),
              value=lambda c: c.data["command"].mode,
              attributes=lambda c: {"eos_mode": c.data["command"].eos_mode, "factor": c.data["command"].factor,
                                    "next_mode": c.data["command"].next_mode}),
    EosSensor(key="target_power", device_class=SensorDeviceClass.POWER,
              native_unit_of_measurement=UnitOfPower.WATT, value=_power),
    EosSensor(key="next_change", device_class=SensorDeviceClass.TIMESTAMP, value=lambda c: c.data["command"].until),
    EosSensor(key="plan_generated", device_class=SensorDeviceClass.TIMESTAMP,
              value=lambda c: parse_time(c.data["plan"].get("generated_at"))),
    EosSensor(key="status", device_class=SensorDeviceClass.ENUM,
              options=["ok", "eos_unreachable", "no_plan", "plan_stale", "plan_expired", "no_instruction",
                       "soc_missing", "soc_invalid", "load_history_missing", "solcast_setup", "solcast_limit", "solcast_failed"],
              value=_status, attributes=lambda c: {"problems": c.data["problems"]}),
    EosSensor(key="last_action", value=lambda c: c.last_action[:255],
              attributes=lambda c: {"at": c.last_action_at, "control": c.control, "dry_run": c.dry_run}),
    # The state is the number of intervals; the rows are in the attribute, for chart cards.
    EosSensor(key="forecast", value=lambda c: len(c.data["series"]),
              attributes=lambda c: {"series": c.data["series"],
                                    "costs": c.data["solution"].get("total_costs_amt"),
                                    "revenues": c.data["solution"].get("total_revenues_amt")}),
)


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities) -> None:
    async_add_entities(EosSensorEntity(entry.runtime_data, description) for description in SENSORS)


class EosSensorEntity(EosEntity, SensorEntity):
    entity_description: EosSensor
    # The series is far too large for the recorder database.
    _unrecorded_attributes = frozenset({"series"})

    def __init__(self, coordinator: EosCoordinator, description: EosSensor) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self):
        return self.entity_description.value(self.coordinator) if self.coordinator.data else None

    @property
    def extra_state_attributes(self):
        if not self.coordinator.data or not self.entity_description.attributes:
            return None
        return self.entity_description.attributes(self.coordinator)
