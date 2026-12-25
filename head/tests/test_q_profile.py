"""tests for q_profile.py, Q's meridian (the front of the head: flat ring, rolled-back petals, 45-degree backs).

Expected values are worked out by hand from the spec (section 2 of 2026-12-24-q-head-design.md), not taken from the module."""
import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bubble  # noqa: E402
import es_profile as es  # noqa: E402
import q_profile as q  # noqa: E402


def test_nose():
    assert q.nose(0) == pytest.approx(180) and q.nose(math.pi / 4) == pytest.approx(135)
    assert q.nose(0.3) == pytest.approx(q.nose(0.3 + math.pi / 2))


def test_ring():
    assert es.DRIVER_FRONT_Y == -114.4544448835993
    assert q.z_ring() == pytest.approx(3.0650, abs=1e-4) and q.ring_y() == pytest.approx(-117.5195, abs=1e-4)


def test_ring_height_floor(monkeypatch):               # a flatter cone would leave the screw pockets too little cover
    monkeypatch.setattr(es, 'z_start', lambda: 2.0)
    assert q.z_ring() == pytest.approx(3.0)


def test_flat_to_the_crest():
    for phi in (0.0, 0.3, math.pi / 4):
        assert q.front_y(np.linspace(81.5, 90.0, 9), phi) == pytest.approx(q.ring_y(), abs=1e-6)


def test_widest_is_the_nose():
    for phi in (0.0, 0.2, math.pi / 4):
        assert q.widest_r(phi) == pytest.approx(q.nose(phi), abs=0.3)


def test_tip_hand_value():                             # arc at 60 degrees on a tip: r 90 + 90 sin 60, Y ring_y + 45
    # the rounding (sigma 4) shrinks the arc by sigma^2 / (2 rho) = 0.09 mm along the normal: 0.18 mm in Y at this slope
    assert q.front_y(90 + 90 * math.sin(math.radians(60)), 0.0) == pytest.approx(-72.52 + 0.18, abs=0.03)


def test_backs_meet_the_bubble():
    # the spec's -35.6 and 89.3 came from the study's 0.5 mm stepping: abs 0.6 (R10)
    assert q.meet_y(math.pi / 4) == pytest.approx(-35.6, abs=0.6) and q.meet_y(0.0) == pytest.approx(89.3, abs=0.6)
    assert all(q.meet_y(math.radians(d)) <= 20.0 for d in (18, 27.5, 30))
    for phi in (0.0, 0.4, math.pi / 4):
        r, y = q.profile(phi)[1][-1]
        assert r == pytest.approx(float(bubble.outer_r(y)), abs=0.05)


def test_back_never_flatter_than_45_in_print():         # prints nose up: where r FALLS as y grows (a face looking down), |dr/dy| <= 1
    for phi in np.radians(np.arange(0, 91, 5)):
        b = q.profile(phi)[1]
        dr, dy = np.diff(b[:, 0]), np.diff(b[:, 1])
        falling = dr < 0
        assert falling.any()
        assert np.all(-dr[falling] / dy[falling] <= 1.0 + 1e-3)


def test_meet_is_the_exact_crease():                   # the unrounded 45-degree line really meets the bubble there
    for phi in (0.0, 0.3, math.pi / 4):
        y = q.meet_y(phi)
        # the line passes through the arc's 110-degree end point, at 1 mm in per mm back
        rho = q.nose(phi) - q.R_CREST
        t = math.radians(q.ARC_END_DEG)
        r_p, y_p = q.R_CREST + rho * math.sin(t), q.ring_y() + rho * (1 - math.cos(t))
        assert r_p - (y - y_p) == pytest.approx(float(bubble.outer_r(y)), abs=1e-6)


def test_the_back_ends_16_mm_past_the_crease():        # 4 sigma along the profile; the rounding has died away by then
    for phi in (0.0, math.pi / 4):
        back = q.profile(phi)[1]
        ym = q.meet_y(phi)
        assert back[-1, 1] > ym
        crease_to_end = math.hypot(back[-1, 0] - float(bubble.outer_r(ym)), back[-1, 1] - ym)
        assert 15.5 <= crease_to_end <= 16.0 + 1e-6       # 16 mm along the profile, a chord a little shorter
    # the farthest back the rounded backs reach (at the tips): still ahead of the seam (Y 110)
    ends = [q.profile(math.radians(d))[1][-1, 1] for d in range(0, 46, 5)]
    assert max(ends) == pytest.approx(ends[0]) and 100.0 < max(ends) < 110.0


