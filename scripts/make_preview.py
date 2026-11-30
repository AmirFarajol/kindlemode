"""Render assets/screenshots/filters-preview.png: one sample screen shown through each filter.

Screenshots can't capture PaperTint's real effect (it changes the display's colour output,
after screenshots are taken), so this applies the same maths to a sample image instead.
"""

import sys
from pathlib import Path

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QGuiApplication, QImage, QPainter, QPixmap, QRadialGradient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "desktop" / "src"))
from papertint.filters import LUMA, NEUTRAL, gamma_ramps, load_filters  # noqa: E402
from papertint.texture import MAX_OPACITY, PAGE_SHADE, grain_image  # noqa: E402

W, H, PAD = 360, 240, 16


def sample() -> QImage:
    img = QImage(W, H, QImage.Format.Format_RGB32)
    img.fill(QColor("#FFFFFF"))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.fillRect(0, 0, W, 28, QColor("#ECECEC"))
    for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        p.setBrush(QColor(c)); p.setPen(Qt.PenStyle.NoPen); p.drawEllipse(10 + i * 18, 9, 11, 11)
    p.fillRect(QRectF(PAD, 44, 110, 80), QColor("#2F7BF6"))
    p.fillRect(QRectF(PAD + 30, 74, 80, 50), QColor("#F4B400"))
    p.setPen(QColor("#111111"))
    f = QFont("Georgia"); f.setPointSize(13); p.setFont(f)
    text = "The rain had stopped by the time she reached the harbour, and the town was quiet."
    p.drawText(QRectF(140, 44, W - 156, 90), Qt.TextFlag.TextWordWrap, text)
    p.fillRect(QRectF(PAD, 144, W - 2 * PAD, 2), QColor("#DDDDDD"))
    for row in range(3):
        p.fillRect(QRectF(PAD, 160 + row * 22, W - 2 * PAD - row * 60, 10), QColor("#9A9A9A"))
    p.end()
    return img


def filtered(src: QImage, f) -> QImage:
    """Same order as on screen: paper grain on top, then grayscale, then the gamma ramps."""
    out = src.copy()
    if f.texture > 0:  # page lighting only on smooth modes, as on screen
        p = QPainter(out)
        p.setOpacity(f.texture * MAX_OPACITY)
        p.fillRect(out.rect(), QBrush(QPixmap.fromImage(grain_image())))
        if f.levels < 2:
            g = QRadialGradient(QPointF(W / 2, H / 2), math.hypot(W, H) / 2)
            g.setColorAt(0.55, QColor(0, 0, 0, 0))
            g.setColorAt(1.0, QColor(0, 0, 0, round(255 * PAGE_SHADE * f.texture)))
            p.setOpacity(1.0)
            p.fillRect(out.rect(), QBrush(g))
        p.end()
    ramps = gamma_ramps(f, 256)
    for y in range(out.height()):
        for x in range(out.width()):
            c = out.pixelColor(x, y)
            rgb = [c.red(), c.green(), c.blue()]
            if f.grayscale:
                rgb = [round(LUMA[0] * rgb[0] + LUMA[1] * rgb[1] + LUMA[2] * rgb[2])] * 3
            out.setPixelColor(x, y, QColor.fromRgbF(*(ramps[i][rgb[i]] for i in range(3))))
    return out


def main() -> int:
    QGuiApplication(sys.argv)
    panels = [("Normal", NEUTRAL)]
    for f in load_filters()[0]:
        if f.has_warmth:
            panels += [(f"{f.name}: day", f), (f"{f.name}: evening light", f.with_warmth(0.5)),
                       (f"{f.name}: night light", f.with_warmth(1.0))]
        else:
            panels.append((f.name, f))
    filters = [f for _, f in panels]
    cols = 3
    rows = (len(filters) + cols - 1) // cols
    label_h = 30
    sheet = QImage(cols * (W + PAD) + PAD, rows * (H + label_h + PAD) + PAD, QImage.Format.Format_RGB32)
    sheet.fill(QColor("#FAFAF7"))
    p = QPainter(sheet)
    src = sample()
    font = QFont(); font.setPointSize(14); font.setBold(True); p.setFont(font)
    for i, f in enumerate(filters):
        x = PAD + (i % cols) * (W + PAD)
        y = PAD + (i // cols) * (H + label_h + PAD)
        p.setPen(QColor("#222222"))
        p.drawText(QRectF(x, y, W, label_h), Qt.AlignmentFlag.AlignVCenter, panels[i][0])
        p.drawImage(x, y + label_h, filtered(src, f))
        p.setPen(QColor("#CCCCCC")); p.drawRect(x, y + label_h, W - 1, H - 1)
    p.end()
    out = ROOT / "assets" / "screenshots" / "filters-preview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(out))
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
