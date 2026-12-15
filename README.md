# StarCraft II Co-op Overlay

**English** | [简体中文](README_CN.md)

Modernized desktop overlay and post-game replay analyzer for **StarCraft II Co-op**, built with **PyQt6**, native **Windows WebView2**, **httpx** (sync & async), **websockets**, **pynput**, **pydantic v2**, **loguru**, **Chart.js v4**, **s2protocol**, and **uv**.

## Features

- **Post-Game Overlay**: Displays player stats, commander masteries, unit kill breakdowns, APM, and resource/army/supply charts (including upstream bank & mineral/vespene charts).
- **Bilingual UI (English / 简体中文)**: Switch languages live from the **Settings** tab, with automatic system locale detection and persistent configuration.
- **Mass Replay Analysis**: Scans local StarCraft II replay folders to compute winrates, commander statistics, map performance, and recent game history.
- **Player Winrates & Notes**: Tracks teammates and personal notes across matches.
- **Commander Randomizer & Mutator Tools**: Randomized commander/prestige picker and weekly mutation viewer.
- **Fast Expand Hints & Performance Overlay**: Optional on-screen fast-expand overlays and real-time CPU/RAM/network monitors.
- **Twitch Bot Integration**: Optional IRC bot for stream commands and interactive viewer triggers.

## Requirements

- Windows (x86_64)
- Python **3.11 – 3.14** (managed automatically via [uv](https://docs.astral.sh/uv/))

## Quick Start

### Install via Scoop (Windows)

```powershell
scoop bucket add sc2-coop-overlay https://github.com/techstay/SC2_Coop_Overlay; scoop install sc2-coop-overlay/sc2-coop-overlay
```

### Run from Source

```bash
# Install dependencies and create the virtual environment
uv sync

# Launch the desktop GUI application
uv run sc2-coop-overlay
```

## Agent & Automation CLI

AI agents and scripts can invoke the CLI directly to analyze recent Co-op games or export rendered post-game screenshots (including Chart.js v4 graphs):

```bash
# Summarize the last 5 Co-op matches as structured JSON or Markdown
uv run sc2-coop-overlay recent -n 5 --format json
uv run sc2-coop-overlay recent -n 5 --format markdown

# Deeply analyze the latest Co-op replay (with optional time-series arrays)
uv run sc2-coop-overlay analyze --latest --include-series

# Headlessly render the post-game overlay + charts into a PNG image for embedding
uv run sc2-coop-overlay render --latest -o latest_overlay.png
```

Alternatively, run as a module:

```bash
uv run python -m sc2_coop_overlay
```

## Project Structure

```text
SC2_Coop_Overlay/
├── pyproject.toml                  # Project metadata, dependencies, ruff & pytest config
├── assets/                         # Application icons, map thumbnails, and patchnotes
├── layouts/                        # HTML/CSS/JS overlay frontend and commander portraits
├── scripts/                        # Packaging and data generation helper scripts
├── src/
│   └── sc2_coop_overlay/
│       ├── __init__.py             # Package version metadata
│       ├── __main__.py             # CLI entry point
│       ├── core/                   # Paths, settings, i18n, httpx client, logging, theming
│       ├── replay/                 # s2protocol parser, replay analysis, stats, dictionaries
│       ├── services/               # Async WebSocket overlay server, Twitch bot, randomizer
│       └── ui/                     # PyQt6 main window, custom widgets, and tab views
└── tests/                          # Pytest unit and PyQt6 UI smoke tests
```

## Development

```bash
# Run linter
uv run ruff check src tests

# Run test suite
uv run pytest -v
```

## Credits

Originally created by [FluffyMaguro](https://github.com/FluffyMaguro/SC2_Coop_Overlay). Modernized with PyQt6, `httpx`, `websockets` asyncio server API, bilingual English/Chinese UI, Python 3.14 compatibility shim for `s2protocol`, and a layered `src/` package layout.
