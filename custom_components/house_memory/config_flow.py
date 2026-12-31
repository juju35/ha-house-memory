"""Config flow for House Memory."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_HOME_NAME, DOMAIN


class HouseMemoryConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle config flow for House Memory."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            name = str(user_input[CONF_HOME_NAME]).strip() or "Home"
            await self.async_set_unique_id(f"{DOMAIN}_{name.lower()}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=name, data={CONF_HOME_NAME: name})

        schema = vol.Schema({vol.Required(CONF_HOME_NAME, default="My Home"): str})
        return self.async_show_form(step_id="user", data_schema=schema)
