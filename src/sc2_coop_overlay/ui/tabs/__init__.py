"""PyQt6 tab widgets for the main window."""

from .game_tab import GameTab
from .link_tab import LinkTab
from .main_tab import MainTab
from .mutation_tab import MutationTab
from .player_tab import PlayerTab
from .resource_tab import ResourceTab
from .rng_tab import RngTab
from .stats_tab import StatsTab
from .twitch_tab import TwitchTab

__all__ = [
    "GameTab",
    "LinkTab",
    "MainTab",
    "MutationTab",
    "PlayerTab",
    "ResourceTab",
    "RngTab",
    "StatsTab",
    "TwitchTab",
]
