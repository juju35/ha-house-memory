# ha-house-memory

<!-- ha-marketplace:exclude-start -->
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![HACS Validation](https://github.com/juju35/ha-house-memory/actions/workflows/hacs.yml/badge.svg)](https://github.com/juju35/ha-house-memory/actions/workflows/hacs.yml)
[![Validate](https://github.com/juju35/ha-house-memory/actions/workflows/validate.yml/badge.svg)](https://github.com/juju35/ha-house-memory/actions/workflows/validate.yml)
[![Lint](https://github.com/juju35/ha-house-memory/actions/workflows/lint.yml/badge.svg)](https://github.com/juju35/ha-house-memory/actions/workflows/lint.yml)
[![Release](https://img.shields.io/github/v/release/juju35/ha-house-memory)](https://github.com/juju35/ha-house-memory/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/juju35/ha-house-memory/blob/main/LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/julienstep9)
<!-- ha-marketplace:exclude-end -->

<p align="center"><img src="https://raw.githubusercontent.com/juju35/ha-house-memory/main/custom_components/house_memory/brand/icon.png" alt="House Memory" width="120"></p>

<p align="center">💛 <b>Free and open source.</b> Support my work with a coffee or a <a href="https://github.com/juju35/ha-house-memory">star on GitHub ⭐</a><br>
<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="36"></a></p>

The memory of a house in Home Assistant: paint codes, tile sizes, measurements and renovation notes, room by room.

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-house-memory&category=integration)

## Features

- **One action to note anything**, from a script, an automation or the developer tools
- **Kept in Home Assistant**, and in its backups
- **Several homes**, each with its own notes
- Nothing leaves your home: no service, no account
- 22 languages, diagnostics without personal data

## Prerequisites

- Home Assistant 2025.8.0 or newer
- Nothing else is required

<!-- ha-marketplace:exclude-start -->
## Installation

### Via the Marketplace (recommended)

Click the button below to add the repository directly:

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-house-memory&category=integration)

Then click **Install** and restart Home Assistant.

Or manually:

1. Go to **Settings → Marketplace → Add from link**
2. Paste `https://github.com/juju35/ha-house-memory`
3. Select **Integration** and click **Add**
4. Click **Install** and restart Home Assistant

### Manual

1. Download `house_memory.zip` from the [latest release](https://github.com/juju35/ha-house-memory/releases/latest)
2. Extract it into `/config/custom_components/house_memory/`
3. Restart Home Assistant
<!-- ha-marketplace:exclude-end -->

## Configuration

Go to **Settings → Devices & services → Add integration** and search for **House Memory**.

Give a name to the home. Add the integration again for another one.

### Sensors

| Sensor | Description |
|---|---|
| Documented rooms | Number of rooms with at least one note |
| Saved notes | Number of notes; every note is in the `rooms` attribute, by room, and left out of the history |

### Actions

| Action | Field | Required | Description |
|---|---|---|---|
| `house_memory.add_note` | `room` | yes | Room; « kitchen » and « Kitchen » are the same |
| | `category` | yes | Paint, tiles, measurement… |
| | `value` | yes | `RAL 9010`, `60 × 60 cm`… |
| | `note` | no | Free text |
| | `config_entry_id` | with several homes | The home |

```yaml
action: house_memory.add_note
data:
  room: Kitchen
  category: Paint
  value: RAL 9010
  note: Two coats, satin
```

To show the notes, in a Markdown card:

```yaml
type: markdown
content: >
  {% for room, notes in state_attr('sensor.home_saved_notes', 'rooms').items() %}
  **{{ room }}**
  {% for n in notes %}- {{ n.category }}: {{ n.value }}
  {% endfor %}{% endfor %}
```

## How it works

The notes are kept in the storage of Home Assistant and go with the entry: removing the home from the integrations removes its notes. There is no action to change or remove a single note yet.

The diagnostics hold the number of notes, not their text.

To debug:

```yaml
logger:
  default: warning
  logs:
    custom_components.house_memory: debug
```

## Development

```bash
pip install -r requirements_test.txt
uvx ruff check .
uvx ruff format --check .
pytest
```

The CI runs the tests on the latest Home Assistant and on 2025.8.0, the oldest supported.

### Releasing

1. Bump `version` in `custom_components/house_memory/manifest.json` and `VERSION` in `custom_components/house_memory/const.py`
2. Add a `## <version> - <date>` section at the top of [CHANGELOG.md](https://github.com/juju35/ha-house-memory/blob/main/CHANGELOG.md)
3. Merge to `main`, then run the **Release** workflow by hand (`gh workflow run release.yml`)

## Translations

The integration follows the language of Home Assistant. Currently supported:

| Language | Code |
|---|---|
| Français | `fr` |
| English | `en` |
| Deutsch | `de` |
| Español | `es` |
| Српски (Serbian, Cyrillic) | `sr` |
| Srpski (Serbian, Latin) | `sr-Latn` |
| Italiano | `it` |
| Nederlands | `nl` |
| Português (Portugal) | `pt` |
| Polski | `pl` |
| Română | `ro` |
| Dansk | `da` |
| Svenska | `sv` |
| Български | `bg` |
| Русский | `ru` |
| Українська | `uk` |
| Magyar | `hu` |
| Slovenčina | `sk` |
| Čeština | `cs` |
| Slovenščina | `sl` |
| Latviešu | `lv` |
| Ελληνικά | `el` |

Contributions for additional languages are welcome!

## License

[MIT](https://github.com/juju35/ha-house-memory/blob/main/LICENSE)

## Support

If you find this project useful, you can support its development:

<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50"></a>
