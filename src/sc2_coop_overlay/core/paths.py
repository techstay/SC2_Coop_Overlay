"""Unified path resolution for project root, runtime data, assets, and layouts."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from sc2_coop_overlay.core import app_info


def project_root() -> Path:
    """Return the application root directory regardless of current working directory."""
    if app_info.isCompiled():
        return Path(app_info.nuitka_exe_folder()).resolve()

    if app_info.isFrozen():
        return Path(sys.executable).resolve().parent

    # src/sc2_coop_overlay/core/paths.py -> parents[3] is the repository root
    return Path(__file__).resolve().parents[3]


def _normalize_legacy_subpath(file: str) -> str:
    """Map legacy asset/layout directory prefixes to the modernized layout."""
    normalized = file.replace("\\", "/")
    if normalized.startswith("src/"):
        return "assets/" + normalized[4:]
    if normalized == "src":
        return "assets"
    if normalized.startswith("Layouts/"):
        return "layouts/" + normalized[8:]
    if normalized == "Layouts":
        return "layouts"
    return normalized


def truePath(file: str) -> str:
    """Return an absolute path relative to the application root directory."""
    mapped = _normalize_legacy_subpath(file)
    if not mapped:
        return str(project_root())
    return os.path.normpath(str(project_root() / mapped))


def innerPath(file: str) -> str:
    """Return an absolute path to a bundled resource file (assets, layouts, etc.)."""
    mapped = _normalize_legacy_subpath(file)
    if app_info.isCompiled():
        return os.path.normpath(os.path.join(app_info.nuitka_exe_folder(), mapped))

    if app_info.isFrozen():
        return os.path.normpath(str(Path(sys.executable).resolve().parent / mapped))

    return os.path.normpath(str(project_root() / mapped))


def asset_path(name: str) -> str:
    """Return the absolute path to a file inside the `assets/` directory."""
    return innerPath(f"assets/{name}")


def layout_path(name: str) -> str:
    """Return the absolute path to a file inside the `layouts/` directory."""
    return truePath(f"layouts/{name}")
