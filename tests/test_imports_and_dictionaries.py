"""Tests verifying all package modules import cleanly and SC2 dictionaries load."""

from __future__ import annotations

import importlib
import pkgutil

import sc2_coop_overlay
from sc2_coop_overlay.replay import dictionaries


def test_all_modules_import_cleanly():
    imported = []
    for mod in pkgutil.walk_packages(sc2_coop_overlay.__path__, sc2_coop_overlay.__name__ + "."):
        importlib.import_module(mod.name)
        imported.append(mod.name)
    assert len(imported) >= 25


def test_sc2_dictionaries_loaded():
    assert len(dictionaries.UnitNameDict) > 100
    assert len(dictionaries.CommanderMastery) > 10
    assert "Raynor" in dictionaries.CommanderMastery
    assert len(dictionaries.COMasteryUpgrades) > 10
