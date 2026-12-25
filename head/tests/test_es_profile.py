# Forked from printed-transmission-line-speaker/tests/test_es_profile.py @ 7afe734 (MIT); values for the SICA 5.5 (2026-12-19).
"""tests for es_profile.py, the driver's numbers and the flat ring over its screws (Q head, 2026-12-24). Run: python -m pytest tests -q

Expected values are worked out by hand, not taken from the module."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import es_profile as es  # noqa: E402
import q_profile as q  # noqa: E402


# SICA 5.5 C 1.5 CP (owner, 2026-12-19): frame edge r 61.5, cone edge (42.5, -5), exit slope tan 23 deg = 0.424475 (owner: "23").
# Hand values: z_s = -5 + 0.424475 * 19 = 3.0650; the ring is flat at the larger of z_s and 1.8 + 1.2 = 3.0, so 3.0650
S23 = math.tan(math.radians(23.0))


def test_starts_on_cone_line():
    assert es.CONE_SLOPE == pytest.approx(S23, abs=1e-9)
    assert es.z_start() == pytest.approx(3.0650, abs=1e-4)


def test_ring_is_flat_at_the_cone_line():
    # spec 2026-12-24, section 2: the ring's face is flat at z_s from r 61.5 out to the seam, and the head runs on at that height
    assert q.z_ring() == pytest.approx(es.z_start(), abs=1e-12)
    assert q.ring_y() == pytest.approx(es.DRIVER_FRONT_Y - 3.0650, abs=1e-4)
    assert es.DRIVER_FRONT_Y == pytest.approx(-114.454, abs=1e-3)


def test_the_curve_is_gone():
    # the ES curve and the petal tips' plane went with the flower (spec 2026-12-24, section 8)
    for name in ('fit', 'height', 'slope', 'surface_y', 'LAND_Y', 'R_LAND', 'P', 'K'):
        assert not hasattr(es, name), name


def test_pocket_cover():
    # NBK SSHS-M4 (head 8.0 x 1.5) in an 8.3 x 1.8 pocket; the flat ring 3.065 thick leaves 3.065 - 1.8 = 1.265 over it
    assert (es.SCREW, es.POCKET) == (dict(d=8.0, h=1.5), dict(d=8.3, depth=1.8))
    assert es.pocket_cover() == pytest.approx(1.265, abs=1e-3)
    assert es.pocket_cover() >= es.COVER_MIN


@pytest.mark.parametrize('r_s', (60.0, 61.5, 63.0))
@pytest.mark.parametrize('s_c', (0.38, S23, 0.47))
def test_ring_height_for_measured_ranges(monkeypatch, r_s, s_c):
    # a measured driver moves the ring's height with the cone's line, never under the pocket's depth plus its cover
    monkeypatch.setattr(es, 'R_S', r_s)
    monkeypatch.setattr(es, 'CONE_SLOPE', s_c)
    z_s = -5.0 + s_c * (r_s - 42.5)
    assert es.z_start() == pytest.approx(z_s, abs=1e-9)
    assert q.z_ring() == pytest.approx(max(z_s, 3.0), abs=1e-9)
    assert es.pocket_cover() == pytest.approx(max(z_s, 3.0) - 1.8, abs=1e-9) and es.pocket_cover() >= es.COVER_MIN - 1e-12


def test_screw_circle_is_the_drivers():
    # the 5.5's 6 screws sit on a 138 mm circle (SICA sheet 14/12/23)
    assert es.HOLE_PCR == pytest.approx(138.0 / 2)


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


def test_a_flatter_cone_keeps_the_cover(monkeypatch):
    # cone slope 0.30 (16.7 deg): the cone's line at r 61.5 is 0.70, under 3.0; the ring stands at 3.0 (a few tenths proud of the
    # cone's line, spec section 2) and the screws keep their 1.2 mm of cover
    monkeypatch.setattr(es, 'CONE_SLOPE', 0.30)
    assert es.z_start() == pytest.approx(0.70, abs=1e-9)
    assert es.pocket_cover() == pytest.approx(es.COVER_MIN, abs=1e-9)
