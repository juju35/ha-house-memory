# House Memory — Agent Context

## Purpose
The memory of a house in Home Assistant: paint codes, tile sizes, measurements and renovation notes, room by room.

## Architecture

```
custom_components/house_memory/
├── __init__.py       # Setup, unload, actions, removal of the storage
├── config_flow.py    # Setup
├── sensor.py         # The sensors
├── store.py          # The notes, in memory and in the storage
├── diagnostics.py    # Counts only, nothing personal
├── const.py          # Constants, VERSION
├── services.yaml     # Fields of the actions
└── icons.json        # Icons of the sensors and of the actions
```

## Rules
- Read the root `CLAUDE.md` first.
- The diagnostics hold the number of notes, not their text.
- The notes are kept in the storage of Home Assistant and go with the entry: removing the home from the integrations removes its notes. There is no action to change or remove a single note yet.
- An action without `config_entry_id` works only when there is a single entry: never act on all of them.
