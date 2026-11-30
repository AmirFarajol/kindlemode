# PyInstaller spec for KindleMode (macOS .app, Windows and Linux folders). Build with scripts/build_desktop.py
import os
import re
import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent
VERSION = re.search(r'__version__ = "([^"]+)"', (ROOT / "desktop/src/kindlemode/__init__.py").read_text()).group(1)
MAC = sys.platform == "darwin"
WIN = sys.platform == "win32"

a = Analysis(
    [str(ROOT / "desktop/src/kindlemode/__main__.py")],
    pathex=[str(ROOT / "desktop/src")],
    datas=[(str(ROOT / "shared/screen-filters.json"), "shared")],
    # The backends are imported lazily per OS; list them so PyInstaller includes them.
    hiddenimports=["kindlemode.backends.macos", "kindlemode.backends.windows", "kindlemode.backends.x11"],
    # No network, web or QML code in KindleMode: leave those Qt modules out (smaller, less attack surface).
    excludes=["tkinter", "PySide6.QtNetwork", "PySide6.QtWebEngineCore", "PySide6.QtQml", "PySide6.QtQuick"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="KindleMode",
    console=False,
    icon=str(ROOT / ("assets/icon/KindleMode.ico" if WIN else "assets/icon/kindlemode-1024.png")) if not MAC else None,
    target_arch=os.environ.get("KINDLEMODE_ARCH", "universal2") if MAC else None,
    codesign_identity=(os.environ.get("KINDLEMODE_SIGN_IDENTITY") or None) if MAC else None,
)
coll = COLLECT(exe, a.binaries, a.datas, name="KindleMode")

if MAC:
    app = BUNDLE(
        coll,
        name="KindleMode.app",
        icon=str(ROOT / "assets/icon/KindleMode.icns"),
        bundle_identifier="io.github.amirfarajol.kindlemode",
        version=VERSION,
        info_plist={
            "CFBundleName": "KindleMode",
            "CFBundleDisplayName": "KindleMode",
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "LSMinimumSystemVersion": "14.0",
            "LSApplicationCategoryType": "public.app-category.utilities",
            "LSUIElement": True,  # menu-bar app: no Dock icon
            "NSHighResolutionCapable": True,
            "NSHumanReadableCopyright": "Copyright © 2026 KindleMode contributors. MIT licence.",
        },
    )