def test_front_and_back_shapes():
    front, back = q.profile(0.0)
    assert front.shape == (64, 2) and back.shape == (52, 2)
    assert front[0] == pytest.approx([es.R_SEAM, q.ring_y()], abs=1e-6)
    assert front[-1, 0] == pytest.approx(q.widest_r(0.0), abs=1e-6)
    assert back[0] == pytest.approx(front[-1], abs=1e-6)
    assert np.all(np.diff(back[:, 1]) > 0)                       # y increases along the back
    assert q.profile(0.0, n_front=10, n_back=7)[0].shape == (10, 2)


def test_repeats_every_90_degrees_and_mirrors():
    for phi in (0.1, 0.7):
        for other in (phi + math.pi / 2, phi - math.pi, math.pi / 2 - phi):
            assert q.widest_r(other) == pytest.approx(q.widest_r(phi), abs=1e-6)
            assert q.meet_y(other) == pytest.approx(q.meet_y(phi), abs=1e-6)
            r = np.array([100.0, 130.0, 160.0])
            assert q.front_y(r, other) == pytest.approx(q.front_y(r, phi), abs=1e-6)
            assert q.back_y(r, other) == pytest.approx(q.back_y(r, phi), abs=1e-6)


def test_the_fillet_is_tangent_to_arc_and_line():      # R11: radius 15, tangent to both; the line, so the crease, is unmoved
    for deg in (0, 10, 22.5, 45):
        phi = math.radians(deg)
        g = q._arc_and_line(phi, q.z_ring())
        c, rho, p, d, f = g['c'], g['rho'], g['p'], g['d'], g['f']
        ta, tl = g['t_arc'], g['t_line']
        t = math.radians(q.ARC_END_DEG)
        assert rho == pytest.approx(q.nose(phi) - q.R_CREST)
        assert p == pytest.approx(c + rho * np.array([math.sin(t), math.cos(t)]), abs=1e-9)       # the arc's 110-degree end
        assert np.linalg.norm(ta - f) == pytest.approx(q.TURN_R, abs=1e-6)
        assert np.linalg.norm(tl - f) == pytest.approx(q.TURN_R, abs=1e-6)
        assert np.linalg.norm(ta - c) == pytest.approx(rho, abs=1e-6)                        # the arc-side point is on the arc
        # arc side: the fillet's radius and the arc's radius are one line (parallel normals), the circles touch inside
        na, nf = (ta - c) / rho, (ta - f) / q.TURN_R
        assert abs(na @ nf) == pytest.approx(1.0, abs=1e-6)
        assert np.linalg.norm(f - c) == pytest.approx(rho - q.TURN_R, abs=1e-6)
        # line side: the fillet's radius is square to the 45-degree line, which still passes through the arc's end point
        assert (tl - f) @ d == pytest.approx(0.0, abs=1e-9)
        assert (tl - p)[0] * d[1] - (tl - p)[1] * d[0] == pytest.approx(0.0, abs=1e-9)
        assert d == pytest.approx([-math.sin(math.radians(q.BACK_DEG)), -math.cos(math.radians(q.BACK_DEG))])
        # the unrounded profile really goes round it: through both tangent points, and clear of the sharp corner at p
        poly = q._polyline(phi, q.z_ring())[0]
        for pt in (ta, tl):
            assert np.hypot(*(poly - pt).T).min() < 1e-6
        assert np.hypot(*(poly - p).T).min() > 0.3


def test_front_y_and_back_y_agree_with_profile():
    # at any azimuth, not only on a grid: the whole front and back, close to the widest r included (where the curve is vertical)
    rng = np.random.default_rng(7)
    degs = [0.0, 0.2, 11.1, 22.25, 33.33, 44.9, 44.99] + list(rng.uniform(0, 360, 5))
    for deg in degs:
        phi = math.radians(deg)
        front, back = q.profile(phi, n_front=6000, n_back=6000)
        w = front[-1, 0]
        rf = np.r_[np.linspace(q.es.R_SEAM, w - 1.5, 400), np.linspace(w - 1.5, w - 0.05, 200)]
        assert q.front_y(rf, phi) == pytest.approx(np.interp(rf, front[:, 0], front[:, 1]), abs=0.02)
        i_in = int(np.argmin(back[:, 0]))
        fall = back[:i_in + 1][::-1]                              # the falling stretch, r ascending
        rb = np.r_[np.linspace(fall[0, 0], w - 1.5, 400), np.linspace(w - 1.5, w - 0.05, 200)]
        assert q.back_y(rb, phi) == pytest.approx(np.interp(rb, fall[:, 0], fall[:, 1]), abs=0.02)
    # vectorised over phi as well as r
    ph = np.radians([3.0, 20.0, 41.0])
    r = np.array([100.0, 120.0, 130.0])
    assert q.front_y(r, ph) == pytest.approx([q.front_y(r[i], ph[i]) for i in range(3)])
