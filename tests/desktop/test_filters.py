"""The filters must actually be easier on the eyes, and the maths must be right."""

from dataclasses import replace

import pytest

from papertint.filters import (
    NEUTRAL,
    blue_reduction,
    color_matrix,
    contrast_on_black,
    gamma_ramps,
    load_filters,
)

FILTERS, DEFAULT = load_filters()


@pytest.mark.parametrize("f", FILTERS, ids=lambda f: f.id)
def test_every_filter_is_warm_not_cold(f):
    r, g, b = f.white
    assert r >= g >= b, "blue must be cut at least as much as green, green at least as much as red"
    assert blue_reduction(f) > 0


@pytest.mark.parametrize("f", FILTERS, ids=lambda f: f.id)
def test_every_filter_keeps_text_readable(f):
    # WCAG AAA for body text is 7:1 (AA is 4.5:1). Even the dimmest mode must reach AAA.
    assert contrast_on_black(f) >= 7


def test_presets_get_progressively_warmer_towards_night():
    by_id = {f.id: f for f in FILTERS}
    assert blue_reduction(by_id["paper"]) < blue_reduction(by_id["evening"]) < blue_reduction(by_id["candle"])


def test_strength_blends_between_off_and_full():
    f = FILTERS[0]
    assert f.at_strength(0).white == pytest.approx((1, 1, 1))
    assert f.at_strength(1).white == pytest.approx(f.white)
    half = f.at_strength(0.5).white
    assert all(w <= h <= 1 for w, h in zip(f.white, half))
    assert f.at_strength(5).white == pytest.approx(f.white)  # clamped


def test_gamma_ramps_map_black_to_ink_and_white_to_paper():
    f = FILTERS[0]
    r, g, b = gamma_ramps(f, 256)
    assert len(r) == 256
    assert (r[0], g[0], b[0]) == pytest.approx(f.black)
    assert (r[-1], g[-1], b[-1]) == pytest.approx(f.white)
    assert all(x <= y for x, y in zip(b, b[1:])), "ramps must be monotonic (no banding inversions)"


def test_neutral_ramps_are_identity():
    r, _, _ = gamma_ramps(NEUTRAL, 3)
    assert r == [0, 0.5, 1]


def test_color_matrix_tint_and_grayscale():
    tint = next(f for f in FILTERS if not f.grayscale)
    m = color_matrix(tint)
    assert [m[i][i] for i in range(3)] == pytest.approx([w - k for w, k in zip(tint.white, tint.black)])
    assert m[4][:3] == pytest.approx(list(tint.black))
    assert m[0][1] == 0 and m[3][3] == 1 and m[4][4] == 1

    gray = next(f for f in FILTERS if f.grayscale)
    m = color_matrix(gray)
    # Pure white in → filtered white out; pure black in → the ink colour (translation row).
    out = [sum(m[i][j] for i in range(3)) + m[4][j] for j in range(3)]
    assert out == pytest.approx(list(gray.white))
    assert m[4][:3] == pytest.approx(list(gray.black))
    # Pure red and pure green come out as the same hue (grey), just different brightness.
    red, green = m[0][:3], m[1][:3]
    assert red[0] / red[2] == pytest.approx(green[0] / green[2])


@pytest.mark.parametrize("f", FILTERS, ids=lambda f: f.id)
def test_ink_is_warm_and_darker_than_paper(f):
    r, g, b = f.black
    assert r >= g >= b
    assert all(k < w for k, w in zip(f.black, f.white))


def test_eink_looks_like_an_e_reader():
    eink = next(f for f in FILTERS if f.id == "eink")
    assert eink.grayscale
    # Real e-ink: no pure black, no bright white. Readable, but far gentler than a screen's 21:1.
    assert eink.black != (0, 0, 0) and max(eink.white) < 0.95
    assert 7 <= contrast_on_black(eink) <= 14


def test_black_point_lifts_the_bottom_of_the_ramp_and_fades_with_strength():
    eink = next(f for f in FILTERS if f.id == "eink")
    r, g, b = gamma_ramps(eink, 256)
    assert (r[0], g[0], b[0]) == pytest.approx(eink.black)
    assert (r[-1], g[-1], b[-1]) == pytest.approx(eink.white)
    assert eink.at_strength(0).black == pytest.approx((0, 0, 0))
    assert eink.at_strength(0.5).black == pytest.approx(tuple(k / 2 for k in eink.black))


def test_eink_has_sixteen_grey_tones_and_others_stay_smooth():
    by_id = {f.id: f for f in FILTERS}
    r, _, _ = gamma_ramps(by_id["eink"], 256)
    assert len(set(r)) == 16
    assert all(x <= y for x, y in zip(r, r[1:]))
    assert len(set(gamma_ramps(by_id["paper"], 256)[0])) == 256


def test_sepia_ink_is_brown_like_a_kindle_page():
    sepia = next(f for f in FILTERS if f.id == "sepia")
    r, g, b = sepia.black
    assert r - b > 0.08, "sepia text is brown, not black"


def test_texture_fades_with_strength():
    eink = next(f for f in FILTERS if f.id == "eink")
    assert eink.at_strength(0).texture == 0
    assert eink.at_strength(0.5).texture == pytest.approx(eink.texture / 2)


def test_ink_weight_darkens_mid_tones_but_keeps_ends():
    paper = next(f for f in FILTERS if f.id == "paper")
    flat = replace(paper, weight=1.0)
    r, _, _ = gamma_ramps(paper, 256)
    r0, _, _ = gamma_ramps(flat, 256)
    assert r[0] == pytest.approx(r0[0]) and r[-1] == pytest.approx(r0[-1])
    assert r[128] < r0[128], "anti-aliased text edges come out darker, like printed ink"
    assert paper.at_strength(0).weight == pytest.approx(1.0)


def test_one_e_ink_mode_with_a_warm_front_light():
    ids = [f.id for f in FILTERS]
    assert ids.count("eink") == 1 and "eink-warm" not in ids
    eink = next(f for f in FILTERS if f.id == "eink")
    assert eink.has_warmth
    cool, half, warm = (eink.with_warmth(w) for w in (0, 0.5, 1))
    assert cool.white == eink.white
    assert blue_reduction(cool) < blue_reduction(half) < blue_reduction(warm)
    for f in (cool, half, warm):
        r, g, b = f.white
        assert r >= g >= b and contrast_on_black(f) >= 7 and f.grayscale and f.levels == 16


def test_warmth_does_nothing_to_modes_without_a_front_light():
    paper = next(f for f in FILTERS if f.id == "paper")
    assert not paper.has_warmth and paper.with_warmth(1) == paper
