"""Tests for core path resolution and settings management."""

from __future__ import annotations

from pathlib import Path

from sc2_coop_overlay.core.paths import asset_path, innerPath, layout_path, project_root, truePath
from sc2_coop_overlay.core.settings import CSettings, update_with_defaults


def test_project_root_and_resources_exist():
    root = project_root()
    assert (root / "pyproject.toml").is_file()
    assert Path(asset_path("OverlayIcon.ico")).is_file()
    assert Path(asset_path("patchnotes.json")).is_file()
    assert Path(layout_path("Layout.html")).is_file()


def test_legacy_path_mapping():
    assert innerPath("src/OverlayIcon.ico") == asset_path("OverlayIcon.ico")
    assert truePath("Layouts/Layout.html") == layout_path("Layout.html")


def test_update_with_defaults_recursive():
    loaded = {"monitor": 2, "charts": {"army": False}}
    defaults = {"monitor": 1, "dark_theme": True, "charts": {"army": True, "vespene": False}}
    update_with_defaults(loaded, defaults)
    assert loaded == {"monitor": 2, "dark_theme": True, "charts": {"army": False, "vespene": False}}


def test_settings_load_and_save():
    import tempfile

    with tempfile.TemporaryDirectory(dir=project_root()) as tmpdir:
        cfg = Path(tmpdir) / "Settings.json"
        manager = CSettings()
        manager.load_settings(str(cfg))
        assert cfg.is_file()
        manager.settings["monitor"] = 3
        manager.save_settings()

        reloaded = CSettings()
        reloaded.load_settings(str(cfg))
        assert reloaded.settings["monitor"] == 3
