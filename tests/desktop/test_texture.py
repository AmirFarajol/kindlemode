"""The paper grain layer: subtle, seamless, and only up when a filter asks for it."""

import pytest

from papertint import texture
from papertint.controller import ScreenController
from papertint.filters import load_filters

FILTERS, _ = load_filters()


def test_grain_is_deterministic_balanced_and_in_range():
    a, b = texture.grain_values(64), texture.grain_values(64)
    assert a == b
    assert all(-1 <= v <= 1 for v in a)
    assert abs(sum(a) / len(a)) < 0.1, "as many light specks as dark ones: no overall dimming"


def test_grain_image_is_a_tile(qapp):
    img = texture.grain_image(32)
    assert (img.width(), img.height()) == (32, 32) and img.hasAlphaChannel()


def test_grain_stays_faint():
    # Even at full texture it must stay a whisper over the text, never a veil.
    assert texture.MAX_OPACITY <= 0.1


@pytest.fixture
def grain(qapp, monkeypatch):
    monkeypatch.setattr(texture.PaperTexture, "supported", True)
    return texture.PaperTexture()


def test_layer_follows_amount_and_switch(grain):
    assert not grain.visible()
    grain.set_amount(0.5)
    assert grain.visible()
    w = next(iter(grain._windows.values()))
    assert w.opacity == pytest.approx(0.5 * texture.MAX_OPACITY)
    grain.set_enabled(False)
    assert not grain.visible()
    grain.set_enabled(True)
    grain.set_amount(0)
    assert not grain.visible()
    grain.set_amount(1)
    grain.clear()
    assert not grain.visible() and w.closed


def test_unsupported_platform_never_shows_a_layer(qapp, monkeypatch):
    monkeypatch.setattr(texture.PaperTexture, "supported", False)
    g = texture.PaperTexture()
    g.set_amount(1)
    assert not g.visible() and not g._windows


def test_controller_reports_texture_and_clears_it_when_off(fake_backend, qtbot):
    c = ScreenController(fake_backend, FILTERS)
    seen = []
    c.shown.connect(lambda f: seen.append(f.texture))
    c.set_strength(1.0, animate=False)
    c.set_filter("eink", animate=False)
    assert seen[-1] == pytest.approx(1.0)
    c.set_filter(None, animate=False)
    assert seen[-1] == 0


def test_no_page_lighting_on_posterised_modes(grain):
    # With 16 tones a smooth edge fade would show as a hard ring, so E-ink turns it off.
    grain.set_amount(1.0, page_light=False)
    w = next(iter(grain._windows.values()))
    assert w.page_light is False
    grain.set_amount(1.0, page_light=True)
    assert w.page_light is True


def test_fibres_are_drawn_into_the_tile(qapp):
    img = texture.grain_image(64)
    # Fibres add strong strokes: some pixels must be far more opaque than plain speckle.
    alphas = [img.pixelColor(x, y).alpha() for y in range(64) for x in range(64)]
    assert max(alphas) > 200
