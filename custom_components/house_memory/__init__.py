"""House Memory integration."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.storage import Store

from .const import DOMAIN, SERVICE_ADD_NOTE, STORAGE_KEY, STORAGE_VERSION
from .store import HouseMemoryBook

PLATFORMS: list[Platform] = [Platform.SENSOR]

ADD_NOTE_SCHEMA = vol.Schema(
    {
        vol.Required("room"): str,
        vol.Required("category"): str,
        vol.Required("value"): str,
        vol.Optional("note", default=""): str,
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    store: Store = Store(hass, STORAGE_VERSION, f"{STORAGE_KEY}_{entry.entry_id}")
    raw = await store.async_load() or {}
    book = HouseMemoryBook(raw.get("rooms"))
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {"book": book, "store": store, "entities": []}

    async def handle_add_note(call: ServiceCall) -> None:
        for data in list(hass.data.get(DOMAIN, {}).values()):
            data["book"].add_note(
                call.data["room"],
                call.data["category"],
                call.data["value"],
                call.data.get("note", ""),
            )
            await data["store"].async_save({"rooms": data["book"].rooms})
            for ent in data["entities"]:
                ent.async_write_ha_state()

    if not hass.services.has_service(DOMAIN, SERVICE_ADD_NOTE):
        hass.services.async_register(DOMAIN, SERVICE_ADD_NOTE, handle_add_note, schema=ADD_NOTE_SCHEMA)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
        if not hass.data.get(DOMAIN):
            hass.services.async_remove(DOMAIN, SERVICE_ADD_NOTE)
    return unloaded
