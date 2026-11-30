"""Draw the KindleMode icon (an open page on warm paper) and write PNG + .icns.

Usage: desktop/.venv/bin/python scripts/make_icon.py
Outputs: assets/icon/kindlemode-1024.png, KindleMode.icns (macOS), KindleMode.ico (Windows), iphone/assets/icon.png
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPainterPath, QPen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "icon"


def draw(size: int, full_bleed: bool = False) -> QImage:
    img = QImage(size, size, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    s = size / 1024
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    # macOS icon grid: 824px rounded square centred in 1024 canvas. iOS: full bleed, OS masks corners.
    inset = 0 if full_bleed else 100 * s
    rect = QRectF(inset, inset, size - 2 * inset, size - 2 * inset)
    bg = QLinearGradient(rect.topLeft(), rect.bottomLeft())
    bg.setColorAt(0, QColor("#F7F4EC"))
    bg.setColorAt(1, QColor("#E9E1CF"))
    path = QPainterPath()
    if full_bleed:
        path.addRect(rect)
    else:
        path.addRoundedRect(rect, 185 * s, 185 * s)
    p.fillPath(path, bg)

    # Open book: two pages meeting at a spine.
    ink = QColor("#1F1D1A")
    cx, top, bottom = size / 2, 330 * s, 700 * s
    for side in (-1, 1):
        page = QPainterPath(QPointF(cx, top + 30 * s))
        page.cubicTo(cx + side * 90 * s, top - 10 * s, cx + side * 200 * s, top - 10 * s, cx + side * 280 * s, top + 10 * s)
        page.lineTo(cx + side * 280 * s, bottom - 20 * s)
        page.cubicTo(cx + side * 200 * s, bottom - 40 * s, cx + side * 90 * s, bottom - 40 * s, cx, bottom)
        page.closeSubpath()
        p.fillPath(page, QColor("#FFFDF7"))
        p.setPen(QPen(ink, 18 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.drawPath(page)
        # text lines
        p.setPen(QPen(QColor("#7A6F5A"), 14 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for i in range(5):
            y = top + 90 * s + i * 55 * s
            x1, x2 = cx + side * 60 * s, cx + side * (220 if i < 4 else 150) * s
            p.drawLine(QPointF(x1, y), QPointF(x2, y))
    p.end()
    return img


def main() -> int:
    QGuiApplication(sys.argv)
    OUT.mkdir(parents=True, exist_ok=True)
    draw(1024).save(str(OUT / "kindlemode-1024.png"))
    draw(1024, full_bleed=True).save(str(ROOT / "iphone" / "assets" / "icon.png"))
    draw(256).save(str(OUT / "KindleMode.ico"))  # Windows

    if shutil.which("iconutil"):
        with tempfile.TemporaryDirectory() as tmp:
            iconset = Path(tmp) / "KindleMode.iconset"
            iconset.mkdir()
            for base in (16, 32, 128, 256, 512):
                draw(base).save(str(iconset / f"icon_{base}x{base}.png"))
                draw(base * 2).save(str(iconset / f"icon_{base}x{base}@2x.png"))
            subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(OUT / "KindleMode.icns")], check=True)
    print("Icons written to", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
