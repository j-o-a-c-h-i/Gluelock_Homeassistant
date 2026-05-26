"""Glue Lock data coordinator."""
from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import GlueApiClient, GlueApiError
from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class GlueCoordinator(DataUpdateCoordinator):
    """Fetches all locks and their state."""

    def __init__(self, hass: HomeAssistant, client: GlueApiClient) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=SCAN_INTERVAL),
        )
        self.client = client

    async def _async_update_data(self) -> dict:
        try:
            locks = await self.client.get_locks()
            return {lock["id"]: lock for lock in locks}
        except GlueApiError as err:
            raise UpdateFailed(f"Error fetching Glue locks: {err}") from err
