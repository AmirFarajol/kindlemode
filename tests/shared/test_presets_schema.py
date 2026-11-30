"""Shared presets must be valid and readable (WCAG AA contrast) on both platforms."""

import json
from pathlib import Path

import jsonschema

SHARED = Path(__file__).resolve().parents[2] / "shared"


def _load(name):
    return json.loads((SHARED / name).read_text(encoding="utf-8"))


def _luminance(hex_colour: str) -> float:
    channels = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_presets_match_schema():
    jsonschema.validate(_load("reading-presets.json"), _load("reading-presets.schema.json"))


def test_preset_ids_unique_and_default_exists():
    data = _load("reading-presets.json")
    ids = [p["id"] for p in data["presets"]]
    assert len(ids) == len(set(ids))
    assert data["default"] in ids


def test_text_contrast_meets_wcag_aa():
    minimum = _load("design-tokens.json")["minContrastRatio"]
    for p in _load("reading-presets.json")["presets"]:
        assert contrast(p["text"], p["background"]) >= minimum, p["id"]
