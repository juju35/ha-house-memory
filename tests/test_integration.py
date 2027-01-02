"""Notes: added to the right home, seen by the sensors, kept across restarts."""

import json

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util.file import WriteError
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

from custom_components.house_memory.const import CONF_HOME_NAME, DOMAIN, SERVICE_ADD_NOTE
from custom_components.house_memory.diagnostics import async_get_config_entry_diagnostics


async def _setup(hass, name="Home") -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title=name, unique_id=name, data={CONF_HOME_NAME: name})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _add(hass, room, value, **more) -> None:
    data = {"room": room, "category": "Paint", "value": value, **more}
    await hass.services.async_call(DOMAIN, SERVICE_ADD_NOTE, data, blocking=True)


async def test_a_second_note_of_a_room_is_seen(hass) -> None:
    await _setup(hass)
    await _add(hass, "Kitchen", "RAL 9010")
    events = async_capture_events(hass, "state_changed")
    await _add(hass, " kitchen ", "RAL 7016")
    await hass.async_block_till_done()
    assert hass.states.get("sensor.home_documented_rooms").state == "1"
    notes = hass.states.get("sensor.home_saved_notes")
    assert notes.state == "2"
    assert [note["value"] for note in notes.attributes["rooms"]["Kitchen"]] == ["RAL 9010", "RAL 7016"]
    assert len(events[0].data["old_state"].attributes["rooms"]["Kitchen"]) == 1


async def test_a_note_goes_to_one_home(hass) -> None:
    await _setup(hass, "Home")
    flat = await _setup(hass, "Flat")
    with pytest.raises(ServiceValidationError):
        await _add(hass, "Kitchen", "RAL 9010")
    await _add(hass, "Kitchen", "RAL 9010", config_entry_id=flat.entry_id)
    assert hass.states.get("sensor.home_saved_notes").state == "0"
    assert hass.states.get("sensor.flat_saved_notes").state == "1"


async def test_notes_survive_a_restart_and_go_with_the_home(hass, hass_storage) -> None:
    entry = await _setup(hass)
    await _add(hass, "Kitchen", "RAL 9010")
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.home_saved_notes").state == "1"
    assert f"{DOMAIN}.{entry.entry_id}" in hass_storage
    await hass.config_entries.async_remove(entry.entry_id)
    assert f"{DOMAIN}.{entry.entry_id}" not in hass_storage


async def test_flow(hass) -> None:
    for expected in (FlowResultType.CREATE_ENTRY, FlowResultType.ABORT):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_HOME_NAME: "Cabin"})
        assert result["type"] is expected


async def test_diagnostics_hold_no_note(hass) -> None:
    entry = await _setup(hass)
    await _add(hass, "Kitchen", "RAL 9010")
    found = await async_get_config_entry_diagnostics(hass, entry)
    assert found["notes_count"] == 1
    assert "Kitchen" not in json.dumps(found)


async def test_failed_write_is_told_and_not_included_in_a_later_save(hass, monkeypatch) -> None:
    book = (await _setup(hass)).runtime_data

    async def fail(_store, _data):
        raise WriteError("disk full")

    # Where Home Assistant writes: it logs the error and does not raise it.
    with monkeypatch.context() as patch:
        patch.setattr(type(book._store), "_async_write_data", fail)
        with pytest.raises(HomeAssistantError):
            await _add(hass, "Hall", "failed")
    assert hass.states.get("sensor.home_saved_notes").state == "0"
    await _add(hass, "Hall", "saved")
    assert [note["value"] for note in book.rooms["Hall"]] == ["saved"]
