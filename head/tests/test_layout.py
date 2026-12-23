"""Checks on layout.py: the box, the pads, the studs, the nut stack, the tip, the O-ring and the timing."""
import math, os, sys
import pytest

HEAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HEAD)
import bubble as B                                              # noqa: E402
import layout as L                                              # noqa: E402


# SICA 5.5 at 23 deg (2026-12-19), worked out by hand: driver front -114.4544; the curve at r 160 is 35.5084 high, so the
# lower gap's bent edge is at -149.9628 + (50 - sqrt(50^2 - 45^2)) = -121.7573 and its back 5 mm behind: the head's front
# face may come to -116.7573, and the baffle stands FACE_GAP behind that, at -115.2574 (the 6.5's head gave -116.04).
BAFFLE = -115.2574


def test_seam_is_held_all_round():
    # owner, 2026-12-23: the four upper screws left the bottom of the seam unheld (lessons 2026-12-23: report the largest
    # unheld angle with a limit). Two more at +-72 bring the largest gap from 235 to 144 degrees
    assert L.SEAM_SCREW_AZ == (-150.0, -117.5, -72.0, 72.0, 117.5, 150.0)
    assert L.seam_largest_gap() == pytest.approx(144.0) and L.seam_largest_gap() <= L.SEAM_GAP_MAX < 180.0
    assert L.seam_largest_gap((-150.0, -117.5, 117.5, 150.0)) == pytest.approx(235.0)
    assert L.seam_largest_gap((0.0, 90.0, 180.0, 270.0)) == pytest.approx(90.0)
    assert L.seam_largest_gap((10.0,)) == pytest.approx(360.0)


def test_baffle_follows_the_flowers_lower_edge():
    assert L.BAFFLE_Y == pytest.approx(BAFFLE, abs=1e-3)
    assert L.baffle_y() == pytest.approx(BAFFLE, abs=1e-3)


def test_block_and_planes():
    assert L.block(260.0) == pytest.approx({'x0': -133.0, 'x1': 133.0, 'y0': BAFFLE - 1.5, 'z1': L.Z4 - 93.5}, abs=1e-3)
    assert L.land_plane('top') == pytest.approx(L.Z4 - 94.5)
    assert L.land_plane('front') == pytest.approx(BAFFLE - 0.5, abs=1e-3)


def test_box_width_rules():                                     # review focus 1
    woofer = lambda w: [p for p in L.box_width_problems(w) if 'woofer' in p]
    assert woofer(249.0) and not woofer(250.0)
    for w in (250.0, 260.0, 300.0):
        assert L.stud_problems(w) == []
    assert any('side' in p for p in L.stud_problems(260.0, ((110.0, -76.0),)))
    assert any('baffle' in p for p in L.stud_problems(260.0, ((95.0, BAFFLE + 39.0),)))
    assert not L.stud_problems(260.0, ((95.0, BAFFLE + 40.01),))


def test_belly_inside_the_box_sides():                          # final review 2026-12-22, I2: nothing past the box's sides
    y, r = B.belly()                                            # from bubble.py: Ø250.73 at Y 0.3 (report: belly_outer_d)
    assert y == pytest.approx(0.3, abs=1e-6) and r == pytest.approx(125.367, abs=1e-3)
    p = L.box_width_problems(250.0)                             # the woofer's minimum, but the belly stands 0.37 mm past each side
    assert len(p) == 1 and 'belly' in p[0] and '0.37 mm past each side' in p[0], p
    assert L.box_width_problems(251.0) == [] and L.box_width_problems(260.0) == []   # no margin: the measured box's width


def test_positions_follow_the_box():                            # review focus 1
    assert L.studs(260.0) == ((-100.0, 0.0), (100.0, 0.0), (-100.0, 90.0), (100.0, 90.0))
    assert L.studs(300.0)[1][0] == 120.0 and L.plate(260.0)['x'] == 118.0 and L.scoop_face_x(260.0) == 83.0
    assert L.plate(260.0) == pytest.approx({'x': 118.0, 'y0': BAFFLE - 1.5, 'y1': 110.0, 't': 8.0, 'r': 12.0}, abs=1e-3)
    assert L.stud_problems(250.0, L.studs(250.0)) == [] and L.stud_problems(300.0, L.studs(300.0)) == []


