# Forked from printed-transmission-line-speaker/tests/test_es_profile.py @ 7afe734 (MIT); values for the SICA 5.5 (2026-12-19).
"""tests for es_profile.py, the waveguide's curve. Run: python -m pytest tests -q

Expected values are worked out by hand from the formula (see es_profile.py), not taken from the module."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import es_profile as es  # noqa: E402


# SICA 5.5 C 1.5 CP (owner, 2026-12-19): frame edge r 61.5, cone edge (42.5, -5), exit slope tan 23 deg = 0.424475 (owner: "23");
# the petal tips stay where the 6.5 head had them (LAND_Y), so the driver's front follows from the curve. Hand values:
# z_s = -5 + 0.424475 * 19 = 3.0650; L = 178.5; D = 0.424475 * 178.5 / 1.7 = 44.5699; heights from the formula in es_profile.py.
S23 = math.tan(math.radians(23.0))


def test_starts_on_cone_line():
    assert es.height(61.5) == pytest.approx(3.065, abs=1e-3)


def test_start_slope_is_cone_slope():
    assert es.CONE_SLOPE == pytest.approx(S23, abs=1e-9)
    assert es.slope(61.5 + 1e-6) == pytest.approx(S23, abs=1e-4)


def test_lands_flat_at_petal_tips():
    # p = 1.45: the slope falls as (1 - u)^0.45, so it is checked very close to the end
    assert abs(es.slope(240.0 - 1e-6)) < 1e-3
    assert es.slope(240.0) == pytest.approx(0.0, abs=1e-12)
    assert es.height(250.0) == es.height(240.0)
    assert es.slope(250.0) == 0.0


def test_reference_heights():
    assert es.fit()['D'] == pytest.approx(44.570, abs=0.005)
    assert es.height(81.5) == pytest.approx(11.156, abs=0.005)
    assert es.height(107.0) == pytest.approx(20.340, abs=0.005)
    assert es.height(160.0) == pytest.approx(35.508, abs=0.005)
    assert es.height(240.0) == pytest.approx(47.635, abs=0.005)


def test_surface_y_is_measured_from_the_driver_front():
    assert es.surface_y(240.0) == pytest.approx(es.DRIVER_FRONT_Y - 47.635, abs=0.01)


def test_petal_tips_stay_where_the_6_5_head_had_them():
    # the 6.5 head: driver front -187 + 60 (1 + 5.5/130)^1.45 e^(0.25 * 5.5/130), its curve 39.482 high at the tips
    front_65 = -187 + 60 * (1 + 5.5 / 130) ** 1.45 * math.exp(0.25 * 5.5 / 130)
    assert es.LAND_Y == pytest.approx(front_65 - (2.6 + 0.38 * 165 / 1.7), abs=1e-9)
    assert es.surface_y(240.0) == pytest.approx(es.LAND_Y, abs=1e-9)
    assert es.DRIVER_FRONT_Y == pytest.approx(-114.454, abs=1e-3)       # 8.15 mm deeper than the 6.5's -122.61


def test_pocket_cover():
    # NBK SSHS-M4 (head 8.0 x 1.5) in an 8.3 x 1.8 pocket; thinnest over the pocket's inner edge
    assert (es.SCREW, es.POCKET) == (dict(d=8.0, h=1.5), dict(d=8.3, depth=1.8))
    assert es.pocket_cover() >= es.COVER_MIN
    assert es.pocket_cover() == pytest.approx(2.470, abs=0.005)     # worked out apart from the module, same 0.25 mm sampling


@pytest.mark.parametrize('r_s', (60.0, 61.5, 63.0))
@pytest.mark.parametrize('s_c', (0.38, S23, 0.47))
def test_fit_holds_for_measured_ranges(monkeypatch, r_s, s_c):
    monkeypatch.setattr(es, 'R_S', r_s)
    monkeypatch.setattr(es, 'CONE_SLOPE', s_c)
    f = es.fit()
    assert f['L'] == pytest.approx(240.0 - r_s)
    assert es.height(r_s) == pytest.approx(-5.0 + s_c * (r_s - 42.5), abs=1e-9)
    assert es.slope(r_s + 1e-6) == pytest.approx(s_c, abs=1e-4)
    assert abs(es.slope(240.0 - 1e-6)) < 1e-3


def test_screw_circle_is_the_drivers():
    # the 5.5's 6 screws sit on a 138 mm circle (SICA sheet 14/12/23); the pocket check reads it from here, not from a copy
    assert es.HOLE_PCR == pytest.approx(138.0 / 2)
    assert es.pocket_cover() == pytest.approx(es.pocket_cover(es.HOLE_PCR))


def test_lip_wall_today():
    # pocket's inner edge 69 - 4.15 = 64.85, chamfered 0.4 at the back; lip at r 61.5, chamfered 0.4: 2.55 mm between
    assert es.lip_wall() == pytest.approx(69.0 - 4.15 - 61.5 - 0.8, abs=1e-9)
    assert es.lip_wall() >= es.LIP_WALL_MIN


def test_ring_is_as_wide_as_before():
    # the ring keeps its 20 mm from the frame's edge to the seam; the ledge starts at the recess edge, 0.5 mm over the 148 flange
    assert es.R_SEAM - es.R_S == pytest.approx(20.0)
    assert es.LEDGE_R0 == pytest.approx(148.0 / 2 + 0.5)


def test_lip_wall_stops_a_wider_frame(monkeypatch):
    # a frame edge at r 64 (within a profile gauge's surprise): the pocket would break through beside the surround
    monkeypatch.setattr(es, 'R_S', 64.0)
    assert es.lip_wall() < es.LIP_WALL_MIN


def test_pocket_cover_stops_a_flatter_cone(monkeypatch):
    # cone slope 0.30 (16.7 deg): the ring starts lower and leaves less than 1.2 mm over the screws: the gate must stop it
    monkeypatch.setattr(es, 'CONE_SLOPE', 0.30)
    assert es.pocket_cover() < es.COVER_MIN
