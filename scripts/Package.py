"""Modernized PyInstaller packaging script for SC2 Co-op Overlay (PyQt6 + WebView2).

Builds a standalone portable Windows directory via PyInstaller and archives it
into ``dist/SC2_Coop_Overlay-<version>-win64-portable.zip``.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def _read_version() -> str:
    pyproject = ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    return str(data["project"]["version"])


def build(version_label: str | None = None) -> Path:
    version = version_label or _read_version()
    dist_root = ROOT / "dist"
    build_root = ROOT / "build"
    app_dir = dist_root / "SC2_Coop_Overlay"

    if app_dir.exists():
        shutil.rmtree(app_dir)

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onedir",
        "--noconsole",
        "--name",
        "SC2_Coop_Overlay",
        "--icon",
        str(ROOT / "assets" / "OverlayIcon.ico"),
        "--paths",
        str(ROOT / "src"),
        "--add-data",
        f"{ROOT / 'src' / 'sc2_coop_overlay' / 'replay' / 'dictionaries'};sc2_coop_overlay/replay/dictionaries",
        "--collect-submodules",
        "s2protocol",
        "--collect-data",
        "s2protocol",
        "--exclude-module",
        "PyQt6.QtWebEngineCore",
        "--exclude-module",
        "PyQt6.QtWebEngineWidgets",
        "--exclude-module",
        "tkinter",
        "--exclude-module",
        "pytest",
        str(ROOT / "src" / "sc2_coop_overlay" / "__main__.py"),
    ]
    print("Running:", " ".join(cmd))
    res = subprocess.run(cmd, cwd=ROOT)
    if res.returncode != 0:
        raise SystemExit(res.returncode)

    # Place runtime assets (including WebView2Loader.dll) and layouts alongside the exe
    shutil.copytree(ROOT / "assets", app_dir / "assets", dirs_exist_ok=True)
    shutil.copytree(ROOT / "layouts", app_dir / "layouts", dirs_exist_ok=True)
    for personal_file in ("custom.css", "custom.js"):
        p = app_dir / "layouts" / personal_file
        if p.is_file():
            os.remove(p)

    zip_path = dist_root / f"SC2_Coop_Overlay-{version}-win64-portable.zip"
    if zip_path.exists():
        zip_path.unlink()

    print(f"Archiving portable bundle -> {zip_path}")
    with ZipFile(zip_path, "w", compression=ZIP_DEFLATED, compresslevel=6) as zf:
        for file_path in sorted(app_dir.rglob("*")):
            if file_path.is_file():
                arcname = Path("SC2_Coop_Overlay") / file_path.relative_to(app_dir)
                zf.write(file_path, arcname.as_posix())

    # Clean temporary spec/build artifacts
    spec_file = ROOT / "SC2_Coop_Overlay.spec"
    if spec_file.is_file():
        spec_file.unlink()
    if build_root.is_dir():
        shutil.rmtree(build_root)

    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"Portable archive ready: {zip_path} ({size_mb:.1f} MB)")
    return zip_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build portable Windows archive for SC2 Co-op Overlay.")
    parser.add_argument("--version", default=None, help="Override version label in the zip filename.")
    args = parser.parse_args()
    build(version_label=args.version)


if __name__ == "__main__":
    main()
