"""Modern logging wrapper powered by `loguru` with backward-compatible `Logger` API."""

from __future__ import annotations

import functools
import sys
import threading
import traceback
from enum import Enum

from loguru import logger as _loguru_logger

_sink_lock = threading.Lock()
_file_sink_id: int | None = None
_active_file_path: str | None = None

# Configure default clean stderr sink once (skip under --noconsole GUI builds where sys.stderr is None)
_loguru_logger.remove()
if sys.stderr is not None:
    _loguru_logger.add(
        sys.stderr,
        level="DEBUG",
        format="<green>{time:DD/MM HH:mm:ss}</green> - <cyan>{extra[tag]: <4}</cyan> (<level>{level.name}</level>): {message}",
        colorize=True,
    )


class LogLevel(Enum):
    DEBUG = 1
    INFO = 2
    WARNING = 3
    ERROR = 4


def _sync_file_sink(enabled: bool, file_path: str) -> None:
    """Attach or detach the rotating loguru file sink based on Logger.LOGGING."""
    global _file_sink_id, _active_file_path
    with _sink_lock:
        if enabled:
            if _file_sink_id is not None and _active_file_path == file_path:
                return
            if _file_sink_id is not None:
                _loguru_logger.remove(_file_sink_id)
            _file_sink_id = _loguru_logger.add(
                file_path,
                level="DEBUG",
                rotation="5 MB",
                retention=5,
                encoding="utf-8",
                format="{time:DD/MM HH:mm:ss} - {extra[tag]: <4} ({level.name}): {message}",
                enqueue=True,
            )
            _active_file_path = file_path
        elif _file_sink_id is not None:
            _loguru_logger.remove(_file_sink_id)
            _file_sink_id = None
            _active_file_path = None


class Logger:
    """Component-tagged logger backed by `loguru`."""

    LOGGING: bool = False
    file_path: str = "Logs.txt"
    levels = LogLevel

    def __init__(self, name: str, level: LogLevel):
        if not isinstance(level, LogLevel):
            raise TypeError(f"Logging level must be LogLevel, got {type(level)}")
        self.name: str = name
        self.level: LogLevel = level
        self._bound = _loguru_logger.bind(tag=name)

    def _emit(self, level_name: str, message: object) -> None:
        _sync_file_sink(Logger.LOGGING, Logger.file_path)
        self._bound.log(level_name, str(message))

    def debug(self, message: object) -> None:
        if self.level.value > LogLevel.DEBUG.value:
            return
        self._emit("DEBUG", message)

    def info(self, message: object) -> None:
        if self.level.value > LogLevel.INFO.value:
            return
        self._emit("INFO", message)

    def warning(self, message: object) -> None:
        if self.level.value > LogLevel.WARNING.value:
            return
        self._emit("WARNING", message)

    def error(self, message: object) -> None:
        self._emit("ERROR", message)


def catch_exceptions(logger: Logger):
    """Decorator that logs unhandled exceptions using the provided logger."""

    def inner_function(job_func):
        @functools.wraps(job_func)
        def wrapper(*args, **kwargs):
            try:
                return job_func(*args, **kwargs)
            except Exception:
                logger.error(traceback.format_exc())

        return wrapper

    return inner_function
