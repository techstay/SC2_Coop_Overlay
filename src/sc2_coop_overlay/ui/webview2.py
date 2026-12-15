"""Native Windows WebView2 widget for PyQt6 using pure ctypes COM bindings.

Eliminates the heavy PyQt6-WebEngine (bundled Chromium) dependency on Windows by
hosting the system Microsoft Edge WebView2 Runtime via ``WebView2Loader.dll``.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes
import os
import tempfile
import traceback
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PyQt6 import QtCore, QtGui, QtWidgets

from sc2_coop_overlay.core.logging import Logger
from sc2_coop_overlay.core.paths import asset_path

logger = Logger("WV2", Logger.levels.INFO)

# COM constants
S_OK = 0
E_NOINTERFACE = -2147467262  # 0x80004002
COREWEBVIEW2_CAPTURE_PREVIEW_IMAGE_FORMAT_PNG = 0
STREAM_SEEK_SET = 0
STREAM_SEEK_END = 2

# Interface IIDs verified against Microsoft.Web.WebView2 1.0.2903.40 WebView2.h
IID_IUNKNOWN = uuid.UUID("00000000-0000-0000-c000-000000000046")
IID_ICOREWEBVIEW2_CONTROLLER2 = uuid.UUID("c979903e-d4ca-4228-92eb-47ee3fa96eab")

_CONSOLE_SHIM_JS = """
(function () {
    if (window.__sc2OverlayConsoleHooked || !window.chrome || !window.chrome.webview) return;
    window.__sc2OverlayConsoleHooked = true;
    for (const level of ['log', 'warn', 'error']) {
        const orig = console[level];
        console[level] = function (...args) {
            try {
                const msg = args.map(a => {
                    if (typeof a === 'string') return a;
                    try { return JSON.stringify(a); } catch (_) { return String(a); }
                }).join(' ');
                window.chrome.webview.postMessage('[console.' + level + '] ' + msg);
            } catch (_) {}
            if (orig) return orig.apply(console, args);
        };
    }
})();
"""


class GUID(ctypes.Structure):
    """Windows COM GUID structure."""

    _fields_ = [
        ("Data1", ctypes.c_uint32),
        ("Data2", ctypes.c_uint16),
        ("Data3", ctypes.c_uint16),
        ("Data4", ctypes.c_ubyte * 8),
    ]

    @classmethod
    def from_uuid(cls, value: uuid.UUID) -> GUID:
        data = value.bytes_le
        return cls.from_buffer_copy(data)


class _ComObjectStruct(ctypes.Structure):
    """Minimal COM object layout whose first field is a vtable pointer."""

    _fields_ = [("lpVtbl", ctypes.c_void_p)]


def _vtable_func(com_ptr: int, index: int, restype: Any, *argtypes: Any) -> Any:
    """Resolve a COM vtable slot on ``com_ptr`` as a callable WINFUNCTYPE."""
    vtbl_ptr = ctypes.cast(com_ptr, ctypes.POINTER(ctypes.c_void_p)).contents.value
    slot_ptr = ctypes.cast(vtbl_ptr, ctypes.POINTER(ctypes.c_void_p))[index]
    proto = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)
    return proto(slot_ptr)


def _com_release(com_ptr: int | None) -> None:
    """Safely call ``IUnknown::Release`` on a raw COM pointer."""
    if com_ptr:
        _vtable_func(com_ptr, 2, ctypes.c_ulong)(com_ptr)


def _com_query_interface(com_ptr: int, iid: uuid.UUID) -> int | None:
    """Call ``IUnknown::QueryInterface`` and return the new pointer or ``None``."""
    guid = GUID.from_uuid(iid)
    out = ctypes.c_void_p()
    hr = _vtable_func(
        com_ptr,
        0,
        ctypes.c_long,
        ctypes.POINTER(GUID),
        ctypes.POINTER(ctypes.c_void_p),
    )(com_ptr, ctypes.byref(guid), ctypes.byref(out))
    if hr == S_OK and out.value:
        return int(out.value)
    return None


def _pack_webview2_color(color: QtGui.QColor) -> int:
    """Pack a QColor into ``COREWEBVIEW2_COLOR`` (struct {BYTE A, R, G, B})."""
    return (
        (color.alpha() & 0xFF)
        | ((color.red() & 0xFF) << 8)
        | ((color.green() & 0xFF) << 16)
        | ((color.blue() & 0xFF) << 24)
    )


def _read_istream_bytes(stream_ptr: int) -> bytes:
    """Read all bytes from a Win32 COM ``IStream`` pointer."""
    seek_fn = _vtable_func(
        stream_ptr,
        5,
        ctypes.c_long,
        ctypes.c_int64,
        ctypes.c_uint32,
        ctypes.POINTER(ctypes.c_uint64),
    )
    end_pos = ctypes.c_uint64(0)
    hr = seek_fn(stream_ptr, 0, STREAM_SEEK_END, ctypes.byref(end_pos))
    if hr != S_OK:
        raise OSError(f"IStream::Seek(END) failed with HRESULT 0x{hr & 0xFFFFFFFF:08X}")

    size = int(end_pos.value)
    if size <= 0:
        return b""

    hr = seek_fn(stream_ptr, 0, STREAM_SEEK_SET, ctypes.byref(end_pos))
    if hr != S_OK:
        raise OSError(f"IStream::Seek(SET) failed with HRESULT 0x{hr & 0xFFFFFFFF:08X}")

    buf = (ctypes.c_ubyte * size)()
    read_bytes = ctypes.c_uint32(0)
    read_fn = _vtable_func(
        stream_ptr,
        3,
        ctypes.c_long,
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.POINTER(ctypes.c_uint32),
    )
    hr = read_fn(stream_ptr, ctypes.byref(buf), size, ctypes.byref(read_bytes))
    if hr != S_OK:
        raise OSError(f"IStream::Read failed with HRESULT 0x{hr & 0xFFFFFFFF:08X}")

    return bytes(buf[: read_bytes.value])


class _ComCallback:
    """Builds a minimal 4-method COM callback object (IUnknown + Invoke)."""

    _live_registry: set[_ComCallback] = set()

    def __init__(self, invoke_argtypes: tuple[Any, ...], handler: Callable[..., int]) -> None:
        self._refcount = 1
        self._handler = handler

        qi_proto = ctypes.WINFUNCTYPE(
            ctypes.c_long,
            ctypes.c_void_p,
            ctypes.POINTER(GUID),
            ctypes.POINTER(ctypes.c_void_p),
        )
        addref_proto = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
        release_proto = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
        invoke_proto = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *invoke_argtypes)

        self._qi_fn = qi_proto(self._query_interface)
        self._addref_fn = addref_proto(self._add_ref)
        self._release_fn = release_proto(self._release)
        self._invoke_fn = invoke_proto(self._invoke)

        class _Vtbl(ctypes.Structure):
            _fields_ = [
                ("QueryInterface", qi_proto),
                ("AddRef", addref_proto),
                ("Release", release_proto),
                ("Invoke", invoke_proto),
            ]

        self._vtbl = _Vtbl(self._qi_fn, self._addref_fn, self._release_fn, self._invoke_fn)
        self._obj = _ComObjectStruct(ctypes.addressof(self._vtbl))
        self.ptr = ctypes.addressof(self._obj)

        # Keep alive in Python while external COM code may still reference it.
        _ComCallback._live_registry.add(self)

    def _query_interface(self, this_ptr: int, riid_ptr: Any, ppv_ptr: Any) -> int:
        # WebView2 only queries handler interfaces it already expects by contract.
        if ppv_ptr:
            ppv_ptr[0] = this_ptr
            self._refcount += 1
            return S_OK
        return E_NOINTERFACE

    def _add_ref(self, _this_ptr: int) -> int:
        self._refcount += 1
        return self._refcount

    def _release(self, _this_ptr: int) -> int:
        self._refcount -= 1
        if self._refcount <= 0:
            _ComCallback._live_registry.discard(self)
            return 0
        return self._refcount

    def _invoke(self, _this_ptr: int, *args: Any) -> int:
        try:
            res = self._handler(*args)
            return S_OK if res is None else int(res)
        except Exception:
            logger.error(f"Unhandled exception inside WebView2 COM callback:\n{traceback.format_exc()}")
            return S_OK

    def release_owner_ref(self) -> None:
        """Drop Python's initial reference once the callback is no longer needed."""
        self._release(self.ptr)


