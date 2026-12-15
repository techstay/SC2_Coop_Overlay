"""Strongly-typed application settings powered by Pydantic v2."""

from __future__ import annotations

import json
import os
import traceback
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from sc2_coop_overlay.core.logging import Logger

logger = Logger("SETT", Logger.levels.INFO)


class ChartSettings(BaseModel):
    """Visibility toggles for post-game overlay charts."""

    model_config = ConfigDict(extra="allow")

    army: bool = True
    supply: bool = True
    kills: bool = True
    collection_rate: bool = True
    minerals: bool = False
    vespene: bool = False
    resources: bool = False


class TwitchBotSettings(BaseModel):
    """Configuration for the optional Twitch IRC integration."""

    model_config = ConfigDict(extra="allow")

    channel_name: str = ""
    bot_name: str = ""
    bot_oauth: str = ""
    bank_locations: dict[str, str] = Field(default_factory=lambda: {"Default": "", "Current": ""})
    responses: dict[str, str] = Field(
        default_factory=lambda: {
            "commands": "!names, !syntax, !overlay, !join, !message, !mutator, !spawn, !wave, !resources",
            "syntax": (
                "!spawn unit_type amount for_player (e.g. !spawn marine 10 2), "
                "!wave size tech (e.g. !wave 7 7), "
                "!resources minerals vespene for_player (e.g. !resources 1000 500 2), "
                "!mutator mutator_name (e.g. !mutator avenger), "
                "!mutator mutator_name disable, !join player (e.g. !join 2)."
            ),
            "overlay": "https://github.com/FluffyMaguro/SC2_Coop_overlay",
            "maguro": "www.maguro.one",
            "names": "https://www.maguro.one/p/unit-names.html",
        }
    )
    greetings: dict[str, str] = Field(default_factory=lambda: {"fluffymaguro": "Hello Maguro!"})
    banned_mutators: list[str] = Field(default_factory=lambda: ["Vertigo", "Propagators", "Fatal Attraction"])
    banned_units: list[str] = Field(default_factory=lambda: [""])
    host: str = "irc.twitch.tv"
    port: int = 6667
    auto_start: bool = False


class AppSettings(BaseModel):
    """Validated root configuration model for StarCraft II Co-op Overlay."""

    model_config = ConfigDict(extra="allow", populate_by_name=True)

    language: str = "auto"
    start_with_windows: bool = False
    start_minimized: bool = False
    enable_logging: bool = True
    show_player_winrates: bool = True
    duration: int = 60
    monitor: int = 1
    force_hide_overlay: bool = False
    show_session: bool = True
    show_random_on_overlay: bool = False
    dark_theme: bool = True
    fast_expand: bool = False
    minimize_to_tray: bool = True
    account_folder: str | None = None
    screenshot_folder: str | None = None
    hotkey_show_hide: str | None = Field(default="Ctrl+Shift+*", alias="hotkey_show/hide")
    hotkey_show: str | None = None
    hotkey_hide: str | None = None
    hotkey_newer: str | None = "Ctrl+Alt+/"
    hotkey_older: str | None = "Ctrl+Alt+*"
    hotkey_winrates: str | None = "Ctrl+Alt+-"
    color_player1: str = "#0080F8"
    color_player2: str = "#00D532"
    color_amon: str = "#FF0000"
    color_mastery: str = "#FFDC87"
    aom_account: str | None = None
    aom_secret_key: str | None = None
    player_notes: dict[str, Any] = Field(default_factory=dict)
    main_names: list[str] = Field(default_factory=list)
    right_offset: int | float = 0
    top_offset: int | float = 0
    width: float = 0.7
    force_width: bool = False
    show_charts: bool = True
    replay_check_interval: int | float = 3
    height: float = 1
    font_scale: float = 1
    check_for_multiple_instances: bool = True
    subtract_height: int = 1
    rng_choices: dict[str, Any] = Field(default_factory=dict)
    performance_geometry: list[int] | tuple[int, int, int, int] | None = None
    performance_show: bool = False
    performance_hotkey: str | None = None
    performance_processes: list[str] = Field(default_factory=lambda: ["SC2_x64.exe", "SC2.exe"])
    show_chat: bool = False
    chat_geometry: list[int] | tuple[int, int, int, int] = (700, 300, 500, 500)
    chat_font_scale: float = 1.3
    webflag: str = "CoverWindow"
    full_analysis_atstart: bool = False
    charts: ChartSettings = Field(default_factory=ChartSettings)
    twitchbot: TwitchBotSettings = Field(default_factory=TwitchBotSettings)


def update_with_defaults(loaded: dict, default: dict) -> None:
    """Recursively fill missing keys in `loaded` from `default`."""
    if not isinstance(default, dict) or not isinstance(loaded, dict):
        raise TypeError("default and loaded have to be dictionaries")

    for key, val in default.items():
        if key not in loaded:
            loaded[key] = val
        elif isinstance(val, dict) and isinstance(loaded[key], dict):
            update_with_defaults(loaded[key], val)


class CSettings:
    """Settings manager backed by Pydantic v2 validation."""

    def __init__(self) -> None:
        self.filepath: str | None = None
        self.model: AppSettings = AppSettings()
        self.default_settings: dict[str, Any] = self.model.model_dump(by_alias=True)
        self.settings: dict[str, Any] = self.model.model_dump(by_alias=True)

    def load_settings(self, filepath: str) -> None:
        """Load and validate settings from a JSON file."""
        self.filepath = filepath
        try:
            if os.path.isfile(self.filepath):
                with open(self.filepath, encoding="utf-8") as f:
                    raw = json.load(f)
                self.model = AppSettings.model_validate(raw)
                self.settings = self.model.model_dump(by_alias=True)
            else:
                self.model = AppSettings()
                self.settings = self.model.model_dump(by_alias=True)
                with open(self.filepath, "w", encoding="utf-8") as f:
                    json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except Exception:
            logger.error(f"Error while loading settings:\n{traceback.format_exc()}")
            if os.path.isfile(self.filepath):
                now = datetime.now().strftime("%Y%m%d_%H%M%S")
                os.replace(self.filepath, f"{self.filepath.replace('.json', '')}_corrupted ({now}).json")
            self.model = AppSettings()
            self.settings = self.model.model_dump(by_alias=True)

        update_with_defaults(self.settings, self.default_settings)

    def save_settings(self) -> None:
        """Validate and persist current settings to disk."""
        if not self.filepath:
            return
        try:
            self.model = AppSettings.model_validate(self.settings)
            self.settings = self.model.model_dump(by_alias=True)
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            logger.info("Settings saved")
        except Exception:
            logger.error(f"Error while saving settings\n{traceback.format_exc()}")

    def settings_for_logs(self) -> dict[str, Any]:
        """Return a sanitized copy of current settings safe to write to logs."""
        out = self.settings.copy()
        out["aom_secret_key"] = "set" if out.get("aom_secret_key") else None
        out.pop("rng_choices", None)
        out.pop("player_notes", None)
        out["twitchbot"] = out["twitchbot"].copy()
        out["twitchbot"]["bot_oauth"] = "set" if out["twitchbot"].get("bot_oauth") else None
        out["twitchbot"].pop("greetings", None)
        out["twitchbot"].pop("responses", None)
        return out

    def width_for_graphs(self) -> None:
        """Ensure overlay width is wide enough when charts are enabled."""
        if self.settings["show_charts"] and self.settings["width"] < 0.7 and not self.settings["force_width"]:
            self.settings["width"] = 0.7


Setting_manager = CSettings()
