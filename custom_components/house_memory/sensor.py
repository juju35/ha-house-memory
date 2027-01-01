"""Sensors of House Memory."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HouseMemoryConfigEntry
from .const import DOMAIN

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: HouseMemoryConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities(HouseMemorySensor(entry, key) for key in ("rooms_count", "notes_count"))


class HouseMemorySensor(SensorEntity):
    """A count of the notes of a home."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_state_class = SensorStateClass.MEASUREMENT
    # The notes can outgrow what the recorder keeps, and have no history to tell.
    _unrecorded_attributes = frozenset({"rooms"})

    def __init__(self, entry: HouseMemoryConfigEntry, key: str) -> None:
        self._book = entry.runtime_data
        self._key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._book.async_listen(self.async_write_ha_state))

    @property
    def native_value(self) -> int:
        return self._book.counts[self._key]

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        return {"rooms": self._book.rooms} if self._key == "notes_count" else None
