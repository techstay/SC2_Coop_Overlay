"""Tests for pynput hotkey normalization, loguru logging, and Pydantic v2 settings."""

from __future__ import annotations

from sc2_coop_overlay.core.hotkeys import HotkeyManager, normalize_hotkey
from sc2_coop_overlay.core.logging import Logger
from sc2_coop_overlay.core.settings import AppSettings


def test_normalize_hotkey_formats():
    assert normalize_hotkey("Ctrl+Shift+*") == "<ctrl>+<shift>+*"
    assert normalize_hotkey("Ctrl+Alt+/") == "<ctrl>+<alt>+/"
    assert normalize_hotkey("Ctrl+Alt+-") == "<ctrl>+<alt>+-"
    assert normalize_hotkey("NUM 0") == "<96>"
    assert normalize_hotkey("F9") == "<f9>"


def test_hotkey_manager_lifecycle():
    mgr = HotkeyManager()
    handle = mgr.add_hotkey("Ctrl+Alt+F12", lambda: None)
    assert isinstance(handle, str) and len(handle) > 0
    mgr.remove_hotkey(handle)
    mgr.unhook_all()


def test_pydantic_settings_validation():
    model = AppSettings.model_validate({"monitor": "2", "hotkey_show/hide": "Ctrl+Shift+H", "charts": {"minerals": True}})
    assert model.monitor == 2
    assert model.hotkey_show_hide == "Ctrl+Shift+H"
    assert model.charts.minerals is True
    assert model.charts.army is True
    dumped = model.model_dump(by_alias=True)
    assert dumped["hotkey_show/hide"] == "Ctrl+Shift+H"


def test_loguru_logger_wrapper():
    log = Logger("TEST", Logger.levels.INFO)
    log.info("loguru smoke message")
    log.debug("filtered debug message")
