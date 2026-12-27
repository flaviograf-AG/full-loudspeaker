"""Checks on layout.py: the box, the pads, the studs, the nut stack, the tip, the O-ring and the timing."""
import math, os, sys
import pytest

HEAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HEAD)
import bubble as B                                              # noqa: E402
import es_profile as es                                         # noqa: E402
import layout as L                                              # noqa: E402
import q_profile as q                                           # noqa: E402
import numpy as np                                              # noqa: E402


# Q (2026-12-24): the box front stands 1 mm behind Q's flat ring (spec section 1): ring_y -117.5195, so the baffle at -116.5195
BAFFLE = -116.5195


def test_seam_is_held_all_round():
    # owner, 2026-12-23: the four upper screws left the bottom of the seam unheld (lessons 2026-12-23: report the largest
    # unheld angle with a limit). Two more at +-72 bring the largest gap from 235 to 144 degrees
    assert L.SEAM_SCREW_AZ == (-150.0, -117.5, -72.0, 72.0, 117.5, 150.0)
    assert L.seam_largest_gap() == pytest.approx(144.0) and L.seam_largest_gap() <= L.SEAM_GAP_MAX < 180.0
    assert L.seam_largest_gap((-150.0, -117.5, 117.5, 150.0)) == pytest.approx(235.0)
    assert L.seam_largest_gap((0.0, 90.0, 180.0, 270.0)) == pytest.approx(90.0)
    assert L.seam_largest_gap((10.0,)) == pytest.approx(360.0)


def test_baffle_is_one_mm_behind_the_ring():
    assert L.BAFFLE_Y == pytest.approx(-116.5195, abs=1e-3)
    assert L.baffle_y() == pytest.approx(-116.5195, abs=1e-3)
    assert L.BAFFLE_Y - q.ring_y() == pytest.approx(1.0)


@pytest.mark.parametrize('s', (-1, 1))
def test_corner_cut_plane(s):
    n, d = L.corner_cut(s, 260.0)
    y0, zt = L.BAFFLE_Y, L.BOX_TOP_Z
    assert float(np.linalg.norm(n)) == pytest.approx(1.0)
    for p in ((s * 50.0, y0, zt), (s * 130.0, y0, zt - 80.0), (s * 130.0, y0 + 80.0, zt)):
        assert float(n @ np.array(p) - d) == pytest.approx(0.0, abs=1e-9)
    corner = np.array((s * 130.0, y0, zt))
    assert n @ corner > d and not n @ np.array((0.0, y0 + 100.0, zt - 100.0)) > d
    assert float(n @ corner - d) == pytest.approx(46.19, abs=0.01)
    assert float(n @ corner - d) == pytest.approx(L.CORNER_CUT / math.sqrt(3.0))
    assert n[0] * s > 0 and n[1] < 0 and n[2] > 0                     # out of the box: sideways, forward, up
    assert [abs(float(c)) for c in n] == pytest.approx([1 / math.sqrt(3.0)] * 3)   # 45 degrees in every view


def test_corner_cut_width():
    n3, d3 = L.corner_cut(1, 300.0)                                   # a wider box: the plane keeps its 80 mm legs
    assert float(n3 @ np.array((150.0, L.BAFFLE_Y, L.BOX_TOP_Z - 80.0)) - d3) == pytest.approx(0.0, abs=1e-9)


def test_block_and_planes():
    assert L.block(260.0) == pytest.approx({'x0': -133.0, 'x1': 133.0, 'y0': BAFFLE - 1.5, 'z1': L.Z4 - 93.5}, abs=1e-3)
    assert L.land_plane('top') == pytest.approx(L.Z4 - 94.5)
    with pytest.raises(ValueError):                             # the front contact face went with the flower (Q head, §4)
        L.land_plane('front')


