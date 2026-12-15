from dataclasses import dataclass

from PyQt6 import QtCore, QtGui


@dataclass
class Colors:
    """ Dataclass for colors used in the app.
    It's separate from a palette used by PyQt5 """

    msg = "#555"
    msg_success = "green"
    msg_failure = 'red'
    chat_main = '#55f'
    chat_other = '#558F22'
    player_highlight = "#55f"
    game_defeat = '#f44'
    game_weekly = '#00971e'


MColors = Colors()


def set_dark_theme(main, app, tab, version):
    MColors.msg = "#ccc"
    MColors.msg_success = '#4f4'
    MColors.msg_failure = '#f44'
    MColors.chat_main = '#4791ff'
    MColors.chat_other = '#20DE49'
    MColors.player_highlight = '#77f'
    MColors.game_weekly = '#4bc53b'

    DARK0 = QtGui.QColor(33, 33, 33)
    DARK1 = QtGui.QColor(55, 55, 55)
    ALT = QtGui.QColor(83, 83, 83)
    LINK = QtGui.QColor(200, 200, 200)

    dark_palette = QtGui.QPalette()
    dark_palette.setColor(QtGui.QPalette.ColorRole.ToolTipBase, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.ToolTipText, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.WindowText, QtCore.Qt.GlobalColor.white)

    dark_palette.setColor(QtGui.QPalette.ColorRole.Button, DARK1)
    dark_palette.setColor(QtGui.QPalette.ColorRole.Window, DARK1)  # far background
    dark_palette.setColor(QtGui.QPalette.ColorRole.Base, DARK0)  # bg of checkboxes, edit fields

    dark_palette.setColor(QtGui.QPalette.ColorRole.Text, QtCore.Qt.GlobalColor.white)

    dark_palette.setColor(QtGui.QPalette.ColorRole.ButtonText, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.BrightText, QtCore.Qt.GlobalColor.red)
    dark_palette.setColor(QtGui.QPalette.ColorRole.Highlight, QtCore.Qt.GlobalColor.white)
    dark_palette.setColor(QtGui.QPalette.ColorRole.HighlightedText, QtCore.Qt.GlobalColor.black)
    dark_palette.setColor(QtGui.QPalette.ColorRole.AlternateBase, ALT)
    dark_palette.setColor(QtGui.QPalette.ColorRole.Link, LINK)

    dark_palette.setColor(QtGui.QPalette.ColorGroup.Disabled, QtGui.QPalette.ColorRole.Text, QtCore.Qt.GlobalColor.darkGray)
    dark_palette.setColor(QtGui.QPalette.ColorGroup.Disabled, QtGui.QPalette.ColorRole.WindowText, QtCore.Qt.GlobalColor.darkGray)
    dark_palette.setColor(QtGui.QPalette.ColorGroup.Disabled, QtGui.QPalette.ColorRole.ButtonText, QtCore.Qt.GlobalColor.darkGray)

    app.setStyle('Fusion')
    app.setPalette(dark_palette)

    # Remove title bar because it cannot by stylized
    tab.dark_mode_active = True
    tab.setWindowFlags(QtCore.Qt.WindowType.FramelessWindowHint | QtCore.Qt.WindowType.Window)
    tab.show()

    # Update title and show new button
    tab.title_bar.new_title.setText(f"StarCraft Co-op Overlay (v{str(version)[0]}.{str(version)[1:]})")
    tab.title_bar.show()

    # Small tweaks
    main.TAB_Games.WD_RecentGamesHeading.setStyleSheet('background-color: #454545; font-weight: bold')
    main.TAB_Games.GameTabLine.setStyleSheet('background-color: #777')
    main.TAB_Games.ed_games_search.setStyleSheet('QLineEdit {background-color: #333; font-weight: normal}'
                                                 'QToolTip {color:black; background-color: #ffffe1; font-weight: normal}')

    main.TAB_Players.WD_WinratesHeading.setStyleSheet("QWidget {background-color: #454545} QLabel {font-weight: bold}")
    main.TAB_Players.PlayerTabLine.setStyleSheet('background-color: #777')
    main.TAB_Players.ED_Player_seach.setStyleSheet('QLineEdit {background-color: #333}'
                                                   'QToolTip {color:black; background-color: #ffffe1; font-weight: normal}')

    main.TAB_Randomizer.BT_RNG_Description.setEnabled(True)
    main.TAB_Stats.LA_GamesFound.setEnabled(True)
    main.TAB_Stats.LA_IdentifiedPlayers.setEnabled(True)

    tab.setStyleSheet("QScrollArea > QWidget > QWidget {background: #454545}"
                      "QPushButton {background: #454545}"
                      "QScrollArea QLineEdit {background: #333}"
                      "QToolTip {color: black; background-color: #ffffe1; font-weight: normal}")
