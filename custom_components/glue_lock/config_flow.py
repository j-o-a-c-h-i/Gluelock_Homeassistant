"""Config flow for Glue Lock."""
from __future__ import annotations

import voluptuous as vol
import aiohttp

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import GlueApiClient, GlueAuthError, GlueApiError
from .const import DOMAIN

STEP_USER_DATA_SCHEMA = vol.Schema({
    vol.Required("api_key"): str,
})


class GlueLockConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            api_key = user_input["api_key"].strip()
            session = async_get_clientsession(self.hass)
            client = GlueApiClient(api_key, session)

            try:
                locks = await client.get_locks()
            except GlueAuthError:
                errors["api_key"] = "invalid_auth"
            except GlueApiError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(api_key[:16])
                self._abort_if_unique_id_configured()
                lock_names = ", ".join(
                    l.get("description", l["id"]) for l in locks
                )
                return self.async_create_entry(
                    title=f"Glue Lock ({lock_names})",
                    data={"api_key": api_key},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
