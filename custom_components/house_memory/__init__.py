"""House Memory integration."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import ATTR_CONFIG_ENTRY_ID, DOMAIN, SERVICE_ADD_NOTE
from .store import HouseMemoryBook

PLATFORMS: list[Platform] = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

TEXT = vol.All(cv.string, vol.Strip, vol.Length(min=1, max=255))
ADD_NOTE_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Required("room"): TEXT,
        vol.Required("category"): TEXT,
        vol.Required("value"): TEXT,
        vol.Optional("note", default=""): vol.All(cv.string, vol.Strip, vol.Length(max=2000)),
    }
)

type HouseMemoryConfigEntry = ConfigEntry[HouseMemoryBook]


def _entry_of(hass: HomeAssistant, call: ServiceCall) -> HouseMemoryConfigEntry:
    """The home of a call: the only one, or the one that is given."""
    entries = [e for e in hass.config_entries.async_entries(DOMAIN) if e.state is ConfigEntryState.LOADED]
    if wanted := call.data.get(ATTR_CONFIG_ENTRY_ID):
        entries = [e for e in entries if e.entry_id == wanted]
    if len(entries) != 1:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="which_one")
    return entries[0]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    async def add_note(call: ServiceCall) -> None:
        book = _entry_of(hass, call).runtime_data
        await book.async_add_note(call.data["room"], call.data["category"], call.data["value"], call.data["note"])

    hass.services.async_register(DOMAIN, SERVICE_ADD_NOTE, add_note, schema=ADD_NOTE_SCHEMA)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HouseMemoryConfigEntry) -> bool:
    entry.runtime_data = HouseMemoryBook(hass, entry.entry_id)
    await entry.runtime_data.async_load()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HouseMemoryConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: HouseMemoryConfigEntry) -> None:
    """The notes go with the home."""
    await HouseMemoryBook(hass, entry.entry_id).async_remove()
