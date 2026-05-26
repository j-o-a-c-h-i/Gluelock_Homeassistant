"""Glue Lock battery sensor."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import GlueCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: GlueCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        GlueBatterySensor(coordinator, lock_id)
        for lock_id in coordinator.data
    )


class GlueBatterySensor(CoordinatorEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE

    def __init__(self, coordinator: GlueCoordinator, lock_id: str) -> None:
        super().__init__(coordinator)
        self._lock_id = lock_id
        self._attr_unique_id = f"{lock_id}_battery"
        self._attr_name = "Battery"

    @property
    def _lock_data(self) -> dict:
        return self.coordinator.data.get(self._lock_id, {})

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(identifiers={(DOMAIN, self._lock_id)})

    @property
    def native_value(self) -> int | None:
        val = self._lock_data.get("batteryStatus")
        return int(val) if val is not None else None
