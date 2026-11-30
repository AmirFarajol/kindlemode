"""Build KindleMode for Windows or Linux into dist/ (an archive + SHA256SUMS.txt).

    python scripts/build_desktop.py          # on Windows -> KindleMode-<v>-windows-x64.zip
                                             # on Linux   -> KindleMode-<v>-linux-x86_64.tar.gz
macOS uses scripts/build_mac.sh (DMG). Builds are unsigned; see docs/signing-and-notarization.md.
"""

from __future__ import annotations

import hashlib
import platform
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST, WORK = ROOT / "dist", ROOT / "build"


def main() -> int:
    if sys.platform == "darwin":
        print("On macOS use scripts/build_mac.sh", file=sys.stderr)
        return 1
    version = re.search(r'__version__ = "([^"]+)"', (ROOT / "desktop/src/kindlemode/__init__.py").read_text()).group(1)
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.rmtree(WORK, ignore_errors=True)
    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--distpath", str(DIST), "--workpath", str(WORK),
         str(ROOT / "desktop/kindlemode.spec")],
        check=True,
    )
    folder = DIST / "KindleMode"
    exe = folder / ("KindleMode.exe" if sys.platform == "win32" else "KindleMode")
    # Smoke test: the bundled binary must start, find its data and load its backend.
    subprocess.run([str(exe), "--reset"], check=True, timeout=60)

    arch = {"amd64": "x64", "x86_64": "x86_64", "arm64": "arm64", "aarch64": "arm64"}.get(platform.machine().lower(), platform.machine())
    if sys.platform == "win32":
        archive = DIST / f"KindleMode-{version}-windows-{arch}.zip"
        shutil.make_archive(str(archive.with_suffix("")), "zip", DIST, "KindleMode")
    else:
        archive = DIST / f"KindleMode-{version}-linux-{arch}.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(folder, arcname="KindleMode")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (DIST / "SHA256SUMS.txt").write_text(f"{digest}  {archive.name}\n")
    print(f"Built {archive} ({digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
