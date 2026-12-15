"""Modern global hotkey manager powered by `pynput`."""

from __future__ import annotations

import threading
import uuid
from collections.abc import Callable, Sequence
from typing import Any

from pynput import keyboard as pynput_keyboard

from sc2_coop_overlay.core.logging import Logger

logger = Logger("HOTK", Logger.levels.INFO)

_MODIFIER_MAP: dict[str, str] = {
    "ctrl": "<ctrl>",
    "control": "<ctrl>",
    "alt": "<alt>",
    "shift": "<shift>",
    "win": "<cmd>",
    "windows": "<cmd>",
    "cmd": "<cmd>",
    "super": "<cmd>",
}

_SPECIAL_KEY_MAP: dict[str, str] = {
    "esc": "<esc>",
    "escape": "<esc>",
    "enter": "<enter>",
    "return": "<enter>",
    "space": "<space>",
    "tab": "<tab>",
    "backspace": "<backspace>",
    "delete": "<delete>",
    "del": "<delete>",
    "insert": "<insert>",
    "ins": "<insert>",
    "home": "<home>",
    "end": "<end>",
    "page up": "<page_up>",
    "pageup": "<page_up>",
    "page down": "<page_down>",
    "pagedown": "<page_down>",
    "up": "<up>",
    "down": "<down>",
    "left": "<left>",
    "right": "<right>",
    "pause": "<pause>",
    "print screen": "<print_screen>",
    # Windows Virtual-Key codes for Numpad keys
    "num 0": "<96>",
    "num0": "<96>",
    "num 1": "<97>",
    "num1": "<97>",
    "num 2": "<98>",
    "num2": "<98>",
    "num 3": "<99>",
    "num3": "<99>",
    "num 4": "<100>",
    "num4": "<100>",
    "num 5": "<101>",
    "num5": "<101>",
    "num 6": "<102>",
    "num6": "<102>",
    "num 7": "<103>",
    "num7": "<103>",
    "num 8": "<104>",
    "num8": "<104>",
    "num 9": "<105>",
    "num9": "<105>",
    "num *": "<106>",
    "num +": "<107>",
    "num -": "<109>",
    "num /": "<111>",
}


def normalize_hotkey(combo: str) -> str:
    """Convert legacy hotkey strings (e.g. `Ctrl+Shift+*`, `NUM 0`) to `pynput` format."""
    if not combo or not combo.strip():
        raise ValueError("Hotkey string cannot be empty")

    raw_parts = [part.strip() for part in combo.split("+") if part.strip()]
    if not raw_parts:
        raise ValueError(f"Invalid hotkey string: {combo!r}")

    converted: list[str] = []
    for part in raw_parts:
        low = part.lower()
        if low in _MODIFIER_MAP:
            converted.append(_MODIFIER_MAP[low])
        elif low in _SPECIAL_KEY_MAP:
            converted.append(_SPECIAL_KEY_MAP[low])
        elif low.startswith("f") and low[1:].isdigit():
            converted.append(f"<{low}>")
        elif len(part) == 1:
            converted.append(part.lower())
        else:
            converted.append(f"<{low}>")

    return "+".join(converted)


class HotkeyManager:
    """Thread-safe global hotkey registry backed by `pynput.keyboard.GlobalHotKeys`."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._bindings: dict[str, tuple[str, Callable[[], Any]]] = {}
        self._listener: pynput_keyboard.GlobalHotKeys | None = None

    def _rebuild_listener(self) -> None:
        if self._listener is not None:
            try:
                self._listener.stop()
            except Exception:
                pass
            self._listener = None

        if not self._bindings:
            return

        hotkey_map: dict[str, Callable[[], Any]] = {}
        for combo, cb in self._bindings.values():
            hotkey_map[combo] = cb

        try:
            self._listener = pynput_keyboard.GlobalHotKeys(hotkey_map)
            self._listener.daemon = True
            self._listener.start()
        except Exception as exc:
            logger.error(f"Failed to start pynput hotkey listener: {exc}")
            self._listener = None

    def add_hotkey(
        self,
        combo: str,
        callback: Callable[..., Any],
        args: Sequence[Any] = (),
    ) -> str:
        """Register a global hotkey and return an opaque handle for removal."""
        normalized = normalize_hotkey(combo)
        handle = uuid.uuid4().hex

        def _wrapped() -> None:
            try:
                callback(*args)
            except Exception as exc:
                logger.error(f"Error executing hotkey {combo!r}: {exc}")

        with self._lock:
            self._bindings[handle] = (normalized, _wrapped)
            self._rebuild_listener()
        return handle

    def remove_hotkey(self, handle: str | None) -> None:
        """Unregister a previously registered hotkey handle."""
        if not handle:
            return
        with self._lock:
            if handle in self._bindings:
                del self._bindings[handle]
                self._rebuild_listener()

    def unhook_all(self) -> None:
        """Remove all registered hotkeys and stop the listener."""
        with self._lock:
            self._bindings.clear()
            self._rebuild_listener()

    def reset(self) -> None:
        """Restart the underlying listener while preserving existing bindings."""
        with self._lock:
            self._rebuild_listener()


hotkey_manager = HotkeyManager()
