"""Headless PyQt6-WebEngine renderer for exporting post-game overlay screenshots."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from sc2_coop_overlay.core.paths import layout_path

DEFAULT_COLORS = ["#0080F8", "#00D532", "#FF0000", "#FFDC87"]
DEFAULT_CHARTS = {
    "army": True,
    "supply": True,
    "kills": True,
    "collection_rate": True,
    "minerals": False,
    "vespene": False,
    "resources": False,
}


def render_replay_to_png(
    replay_dict: dict[str, Any],
    output_path: str | Path,
    *,
    show_charts: bool = True,
    chart_flags: dict[str, bool] | None = None,
    colors: list[str] | None = None,
    language: str = "auto",
    width: int = 1480,
    height: int = 1160,
    wait_ms: int = 900,
) -> Path:
    """Render a parsed replay dictionary with `layouts/Layout.html` into a PNG image.

    Runs PyQt6-WebEngine off-screen (without disturbing the desktop) so AI agents
    and scripts can capture the exact post-game overlay and Chart.js v4 graphs.
    """
    from PyQt6 import QtCore, QtGui, QtWebEngineCore, QtWebEngineWidgets, QtWidgets

    from sc2_coop_overlay.core.i18n import resolve_language

    resolved_lang = resolve_language(language)

    layout_html = Path(layout_path("Layout.html"))
    if not layout_html.is_file():
        raise FileNotFoundError(f"Overlay layout not found: {layout_html}")

    # Ensure optional custom hooks exist so Layout.html loads cleanly without 404s
    for custom_name, placeholder in (
        ("custom.css", "/* insert custom css here */\n"),
        ("custom.js", "// insert custom javascript here\n"),
    ):
        custom_file = Path(layout_path(custom_name))
        if not custom_file.is_file():
            custom_file.write_text(placeholder, encoding="utf-8")

    out_path = Path(output_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication(sys.argv[:1])

    view = QtWebEngineWidgets.QWebEngineView()
    view.setAttribute(QtCore.Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    view.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground, True)
    view.resize(width, height)

    page = QtWebEngineCore.QWebEnginePage(view)
    page.setBackgroundColor(QtGui.QColor("#0f1218"))
    view.setPage(page)

    charts_cfg = dict(DEFAULT_CHARTS)
    if chart_flags:
        charts_cfg.update(chart_flags)
    if not show_charts:
        charts_cfg = {k: False for k in charts_cfg}

    init_payload = {
        "initEvent": True,
        "colors": colors or DEFAULT_COLORS,
        "duration": 9999,
        "charts": charts_cfg,
        "language": resolved_lang,
    }

    loop = QtCore.QEventLoop()
    result_holder: dict[str, Any] = {"ok": False, "error": None}

    def _capture() -> None:
        try:
            pixmap = view.grab()
            img = pixmap.toImage()
            crop_h = img.height()
            crop_w = int(img.height() * (1240 if show_charts else 700) / 1200)
            crop_w = min(img.width(), max(crop_w, 480))
            crop_x = max(0, img.width() - crop_w)
            cropped = img.copy(crop_x, 0, crop_w, crop_h)
            cropped = cropped.convertToFormat(QtGui.QImage.Format.Format_RGB888)
            saved = cropped.save(str(out_path), "PNG")
            result_holder["ok"] = bool(saved)
            if not saved:
                result_holder["error"] = f"Failed to write PNG to {out_path}"
        except Exception as exc:
            result_holder["error"] = repr(exc)
        finally:
            loop.quit()

    def _on_load_finished(ok: bool) -> None:
        if not ok:
            result_holder["error"] = f"Failed to load {layout_html}"
            loop.quit()
            return

        init_json = json.dumps(init_payload)
        replay_json = json.dumps(replay_dict)
        js = (
            "do_not_use_websocket = true;"
            "for (const id of ['stats', 'charts', 'bgdiv', 'killbar1', 'killbar2']) {"
            "  const el = document.getElementById(id);"
            "  if (el) el.style.transition = 'none';"
            "}"
            f"initColorsDuration({init_json});"
            f"postGameStats({replay_json}, true);"
            "showstats();"
            "const st = document.getElementById('stats');"
            "if (st) { st.style.top = '1.6vh'; }"
            "document.querySelectorAll('.commstats').forEach(el => { el.style.marginTop = '1.0vh'; });"
            "document.body.style.backgroundColor = '#0f1218';"
        )
        page.runJavaScript(js)
        QtCore.QTimer.singleShot(wait_ms, _capture)

    view.loadFinished.connect(_on_load_finished)
    view.show()
    view.load(QtCore.QUrl.fromLocalFile(str(layout_html)))

    # Safety timeout so CLI never hangs indefinitely
    QtCore.QTimer.singleShot(15000, loop.quit)
    loop.exec()

    view.close()
    view.deleteLater()

    if not result_holder["ok"]:
        raise RuntimeError(result_holder["error"] or "Overlay screenshot capture timed out")

    return out_path
