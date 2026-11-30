# PyInstaller spec for PaperTint (macOS .app, Windows and Linux folders). Build with scripts/build_desktop.py
import os
import re
import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent
VERSION = re.search(r'__version__ = "([^"]+)"', (ROOT / "desktop/src/papertint/__init__.py").read_text()).group(1)
MAC = sys.platform == "darwin"
WIN = sys.platform == "win32"

a = Analysis(
    [str(ROOT / "desktop/src/papertint/__main__.py")],
    pathex=[str(ROOT / "desktop/src")],
    datas=[(str(ROOT / "shared/screen-filters.json"), "shared")],
    # The backends are imported lazily per OS; list them so PyInstaller includes them.
    hiddenimports=["papertint.backends.macos", "papertint.backends.windows", "papertint.backends.x11"],
    # No network, web or QML code in PaperTint: leave those Qt modules out (smaller, less attack surface).
    excludes=["tkinter", "PySide6.QtNetwork", "PySide6.QtWebEngineCore", "PySide6.QtQml", "PySide6.QtQuick"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PaperTint",
    console=False,
    icon=str(ROOT / ("assets/icon/PaperTint.ico" if WIN else "assets/icon/papertint-1024.png")) if not MAC else None,
    target_arch=os.environ.get("PAPERTINT_ARCH", "universal2") if MAC else None,
    codesign_identity=(os.environ.get("PAPERTINT_SIGN_IDENTITY") or None) if MAC else None,
)
coll = COLLECT(exe, a.binaries, a.datas, name="PaperTint")

if MAC:
    app = BUNDLE(
        coll,
        name="PaperTint.app",
        icon=str(ROOT / "assets/icon/PaperTint.icns"),
        bundle_identifier="io.github.amirfarajol.papertint",
        version=VERSION,
        info_plist={
            "CFBundleName": "PaperTint",
            "CFBundleDisplayName": "PaperTint",
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "LSMinimumSystemVersion": "14.0",
            "LSApplicationCategoryType": "public.app-category.utilities",
            "LSUIElement": True,  # menu-bar app: no Dock icon
            "NSHighResolutionCapable": True,
            "NSHumanReadableCopyright": "Copyright © 2026 PaperTint contributors. MIT licence.",
        },
    )
