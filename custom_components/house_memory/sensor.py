"""Sensor platform for House Memory."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .store import HouseMemoryBook


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    book: HouseMemoryBook = hass.data[DOMAIN][entry.entry_id]["book"]
    entities = [
        HouseMemorySensor(book, entry.entry_id, "rooms_count"),
        HouseMemorySensor(book, entry.entry_id, "notes_count"),
    ]
    hass.data[DOMAIN][entry.entry_id]["entities"] = entities
    async_add_entities(entities)


class HouseMemorySensor(SensorEntity):
    """House Memory summary sensor."""

    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, book: HouseMemoryBook, entry_id: str, key: str) -> None:
        self._book = book
        self._key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry_id}_{key}"

    @property
    def native_value(self) -> Any:
        return self._book.summary()[self._key]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"rooms": self._book.rooms}
