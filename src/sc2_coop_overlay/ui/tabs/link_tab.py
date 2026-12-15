from PyQt6 import QtCore, QtGui, QtWidgets

from sc2_coop_overlay.core.paths import innerPath
from sc2_coop_overlay.ui.debug_window import DebugWindow


class LinkTab(QtWidgets.QWidget):
    def __init__(self, parent):
        super().__init__()
        self.p = parent

        # Reset keyboard threads
        self.bt_reset_keyboard = QtWidgets.QPushButton(self)
        self.bt_reset_keyboard.setGeometry(QtCore.QRect(830, 15, 125, 25))
        self.bt_reset_keyboard.setText('Reset keyboard')
        self.bt_reset_keyboard.setToolTip('Resets keyboard threads.\nThis might fix issues if hotkeys are not reacting.')
        self.bt_reset_keyboard.clicked.connect(self.p.reset_keyboard_thread)

        # Reset keyboard threads
        self.bt_reset_overlay = QtWidgets.QPushButton(self)
        self.bt_reset_overlay.setGeometry(QtCore.QRect(830, 50, 125, 25))
        self.bt_reset_overlay.setText('Reset overlay')
        self.bt_reset_overlay.setToolTip('Resets the overlay widget.\nThis might fix issues if overlay is not reacting.')
        self.bt_reset_overlay.clicked.connect(self.p.create_reset_overlay)

        # Debug
        self.bt_debug_window = QtWidgets.QPushButton(self)
        self.bt_debug_window.setGeometry(QtCore.QRect(830, 85, 125, 25))
        self.bt_debug_window.setText('Debug window')
        self.bt_debug_window.clicked.connect(self.debug_window_clicked)

        # Links
        self.fr_links = QtWidgets.QFrame(self)
        self.fr_links.setGeometry(QtCore.QRect(15, 15, 550, 235))
        self.fr_links.setAutoFillBackground(True)
        self.fr_links.setFrameShape(QtWidgets.QFrame.Shape.StyledPanel)
        self.fr_links.setFrameShadow(QtWidgets.QFrame.Shadow.Plain)

        # Maguro.one
        self.img_blog = QtWidgets.QLabel(self.fr_links)
        self.img_blog.setGeometry(QtCore.QRect(30, 20, 31, 41))
        self.img_blog.setPixmap(QtGui.QPixmap(innerPath("assets/maguro.jpg")))

        self.blog = QtWidgets.QLabel(self.fr_links)
        self.blog.setGeometry(QtCore.QRect(80, 20, 131, 41))
        self.blog.setText('<a href="www.maguro.one">Maguro.one</a>')

        # My discord
        self.img_discord = QtWidgets.QLabel(self.fr_links)
        self.img_discord.setGeometry(QtCore.QRect(30, 70, 41, 51))
        self.img_discord.setPixmap(QtGui.QPixmap(innerPath("assets/mdiscord.png")))

        self.discord = QtWidgets.QLabel(self.fr_links)
        self.discord.setGeometry(QtCore.QRect(80, 80, 131, 31))
        self.discord.setText('<a href="https://discord.gg/FtGdhqD">My discord</a>')

        # Twitter
        # self.img_twitter = QtWidgets.QLabel(self.fr_links)
        # self.img_twitter.setGeometry(QtCore.QRect(30, 120, 41, 51))
        # self.img_twitter.setPixmap(QtGui.QPixmap(innerPath("assets/twitter.png")))

        # self.twitter = QtWidgets.QLabel(self.fr_links)
        # self.twitter.setGeometry(QtCore.QRect(80, 130, 160, 31))
        # self.twitter.setText('<a href="https://twitter.com/FluffyMaguro">@FluffyMaguro</a>')

        # GitHub
        self.img_github = QtWidgets.QLabel(self.fr_links)
        self.img_github.setGeometry(QtCore.QRect(30, 120, 41, 41))
        self.img_github.setPixmap(QtGui.QPixmap(innerPath("assets/github.png")))

        self.github = QtWidgets.QLabel(self.fr_links)
        self.github.setGeometry(QtCore.QRect(80, 120, 200, 41))
        self.github.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeading | QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.github.setText('<a href="https://github.com/FluffyMaguro/SC2_Coop_overlay">Overlay on GitHub</a>')

        # Subreddit
        self.img_reddit = QtWidgets.QLabel(self.fr_links)
        self.img_reddit.setGeometry(QtCore.QRect(300, 20, 41, 41))
        self.img_reddit.setPixmap(QtGui.QPixmap(innerPath("assets/reddit.png")))

        self.reddit = QtWidgets.QLabel(self.fr_links)
        self.reddit.setGeometry(QtCore.QRect(350, 20, 161, 41))
        self.reddit.setText('<a href="https://www.reddit.com/r/starcraft2coop/">Co-op subreddit</a>')

        # Forums
        self.img_battlenet = QtWidgets.QLabel(self.fr_links)
        self.img_battlenet.setGeometry(QtCore.QRect(300, 70, 41, 51))
        self.img_battlenet.setPixmap(QtGui.QPixmap(innerPath("assets/sc2.png")))

        self.battlenet = QtWidgets.QLabel(self.fr_links)
        self.battlenet.setGeometry(QtCore.QRect(350, 80, 131, 31))
        self.battlenet.setText('<a href="https://us.forums.blizzard.com/en/sc2/c/co-op-missions-discussion">Co-op forums</a>')

        # Co-op discord
        self.img_coop_discord = QtWidgets.QLabel(self.fr_links)
        self.img_coop_discord.setGeometry(QtCore.QRect(300, 130, 31, 41))
        self.img_coop_discord.setPixmap(QtGui.QPixmap(innerPath("assets/discord.png")))

        self.coop_discord = QtWidgets.QLabel(self.fr_links)
        self.coop_discord.setGeometry(QtCore.QRect(350, 130, 141, 31))
        self.coop_discord.setText('<a href="https://discord.gg/VQnXMdm">Co-op discord</a>')

        # Donate
        self.fr_donate = QtWidgets.QFrame(self)
        self.fr_donate.setGeometry(QtCore.QRect(15, 270, 550, 100))
        self.fr_donate.setAutoFillBackground(True)
        self.fr_donate.setFrameShape(QtWidgets.QFrame.Shape.StyledPanel)
        self.fr_donate.setFrameShadow(QtWidgets.QFrame.Shadow.Plain)

        self.img_paypal = QtWidgets.QLabel(self.fr_donate)
        self.img_paypal.setGeometry(QtCore.QRect(210, 14, 200, 41))
        self.img_paypal.setPixmap(QtGui.QPixmap(innerPath("assets/paypal.png")))

        self.paypal = QtWidgets.QLabel(self.fr_donate)
        self.paypal.setGeometry(QtCore.QRect(170, 47, 250, 41))
        self.paypal.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeading | QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.paypal.setText('<a href="https://www.paypal.com/paypalme/FluffyMaguro">Donate if you feel generous</a>')

        # Styling
        for item in {self.blog, self.reddit, self.github, self.discord, self.battlenet, self.paypal, self.coop_discord}:
            item.setStyleSheet("font-size: 18px")
            item.setOpenExternalLinks(True)

    def debug_window_clicked(self):
        """ Creates, shows or hides debug window"""
        if hasattr(self.p, "DebugWindow"):
            if self.p.DebugWindow.isVisible():
                self.p.DebugWindow.hide()
            else:
                self.p.DebugWindow.show()
        else:
            self.p.DebugWindow = DebugWindow(self.p)