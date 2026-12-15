"""Modernized Nuitka build script for SC2 Co-op Overlay (PyQt6 + src layout)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build() -> int:
    start = time.time()
    cmd = [
        sys.executable,
        "-m",
        "nuitka",
        "--standalone",
        "--windows-console-mode=disable",
        "--enable-plugin=pyqt6",
        "--include-qt-plugins=sensible,styles,platforms",
        "--nofollow-import-to=tkinter",
        "--nofollow-import-to=pytest",
        f"--windows-icon-from-ico={ROOT / 'assets' / 'OverlayIcon.ico'}",
        f"--include-data-dir={ROOT / 'assets'}=assets",
        f"--include-data-dir={ROOT / 'layouts'}=layouts",
        f"--include-data-dir={ROOT / 'src' / 'sc2_coop_overlay' / 'replay' / 'dictionaries'}=sc2_coop_overlay/replay/dictionaries",
        "--output-filename=SC2_Coop_Overlay.exe",
        str(ROOT / "src" / "sc2_coop_overlay" / "__main__.py"),
    ]
    print("Running:", " ".join(cmd))
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        return result.returncode

    dist_dir = ROOT / "__main__.dist"
    target_dir = ROOT / "dist" / "SC2_Coop_Overlay"
    if dist_dir.is_dir():
        if target_dir.exists():
            shutil.rmtree(target_dir)
        target_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(dist_dir), str(target_dir))
        for temp_file in ("custom.css", "custom.js"):
            p = target_dir / "layouts" / temp_file
            if p.is_file():
                os.remove(p)

    print(f"Build finished in {time.time() - start:.1f}s -> {target_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
