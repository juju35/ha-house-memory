"""In-memory and persistent room-note store for House Memory."""

from __future__ import annotations

from typing import Any


class HouseMemoryBook:
    """Tracks paint codes, tile sizes, measurements, and renovation notes per room."""

    def __init__(self, initial: dict[str, list[dict[str, Any]]] | None = None) -> None:
        self.rooms: dict[str, list[dict[str, Any]]] = dict(initial or {})

    def add_note(self, room: str, category: str, value: str, note: str = "") -> dict[str, Any]:
        """Add or append a reference entry for a room."""
        key = room.strip()
        entry = {"category": category.strip(), "value": value.strip(), "note": note.strip()}
        self.rooms.setdefault(key, []).append(entry)
        return entry

    def summary(self) -> dict[str, Any]:
        """Return counts and room breakdown."""
        notes_count = sum(len(items) for items in self.rooms.values())
        return {
            "rooms_count": len(self.rooms),
            "notes_count": notes_count,
            "rooms": self.rooms,
        }
