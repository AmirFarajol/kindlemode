"""Remember screen changes that would outlive the app, so they can be undone after a crash.

macOS grayscale and X11 gamma stay on if KindleMode is killed. Before turning one on we write
a small marker file; on the next launch (or `kindlemode --reset`) we see it and reset the screen.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def state_dir() -> Path:
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    elif sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local" / "state"))
    return base / "KindleMode"


class PersistentEffects:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or state_dir() / "persistent-effects.json"

    def active(self) -> set[str]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return {str(x) for x in data.get("active", [])}
        except (OSError, ValueError):
            return set()

    def _write(self, effects: set[str]) -> None:
        if not effects:
            self.path.unlink(missing_ok=True)
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"active": sorted(effects)}), encoding="utf-8")
        os.replace(tmp, self.path)  # atomic: never leaves a half-written file

    def mark(self, effect: str) -> None:
        self._write(self.active() | {effect})

    def clear(self, effect: str) -> None:
        self._write(self.active() - {effect})