def test_scoop_x():                                             # the scoop's face and inner wall, shared by the build and the audits
    xf, yf, zt, H = 83.0, 0.0, L.scoop_top_z(), L.SCOOP_HALF
    assert L.scoop_x(xf, yf, yf + 5.0, zt - 3.0) == pytest.approx(xf)                     # full depth: the face at xf
    assert L.scoop_x(xf, yf, yf - H - 4.0, zt - 3.0) == pytest.approx(xf + 4.0)           # its 45-degree end, along Y
    assert L.scoop_x(xf, yf, yf, zt + 7.0) == pytest.approx(xf + 7.0)                     # its 45-degree roof
    assert L.scoop_x(xf, yf, yf, zt - 3.0, 6.0) == pytest.approx(xf - 6.0)                # the inner wall, 6 mm in
    assert L.scoop_x(xf, yf, yf + H + 20.0, zt - 3.0, 6.0) == pytest.approx(xf + 20.0 - 6.0 * 2 ** 0.5)   # square to the end
    assert len(L.scoop_facets(xf, yf)) == 6


def test_eight_pads():
    want = [('top', s * 70.0, round(BAFFLE + 20.0, 3)) for s in (-1, 1)] + [('front', s * 70.0, round(L.Z4 - 135.0, 3)) for s in (-1, 1)] \
         + [('top', s * 100.0, y) for s in (-1, 1) for y in (-30.0, 60.0)]
    assert sorted((p.face, p.x, round(p.u, 3)) for p in L.PADS) == sorted(want)
    assert all(p.along == ('y' if p.name.startswith('foot_') else 'x') for p in L.PADS)   # ruling T4-q2: the feet's pads turned


def test_nut_stack_and_spanner_band():
    assert L.nut_seat_z() == pytest.approx(L.Z4 - 93.5 + 8.0 + 3.0 + 1.6)          # Z4 - 80.9
    assert L.spanner_band() == pytest.approx((L.Z4 - 81.4, L.Z4 - 78.4, L.Z4 - 75.4))


def test_tip_inside_the_box():                                  # review focus 1
    assert L.box_back_y(360.0) == pytest.approx(BAFFLE + 360.0) and L.tip_problems(360.0) == []
    assert L.tip_problems(340.0) and 'box' in L.tip_problems(340.0)[0]


def test_oring_gland_arithmetic():
    g = L.oring_gland(141.1, 3.0, 135.9, 4.0)
    assert g['squeeze'] == pytest.approx((3.0 - (141.1 - 135.9) / 2) / 3.0, abs=1e-9)
    assert g['fill'] == pytest.approx(math.pi * 1.5 ** 2 / (4.0 * 2.6), abs=1e-9)
    assert L.oring_gland(141.1, 3.0, 135.9, 4.0, err=0.3)['squeeze'] == pytest.approx((3.0 - (141.1 / 2 + 0.3 - 135.9 / 2)) / 3.0, abs=1e-9)


def test_oring_gland_tolerates_print_error():                   # review focus 3 (head revision, Task 3)
    g = L.ORING
    for err in (-0.2, 0.0, 0.2):
        q = L.oring_gland(141.1, g['cs'], g['groove_d'], g['groove_w'], err)
        assert 0.15 <= q['squeeze'] <= 0.30 and q['fill'] <= 0.85
    assert 0.02 <= (g['groove_d'] - g['id']) / g['id'] <= 0.05      # stretch: Trelleborg 2-8 % static, 5 % at most here


def test_timing_and_box():
    # coax: driver front -114.4544 + 43.06 (its drawing, analysis/driver_depths.json) = -71.3944;
    # woofer: BAFFLE - 8.60 + 55.28 = -68.5774 -> 2.817 mm behind, 0.65 deg at 220 Hz (the 6.5: 4.68 mm, 1.08 deg)
    assert L.coax_ac_y() == pytest.approx(-71.394, abs=0.005)
    assert L.acoustic_offset_mm() == pytest.approx(2.817, abs=0.005)
    assert L.phase_deg(220.0) == pytest.approx(0.650, abs=0.005)
    # SICA 5.5 sheet: Vas 5.4 L, Qts 0.31, Fs 62.0 Hz: 0.31 sqrt(1 + 5.4 / 14.3), 62.0 sqrt(...)
    assert L.qtc(14.3) == pytest.approx(0.3639, abs=0.0005)
    assert L.fc(14.3) == pytest.approx(72.77, abs=0.01)
    assert L.SICA['displacement_l'] == pytest.approx(0.40)


def test_build_refuses_a_narrow_box_at_once(blender):
    """final review 2026-12-19: W < 250 used to fail only later, by accident, on a stud rule"""
    import subprocess
    env = dict(os.environ, CH_BOX_W='240')
    r = subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '3', '--python',
                        os.path.join(HEAD, 'build_closed_head.py')], env=env, capture_output=True, text=True, timeout=180)
    assert r.returncode == 3
    assert 'under 250' in r.stdout + r.stderr