def test_cut_tool():
    """spec §3: the cut takes the block less the two corner cuts, each moved 1.5 mm into the box"""
    import numpy as np
    planes = L.cut_tool(260.0)
    assert len(planes) == 8
    for side in (-1, 1):
        n, d = L.corner_cut(side, 260.0)
        pn, pd = planes[6 + (side + 1) // 2]
        assert pn == pytest.approx(tuple(n)) and pd == pytest.approx(d + 1.5)
    z1, y0 = L.Z4 - 93.5, BAFFLE - 1.5
    inside = [(0.0, 0.0, z1 - 0.01), (132.99, 200.0, 1.0), (0.0, y0 + 0.01, z1 - 0.01)]
    outside = [(0.0, 0.0, z1 + 0.01), (133.01, 0.0, 100.0), (0.0, y0 - 0.01, 100.0),
               (125.0, BAFFLE + 2.0, L.BOX_TOP_Z - 2.0),          # over the corner cut, near its edge: kept
               (80.0, -95.0, L.Z4 - 100.0)]                       # the spec's small face at |x| 50 to 95 near the front: kept
    assert L.in_cut_tool(inside, w=260.0).all() and not L.in_cut_tool(outside, w=260.0).any()
    # e moves the test inward: 0.01 mm inside each plane is in at e 0 and out at e 0.02
    assert L.in_cut_tool([(0.0, 0.0, z1 - 0.01)], 0.0, 260.0)[0] and not L.in_cut_tool([(0.0, 0.0, z1 - 0.01)], 0.02, 260.0)[0]
    assert L.in_cut_tool(np.zeros((0, 3)), w=260.0).shape == (0,)


def test_magnet_seats():
    """spec 2026-12-24 section 5 (amended 2026-12-25), check 11; plan Task 5: the protector's seats at r 94 on Q's four gaps (the
    diagonals), each head magnet printed in, in a pocket 20.5 x 6.3 along Y whose roof lies 2.0 behind the front's most rearward
    point over it. Worked out by script for the spec (2026-12-25): skin 2.0 to 4.32, 2.25 to the ring's seam wall, the lower
    pockets 16.8 above the floor"""
    assert L.GUARD_AZ == (45.0, 135.0, 225.0, 315.0) and L.GUARD_R == 94.0
    assert (L.MAG_POCKET_D, L.MAG_POCKET_DEPTH, L.MAG_ROOF) == (20.5, 6.3, 2.0)
    seats = [L.magnet_seat(a) for a in L.GUARD_AZ]
    for s, a in zip(seats, L.GUARD_AZ):
        assert (s['x'], s['z'] - L.Z4) == pytest.approx((94.0 * math.sin(math.radians(a)), 94.0 * math.cos(math.radians(a))), abs=1e-9)
        assert s['roof_y'] == pytest.approx(seats[0]['roof_y'], abs=1e-9)          # Q repeats every 90 degrees: one pause for all four
        assert s['roof_y'] - s['front_y_max'] == pytest.approx(2.0, abs=1e-9)
        assert s['back_y'] - s['roof_y'] == pytest.approx(6.3, abs=1e-9)
    # by hand: the pocket's outer rim (r 104.25) on the gap's arc (centre r 90, radius 135 - 90), its inner rim (r 83.75) on the flat
    s = seats[0]
    assert s['front_y_max'] == pytest.approx(q.ring_y() + 45.0 - math.sqrt(45.0 ** 2 - 14.25 ** 2), abs=1e-3)
    assert s['front_y_min'] == pytest.approx(q.ring_y(), abs=1e-9)
    assert s['roof_y'] == pytest.approx(-113.2029, abs=1e-3) and s['roof_y'] - s['front_y_min'] == pytest.approx(4.3166, abs=1e-3)
    assert L.GUARD_R - L.MAG_POCKET_D / 2 - es.R_SEAM == pytest.approx(2.25)        # the web to the ring's seam wall
    assert min(t['z'] for t in seats) - L.MAG_POCKET_D / 2 - L.FLOOR_Z == pytest.approx(16.782, abs=1e-3)   # above the floor
    assert L.Y_SEAM - s['roof_y'] == pytest.approx(223.203, abs=1e-3)              # the pause, above the head's bed (its seam face)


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


def test_seven_pads():
    """spec 2026-12-24 section 4 (plan Task 6): a bean across the front, straight side forward; an oval on each corner block, its long
    side along the cut and 3.25 mm inside its edge (the pocket 3.0); an oval 30 mm ahead of each stud, long side along Y. angle_deg
    turns a pad's long side from +X towards +Y (seen from above): the right cut runs at 45 degrees, the left at 135"""
    assert (L.PAD_L, L.PAD_W, L.PAD_T, L.PAD_POCKET, L.PAD_CLEAR) == (32.0, 26.0, 2.0, 1.0, 0.25)   # the owner's 26 mm (TL v2's 25)
    assert (L.BEAN_L, L.BEAN_W, L.BEAN_WAIST) == (95.0, 24.0, 17.0)
    got = {p.name: (p.kind, p.x, p.y, p.angle_deg) for p in L.PADS}
    assert sorted(got) == ['bean', 'corner_l', 'corner_r', 'stud_fl', 'stud_fr', 'stud_rl', 'stud_rr']
    # the bean's y is its straight side's: BEAN_BACK (4.25, ruling R23) behind the box front
    assert got['bean'] == ('bean', 0.0, pytest.approx(BAFFLE + 4.25, abs=1e-4), 0.0)
    # the corner ovals (spec: (+-80.1, -63.5)): the oval's front end 42.75 along the cut, from its front end at (+-50, Y0)
    assert got['corner_r'] == ('oval', pytest.approx(80.052, abs=1e-3), pytest.approx(-63.486, abs=1e-3), 45.0)
    assert got['corner_l'] == ('oval', pytest.approx(-80.052, abs=1e-3), pytest.approx(-63.486, abs=1e-3), 135.0)
    for k, (x, y) in (('stud_fl', (-100.0, -30.0)), ('stud_fr', (100.0, -30.0)), ('stud_rl', (-100.0, 60.0)), ('stud_rr', (100.0, 60.0))):
        assert got[k] == ('oval', x, y, 90.0)
    # each corner oval's centre lies PAD_W / 2 + 3.25 inside its cut's edge on the box top, its long side along the cut
    for p, s in ((L.PADS[1], -1), (L.PADS[2], 1)):
        assert p.name == ('corner_l' if s < 0 else 'corner_r')
        x0 = s * (130.0 - 80.0)
        assert ((p.x - x0) * s - (p.y - L.BAFFLE_Y)) / math.sqrt(2.0) == pytest.approx(-(13.0 + 3.25), abs=1e-9)
        assert (math.cos(math.radians(p.angle_deg)) * s, math.sin(math.radians(p.angle_deg))) == pytest.approx((2 ** -0.5, 2 ** -0.5))
    # they move with the box's width, as the cuts and the studs do
    w300 = {p.name: (p.x, p.y) for p in L.pads(300.0)}
    assert w300['corner_r'] == pytest.approx((100.052, -63.486), abs=1e-3) and w300['stud_rr'] == (120.0, 60.0)
    assert w300['bean'] == pytest.approx((0.0, BAFFLE + 4.25), abs=1e-4)


def test_stud_holes():
    """spec section 4: one round hole fixes the place, one cross slot the turn, the rear slots take the tolerance (front left: the
    stud at x -100)"""
    assert L.STUD_HOLES == {'fl': ('round', 6.4), 'fr': ('slot_x', 6.4, 12.0), 'rl': ('slot_y', 8.0, 16.0), 'rr': ('slot_y', 8.0, 16.0)}
    assert [L.stud_key(x, y) for x, y in L.STUDS] == ['fl', 'fr', 'rl', 'rr'] and L.STUDS[0][0] < 0
    assert [L.hole_size(k) for k in ('fl', 'fr', 'rl', 'rr')] == [(6.4, 6.4), (12.0, 6.4), (8.0, 16.0), (8.0, 16.0)]   # along X, along Y
    assert L.in_stud_hole(-100.0 + 3.19, 0.0, -100.0, 0.0) and not L.in_stud_hole(-100.0 + 3.21, 0.0, -100.0, 0.0)
    assert L.in_stud_hole(100.0 + 5.99, 0.0, 100.0, 0.0) and not L.in_stud_hole(100.0, 3.21, 100.0, 0.0)      # across: X 12, Y 6.4
    assert L.in_stud_hole(100.0, 90.0 + 7.99, 100.0, 90.0) and not L.in_stud_hole(100.0 + 4.01, 90.0, 100.0, 90.0)
    assert L.in_stud_hole(-100.0 + 3.5, 0.0, -100.0, 0.0, margin=0.5)
    assert not hasattr(L, 'SLOT_W') and not hasattr(L, 'SLOT_L')                 # one size for all four went with the Q head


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
    # woofer (SB23MFCL45-4, SB's 3D model): BAFFLE + 76.55 = -39.9695, flush in the baffle -> 31.425 mm behind, 7.26 deg at 220 Hz; the
    # SB23CACS45-4 before it: BAFFLE - 8.60 + 55.28 = -69.8395 -> 1.555 mm
    assert L.coax_ac_y() == pytest.approx(-71.394, abs=0.005)
    assert L.acoustic_offset_mm() == pytest.approx(31.425, abs=0.005)
    assert L.acoustic_offset_mm('SB23CACS45-4') == pytest.approx(1.555, abs=0.005)
    assert L.phase_deg(220.0) == pytest.approx(7.256, abs=0.02)
    # SICA 5.5 sheet: Vas 5.4 L, Qts 0.31, Fs 62.0 Hz: 0.31 sqrt(1 + 5.4 / 14.3), 62.0 sqrt(...)
    assert L.qtc(14.3) == pytest.approx(0.3639, abs=0.0005)
    assert L.fc(14.3) == pytest.approx(72.77, abs=0.01)
    assert L.SICA['displacement_l'] == pytest.approx(0.40)


def test_name_on_the_plate():
    """owner, 2026-12-25: "GRAF" at the bubble base on both sides. The drawing (TL v2's outlines) on the plate's top, read from
    outside each side without a mirror, inside the plate's edge and off every rubber washer's room by NAME_GAP"""
    import json
    d = json.load(open(os.path.join(HEAD, 'ornament_letters.json')))
    assert (d['name'], d['font']) == (L.NAME_TEXT, 'Times New Roman') and (d['width_mm'], d['height_mm']) == (51.4, 13.29)
    pts = [q for poly in d['polygons'] for ring in poly for q in ring]
    p = L.plate()
    for side in (-1, 1):
        # no mirror: u to the reader's right and v away from the reader, the reader outside that side
        ox, oy = L.name_point(side, 0.0, 0.0)
        ux, uy = (a - b for a, b in zip(L.name_point(side, 1.0, 0.0), (ox, oy)))
        vx, vy = (a - b for a, b in zip(L.name_point(side, 0.0, 1.0), (ox, oy)))
        assert ux * vy - uy * vx == pytest.approx(1.0)
        assert vx == pytest.approx(-side)                                   # the tops towards the bubble
        assert uy == pytest.approx(-1.0 if side < 0 else 1.0)              # left reads to the front, right to the back
        assert L.name_up_in_print(side) == pytest.approx((-uy, -vy))        # up in print is -Y, seen in the drawing
        xy = [L.name_point(side, u, v) for u, v in pts]
        assert min(p['x'] - abs(x) for x, _ in xy) >= L.NAME_GAP           # inside the plate's long edge
        assert min(L.washer_room_gap(x, y) for x, y in xy) >= L.NAME_GAP
    # calibrated (2026-12-25): 9.35 mm to the plate's edge on both sides; 7.34 (left) and 7.30 (right) to the nearest washer's room,
    # the name running from Y 17.3 to 68.7 between the front washer (to Y 10) and a rear one at its slot's front end (from Y 76)
    for side, gap in ((-1, 7.341), (1, 7.300)):
        xy = [L.name_point(side, u, v) for u, v in pts]
        assert min(p['x'] - abs(x) for x, _ in xy) == pytest.approx(9.353, abs=0.002)
        assert min(L.washer_room_gap(x, y) for x, y in xy) == pytest.approx(gap, abs=0.002)


def test_build_refuses_a_narrow_box_at_once(blender):
    """final review 2026-12-19: W < 250 used to fail only later, by accident, on a stud rule"""
    import subprocess
    env = dict(os.environ, CH_BOX_W='240')
    r = subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '3', '--python',
                        os.path.join(HEAD, 'build_closed_head.py')], env=env, capture_output=True, text=True, timeout=180)
    assert r.returncode == 3
    assert 'under 250' in r.stdout + r.stderr
