"""Modern PyQt6 theming with a sleek dark QSS stylesheet."""

from __future__ import annotations

from dataclasses import dataclass

from PyQt6 import QtCore, QtGui


@dataclass
class Colors:
    """Semantic UI colors used across tabs and overlays."""

    msg: str = "#555"
    msg_success: str = "green"
    msg_failure: str = "red"
    chat_main: str = "#55f"
    chat_other: str = "#558F22"
    player_highlight: str = "#55f"
    game_defeat: str = "#f44"
    game_weekly: str = "#00971e"


MColors = Colors()

MODERN_DARK_QSS = """
QTabWidget::pane {
    border: 1px solid #2e3646;
    background: #1b2029;
    border-radius: 6px;
}
QTabBar::tab {
    background: #222834;
    color: #b8c2d1;
    padding: 6px 12px;
    margin-right: 2px;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
}
QTabBar::tab:selected {
    background: #2d3748;
    color: #ffffff;
    border-bottom: 2px solid #3b82f6;
    font-weight: bold;
}
QTabBar::tab:hover:!selected {
    background: #283040;
    color: #e2e8f0;
}
QPushButton {
    background-color: #2a3344;
    color: #f1f5f9;
    border: 1px solid #3b465c;
    border-radius: 5px;
    padding: 3px 10px;
}
QPushButton:hover {
    background-color: #344056;
    border-color: #3b82f6;
}
QPushButton:pressed {
    background-color: #1f2937;
}
QPushButton:disabled {
    background-color: #1f2430;
    color: #64748b;
    border-color: #293040;
}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #151921;
    color: #f1f5f9;
    border: 1px solid #333e52;
    border-radius: 4px;
    padding: 2px 6px;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border-color: #3b82f6;
}
QComboBox QAbstractItemView {
    background-color: #1e2430;
    color: #f1f5f9;
    selection-background-color: #3b82f6;
    border: 1px solid #333e52;
}
QScrollArea > QWidget > QWidget {
    background: #1f2531;
}
QScrollBar:vertical {
    background: #181c24;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #3a4559;
    min-height: 24px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #4b5a75;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QToolTip {
    color: #f8fafc;
    background-color: #1e293b;
    border: 1px solid #3b82f6;
    padding: 4px 6px;
    border-radius: 4px;
}
"""


def set_dark_theme(main, app, tab, version) -> None:
    """Apply the modern dark palette and QSS stylesheet to the PyQt6 desktop app."""
    MColors.msg = "#cbd5e1"
    MColors.msg_success = "#4ade80"
    MColors.msg_failure = "#f87171"
    MColors.chat_main = "#60a5fa"
    MColors.chat_other = "#34d399"
    MColors.player_highlight = "#60a5fa"
    MColors.game_weekly = "#4ade80"

    dark_base = QtGui.QColor(21, 25, 33)
    dark_window = QtGui.QColor(27, 32, 41)
    dark_alt = QtGui.QColor(37, 44, 56)
    accent = QtGui.QColor(59, 130, 246)
    link_color = QtGui.QColor(147, 197, 253)

    dark_palette = QtGui.QPalette()
    dark_palette.setColor(QtGui.QPalette.ColorRole.ToolTipBase, dark_alt)
    dark_palette.setColor(QtGui.QPalette.ColorRole.ToolTipText, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.WindowText, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.Button, dark_alt)
    dark_palette.setColor(QtGui.QPalette.ColorRole.Window, dark_window)
    dark_palette.setColor(QtGui.QPalette.ColorRole.Base, dark_base)
    dark_palette.setColor(QtGui.QPalette.ColorRole.Text, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.ButtonText, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.BrightText, QtGui.QColor(248, 113, 113))
    dark_palette.setColor(QtGui.QPalette.ColorRole.Highlight, accent)
    dark_palette.setColor(QtGui.QPalette.ColorRole.HighlightedText, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.AlternateBase, dark_alt)
    dark_palette.setColor(QtGui.QPalette.ColorRole.Link, link_color)

    dark_palette.setColor(QtGui.QPalette.ColorGroup.Disabled, QtGui.QPalette.ColorRole.Text, QtCore.Qt.GlobalColor.darkGray)
    dark_palette.setColor(QtGui.QPalette.ColorGroup.Disabled, QtGui.QPalette.ColorRole.WindowText, QtCore.Qt.GlobalColor.darkGray)
    dark_palette.setColor(QtGui.QPalette.ColorGroup.Disabled, QtGui.QPalette.ColorRole.ButtonText, QtCore.Qt.GlobalColor.darkGray)

    app.setStyle("Fusion")
    app.setPalette(dark_palette)

    tab.dark_mode_active = True
    tab.setWindowFlags(QtCore.Qt.WindowType.FramelessWindowHint | QtCore.Qt.WindowType.Window)
    tab.show()

    tab.title_bar.new_title.setText(f"StarCraft Co-op Overlay (v{str(version)[0]}.{str(version)[1:]})")
    tab.title_bar.show()

    main.TAB_Games.WD_RecentGamesHeading.setStyleSheet("background-color: #252c38; font-weight: bold")
    main.TAB_Games.GameTabLine.setStyleSheet("background-color: #3b465c")
    main.TAB_Games.ed_games_search.setStyleSheet("QLineEdit {background-color: #151921; font-weight: normal}")

    main.TAB_Players.WD_WinratesHeading.setStyleSheet("QWidget {background-color: #252c38} QLabel {font-weight: bold}")
    main.TAB_Players.PlayerTabLine.setStyleSheet("background-color: #3b465c")
    main.TAB_Players.ED_Player_seach.setStyleSheet("QLineEdit {background-color: #151921}")

    main.TAB_Randomizer.BT_RNG_Description.setEnabled(True)
    main.TAB_Stats.LA_GamesFound.setEnabled(True)
    main.TAB_Stats.LA_IdentifiedPlayers.setEnabled(True)

    tab.setStyleSheet(MODERN_DARK_QSS)
