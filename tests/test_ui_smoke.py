"""Smoke tests verifying PyQt6 widgets and main window initialize without errors."""

from __future__ import annotations

import os

import pytest
from PyQt6 import QtWidgets

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="module")
def qapp():
    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication([])
    return app


def test_main_window_setup_ui(qapp):
    from sc2_coop_overlay.core.theming import set_dark_theme
    from sc2_coop_overlay.ui import main_window, widgets

    tab_widget = widgets.CustomQTabWidget()
    ui = main_window.UI_TabWidget()
    ui.setupUI(tab_widget)
    set_dark_theme(ui, qapp, tab_widget, main_window.APPVERSION)

    assert tab_widget.count() >= 6
    assert tab_widget.dark_mode_active is True
    assert ui.TAB_Main is not None
    assert ui.TAB_Stats is not None

    # Verify live bilingual UI switching (English <-> Simplified Chinese)
    ui.change_language("zh_CN", save=False)
    assert tab_widget.tabText(0) == "设置"
    assert ui.TAB_Main.CH_DarkTheme.text() == "深色主题"

    ui.change_language("en", save=False)
    assert tab_widget.tabText(0) == "Settings"
    assert ui.TAB_Main.CH_DarkTheme.text() == "Dark theme"

    tab_widget.tray_icon.hide()
    tab_widget.close()


def test_auxiliary_widgets_initialize(qapp):
    from sc2_coop_overlay.ui.debug_window import DebugWindow
    from sc2_coop_overlay.ui.fast_expand import FastExpandSelector
    from sc2_coop_overlay.ui.system_info import SystemInfo

    fe = FastExpandSelector()
    sys_info = SystemInfo()
    dbg = DebugWindow()

    assert fe.width() > 0
    assert sys_info.width() > 0
    assert dbg.width() > 0

    fe.close()
    sys_info.close()
    dbg.close()


def test_webview2_widget_and_loader_present(qapp):
    from pathlib import Path

    from PyQt6 import QtCore, QtGui

    from sc2_coop_overlay.core.paths import asset_path
    from sc2_coop_overlay.ui.webview2 import WebView2Widget
    from sc2_coop_overlay.ui.widgets import CustomWebView

    assert Path(asset_path("WebView2Loader.dll")).is_file()

    wv = CustomWebView()
    assert isinstance(wv, WebView2Widget)
    assert wv.page() is wv
    wv.setBackgroundColor(QtGui.QColor(0, 0, 0, 0))
    wv.load(QtCore.QUrl("about:blank"))
    wv.runJavaScript("1 + 1")
    wv.close()