_loader_dll: ctypes.WinDLL | None = None


def _get_webview2_loader() -> ctypes.WinDLL:
    """Load ``WebView2Loader.dll`` from ``assets/`` (or system PATH fallback)."""
    global _loader_dll
    if _loader_dll is not None:
        return _loader_dll

    candidates = [
        Path(asset_path("WebView2Loader.dll")),
        Path(__file__).resolve().parents[3] / "assets" / "WebView2Loader.dll",
    ]
    dll_path: str | None = None
    for candidate in candidates:
        if candidate.is_file():
            dll_path = str(candidate)
            break

    dll = ctypes.WinDLL(dll_path or "WebView2Loader.dll")
    dll.CreateCoreWebView2EnvironmentWithOptions.argtypes = [
        ctypes.c_wchar_p,
        ctypes.c_wchar_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
    ]
    dll.CreateCoreWebView2EnvironmentWithOptions.restype = ctypes.c_long
    _loader_dll = dll
    return dll


def _default_user_data_dir() -> str:
    """Return a writable per-user WebView2 user-data directory."""
    base = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
    folder = Path(base) / "SC2_Coop_Overlay" / "WebView2"
    folder.mkdir(parents=True, exist_ok=True)
    return str(folder)


class WebView2Widget(QtWidgets.QWidget):
    """Lightweight PyQt6 widget hosting Microsoft Edge WebView2 via Win32 HWND.

    Provides a drop-in subset of the ``QWebEngineView`` / ``QWebEnginePage`` API
    used by SC2 Co-op Overlay: ``load()``, ``runJavaScript()``, ``page()``,
    ``setBackgroundColor()``, ``loadFinished``, and ``capture_png()``.
    """

    loadFinished = QtCore.pyqtSignal(bool)
    consoleMessage = QtCore.pyqtSignal(str)
    ready = QtCore.pyqtSignal()

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)
        self._env_ptr: int | None = None
        self._controller_ptr: int | None = None
        self._controller2_ptr: int | None = None
        self._webview_ptr: int | None = None

        self._init_started = False
        self._is_ready = False
        self._closed = False

        self._pending_url: str | None = None
        self._pending_scripts: list[str] = []
        self._bg_color: QtGui.QColor = QtGui.QColor(0, 0, 0, 0)
        self._callbacks: list[_ComCallback] = []

        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_NativeWindow, True)

    def page(self) -> WebView2Widget:
        """Return ``self`` for API compatibility with ``QWebEngineView.page()``."""
        return self

    def setBackgroundColor(self, color: QtGui.QColor | QtCore.Qt.GlobalColor) -> None:
        """Set the WebView2 default background color (supports full transparency)."""
        self._bg_color = QtGui.QColor(color)
        self._apply_background_color()

    def load(self, url: QtCore.QUrl | str) -> None:
        """Navigate to a ``QUrl`` or URL string (queued if WebView2 is still initializing)."""
        target = url.toString() if isinstance(url, QtCore.QUrl) else str(url)
        self._pending_url = target
        if self._is_ready and self._webview_ptr:
            self._navigate_now(target)
        else:
            self._ensure_initialized()

    def runJavaScript(self, script: str) -> None:
        """Execute JavaScript in the WebView2 page (queued until ready)."""
        if self._is_ready and self._webview_ptr:
            self._execute_script_now(script)
        else:
            self._pending_scripts.append(script)
            self._ensure_initialized()

    def capture_png(self, callback: Callable[[bytes | None, str | None], None]) -> None:
        """Asynchronously capture the rendered WebView2 viewport as PNG bytes."""
        if not self._is_ready or not self._webview_ptr:
            callback(None, "WebView2 is not initialized yet")
            return

        shlwapi = ctypes.WinDLL("shlwapi")
        shlwapi.SHCreateMemStream.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        shlwapi.SHCreateMemStream.restype = ctypes.c_void_p

        stream_ptr = int(shlwapi.SHCreateMemStream(None, 0))
        if not stream_ptr:
            callback(None, "SHCreateMemStream returned NULL")
            return

        def _on_captured(error_code: int) -> int:
            try:
                if error_code != S_OK:
                    callback(None, f"CapturePreview failed with HRESULT 0x{error_code & 0xFFFFFFFF:08X}")
                else:
                    png_bytes = _read_istream_bytes(stream_ptr)
                    callback(png_bytes, None)
            except Exception as exc:
                callback(None, repr(exc))
            finally:
                _com_release(stream_ptr)
            return S_OK

        cb = _ComCallback((ctypes.c_long,), _on_captured)
        hr = _vtable_func(
            self._webview_ptr,
            30,
            ctypes.c_long,
            ctypes.c_int,
            ctypes.c_void_p,
            ctypes.c_void_p,
        )(
            self._webview_ptr,
            COREWEBVIEW2_CAPTURE_PREVIEW_IMAGE_FORMAT_PNG,
            stream_ptr,
            cb.ptr,
        )
        cb.release_owner_ref()
        if hr != S_OK:
            _com_release(stream_ptr)
            callback(None, f"ICoreWebView2::CapturePreview call failed with HRESULT 0x{hr & 0xFFFFFFFF:08X}")

    def capture_png_sync(self, timeout_ms: int = 5000) -> bytes:
        """Synchronously capture the rendered WebView2 viewport as PNG bytes."""
        loop = QtCore.QEventLoop()
        result: dict[str, Any] = {"data": None, "error": None}

        def _done(data: bytes | None, err: str | None) -> None:
            result["data"] = data
            result["error"] = err
            loop.quit()

        self.capture_png(_done)
        QtCore.QTimer.singleShot(timeout_ms, loop.quit)
        loop.exec()

        if result["error"]:
            raise RuntimeError(result["error"])
        if not result["data"]:
            raise RuntimeError("WebView2 CapturePreview timed out")
        return bytes(result["data"])

    def showEvent(self, event: QtGui.QShowEvent) -> None:
        super().showEvent(event)
        self._ensure_initialized()
        self._sync_visibility(True)
        self._sync_bounds()

    def hideEvent(self, event: QtGui.QHideEvent) -> None:
        super().hideEvent(event)
        self._sync_visibility(False)

    def resizeEvent(self, event: QtGui.QResizeEvent) -> None:
        super().resizeEvent(event)
        self._sync_bounds()

    def moveEvent(self, event: QtGui.QMoveEvent) -> None:
        super().moveEvent(event)
        if self._controller_ptr:
            _vtable_func(self._controller_ptr, 23, ctypes.c_long)(self._controller_ptr)

    def closeEvent(self, event: QtGui.QCloseEvent) -> None:
        self._teardown()
        super().closeEvent(event)

    def _ensure_initialized(self) -> None:
        if self._init_started or self._closed:
            return
        if os.name != "nt":
            return
        app = QtWidgets.QApplication.instance()
        if app is not None and app.platformName() == "offscreen":
            return

        self._init_started = True
        hwnd = int(self.winId())
        if not hwnd:
            logger.error("WebView2Widget failed to obtain a native Win32 HWND")
            return

        try:
            loader = _get_webview2_loader()
        except Exception:
            logger.error(f"Failed to load WebView2Loader.dll:\n{traceback.format_exc()}")
            return

        user_data_dir = _default_user_data_dir()

        def _on_env_created(hr: int, env_ptr: int) -> int:
            if self._closed or hr != S_OK or not env_ptr:
                logger.error(f"CreateCoreWebView2EnvironmentWithOptions failed: HRESULT 0x{hr & 0xFFFFFFFF:08X}")
                return S_OK

            # AddRef so we own a reference beyond the callback
            _vtable_func(env_ptr, 1, ctypes.c_ulong)(env_ptr)
            self._env_ptr = int(env_ptr)
            self._create_controller(int(self.winId()))
            return S_OK

        env_cb = _ComCallback((ctypes.c_long, ctypes.c_void_p), _on_env_created)
        hr = loader.CreateCoreWebView2EnvironmentWithOptions(
            None,
            user_data_dir,
            None,
            env_cb.ptr,
        )
        env_cb.release_owner_ref()
        if hr != S_OK:
            logger.error(f"CreateCoreWebView2EnvironmentWithOptions returned HRESULT 0x{hr & 0xFFFFFFFF:08X}")

    def _create_controller(self, hwnd: int) -> None:
        if not self._env_ptr or self._closed:
            return

        def _on_controller_created(hr: int, controller_ptr: int) -> int:
            if self._closed or hr != S_OK or not controller_ptr:
                logger.error(f"CreateCoreWebView2Controller failed: HRESULT 0x{hr & 0xFFFFFFFF:08X}")
                return S_OK

            _vtable_func(controller_ptr, 1, ctypes.c_ulong)(controller_ptr)
            self._controller_ptr = int(controller_ptr)
            self._controller2_ptr = _com_query_interface(self._controller_ptr, IID_ICOREWEBVIEW2_CONTROLLER2)

            wv_out = ctypes.c_void_p()
            wv_hr = _vtable_func(
                self._controller_ptr,
                25,
                ctypes.c_long,
                ctypes.POINTER(ctypes.c_void_p),
            )(self._controller_ptr, ctypes.byref(wv_out))
            if wv_hr != S_OK or not wv_out.value:
                logger.error(f"get_CoreWebView2 failed: HRESULT 0x{wv_hr & 0xFFFFFFFF:08X}")
                return S_OK

            self._webview_ptr = int(wv_out.value)
            self._configure_webview()
            self._apply_background_color()
            self._sync_bounds()
            self._sync_visibility(self.isVisible())

            self._is_ready = True
            self.ready.emit()

            if self._pending_url:
                self._navigate_now(self._pending_url)
            if self._pending_scripts:
                scripts = list(self._pending_scripts)
                self._pending_scripts.clear()
                for js in scripts:
                    self._execute_script_now(js)
            return S_OK

        ctrl_cb = _ComCallback((ctypes.c_long, ctypes.c_void_p), _on_controller_created)
        hr = _vtable_func(
            self._env_ptr,
            3,
            ctypes.c_long,
            wintypes.HWND,
            ctypes.c_void_p,
        )(self._env_ptr, hwnd, ctrl_cb.ptr)
        ctrl_cb.release_owner_ref()
        if hr != S_OK:
            logger.error(f"CreateCoreWebView2Controller call failed: HRESULT 0x{hr & 0xFFFFFFFF:08X}")

    def _configure_webview(self) -> None:
        if not self._webview_ptr:
            return

        # Disable context menu, status bar, and zoom control on the overlay surface
        settings_out = ctypes.c_void_p()
        hr = _vtable_func(
            self._webview_ptr,
            3,
            ctypes.c_long,
            ctypes.POINTER(ctypes.c_void_p),
        )(self._webview_ptr, ctypes.byref(settings_out))
        if hr == S_OK and settings_out.value:
            settings_ptr = int(settings_out.value)
            for slot in (10, 14, 18):  # IsStatusBarEnabled, AreDefaultContextMenusEnabled, IsZoomControlEnabled
                _vtable_func(settings_ptr, slot, ctypes.c_long, wintypes.BOOL)(settings_ptr, 0)
            _com_release(settings_ptr)

        # Register NavigationCompleted handler -> emit Qt loadFinished(bool)
        def _on_nav_completed(_sender: int, args_ptr: int) -> int:
            ok = True
            if args_ptr:
                is_success = wintypes.BOOL(1)
                _vtable_func(
                    args_ptr,
                    3,
                    ctypes.c_long,
                    ctypes.POINTER(wintypes.BOOL),
                )(args_ptr, ctypes.byref(is_success))
                ok = bool(is_success.value)
            self.loadFinished.emit(ok)
            return S_OK

        nav_cb = _ComCallback((ctypes.c_void_p, ctypes.c_void_p), _on_nav_completed)
        self._callbacks.append(nav_cb)
        nav_token = ctypes.c_int64(0)
        _vtable_func(
            self._webview_ptr,
            15,
            ctypes.c_long,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_int64),
        )(self._webview_ptr, nav_cb.ptr, ctypes.byref(nav_token))

        # Forward console messages via WebMessageReceived
        def _on_web_message(_sender: int, args_ptr: int) -> int:
            if not args_ptr:
                return S_OK
            msg_ptr = ctypes.c_wchar_p()
            msg_hr = _vtable_func(
                args_ptr,
                5,
                ctypes.c_long,
                ctypes.POINTER(ctypes.c_wchar_p),
            )(args_ptr, ctypes.byref(msg_ptr))
            if msg_hr == S_OK and msg_ptr.value:
                text = msg_ptr.value
                ctypes.windll.ole32.CoTaskMemFree(msg_ptr)
                self.consoleMessage.emit(text)
            return S_OK

        msg_cb = _ComCallback((ctypes.c_void_p, ctypes.c_void_p), _on_web_message)
        self._callbacks.append(msg_cb)
        msg_token = ctypes.c_int64(0)
        _vtable_func(
            self._webview_ptr,
            34,
            ctypes.c_long,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_int64),
        )(self._webview_ptr, msg_cb.ptr, ctypes.byref(msg_token))

        # Inject console forwarding shim on every document load
        _vtable_func(
            self._webview_ptr,
            27,
            ctypes.c_long,
            ctypes.c_wchar_p,
            ctypes.c_void_p,
        )(self._webview_ptr, _CONSOLE_SHIM_JS, None)

    def _apply_background_color(self) -> None:
        if not self._controller2_ptr:
            return
        packed = _pack_webview2_color(self._bg_color)
        _vtable_func(
            self._controller2_ptr,
            27,
            ctypes.c_long,
            ctypes.c_uint32,
        )(self._controller2_ptr, packed)

    def _sync_bounds(self) -> None:
        if not self._controller_ptr:
            return
        hwnd = int(self.winId())
        if not hwnd:
            return
        rect = wintypes.RECT()
        ctypes.windll.user32.GetClientRect(hwnd, ctypes.byref(rect))
        _vtable_func(
            self._controller_ptr,
            6,
            ctypes.c_long,
            wintypes.RECT,
        )(self._controller_ptr, rect)

    def _sync_visibility(self, visible: bool) -> None:
        if not self._controller_ptr:
            return
        _vtable_func(
            self._controller_ptr,
            4,
            ctypes.c_long,
            wintypes.BOOL,
        )(self._controller_ptr, 1 if visible else 0)

    def _navigate_now(self, url: str) -> None:
        if not self._webview_ptr:
            return
        _vtable_func(
            self._webview_ptr,
            5,
            ctypes.c_long,
            ctypes.c_wchar_p,
        )(self._webview_ptr, url)

    def _execute_script_now(self, script: str) -> None:
        if not self._webview_ptr:
            return
        _vtable_func(
            self._webview_ptr,
            29,
            ctypes.c_long,
            ctypes.c_wchar_p,
            ctypes.c_void_p,
        )(self._webview_ptr, script, None)

    def _teardown(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._is_ready = False
        if self._controller_ptr:
            try:
                _vtable_func(self._controller_ptr, 24, ctypes.c_long)(self._controller_ptr)
            except Exception:
                pass
        _com_release(self._webview_ptr)
        _com_release(self._controller2_ptr)
        _com_release(self._controller_ptr)
        _com_release(self._env_ptr)
        self._webview_ptr = None
        self._controller2_ptr = None
        self._controller_ptr = None
        self._env_ptr = None
        for cb in self._callbacks:
            cb.release_owner_ref()
        self._callbacks.clear()
