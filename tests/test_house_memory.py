"""Tests for House Memory."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE_PATH = ROOT / "custom_components" / "house_memory" / "store.py"


def _load_book():
    ns: dict = {}
    exec(STORE_PATH.read_text(), ns)
    return ns["HouseMemoryBook"]


def test_house_memory_book() -> None:
    book_cls = _load_book()
    book = book_cls()
    book.add_note("Kitchen", "paint", "RAL 9010", "Ceiling matte")
    book.add_note("Kitchen", "tile", "60x60 cm", "Porcelain floor")
    book.add_note("Bedroom", "paint", "Sage Green", "2 coats")
    summary = book.summary()
    assert summary["rooms_count"] == 2
    assert summary["notes_count"] == 3


def test_translations_and_manifest() -> None:
    manifest = json.loads((ROOT / "custom_components" / "house_memory" / "manifest.json").read_text())
    assert manifest["domain"] == "house_memory"
    assert len(list((ROOT / "custom_components" / "house_memory" / "translations").glob("*.json"))) == 22
