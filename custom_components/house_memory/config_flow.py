"""Config flow of House Memory."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_HOME_NAME, DOMAIN


class HouseMemoryConfigFlow(ConfigFlow, domain=DOMAIN):
    """Asks for a name."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            name = user_input[CONF_HOME_NAME].strip() or self.hass.config.location_name
            await self.async_set_unique_id(name.casefold())
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=name, data={CONF_HOME_NAME: name})
        schema = vol.Schema({vol.Required(CONF_HOME_NAME, default=self.hass.config.location_name): str})
        return self.async_show_form(step_id="user", data_schema=schema)
