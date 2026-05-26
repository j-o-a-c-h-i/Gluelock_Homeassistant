"""Glue Lock entity."""
from __future__ import annotations

import logging

from homeassistant.components.lock import LockEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import GlueApiError
from .const import DOMAIN, LOCK_EVENTS_LOCKED, LOCK_EVENTS_UNLOCKED
from .coordinator import GlueCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: GlueCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        GlueLockEntity(coordinator, lock_id)
        for lock_id in coordinator.data
    )


class GlueLockEntity(CoordinatorEntity, LockEntity):
    _attr_has_entity_name = True
    _attr_name = None  # use device name

    def __init__(self, coordinator: GlueCoordinator, lock_id: str) -> None:
        super().__init__(coordinator)
        self._lock_id = lock_id
        self._attr_unique_id = lock_id

    @property
    def _lock_data(self) -> dict:
        return self.coordinator.data.get(self._lock_id, {})

    @property
    def device_info(self) -> DeviceInfo:
        data = self._lock_data
        return DeviceInfo(
            identifiers={(DOMAIN, self._lock_id)},
            name=data.get("description", self._lock_id),
            manufacturer="GlueHome",
            model=data.get("modelName", "Glue Lock"),
            sw_version=data.get("firmwareVersion"),
        )

    @property
    def is_locked(self) -> bool | None:
        event = self._lock_data.get("lastLockEvent", {})
        event_type = event.get("eventType") if event else None
        if event_type in LOCK_EVENTS_LOCKED:
            return True
        if event_type in LOCK_EVENTS_UNLOCKED:
            return False
        return None

    @property
    def available(self) -> bool:
        return (
            self.coordinator.last_update_success
            and self._lock_data.get("connectionStatus") == "connected"
        )

    async def async_lock(self, **kwargs) -> None:
        await self._operate("lock")

    async def async_unlock(self, **kwargs) -> None:
        await self._operate("unlock")

    async def _operate(self, op_type: str) -> None:
        client = self.coordinator.client
        try:
            op = await client.create_operation(self._lock_id, op_type)
            op_id = op.get("id")
            if op_id and op.get("status") == "pending":
                await client.wait_for_operation(self._lock_id, op_id)
        except GlueApiError as err:
            _LOGGER.error("Glue lock operation %s failed: %s", op_type, err)
            return
        await self.coordinator.async_request_refresh()
