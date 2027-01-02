"""The notes of a home, kept across restarts."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from copy import deepcopy
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store

from .const import DOMAIN, STORAGE_VERSION


class HouseMemoryBook:
    """Paint codes, tile sizes, measurements and notes, room by room."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry_id}")
        self._write_lock = asyncio.Lock()
        self._rooms: dict[str, list[dict[str, str]]] = {}
        self._listeners: set[Callable[[], None]] = set()

    async def async_load(self) -> None:
        self._rooms = (await self._store.async_load() or {}).get("rooms", {})

    async def async_remove(self) -> None:
        await self._store.async_remove()

    async def async_add_note(self, room: str, category: str, value: str, note: str = "") -> None:
        """Add a note to a room, whatever the case its name is written in."""
        async with self._write_lock:
            name = next((known for known in self._rooms if known.casefold() == room.casefold()), room)
            entry = {"category": category, "value": value, "note": note}
            rooms = {**self._rooms, name: [*self._rooms.get(name, []), entry]}
            await self._store.async_save({"rooms": rooms})
            # Home Assistant only logs a write that failed: what is on the disk tells it.
            if (await self._store.async_load() or {}).get("rooms") != rooms:
                raise HomeAssistantError(translation_domain=DOMAIN, translation_key="not_saved")
            self._rooms = rooms
        for listener in list(self._listeners):
            listener()

    @callback
    def async_listen(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    @property
    def rooms(self) -> dict[str, list[dict[str, str]]]:
        """A copy: a state that holds the live notes would never be seen as changed."""
        return deepcopy(self._rooms)

    @property
    def counts(self) -> dict[str, int]:
        return {"rooms_count": len(self._rooms), "notes_count": sum(map(len, self._rooms.values()))}
