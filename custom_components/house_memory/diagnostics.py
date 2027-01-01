"""Diagnostics: the counts, never the notes nor the names of the rooms."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from . import HouseMemoryConfigEntry
from .const import VERSION


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: HouseMemoryConfigEntry) -> dict[str, Any]:
    return {"version": VERSION, **entry.runtime_data.counts}
