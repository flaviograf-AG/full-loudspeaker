"""The MDF box (box_layout.py): its panels, air, braces, holes and checks. Values calibrated by running it first
(2026-12-23), then asserted."""
import itertools
import json
import math
import os
import re
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402
import box_drawings as BD                                             # noqa: E402


def test_no_problems():
    assert B.problems() == []


def test_outer_size_and_air():
    # 750, then 760 for the corner blocks under the feet, then 771 for the owner's 19 mm walls (2026-12-23); the net
    # air 50.05 L, then 50.24 L with the 14-part crossover of 2026-12-24 (its parts 0.49 L instead of 0.68), then 50.12 L with
    # the Q head's backing blocks (0.12 L; the box height stays, spec 2026-12-24-q-head-design.md, section 6), then 50.15 L
    # with the crossover refit of 2026-12-25 (its parts 0.03 L smaller). Then 774 for the crossover on the floor (spec
    # 2026-12-26-crossover-on-the-floor-design.md, 5.4): the braces' crosses take 0.36 L, the one board and the smaller plate
    # 0.013 L less than before; at 771 the air would be 49.80 L, 0.10 L from the band's edge, so the box grows 3 mm (50.02 L).
    # Then 49.46 L with the SB23MFCL45-4 flush in the baffle (owner, 2026-12-27): its motor is bigger and 21 mm deeper; the height
    # stays (box_layout.NET_TOL_L)
    assert (B.T, B.TB) == (19.0, 22.0)
    assert (B.W, B.D, B.H) == (260.0, 360.0, 774.0)
    assert B.gross_air_l() == pytest.approx(222 * 319 * 736 * 1e-6, abs=1e-6)
    assert B.net_air_l() == pytest.approx(49.452, abs=0.005)
    assert B.height_for() == pytest.approx(781.74, abs=0.05)
    led = {i: v for i, v, _ in B.displacement_ledger()}
    assert led['two cross braces'] == pytest.approx(1.615, abs=0.002)
    # one 210 x 250 plate, its rim and six feet, two of them 50 long; Rw's plate 140 x 135 x 3 and Rw
    assert led['crossover board'] == pytest.approx(0.241, abs=0.001)
    assert led['hot resistor on its plate'] == pytest.approx(0.087, abs=0.001)
    # the cuts take only air the blocks already took: per corner the cut's tetrahedron inside the box has legs of 20 mm, all
    # inside the 40 x 40 x 38 block, so the entry is the blocks' own volume
    assert led['corner cuts and backing blocks'] == pytest.approx(4 * 40 * 40 * 19 * 1e-6, abs=1e-9)


def test_panels_fill_the_box_exactly():
    """the six panels and the inside add up to the outer block, and no two panels overlap"""
    ps = B.panels()
    vol = sum(p.dx * p.dy * p.dz for p in ps) + B.IW * B.ID * B.IH
    assert vol == pytest.approx(B.W * B.D * B.H, rel=1e-12)
    for a, b in itertools.combinations(ps, 2):
        ov = [min(a0 + ad, b0 + bd) - max(a0, b0) for a0, ad, b0, bd in
              ((a.x0, a.dx, b.x0, b.dx), (a.y0, a.dy, b.y0, b.dy), (a.z0, a.dz, b.z0, b.dz))]
        assert min(ov) <= 1e-9, (a.name, b.name)


def test_cut_list():
    got = {(p, q, a, b, t) for p, q, a, b, t, _ in B.cut_list()}
    assert got == {('top', 1, 260.0, 360.0, 19.0), ('bottom', 1, 260.0, 360.0, 19.0), ('baffle', 1, 260.0, 736.0, 22.0),
                   ('back', 1, 260.0, 736.0, 19.0), ('side_left', 1, 319.0, 736.0, 19.0), ('side_right', 1, 319.0, 736.0, 19.0),
                   ('brace', 2, 222.0, 319.0, 19.0), ('corner block', 8, 60.0, 60.0, 19.0), ('backing block', 4, 40.0, 40.0, 19.0)}
    brace = [n for p, *_, n in B.cut_list() if p == 'brace'][0]
    assert 'four windows 63.5 x 112' in brace and 'bars 25' in brace and 'Ø16 hole' in brace


def test_cutting_plan_fits_one_sheet():
    """the pair's 19 mm parts on one 2440 x 1220 sheet, none overlapping (kerf between)"""
    parts = BD.cutting_layout()
    assert len(parts) == 14                        # 4 sides, 2 backs, 4 caps, 4 braces
    for _, x, y, w, h in parts:
        assert x >= 0 and y >= 0 and x + w <= 2440 and y + h <= 1220
    for (_, x1, y1, w1, h1), (_, x2, y2, w2, h2) in itertools.combinations(parts, 2):
        assert x1 + w1 + BD.KERF <= x2 + 1e-9 or x2 + w2 + BD.KERF <= x1 + 1e-9 or \
            y1 + h1 + BD.KERF <= y2 + 1e-9 or y2 + h2 + BD.KERF <= y1 + 1e-9


def test_drawings_are_the_box():
    """the box's drawings on disk (the files box_drawings.py writes: B00 to B08, with B03b and B04b for the floor) are the current
    ones: no sheet of the old layout is left (B05b, B06b: the boards on the back wall, the plate on the right side), B00_tables.md is
    what tables_md() writes, and it names the new sheets and the 774 height. B09 and up belong to the crossover board."""
    out = os.path.join(HERE, 'drawings')
    box_sheets = sorted(f for f in os.listdir(out) if re.match(r'B0[0-8]', f))
    assert box_sheets == ['B00_tables.md', 'B01_overview.png', 'B02_top.png', 'B03_bottom.png', 'B03b_bottom_inner.png',
                          'B04_baffle.png', 'B04b_baffle_inner.png', 'B05_back_outer.png', 'B06_side.png', 'B07_brace.png',
                          'B08_cutting_plan.png']
    for f in box_sheets[1:]:                                           # every sheet is a real picture, not an empty file
        assert os.path.getsize(os.path.join(out, f)) > 10000, f
    with open(os.path.join(out, 'B00_tables.md'), encoding='utf-8') as fh:
        tables = fh.read()
    assert tables == BD.tables_md()
    assert 'B03b' in tables and 'B04b' in tables and '260 x 360 x 774' in tables
    assert 'B05b' not in tables and 'B06b' not in tables and 'right side only' not in tables
    # the board's six inserts (four in the blocks, two in the floor) and the plate's four on the baffle, set at the refit (owner,
    # 2026-12-26: threaded inserts, not screws straight into the MDF)
    assert tables.count('board foot: M3 x 8 insert in the corner block (M3 x 14 through a grommet)') == 4
    assert tables.count('board foot: M3 x 8 insert in the floor (M3 x 14 through a grommet)') == 2
    assert tables.count('heat sink plate: M4 x 10 insert, set at the refit through the plate (M4 x 20 through a 10 mm spacer)') == 4
    # the right side's 22: M4 x 30 into inserts, on the four sheets they go through and the side's own; the others chipboard
    assert tables.count("The right side's screws through this panel (%s" % B.SIDE_SCREW['size']) == 5
    assert '- %s: 33 per box.' % B.SCREW['size'] in tables and '- %s: 22 per box' % B.SIDE_SCREW['size'] in tables
    assert 'M3 x 8, 6 per box' in tables and 'M4 x 10, about 38 per box' in tables
    assert 'are starting sizes from Accu-Components\' chart for comparable inserts (4.6-4.8 and 6.0-6.2)' in tables


def test_drivers_and_braces():
    r = B.report()
    assert r['woofer']['centre_below_top'] == pytest.approx(137.0, abs=0.01)          # 192 until the Q head
    assert r['radiators']['centre_below_top'] == pytest.approx(433.5, abs=0.01)
    assert r['radiators']['centre_from_front'] == pytest.approx(181.5, abs=0.01)
    assert [b['top_below_top'] for b in r['braces']] == pytest.approx([303.5, 544.5], abs=0.01)
    # the upper brace stays where it was while the woofer moved 55 mm up: its lowest T-nut flanges now clear it by 57.3 mm (2.34
    # with the woofer 192 under the top; review 2026-12-24 wanted 2)
    assert B.lowest_woofer_tnut_flange_z() - B.braces()[0][1] == pytest.approx(57.34, abs=0.01)
    assert r['radiators']['gap_between_mm'] == pytest.approx(110.2, abs=0.1)
    # a "+" in each brace (spec 2026-12-26, 5.4): rails 35 as before, bars 25 on its centre lines, four windows 63.5 x 112 (R6)
    assert B.brace_window() == (63.5, 112.0)
    ws = B.brace_windows()
    assert len(ws) == 4
    for x0, x1, y0, y1 in ws:
        assert (x1 - x0, y1 - y0) == pytest.approx(B.brace_window())
    yi0, yi1 = B.Y0 + B.TB, B.Y0 + B.D - B.T                          # the baffle's and the back's inner faces
    assert sorted({round(v, 6) for x0, x1, _, _ in ws for v in (x0, x1)}) == pytest.approx([-111 + 35, -12.5, 12.5, 111 - 35])
    assert sorted({round(v, 6) for _, _, y0, y1 in ws for v in (y0, y1)}) == \
        pytest.approx([yi0 + 35, B.RADIATOR_Y - 12.5, B.RADIATOR_Y + 12.5, yi1 - 35])   # the side-to-side bar on the radiators' line
    assert B.RADIATOR_Y - yi0 == pytest.approx(159.5)
    assert r['brace_open_pct'] == 40.2                                # 53.4 with one window
    assert 2 * B.brace_volume_l() == pytest.approx(1.615, abs=0.002)


def test_brace_wire_hole(monkeypatch):
    """spec 2026-12-26, 5.2 and 5.4: the woofer's pair and the coax's two flat cords (8 x 4) come down the back wall to the board, and
    while the right side is off a temporary pair runs up from the posts: a Ø16 hole through each brace's back rail on the middle,
    17.5 from the back's inner face, where the front-to-back bar meets the rail (Ø10 when only the posts' wires went up). Their
    sections fill at most half of it, and problems() names the hole when they would not"""
    assert B.WIRE_HOLE_D == 16.0
    x, y = B.wire_hole_xy()
    assert x == 0.0 and (B.Y0 + B.D - B.T) - y == pytest.approx(17.5)
    assert sum(B.WIRE_BUNDLE.values()) == pytest.approx(2 * 8 * 4 + 2 * 2 * math.pi * 1.5 ** 2)   # two cords; two pairs of Ø3.0
    assert sum(B.WIRE_BUNDLE.values()) <= 0.5 * math.pi * 8 ** 2
    assert B.report()['wire_hole']['d'] == 16.0
    assert not [p for p in B.problems() if 'wire hole' in p]
    monkeypatch.setattr(B, 'WIRE_HOLE_D', 10.0)
    assert [p for p in B.problems() if 'wire hole' in p]


def test_woofer_up():
    """spec 2026-12-24-q-head-design.md, section 7: the woofer 232 mm under the coax's axis, so 137 under the box top (the top
    stays 95 under the axis); its Ø205 cut-out then ends 15.5 mm under the top panel's inner face. The upper brace keeps its
    height, 303.5 under the top, as a number of its own (it no longer follows the woofer)"""
    assert B.below_top(B.WOOFER_Z) == pytest.approx(137.0, abs=1e-9)
    assert (B.ZT - B.T) - (B.WOOFER_Z + B.WOOFER_CUTOUT_D / 2) == pytest.approx(15.5, abs=0.1)
    assert B.UPPER_BRACE_TOP == 303.5
    assert B.below_top(B.braces()[0][1]) == pytest.approx(303.5, abs=1e-9)


def test_corner_cuts_and_blocks():
    """spec section 6: each upper front corner cut by the plane through (+-(W/2 - 80), Y0, ZT), (+-W/2, Y0, ZT - 80) and
    (+-W/2, Y0 + 80, ZT) (head/layout.py corner_cut, shared with the head); a backing block of two 40 x 40 x 19 squares glued in
    each corner first. The cut clears the woofer's frame (Ø234) by 15.2 mm on the baffle face; MDF behind the cut face, square
    to it, 10.4 at the least (sampled on the cut's triangle: 18/sqrt(3) under the blocks' lower inner corner); the blocks 4.5 mm
    off the woofer's Ø205 cut-out and further off its T-nuts' flanges"""
    assert B.problems() == []
    assert B.cut_to_woofer_frame() == pytest.approx(15.2, abs=0.1)
    assert B.mdf_behind_cut() == pytest.approx(10.4, abs=0.1)
    clear = B.cut_block_clearances()
    assert clear['cutout_mm'] == pytest.approx(4.5, abs=0.1) and clear['tnut_flanges_mm'] >= 4.0
    assert [(b['side'], b['x'], b['layers']) for b in B.CUT_BLOCKS] == [(-1, (-111.0, -71.0), 2), (1, (71.0, 111.0), 2)]
    for b in B.CUT_BLOCKS:
        assert b['y'] == pytest.approx((B.Y0 + 22, B.Y0 + 62)) and b['z'] == pytest.approx((B.ZT - 19 - 38, B.ZT - 19))


@pytest.mark.parametrize('side', (-1, 1))
def test_cut_triangle_lies_on_the_heads_cut_plane(side):
    """the box's cut face (cut_triangle, which the drawings and build_box.py cut by) and the head's cut plane (head/layout.py
    corner_cut, which the head follows) are one plane: the triangle's three corners lie on it, within 1e-9 mm (final review
    2026-12-25)"""
    n, d = B.L.corner_cut(side, B.W)
    for q in B.cut_triangle(side):
        assert abs(sum(a * b for a, b in zip(n, q)) - d) < 1e-9, (side, q)


def test_corner_ovals_sit_on_the_backing_blocks():
    """ruling R31: each corner oval of the head's pad layout (head/layout.py pads) lies at least 70 % over its backing block's
    footprint on the box top (the spec's table: 76 %), computed from the outlines, so the head's pads and the box's blocks cannot
    drift apart"""
    from shapely.geometry import Polygon, box
    for name, side in (('corner_l', -1), ('corner_r', 1)):
        pad = [p for p in B.L.pads(B.W) if p.name == name][0]
        blk = [b for b in B.CUT_BLOCKS if b['side'] == side][0]
        oval = Polygon(B.L.pad_outline(pad))
        share = oval.intersection(box(blk['x'][0], blk['y'][0], blk['x'][1], blk['y'][1])).area / oval.area
        assert share >= 0.70, (name, share)


def test_guard_sockets_fit_the_woofer(monkeypatch):
    """ruling R33: the woofer guard's sockets (guards_report.json) stand on the guard's circle round the woofer as placed here, their
    flanges 1.5 mm off its frame (build_guards WOOFER_ANCHOR_GAP), their holes 18.0 off its cut-out. The report written for the woofer
    55 mm lower (sockets at (+-101.98, 262.01) and (0, 66.10)) put the two upper flanges 20.7 mm onto the frame and passed:
    problems() now catches a stale report"""
    g = B.guard_socket_clearances()
    assert g['frame_mm'] == pytest.approx(1.5, abs=0.01)
    assert g['cutout_mm'] == pytest.approx(18.0, abs=0.01)
    assert g['off_circle_mm'] <= 0.01
    stale = dict(B.guards(), woofer=[(-101.984, 262.012), (101.984, 262.012), (0.0, 66.101)])
    monkeypatch.setattr(B, 'guards', lambda: stale)
    g = B.guard_socket_clearances()
    assert g['frame_mm'] == pytest.approx(-20.70, abs=0.01) and g['off_circle_mm'] == pytest.approx(54.00, abs=0.01)   # the lower one
    assert [p for p in B.problems() if p.startswith('the woofer guard')]


def test_holes_follow_the_head_and_the_guards():
    hs = B.holes()
    cable = [h for h in hs if h.panel == 'top' and h.what.startswith('cable hole')]
    assert len(cable) == 1 and cable[0].d == 12.0
    assert B.from_front(cable[0].y) == pytest.approx(281.52, abs=0.01)
    studs = sorted((round(B.from_left(h.x), 2), round(B.from_front(h.y), 2)) for h in hs if 'head stud' in h.what)
    assert studs == [(30.0, 116.52), (30.0, 206.52), (230.0, 116.52), (230.0, 206.52)]
    with open(os.path.join(HERE, 'guards_report.json'), encoding='utf-8') as fh:
        g = json.load(fh)
    sockets = sorted((round(h.x, 2), round(h.z, 2)) for h in hs if h.panel == 'baffle' and 'socket' in h.what)
    assert sockets == sorted((round(x, 2), round(z, 2)) for x, z in g['woofer']['anchors_xz'])
    assert sum(1 for h in hs if 'radiator guard' in h.what) == 8


def test_woofer_screws_on_its_circle_turned():
    """eight T-nuts on the Ø219 circle (SB's 3D model), turned 22.5 deg: none on the level line, all inside the
    side panels' edges"""
    ws = [h for h in B.holes() if 'woofer screw' in h.what]
    assert len(ws) == 8
    for h in ws:
        r = math.hypot(h.x - B.WOOFER_X, h.z - B.WOOFER_Z)
        assert r == pytest.approx(109.5, abs=1e-6)
        a = math.degrees(math.atan2(h.x - B.WOOFER_X, h.z - B.WOOFER_Z)) % 45.0
        assert a == pytest.approx(22.5, abs=1e-6)
        assert abs(h.x) + B.TNUT['flange_d'] / 2 <= B.IW / 2


def test_binding_posts():
    posts = [h for h in B.holes() if 'binding post' in h.what]
    assert len(posts) == 2 and all(h.d == 4.5 for h in posts)       # owner: 2 x 4.5 mm on the rear
    assert abs(posts[0].x - posts[1].x) == pytest.approx(25.0)
    assert all(B.from_bottom(h.z) == pytest.approx(100.0) for h in posts)


def test_printed_feet(monkeypatch):
    """owner, 2026-12-25: printed pedestal feet on two bean gel pads each, M8 bolts into the E-nuts, a steel pin against turning
    (spec docs/superpowers/specs/2026-12-25-printed-feet-design.md, 5.3-5.4). Since 2026-12-26 (spec
    2026-12-26-crossover-on-the-floor-design.md, 5.5 and 8.2): bolts 32 from every face, the top face a 60 x 60 square (R6) 2.0
    inside the box's edges, the beans' outer ends 20 past the side faces, the back feet's pin in front of the bolt"""
    def at(xy):
        return [(round(B.from_left(x), 1), round(B.from_front(y), 1)) for x, y in xy]
    assert at(B.feet_xy()) == [(32.0, 32.0), (32.0, 328.0), (228.0, 32.0), (228.0, 328.0)]   # corner_blocks_xy()'s order
    assert at(B.pin_xy()) == [(32.0, 52.0), (32.0, 308.0), (228.0, 52.0), (228.0, 308.0)]
    assert (B.pin_offset_y(True), B.pin_offset_y(False)) == (20.0, -20.0)          # towards the box's middle, inside the blocks
    # the corner blocks over them, each in an inner corner of the floor (where B03 dashes them and build_box.py puts them), and
    # their air in the ledger (restored from the cones' test: final review, ruling R4)
    assert at(B.corner_blocks_xy()) == [(49.0, 52.0), (49.0, 311.0), (211.0, 52.0), (211.0, 311.0)]
    for (x, y), (bx, by) in zip(B.feet_xy(), B.corner_blocks_xy()):  # each E-nut 17 across and 20 (front) or 17 (back) along
        assert (abs(x - bx), abs(y - by)) == pytest.approx((17.0, 20.0 if B.from_front(y) < 180 else 17.0))
    led = {i: v for i, v, _ in B.displacement_ledger()}
    assert led['corner blocks under the feet'] == pytest.approx(4 * 2 * 19 * 60 * 60 * 1e-6)
    bottom = [h for h in B.holes() if h.panel == 'bottom' and h.what.startswith('foot:')]
    assert sorted((h.d, h.depth) for h in bottom) == [(6.5, 11.0)] * 4 + [(9.0, 32.0)] * 4 + [(11.0, 20.0)] * 4
    assert B.feet_span() == pytest.approx(296.0)
    assert B.TILT_DEG == 4.0                                          # owner, 2026-12-27 (2 from 2026-12-24)
    assert B.tilt_front_out() == pytest.approx(20.698, abs=0.001)
    assert (B.foot_h(False), B.foot_h(True)) == pytest.approx((14.8, 35.498), abs=0.001)
    assert B.FEET['pad_out'] == pytest.approx(B.L.PAD_T - B.FEET['pocket'])
    assert B.stand_h() == pytest.approx(15.8)
    assert (B.bolt_past_foot(False), B.bolt_past_foot(True)) == pytest.approx((21.7, 24.002), abs=0.001)
    for front in (False, True):                                       # the E-nut's full 20, the tip inside the bore, past its point
        assert B.FEET['enut_l'] <= B.bolt_past_foot(front) <= B.FEET['bore_depth'] - 0.3 * B.FEET['bore_d']
    assert B.bolt_head_inside() == pytest.approx(1.045, abs=0.001) and B.bolt_head_inside() >= 1.0
    # the beans: their waist 4.5 outboard of the bolt, their outer ends 20 past the side face (x 150: where the speaker tips
    # sideways), their straight sides outward, their ends 15.4 apart
    assert B.pad_offset() == pytest.approx(4.5)
    assert B.foot_tip_x() == pytest.approx(150.0)
    back, front = B.foot_pocket_outlines()
    assert back[:, 0].max() == pytest.approx(B.pad_offset() + B.L.BEAN_L / 2) and front[:, 0].max() == pytest.approx(52.0)
    assert (back[:, 1].max(), front[:, 1].min()) == pytest.approx((15.4 / 2 + 24, -(15.4 / 2 + 24)))
    assert back[:, 1].min() - front[:, 1].max() == pytest.approx(15.4)
    # the counterbore's wall to each pocket, measured at the beans' new place along x; shapely agrees with the numpy measure
    from shapely.geometry import Point, Polygon
    assert B.pocket_wall() == pytest.approx(1.514, abs=0.005) and B.pocket_wall() >= 1.5
    shap = min(Point(0, 0).distance(Polygon(o).exterior) for o in B.foot_pocket_outlines(B.L.PAD_CLEAR)) - B.FEET['cbore_d'] / 2
    assert B.pocket_wall() == pytest.approx(shap, abs=1e-9)
    # the top face: 60 x 60, counter-clockwise, its edges 2.0 inside the side face and the front or back face
    # (a back foot, 14.8 tall since 2026-12-27: 75 wide, reaching 10 past the side face, so that its flare prints)
    for front, wide in ((True, 60.0), (False, 75.0)):
        top = B.foot_top_outline(front)
        assert (np.ptp(top[:, 0]), np.ptp(top[:, 1])) == pytest.approx((wide, 60.0))
        assert Polygon(top).exterior.is_ccw
    for x, y in B.feet_xy():
        front = B._is_front(y)
        top = B.foot_top_outline(front)
        X, Y = x + np.sign(x) * top[:, 0], y + top[:, 1]                # the foot's frame: +x outboard, +y towards the back
        assert min(Y.min() - B.Y0, B.Y0 + B.D - Y.max()) == pytest.approx(2.0)
        assert B.W / 2 - np.abs(X).max() == pytest.approx(2.0 if front else -10.0)
    assert not [p for p in B.problems() if 'foot' in p or 'feet' in p or 'pin' in p]
    # the checks bite: a foot 31 from the side puts its top 1.0 from the edge; beans' ends 14.5 apart leave 1.1 of wall
    monkeypatch.setattr(B, 'FOOT_FROM_SIDE', 31.0)
    assert [p for p in B.problems() if "a foot's top face" in p]
    monkeypatch.undo()
    monkeypatch.setitem(B.FEET, 'pad_gap_ends', 14.5)
    assert [p for p in B.problems() if 'pocket wall' in p]


def test_pin_hole_takes_the_drill_point(monkeypatch):
    """final review 2026-12-25 (ruling R7): the guide gives a hole's depth to the drill's tip, and a drill's point takes 0.3 d. The pin
    stands pin_l - pin_in_foot (8) out of the foot; its hole must be full width 0.5 mm past that, or the pin's chamfered end jams in
    the point and holds the foot off the box. 11 deep: full width to 9.05, and 8 mm of the 19 mm bottom panel left above it. The 9 it
    was: full width only to 7.05, and problems() says so"""
    F = B.FEET
    assert F['pin_hole_mdf_depth'] - 0.3 * F['pin_hole_mdf_d'] >= F['pin_l'] - F['pin_in_foot'] + 0.5
    assert F['pin_hole_mdf_depth'] - 0.3 * F['pin_hole_mdf_d'] == pytest.approx(9.05)
    assert B.T - F['pin_hole_mdf_depth'] == pytest.approx(8.0)
    assert not [p for p in B.problems() if 'pin' in p]
    monkeypatch.setitem(F, 'pin_hole_mdf_depth', 9.0)
    assert [p for p in B.problems() if 'pin' in p]


def test_crossover_on_the_floor():
    """spec 2026-12-26, 5.2: one board, 210 across x 250 front to back, centred across, its front edge 36 behind the baffle's inner
    face (room for Rw) and its back edge 33 in front of the back's (the posts' studs and nuts); its underside on the corner blocks'
    tops plus the grommet feet's standoff. Six feet: four over the blocks, 10 in from its corners, two on the floor at mid-length
    with tubes 38 longer"""
    bb = B.board_box()
    floor, yi0 = B.ZB + B.T, B.Y0 + B.TB                              # the inner floor, the baffle's inner face
    assert (bb['x0'], bb['x1']) == (-105.0, 105.0)
    assert bb['y0'] - yi0 == pytest.approx(36.0)
    assert (B.Y0 + B.D - B.T) - bb['y1'] == pytest.approx(33.0)
    assert bb['z_under'] - floor == pytest.approx(54.6)               # blocks 38 + BOARD_FEET_STANDOFF 16.6
    assert (bb['z_face'] - floor, bb['z_parts'] - floor) == pytest.approx((58.6, 128.6))
    feet = B.board_feet()
    assert [(round(B.from_left(x), 1), round(y - yi0, 1), on) for x, y, on in feet] == [
        (35.0, 46.0, 'block'), (225.0, 46.0, 'block'), (35.0, 276.0, 'block'), (225.0, 276.0, 'block'),
        (35.0, 161.0, 'floor'), (225.0, 161.0, 'floor')]
    assert (B.board_foot_tube('block'), B.board_foot_tube('floor')) == (12.0, 50.0)
    assert B.braces()[1][2] - bb['z_parts'] == pytest.approx(62.9)    # room under the lower brace for hands and wires
    # M3 x 8 inserts since the owner's ruling of 2026-12-26 (Ø2 x 14 pilots for 3.0 x 20 wood screws until then): Ø4.7, a start from
    # Accu-Components' chart (4.6-4.8), 10 deep (the insert's 8 + 2 for the drill's point)
    inserts = [h for h in B.holes() if h.what.startswith('board foot')]
    assert len(inserts) == 6
    assert all((h.panel, h.face, h.d, h.depth) == ('bottom', 'inner', 4.7, 10.0) for h in inserts)
    for (x, y, on), h in zip(feet, inserts):
        assert (h.x, h.y) == pytest.approx((x, y))
        assert h.z == pytest.approx(floor + 38.0 if on == 'block' else floor)
        assert ('in the corner block' if on == 'block' else 'in the floor') in h.what
        assert B.hole_span(h) == pytest.approx((h.z - 10.0, h.z))      # drilled down from the block's top or the floor
    # the screw: M3 x 14 pan head (ISO 7045 dk 6.0) + M3 washer (0.5) on the grommet (6.6 uncompressed): it reaches 6.9 into the
    # insert's 8, its tip inside it
    assert (B.BOARD_SCREW['l'], B.BOARD_SCREW['washer_t'], B.BOARD_SCREW['head_d']) == (14.0, 0.5, 6.0)
    assert B.board_screw_reach() == pytest.approx(6.9)
    assert B.INSERT['M3']['l'] / 2 < B.board_screw_reach() <= B.INSERT['M3']['l']
    assert B.BOARD_SCREW['washer_d'] < B.FOOT['tube_id'] and B.BOARD_SCREW['head_d'] < B.FOOT['tube_id']
    r = B.report()['board']
    assert tuple(r['size']) == (210.0, 250.0)
    assert [f['on'] for f in r['feet']] == ['block'] * 4 + ['floor'] * 2
    assert not [p for p in B.problems() if 'board' in p]


def test_floor_parts_follow_the_floor(monkeypatch):
    """Review Focus 2: the board, its feet and Rw's plate are measured from the inner floor (the old boards were placed from the top),
    so a change of height leaves them where they are above it"""
    monkeypatch.setattr(B, 'H', 780.0)
    monkeypatch.setattr(B, 'ZB', B.ZT - 780.0)
    monkeypatch.setattr(B, 'IH', 780.0 - 2 * B.T)
    floor = B.ZB + B.T
    assert B.board_box()['z_under'] - floor == pytest.approx(54.6)
    assert B.heat_sink_box()[0][2] - floor == pytest.approx(45.0)
    assert sorted({round(h.z - floor, 6) for h in B.holes() if h.what.startswith('board foot')}) == pytest.approx([0.0, 38.0])
    assert sorted({round(h.z - floor, 6) for h in B.holes() if 'heat sink' in h.what}) == pytest.approx([55.0, 170.0])


def test_rz_plate():
    """spec 2026-12-26, 5.3: Rw's plate on the baffle's inner face in the bottom compartment, centred, 140 wide x 135 tall x 3, 45 to
    180 above the inner floor (over the front blocks, under the lower brace), on four 10 mm spacers whose pilots are drilled at the
    refit through the plate; Rw on its inner face, length across. Its top 27.8 from the baffle, 8.2 short of the board's front edge.
    The right side's plate pilots are gone"""
    (x0, y0, z0), (x1, y1, z1) = B.heat_sink_box()
    floor, yi0 = B.ZB + B.T, B.Y0 + B.TB
    assert (x0, x1) == pytest.approx((-70.0, 70.0))
    assert (y0 - yi0, y1 - y0) == pytest.approx((10.0, 3.0))
    assert (z0 - floor, z1 - floor) == pytest.approx((45.0, 180.0))
    assert B.rw_size() == pytest.approx(dict(l=72.5, w=29.7, h=14.8))      # analysis/parts_bom.json: the Arcol HS50
    (rx0, ry0, rz0), (rx1, ry1, rz1) = B.rw_box()
    assert (rx0, rx1) == pytest.approx((-36.25, 36.25))                       # length across, terminals sideways
    assert ry0 == pytest.approx(y1) and (rz0 + rz1) / 2 == pytest.approx((z0 + z1) / 2)
    assert ry1 - yi0 == pytest.approx(27.8)
    assert B.board_box()['y0'] - ry1 == pytest.approx(8.2)
    hs = [h for h in B.holes() if 'heat sink' in h.what]
    assert len(hs) == 4 and all((h.panel, h.face) == ('baffle', 'inner') for h in hs)
    assert sorted((round(h.x, 6), round(h.z - floor, 6)) for h in hs) == [(-60.0, 55.0), (-60.0, 170.0), (60.0, 55.0), (60.0, 170.0)]
    assert all(h.y == pytest.approx(yi0) and 'set at the refit' in h.what for h in hs)
    # M4 x 10 inserts since the owner's ruling of 2026-12-26 (Ø3 x 12 pilots for 4.0 x 25 wood screws until then): Ø6.1 x 12 in the
    # 22 mm baffle; the M4 x 20 pan head through the plate (3) and a spacer (10) takes 7 of the insert's 10
    assert all((h.d, h.depth) == (6.1, 12.0) for h in hs) and B.TB - 12.0 == pytest.approx(10.0)
    assert B.plate_screw_reach() == pytest.approx(7.0)
    assert B.INSERT['M4']['l'] / 2 < B.plate_screw_reach() <= B.INSERT['M4']['l']
    assert not [h for h in B.holes() if h.panel == 'side_right' and 'heat sink' in h.what]
    r = B.report()['heatsink']
    assert r['wall'] == 'baffle' and r['box'] == [[round(v, 2) for v in p] for p in B.heat_sink_box()]
    assert not [p for p in B.problems() if 'plate' in p or 'Rw' in p]


def test_panels_ring_above_the_crossover():
    """the lowest bending mode of each panel section (simply supported: a lower bound, glued edges ring higher) 0.9
    octave above the 220 Hz crossover, where the woofer's filter is down about 11 dB"""
    fs = [f for *_, f in B.panel_spans()]
    assert min(fs) == pytest.approx(426, abs=2)
    assert min(fs) > 400


def test_screws_clamp_every_joint():
    rows = B.screw_rows()
    joints = [r for r in rows if not r[1].startswith('brace')]
    braces = [r for r in rows if r[1].startswith('brace')]
    assert len(joints) == 11 and len(braces) == 6                      # no top-to-baffle row
    for through, into, along, pos in joints:
        assert pos[0] >= B.SCREW['edge'] - 1e-9 and len(pos) >= 2
        assert max(b - a for a, b in zip(pos, pos[1:])) <= B.SCREW['pitch'] + 1e-9
    # the corner cuts end three joints at the top's front corners: their screws keep 40 mm (the baffle's sides
    # 31.5: box_layout.BAFFLE_TOP_KEEP) from where the cut crosses the row on
    # the face they go in from (it ran through the screws at 40 and 220 into the baffle, 62 into the sides, and the baffle's top
    # pair at 693), so the saw meets none
    at = {(r[0], r[1]): r[3] for r in joints}
    assert ('top', 'baffle') not in at                              # they came out in the woofer's cut-out (2026-12-27)
    assert at[('top', 'side_left')] == at[('top', 'side_right')] == [88.5, 183.8, 279.0]          # at 48.5 along the side
    # the vertical rows grow with the inside height (736 since 2026-12-26): the cut crosses them at 684.5
    assert at[('baffle', 'side_left')] == at[('baffle', 'side_right')] == [40.0, 162.6, 285.2, 407.8, 530.4, 653.0]
    assert at[('top', 'back')] == [40.0, 130.0, 220.0]               # no cut: as before
    assert at[('back', 'side_left')][-1] == 696.0
    # the bottom's rows keep clear of the feet (test_bottom_screws_clear_the_feet): 59 before the crossover went to the floor
    assert sum(len(r[3]) for r in rows) == 55
    assert all(r[0] != 'baffle' for r in braces)                      # the show face: no screws into the braces
    assert sorted(p for r in braces if r[0] == 'back' for p in r[3]) == [40.0, 40.0, 182.0, 182.0]
    # owner 2026-12-26: the right side's 22 are M4 x 30 countersunk socket screws into M4 x 10 inserts, the other 33 chipboard screws
    count = lambda kind, joint: sum(len(r[3]) for r in rows if B.screw_kind(r[0], r[1]) == kind and r[1].startswith('brace') != joint)
    assert (count('chipboard', True), count('chipboard', False), count('side', True), count('side', False)) == (25, 8, 18, 4)
    assert B.report()['screws'] == dict(chipboard=33, right_side=22)


def test_right_side_on_inserts():
    """owner 2026-12-26 ("I prefer not to insert screws directly onto mdf but via wood inserts", and "Also the right side's 22"):
    the right side's 22 go into M4 x 10 inserts (ALL-NUT B063), 18 in its own edges and 4 in the braces' right ends, in the
    dry-fit pilots opened to the inserts' hole: Ø6.1, a start from Accu-Components' chart (6.0-6.2) to settle in an off-cut. One
    screw, M4 x 30 countersunk (ISO 10642), for all: through a 19 mm panel its tip goes 11 into the edge and it takes all 10 of
    the insert, through the 22 mm baffle 8; one depth for all 22, 13 (the deepest tip + 2), so no tip bottoms"""
    si = B.side_inserts()
    assert [(s['part'], s['edge'], s['through'], len(s['positions']), s['tip'], s['reach']) for s in si] == [
        ('side_right', 'top edge', 'top', 3, 11.0, 10.0), ('side_right', 'bottom edge', 'bottom', 3, 11.0, 10.0),
        ('side_right', 'front edge', 'baffle', 6, 8.0, 8.0), ('side_right', 'back edge', 'back', 6, 11.0, 10.0),
        ('brace_upper', 'right end', 'side_right', 2, 11.0, 10.0), ('brace_lower', 'right end', 'side_right', 2, 11.0, 10.0)]
    assert sum(len(s['positions']) for s in si) == 22
    assert B.side_insert_depth() == 13.0 and all(B.side_insert_depth() >= s['tip'] + B.INSERT_PAST for s in si)
    assert (B.INSERT['M3'], B.INSERT['M4']) == (dict(l=8.0, hole_d=4.7, chart=(4.6, 4.8)), dict(l=10.0, hole_d=6.1, chart=(6.0, 6.2)))
    assert all(lo <= v['hole_d'] <= hi for v in B.INSERT.values() for lo, hi in [v['chart']])
    assert (B.insert_depth('M3'), B.insert_depth('M4')) == (10.0, 12.0)
    assert (B.SIDE_SCREW['l'], B.SIDE_SCREW['head_d'], B.SIDE_SCREW['key']) == (30.0, 8.96, 2.5)
    assert B.insert_count() == dict(M3=dict(board_feet=6, total=6), M4=dict(right_side=22, plate=4, tie_mounts=12, total=38))
    assert B.screw_kind('baffle', 'side_right') == B.screw_kind('side_right', 'brace_upper') == 'side'
    assert B.screw_kind('side_left', 'brace_upper') == B.screw_kind('back', 'side_left') == 'chipboard'
    assert not [p for p in B.problems() if 'insert' in p]
    assert B.problems() == []


def test_bottom_screws_clear_the_feet(monkeypatch):
    """Review Focus 3 (spec 2026-12-26, 5.5 and 8.2): every screw through the bottom keeps its head 5 mm off every foot's top
    face, the 60 x 60 square: the front and back rows (chipboard, Ø8) start 71 from the side faces, with the spacing rule
    unchanged. The clearance is measured here with shapely, apart from box_layout's own measure, and problems() reports a screw
    under a foot when the rows keep only 40. Since the owner's inserts (2026-12-26) the right side's row is of M4 x 30 countersunk
    socket screws, heads Ø8.96, and both side rows are kept with that head (fix round 1: symmetric, 71.48 from the front and back
    faces, 49.5 / 158 / 266.5 from the baffle's inner face), so the left row's chipboard heads keep 5.5 off the feet"""
    at = {(r[0], r[1]): r[3] for r in B.screw_rows()}
    assert at[('bottom', 'baffle')] == at[('bottom', 'back')] == [74.0, 186.0]
    assert at[('bottom', 'side_left')] == at[('bottom', 'side_right')] == [49.5, 158.0, 266.5]  # along the side, from the baffle
    assert (B.bottom_row_head(False), B.bottom_row_head(True)) == (8.0, 8.96)
    assert B.bottom_screw_keep(False) == 74.0 and B.bottom_screw_keep(True) == pytest.approx(71.48)
    assert B.report()['feet']['bottom_screw_keep_mm'] == dict(side=74.0, end=71.48)
    screws = B.bottom_screws()
    assert sorted((round(B.from_left(x), 1), round(B.from_front(y), 1), hd) for x, y, hd in screws) == sorted(
        [(u, v, 8.0) for u in (74.0, 186.0) for v in (11.0, 350.5)] + [(9.5, v, 8.0) for v in (71.5, 180.0, 288.5)]
        + [(250.5, v, 8.96) for v in (71.5, 180.0, 288.5)])
    from shapely.geometry import Point, Polygon
    tops = [Polygon(np.c_[x + np.sign(x) * t[:, 0], y + t[:, 1]]) for x, y in B.feet_xy() for t in [B.foot_top_outline(B._is_front(y))]]
    gap = lambda keep: min(Point((x, y)).distance(t) - hd / 2 for x, y, hd in screws if keep(x, hd) for t in tops)
    assert gap(lambda x, hd: True) == pytest.approx(5.0, abs=0.01) and gap(lambda x, hd: True) >= B.FOOT_SCREW_CLEAR - 1e-6
    assert gap(lambda x, hd: hd > 8.0) == pytest.approx(5.02, abs=0.01)                          # the right row's M4 heads
    assert gap(lambda x, hd: hd == 8.0 and abs(B.from_left(x) - 9.5) < 0.1) == pytest.approx(5.5, abs=0.01)  # the left row
    assert not [p for p in B.problems() if 'bottom screw' in p]
    monkeypatch.setattr(B, 'bottom_screw_keep', lambda end: 40.0)
    assert [p for p in B.problems() if 'bottom screw' in p]


def test_guide_quotes_the_program():
    """docs/box-build.md copies the program's numbers by hand: this fails when the text lags (review 2026-12-24, I8)"""
    guide = open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8').read()
    g = lambda v: '%g' % round(v, 1)
    (_, u1, u0), (_, l1, l0) = B.braces()
    want = [
        '%g wide x %g deep x %g tall' % (B.W, B.D, B.H),
        "the upper one's top face %s below the top, the lower one's %s below the top" % (g(B.below_top(u1)), g(B.below_top(l1))),
        'centres %s below the top and %s behind the front face' % (g(B.below_top(B.radiator_z())), g(B.from_front(B.RADIATOR_Y))),
        '%.2f L net' % B.net_air_l(),
        'spacers %s tall' % g(B.from_bottom(l0) - B.T),
        'its underside is then %s above the box\'s bottom face and its top face %s' % (g(B.from_bottom(l0)), g(B.from_bottom(l1))),
        'spacers %s tall standing on the lower brace (top face %s' % (g(B.from_bottom(u0) - B.from_bottom(l1)), g(B.from_bottom(u1))),
        'centre 159.5 from the side\'s own front edge and %s from its bottom edge' % g(B.from_bottom(B.radiator_z()) - B.T),
        'Ø%g holes for the woofer\'s T-nuts' % B.TNUT['hole_d'],
        'Ø%g, %g deep: through the bottom' % (B.FEET['bore_d'], B.FEET['bore_depth']),
        'Ø%g, %g deep: the E-nut\'s bore' % (B.FEET['enut_drill'], B.FEET['enut_l']),
        'Ø%g, %g deep: the turn-stop pin\'s hole' % (B.FEET['pin_hole_mdf_d'], B.FEET['pin_hole_mdf_depth']),
        # the pin hole 11 deep, not 9: the drill's point (final review, ruling R7)
        'so that the pin\'s %g mm go in at full width' % (B.FEET['pin_l'] - B.FEET['pin_in_foot']),
        'with %g mm of the panel\'s %g left above it' % (B.T - B.FEET['pin_hole_mdf_depth'], B.T),
        'Chamfer the edges of the Ø%g and Ø%g holes' % (B.FEET['enut_drill'], B.FEET['pin_hole_mdf_d']),
        # the foot's outline and the try-out's pin (final review, C5 and C8)
        'whose outline is %g x %g (the pads\' pockets grown %g mm)' % (
            B.L.BEAN_L + 2 * (B.L.PAD_CLEAR + B.FEET['wall']),
            2 * (B.FEET['pad_gap_ends'] / 2 + B.L.BEAN_W + B.L.PAD_CLEAR + B.FEET['wall']), B.FEET['wall']),
        'a steel pin must go %g mm into the Ø%g hole' % (B.FEET['pin_in_foot'], B.FEET['pin_hole_foot_d']),
        # the feet's places: test_guide_quotes_the_crossover_on_the_floor (32 in from every face since 2026-12-26)
        'back feet %.2f mm, front feet %.2f mm' % (B.foot_h(False), B.foot_h(True)),
        'M8 x %g' % B.FEET['bolt_back_l'], 'M8 x %g' % B.FEET['bolt_front_l'],
        '%g Nm' % B.FEET['torque_nm'],
        'is %g Hz' % round(min(f for *_, f in B.panel_spans())),
        # the woofer up and the corner cuts (Task 7, 2026-12-25)
        'centre %g below the top (232 under the coax\'s axis)' % B.below_top(B.WOOFER_Z),
        'centre 130 from the left edge and %s from the bottom edge' % g(B.from_bottom(B.WOOFER_Z) - B.T),
        'cut-out ends %g above it' % round(B.WOOFER_Z - B.WOOFER_CUTOUT_D / 2 - u1),
        '| backing block | %d | %g x %g | %g |' % (len(B.CUT_BLOCKS) * B.CUT_BLOCK['layers'], B.CUT_BLOCK['size'], B.CUT_BLOCK['size'], B.T),
        'at least %.1f mm of MDF behind it' % B.mdf_behind_cut(),
        'the cut passes %.1f clear of the woofer\'s frame' % B.cut_to_woofer_frame(),
    ]
    # the screws by kind (owner 2026-12-26): chipboard for the joints that are glued, the right side's 22 into inserts
    chip = [r for r in B.screw_rows() if B.screw_kind(r[0], r[1]) == 'chipboard']
    want.append('| %d | panel joints (%d) and braces (%d)' % (sum(len(r[3]) for r in chip),
                                                            sum(len(r[3]) for r in chip if not r[1].startswith('brace')),
                                                            sum(len(r[3]) for r in chip if r[1].startswith('brace'))))
    # the joints' screw rows, as the guide lists them panel by panel (fix round 1, 2026-12-25: the back's heights were given as
    # "the same as the baffle's" after the corner cuts had shortened the baffle's rows only). Both sides of each row must agree:
    # the guide gives one list for "each side edge"
    rows = {(r[0], r[1]): r[3] for r in B.screw_rows()}
    listed = lambda ps: ', '.join(g(p) for p in ps[:-1]) + ' and ' + g(ps[-1])
    for face in ('baffle', 'back'):
        for side in ('side_left', 'side_right'):
            want.append('%s from each side edge, at %s from the bottom edge' % (g(B.T / 2), listed(rows[(face, side)])))
    # the woofer's recess, and its order: the circle jig needs the centre that the cut-out takes away
    want.append('Radiator recess first: Ø%g, %g deep,' % (B.RAD_RECESS_D, B.RAD_RECESS))
    want.append('Woofer recess first: Ø%g, %g deep,' % (B.WOOFER_RECESS_D, B.WOOFER_RECESS))
    want.append('**Nine screw holes**, Ø4.5, countersunk on the outer face, none of them into the baffle')
    want.append('%.2f L net' % B.net_air_l())
    want.append('into the back: %s from the back edge, at %s from the left edge' % (g(B.T / 2), listed(rows[('top', 'back')])))
    for side in ('side_left', 'side_right'):
        want.append('into the sides: %s from each side edge, at %s from the front edge' % (
            g(B.T / 2), listed([p + B.TB for p in rows[('top', side)]])))
    # the bottom's side rows: both kept clear of the feet with the right side's wider head (M4 x 30, Ø8.96; fix round 1)
    assert rows[('bottom', 'side_left')] == rows[('bottom', 'side_right')]
    want.append('back %s from the back edge, each at %s from the left edge; into the sides %s from each side edge, at %s from '
                "the front edge, both sides alike: the right side's M4 x 30 have the wider head (Ø%s, against the chipboard "
                "screws' Ø%g), and the left row keeps their places" % (
                    g(B.T / 2), listed(rows[('bottom', 'back')]), g(B.T / 2),
                    listed([p + B.TB for p in rows[('bottom', 'side_right')]]), g(B.SIDE_SCREW['head_d']), B.SCREW['head_d']))
    want.append('into the baffle %s from the front edge and into the' % g(B.TB / 2))
    assert rows[('bottom', 'baffle')] == rows[('bottom', 'back')]        # the guide's "each at"
    want.append('screw through it into the back and the two sides (%d screws)' % sum(len(r) for (a, _), r in rows.items() if a == 'top'))
    for side_h in [h for h in B.holes() if h.panel == 'side_right' and 'T-nut' in h.what]:
        want.append('(%s, %s)' % (g(side_h.y - B.Y0 - B.TB), g(B.from_bottom(side_h.z) - B.T)))
    for baffle_h in [h for h in B.holes() if h.panel == 'baffle' and ('T-nut' in h.what or 'woofer guard' in h.what)]:
        want.append('(%s, %s)' % (g(baffle_h.x + B.W / 2), g(B.from_bottom(baffle_h.z) - B.T)))
    with open(os.path.join(HERE, 'board_report.json'), encoding='utf-8') as fh:
        board = json.load(fh)['X']                                      # one board since 2026-12-26 (boards W and C until then)
    want.append('`box/print/XB_BoardX.stl` | 1 | the board, %g x %g, face down, no supports, %g g' % (
        *B.XBOARD['size'], round(board['mass_g_petg'])))
    with open(os.path.join(HERE, '..', 'head', 'closed_head_report.json'), encoding='utf-8') as fh:
        want.append('the head %.1f kg' % json.load(fh)['mass']['total_kg'])      # the feet's load (final review, C7)
    flat = ' '.join(guide.split())                                  # the guide wraps its lines
    missing = [w for w in want if ' '.join(w.split()) not in flat]
    assert not missing, missing


def test_guide_quotes_the_crossover_on_the_floor():
    """docs/box-build.md as rewritten for spec 2026-12-26 (plan Task 8): the air budget row by row from the ledger, the cut
    list, the right side's screws, the board, its feet and Rw's plate measured from the inner floor, the braces' cross and its
    router guide, the wires from board_wiring's modelled runs, the feet 32 in with their pads past the sides, the woofer's
    terminals and the lining's height, all against the program and its reports"""
    import board_wiring as BW
    guide = ' '.join(open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8').read().split())
    listed = lambda ps: ', '.join('%g' % round(p, 1) for p in ps[:-1]) + ' and ' + '%g' % round(ps[-1], 1)
    floor, yi0 = B.ZB + B.T, B.Y0 + B.TB
    bb = B.board_box()
    # section 1: the air budget under the ledger's own names (the guide's sign: what takes air is negative); section 4: the
    # cut list, the two sides on one row
    want = ['| inside the walls | %.3f |' % B.gross_air_l(), '| **net** | **%.3f** |' % B.net_air_l()]
    want += ['| %s | %+.3f |' % (item, -litres) for item, litres, _ in B.displacement_ledger() if round(litres, 3)]
    for part, qty, a, b, t, _ in B.cut_list():
        if part != 'side_right':
            name, n = ('side (left, right)', 2) if part == 'side_left' else (part, qty)
            want.append('| %s | %d | %g x %g | %g |' % (name, n, a, b, t))
    # the right side: screwed on dry with its own screws until the final glue-up (spec 5.1)
    rs = [r for r in B.screw_rows() if 'side_right' in r[:2]]
    n = lambda pred: sum(len(r[3]) for r in rs if pred(r))
    want.append('its %d M4 screws' % n(lambda r: True))               # all of them for the glue-up (section 7)
    # from the feet and the head on, the top's and the bottom's screws into it cannot be reached (review of Task 8, I1); since
    # 2026-12-26 M4 x 30 into inserts, by hand with the ISO 10642 screw's key
    want.append("turn the %d M4 x %g that the feet and the head leave reachable into their inserts, by hand with the %g mm hex "
                "key: the baffle's %d, the back's %d and the braces' %d" % (
                    n(lambda r: r[0] not in ('top', 'bottom')), B.SIDE_SCREW['l'], B.SIDE_SCREW['key'], n(lambda r: r[0] == 'baffle'),
                    n(lambda r: r[0] == 'back'), n(lambda r: r[1].startswith('brace'))))
    want.append("The top's %d and the bottom's %d screws into the right side stay out from here on" % (
        n(lambda r: r[0] == 'top'), n(lambda r: r[0] == 'bottom')))
    # the reason as the guide gives it, from the head's base plate (its half-width x, from the box front to y1): the top's
    # front two sit just outside its edge, alongside it; the back one lies behind it, in the open
    with open(os.path.join(HERE, '..', 'head', 'closed_head_report.json'), encoding='utf-8') as fh:
        plate = json.load(fh)['plate']
    top_y = [yi0 + p for p in dict(((r[0], r[1]), r[3]) for r in rs)[('top', 'side_right')]]
    assert [y < plate['y'][1] for y in top_y] == [True, True, False]
    want.append('its edge passes %g mm from their centres' % round(B.W / 2 - B.T / 2 - plate['x_mm'], 1))
    after = guide.split('## 8. Air-tightness check')[1]                # once the feet and the head are on, never all of them
    assert '%d screws' % n(lambda r: True) not in after and "side's %d" % n(lambda r: True) not in after
    # the floor's felt goes in after the lower brace, whose spacers stand on the bare floor as in the dry fit (review, I2)
    steps = guide.split('## 7. Glue-up')[1].split('## 8. ')[0]
    assert steps.index('glue the floor\'s felt') > steps.index('11. **The right side off.**')
    # the board, its six feet and Rw's plate, all measured from the inner floor (spec 5.2, 5.3)
    want.append("its front edge %g behind the baffle's inner face and its back edge %g in front of the back's" % (
        bb['y0'] - yi0, B.Y0 + B.D - B.T - bb['y1']))
    want.append('its underside %.1f above the inner floor, its parts up to %.1f' % (bb['z_under'] - floor, bb['z_parts'] - floor))
    want.append('%.1f under the lower brace' % (B.braces()[1][2] - bb['z_parts']))
    pil = [h for h in B.holes() if h.what.startswith('board foot')]
    want.append('at %s from the left edge and at %s from the front edge' % (
        listed(sorted({B.from_left(h.x) for h in pil})), listed(sorted({B.from_front(h.y) for h in pil}))))
    want.append("the floor feet's screws sit %g mm down their tubes (the block feet's %g)" % (
        B.board_foot_tube('floor') + B.BOARD['t'], B.board_foot_tube('block') + B.BOARD['t']))
    hs = B.HEATSINK
    (_, _, z0), (_, _, z1) = B.heat_sink_box()
    want.append('%g x %g x %g' % (hs['w'], hs['h'], hs['t']))
    want.append('%g to %g above the inner floor' % (z0 - floor, z1 - floor))
    pilots = [h for h in B.holes() if 'heat sink' in h.what]
    hu, hv = sorted({B.from_left(h.x) for h in pilots}), sorted({h.z - floor for h in pilots})
    want.append('at %s from the left edge and %s from the bottom edge' % (listed(hu), listed(hv)))
    want.append('(%g x %g apart' % (hu[-1] - hu[0], hv[-1] - hv[0]))
    # the braces' cross and its router guide (spec 5.4 and 8.3; build_guards.py's report)
    want.append('Four windows %g x %g' % B.brace_window())
    want.append('Wire hole Ø%g' % B.WIRE_HOLE_D)
    with open(os.path.join(HERE, 'guards_report.json'), encoding='utf-8') as fh:
        t = json.load(fh)['brace_template']
    want.append('a %g mm plate with a lip %g deep and %g wide, %g clear of the brace, %g x %g overall; lip up, no supports, %g g' % (
        t['plate_t'], t['lip']['depth'], t['lip']['width'], t['lip']['clear'], *t['size_mm'][:2], round(t['parts']['grams'])))
    # the wires: each modelled run + 0.1 m, rounded up to 0.05 m (board_wiring); the woofer's two wires each their own
    m, cut = BW.wire_lengths_m(), BW.wire_cuts_m()
    want.append('the post pair %.2f m each, the woofer pair (red %.2f m, black %.2f m), the Rw pair %.2f m each' % (
        m['post_pair'], cut['WOOF+'], cut['WOOF-'], m['rw_pair']))
    want.append("the coax's two cords take %.2f m each inside the box" % m['coax_cords'])
    # the feet: 32 in from every face, the pins towards the box's middle, the pads past the sides (spec 5.5 and 8.2)
    fx = sorted({B.from_left(x) for x, _ in B.feet_xy()})
    want.append('at %s from the left edge and at %s from the front edge' % (listed(fx), listed(sorted({B.from_front(y) for _, y in B.feet_xy()}))))
    front_pin, back_pin = sorted({B.from_front(y) for _, y in B.pin_xy()})
    want.append('at %s from the left edge and at %g (front feet) and %g (back feet) from the front edge' % (listed(fx), front_pin, back_pin))
    want.append('%g x tan %g° = %.2f mm' % (B.feet_span(), B.TILT_DEG, B.tilt_front_out()))
    want.append("the box's underside is %.2f mm above the floor at the back" % B.stand_h())
    F = B.FEET
    want.append('a %g x %g square with R%g corners' % (F['top_side'], F['top_side'], F['top_r']))
    want.append('their outer ends %g mm past the side faces' % F['reach'])
    want.append('their waist %g mm outboard of the bolt' % B.pad_offset())
    want.append('the footprint %.1f mm wide' % (2 * (B.foot_tip_x() + B.L.PAD_CLEAR + F['wall'])))
    # the woofer turned WOOFER_BOLT_ROT: its + terminal on the bolt hole that far left of straight down, the - one opposite
    # (board_wiring.woofer_terminals; head x is negative to the left seen from the front)
    term = BW.woofer_terminals()
    assert term['+'][0] < B.WOOFER_X < term['-'][0] and term['+'][2] < B.WOOFER_Z < term['-'][2]
    want.append('%g° left of straight down seen from the front' % B.WOOFER_BOLT_ROT)
    want.append('%g° right of straight up' % B.WOOFER_BOLT_ROT)
    # the lining (spec 5.6): the bottom compartment's back and sides only above the board's tallest part
    want.append("above the board's tallest part (%.1f above the inner floor)" % (bb['z_parts'] - floor))
    missing = [w for w in want if ' '.join(w.split()) not in guide]
    assert not missing, missing


def test_guide_quotes_the_final_review():
    """the final review of 2026-12-26 in the guide, against the program. The floor's felt: holes of B03b's FELT_HOLE_D (Ø30,
    superseding R4's Ø16) round the floor feet's Ø12 tubes, at least 5 mm to spare each side for a hand-cut hole; the felt
    FELT_OFF_GLUE (5 mm) short of the right side's line, as off every glue land (ledger 144). The board's inserts 16 from the
    side walls, set on the bench at 5.5 (the owner's inserts, 2026-12-26: the bench route is the route). The floor feet's tubes 58.6 above
    the floor, past a jobber Ø2 bit (about 49 long), under the nail's 75 (ledger 140). The corner blocks 1 mm in from the
    walls' lines (5.5), so the right side meets its four edges' faces and three others: the braces' ends and the backing
    block, none of the blocks"""
    guide = ' '.join(open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8').read().split())
    floor, bb = B.ZB + B.T, B.board_box()
    tube_top = bb['z_face'] - floor
    assert 49.0 < tube_top < 75.0 - 10.0
    side_gap = B.IW / 2 - max(abs(x) for x, _, _ in B.board_feet())
    assert (BD.FELT_HOLE_D - B.FOOT['tube_od']) / 2 >= 5.0
    # since the owner's inserts (2026-12-26) the floor feet's inserts are set before the felt, so each hole is cut round a known
    # centre; centred there, the left hole leaves a 1 mm sliver by the wall and the right one runs out through the felt's edge,
    # FELT_OFF_GLUE short of the right side's line: "a Ø30 hole, or a notch to the wall" (controller's wording point)
    sliver = side_gap - BD.FELT_HOLE_D / 2
    assert sliver == pytest.approx(1.0) and side_gap - BD.FELT_OFF_GLUE < BD.FELT_HOLE_D / 2
    want = [
        "with a Ø%g hole, or a notch to the wall, round each of the board's two floor inserts" % BD.FELT_HOLE_D,
        "the left one would leave a %g mm sliver of felt against the left side, and the right one runs out through the felt's "
        "edge, %g mm short of the right side's line, so cut either as a notch to the wall" % (sliver, BD.FELT_OFF_GLUE),
        "a Ø%g hole clears the foot's Ø%g tube by %g mm all round" % (BD.FELT_HOLE_D, B.FOOT['tube_od'],
                                                                      (BD.FELT_HOLE_D - B.FOOT['tube_od']) / 2),
        "%g mm short of the right side's inner face" % BD.FELT_OFF_GLUE,
        "%g mm short of the right side's line" % BD.FELT_OFF_GLUE,
        "Keep the felt %g mm off every glue land, the right side's included" % BD.FELT_OFF_GLUE,
        "All six sit %g from a side wall's inner face" % side_gap,
        "the floor feet's tubes reach %.1f above the floor, more than a jobber Ø2 bit (about 49 long) can" % tube_top,
        'a nail thin enough for the grommet\'s bore and at least 75 long',
        "1 mm in from the walls' lines so that no block can stop a wall seating",
        "the strips where the two braces' ends and the right backing block meet it (the corner blocks stand 1 mm clear of it",
        'brace ends and the right backing block, with the faces they meet (the corner blocks stand 1 mm clear of the side',
        'onto four edges and three other faces at once',
        'Take the tape off the seams outside first; the tape on the side\'s edges and faces stays.',
        'Take the tape off the seams outside first. Then take the right side off again',
        'Take the tape off the seams and the right side off',
        'But a foot on the diagonally opposite corner, turned 180°, seats with its pads out past the side and looks right: '
        'only its letters (read them before it goes on) and the tilt check (step 5) catch it',
    ]
    missing = [w for w in want if w not in guide]
    assert not missing, missing
    assert 'five other faces' not in guide and 'two right corner blocks' not in guide and '2 mm short' not in guide
    # README: the braces' router guide needs the large bed too; the feet and the guards in the rebuild block; NumPy 2
    with open(os.path.join(HERE, 'guards_report.json'), encoding='utf-8') as fh:
        size = json.load(fh)['brace_template']['size_mm']
    readme = ' '.join(open(os.path.join(HERE, '..', 'README.md'), encoding='utf-8').read().split())
    assert "The braces' router guide, %g x %g mm, needs the same large bed" % tuple(size[:2]) in readme
    assert '--python build_guards.py' in readme and '--python build_feet.py' in readme and 'NumPy (2.0 or later' in readme


def test_guide_quotes_the_inserts():
    """owner 2026-12-26: threaded inserts wherever a screw went straight into the MDF (the board's six feet, Rw's plate, the tie
    mounts and the right side's 22). The guide's materials, starting holes, depths, screws and counts against box_layout; the
    hole sizes a start from Accu-Components' chart, the off-cut test the rule, as for the M8 E-nut"""
    guide = ' '.join(open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8').read().split())
    m3, m4, c = B.INSERT['M3'], B.INSERT['M4'], B.insert_count()
    chip = sum(len(r[3]) for r in B.screw_rows() if B.screw_kind(r[0], r[1]) == 'chipboard')
    floor_tube = B.board_foot_tube('floor') + B.BOARD['t']
    side, bottom = [next(p for p in B.panels() if p.name == n) for n in ('side_right', 'bottom')]
    assert (side.y0 - bottom.y0, (bottom.y0 + bottom.dy) - (side.y0 + side.dy)) == (B.TB, B.T) == (22.0, 19.0)
    assert side.x0 + side.dx == bottom.x0 + bottom.dx                 # the side's outer face flush with the bottom's edge
    want = [
        # section 2
        '| countersunk socket screw M4 x %g (ISO 10642), for a %g mm hex key | %d |' % (
            B.SIDE_SCREW['l'], B.SIDE_SCREW['key'], c['M4']['right_side']),
        '| threaded insert for wood, M3 x %g, 304 stainless, hex drive (ALL-NUT B063) | %d (%d for the pair) |' % (
            m3['l'], c['M3']['total'], 2 * c['M3']['total']),
        '| threaded insert for wood, M4 x %g, the same | about %d (about %d for the pair) |' % (
            m4['l'], c['M4']['total'], 2 * c['M4']['total']),
        "the right side's %d (section 6), Rw's plate %d and the cable-tie mounts about %d (10.1)" % (
            c['M4']['right_side'], c['M4']['plate'], c['M4']['tie_mounts']),
        '| pan-head machine screw M3 x %g (ISO 7045, cross recess PH1) + M3 washer (ISO 7089, %g thick, Ø%g) | 6 each |' % (
            B.BOARD_SCREW['l'], B.BOARD_SCREW['washer_t'], B.BOARD_SCREW['washer_d']),
        'past the washer (%g) and the grommet (%g), it reaches %g mm into the %g mm insert, its tip inside it' % (
            B.BOARD_SCREW['washer_t'], B.GROMMET['top'] + B.GROMMET['groove'] + B.GROMMET['lower'], B.board_screw_reach(), m3['l']),
        "the floor feet's screws sit %g mm down their 8 mm tubes" % floor_tube,
        '| pan-head machine screw M4 x %g (ISO 7045, PH2) | 4 | plate to the baffle: through the plate (%g) and a spacer (%g), %g mm '
        'into a %g mm M4 insert |' % (B.PLATE_SCREW['l'], B.HEATSINK['t'], B.HEATSINK['standoff'], B.plate_screw_reach(), m4['l']),
        'as long as the mount\'s base is thick plus %g to %g mm' % B.TIE_SCREW['reach'],
        # sections 3 and 5: the bits for the off-cut test, the starting sizes and depths
        'for the threaded inserts Ø%.1f, %.1f and %.1f and Ø%.1f, %.1f and %.1f' % (
            m3['chart'][0], m3['hole_d'], m3['chart'][1], m4['chart'][0], m4['hole_d'], m4['chart'][1]),
        'A drill-driver with an adjustable clutch, for the %d chipboard screws' % chip,
        "Accu-Components' chart for comparable inserts gives %.1f to %.1f for M3 and %.1f to %.1f for M4, so start at Ø%g and Ø%g" % (
            *m3['chart'], *m4['chart'], m3['hole_d'], m4['hole_d']),
        "Each hole is the insert's length plus %g deep" % B.INSERT_PAST,
        "%g for an M3, %g for an M4, %g for the right side's" % (B.insert_depth('M3'), B.insert_depth('M4'), B.side_insert_depth()),
        "countersunk for the M4 x %g's head, Ø%g (ISO 10642)" % (B.SIDE_SCREW['l'], round(B.SIDE_SCREW['head_d'])),
        # 5.5, 6 and 10.1: where each is set
        'drill each Ø%g x %g' % (m3['hole_d'], B.insert_depth('M3')),
        'Ø%g x %g to start (section 5), the bit following the pilot' % (m4['hole_d'], B.side_insert_depth()),
        'through a 19 mm panel each reaches through all %g mm of its insert, through the 22 mm baffle %g into it' % (
            min(s['reach'] for s in B.side_inserts() if s['through'] != 'baffle'),
            [s['reach'] for s in B.side_inserts() if s['through'] == 'baffle'][0]),
        'MDF edges split under an insert:',
        'Drill them Ø%g x %g (or the size your off-cut test settled, section 5), square to the baffle' % (
            m4['hole_d'], B.insert_depth('M4')),
        "Each reaches %g mm into its insert's %g" % (B.plate_screw_reach(), m4['l']),
        "the screw then reaches %g mm into the insert's %g, its tip inside it" % (B.board_screw_reach(), m3['l']),
        # fix round 1 (2026-12-26): each figure is the screw's reach; the builder checks the inserts' threaded length
        '**Check the threaded length.** The guide gives each screw\'s reach into its insert',
        "%g of the M3's %g under the board's feet, %g of the M4's %g under Rw's plate, all %g for the right side's screws through "
        "a 19 mm panel and %g through the baffle, %g to %g for the tie mounts'" % (
            B.board_screw_reach(), m3['l'], B.plate_screw_reach(), m4['l'],
            min(s['reach'] for s in B.side_inserts() if s['through'] != 'baffle'),
            [s['reach'] for s in B.side_inserts() if s['through'] == 'baffle'][0], *B.TIE_SCREW['reach']),
        "Each screw should hold on at least a standard nut's height of thread, %g for M3 and %g for M4 (ISO 4032), and these "
        "lengths do with a socket up to %g deep" % (B.NUT_H['M3'], B.NUT_H['M4'], B.insert_socket_max()),
        "ISO 4032 (hexagon nuts: height %g for M3, %g for M4)" % (B.NUT_H['M3'], B.NUT_H['M4']),
        "Nor does it give the threaded length: each screw length here is from the screw's reach into its insert",
        # fix round 1: the right side's pilots centred, a screw that will not start, a missed board insert, glue-up step 1
        "a self-centring (Vix) bit with a Ø3 drill that reaches 35 deep, or a centring sleeve that fits the Ø4.5 holes",
        "The right side's 22 (next paragraph) are drilled with the self-centring (Vix) bit or through the centring sleeve",
        'If a screw will not start, do not force it',
        # fix round 2: the recovery in an order a builder can follow (board out to drill, in to spot, out to drill, in to check)
        'An insert that misses its foot: take the board out, turn the insert out, drill its hole out Ø8 x 12, glue in a '
        'length of 8 mm hardwood dowel, let it set and cut it flush. Stand the board in its place again and spot the '
        "foot's centre on the dowel with the long Ø2 bit down the tube; take the board out, drill Ø%g x %g at the mark and "
        'set a new insert; stand the board in once more and check that foot again' % (m3['hole_d'], B.insert_depth('M3')),
        "First, before any glue goes on, screw the taped right side to the bottom",
        # fix round 2: where the side stands on the bottom, from the panels as the model places them (the side runs from the
        # baffle's inner face to the back's: TB behind the bottom's front edge, T in front of its back edge, outer faces flush)
        "so that the bottom's right-hand edge and the side's outer face both rest on the bench, flush",
        "its front edge goes %g behind the bottom's front edge and its back edge %g in front of the bottom's back edge" % (
            side.y0 - bottom.y0, (bottom.y0 + bottom.dy) - (side.y0 + side.dy)),
        "A clamp or a helper holds the bottom on its edge until the first screw bites; turn the three M4 x %g in by hand" % (
            B.SIDE_SCREW['l']),
        'Then stand the pair up, the bottom flat on the bench and the side upright on it, and check that the witness lines '
        'across this joint (section 6) meet',
        'two glued panels and %d screws at once' % (
            sum(len(r[3]) for r in B.screw_rows() if r[0] == 'back' and r[1].startswith('side'))
            + sum(len(r[3]) for r in B.screw_rows() if r[0] == 'bottom' and r[1] in ('side_left', 'back'))),
        'with a %g mm hex bit in the drill-driver at its lowest clutch setting, stopped as each head seats' % B.SIDE_SCREW['key'],
        # fix round 1: the tie mounts' inserts set before the board goes in, the chips vacuumed out, the mounts screwed on later
        "**The tie mounts' inserts,** now, with the side off and the board out, so that no chips fall on the wired board",
        'Ø%g x %g (or the size your off-cut test settled, section 5), square to the face' % (m4['hole_d'], B.insert_depth('M4')),
        'Nothing is drilled after this. Vacuum the chips out of every compartment now',
        'the M%g x %g insert set for it at step 5' % (4, m4['l']),
        'in the %g between the upper brace and the top, the back\'s in the %g between the baffle and the back' % (
            B.below_top(B.braces()[0][1]) - B.T, B.ID),
        'in the %g between them' % (B.below_top(B.braces()[0][1]) - B.T),
        # sources
        '<https://de.aliexpress.com/item/1005007131126638.html>', '<https://de.aliexpress.com/item/32867372203.html>',
        '<https://accu-components.com/de/p/505-selftapping-threaded-insert-pilot-hole-size-charts-for-metal-plastic-wood>',
    ]
    missing = [w for w in want if ' '.join(w.split()) not in guide]
    assert not missing, missing
    # the deepest unthreaded socket these lengths allow: Rw's plate screw's 7 less an M4 nut's 3.2 (calibrated 2026-12-26)
    assert B.insert_socket_max() == pytest.approx(B.plate_screw_reach() - B.NUT_H['M4']) == pytest.approx(3.8)
    # every M4 tip inside its insert's hole, every reach above half the insert (box_layout.problems() checks the same)
    assert all(s['reach'] > m4['l'] / 2 and s['tip'] + B.INSERT_PAST <= B.side_insert_depth() for s in B.side_inserts())
    # nothing drives the right side's screws into pilots any more, or a wood screw into the MDF where an insert now is
    for gone in ('into the dry-fit pilots', 'into the same pilots', '3.0 x 20', '3.0 x 12', '4.0 x 25', 'Ø2 x 14', 'Ø3 x 12',
                 # fix round 1: no thread-engagement figures, no drilling after the board is in, no asymmetric bottom rows
                 'takes all 10', 'of thread in', 'Each takes', 'the screw then takes', 'set now through the open side',
                 '20 screws at once', 'which always go in by hand', 'into the left side, and at',
                 # fix round 2: the side cannot be flush with the bottom's front and back edges (319 against 360)
                 'flush at the front and back', 'turn it out, drill its hole out'):
        assert gone not in guide, gone


DOCS = ('docs/box-build.md', 'docs/measuring.md', 'docs/sound-design.md', 'README.md', 'head/README.md')


def test_docs_name_only_files_that_exist():
    """the docs name no file that is gone (plan Task 8: the old boards' STLs and renders, sheets B05b and B12, the two feet
    of 2026-12-25): every print file, picture, PDF or model they name, with its folder or bare, and every sheet B00 to B19,
    is in the repository. A bare name is looked for in the folders that hold such files, and beside the doc"""
    root = os.path.join(HERE, '..')
    folders = ('box', 'head', 'box/print', 'head/print', 'box/drawings', 'box/renders', 'head/renders', 'analysis/charts')
    with_dir = re.compile(r'(?<![\w/])(?:\.\./)*((?:box|head|analysis|docs|datasheets)/[\w./-]+\.(?:png|stl|pdf|glb))')
    rel = re.compile(r'(?<![\w/.])((?:renders|print|drawings|charts)/[\w./-]+\.(?:png|stl|pdf|glb))')
    bare = re.compile(r'(?<![\w/.-])([A-Za-z][\w-]*\.(?:png|stl|pdf|glb))')
    sheet = re.compile(r'\b(B[01]\d[a-z]?)\b')
    sheets = {f.split('_')[0] for f in os.listdir(os.path.join(root, 'box', 'drawings'))}
    missing = []
    for doc in DOCS:
        text = open(os.path.join(root, doc), encoding='utf-8').read()
        here = os.path.dirname(doc)
        missing += [(doc, p) for p in with_dir.findall(text) if not os.path.exists(os.path.join(root, p))]
        missing += [(doc, p) for p in rel.findall(text) if not os.path.exists(os.path.join(root, here, p))]
        missing += [(doc, n) for n in bare.findall(text) if n != 'Z002810.pdf'      # SICA's own file name, in its URL
                    and not any(os.path.exists(os.path.join(root, f, n)) for f in folders + (here,))]
        missing += [(doc, s) for s in sheet.findall(text) if s not in sheets]
    assert not missing, missing


def test_the_tweeter_on_the_printed_feet():
    """owner, 2026-12-24: the tweeter stays at 906 mm; 2026-12-27: "if possible 4 degrees tilted backwards", built by
    shortening the back feet ("shorten the rear ones"), the front ones as tall as at 2 degrees (35.51): 0.6 mm under the 906"""
    assert B.foot_h(True) <= 35.51
    assert B.tweeter_above_floor() == pytest.approx(905.381, abs=0.005)
    assert B.height_for_tweeter() == pytest.approx(774.0, abs=0.01)
    assert abs(B.H - B.height_for_tweeter()) < 0.5                     # H stays the whole millimetre nearest
    # height_for_tweeter inverts tweeter_above_floor, and each mm the box stands higher is a mm off its height (restored from the
    # cones' test: final review, ruling R4)
    assert B.tweeter_above_floor(B.height_for_tweeter()) == pytest.approx(B.TWEETER_ABOVE_FLOOR, abs=1e-6)
    assert B.height_for_tweeter(stand=20.0) - B.height_for_tweeter(stand=21.0) == pytest.approx(1.0, abs=1e-6)


def test_pocket_half_a_millimetre(monkeypatch):
    """spec 9: if a bean squashes 0.5 mm or more, the pockets go 0.5 deep and the feet 0.5 shorter. The guide's recipe edits pocket and
    h_back only: box_layout derives pad_out from pocket on import, so here it is set as box_layout derives it. The holes, bolts and pins
    stay. The guide quotes the recipe's values and the feet's heights and stand-out that follow (final review, C1 and C2)"""
    pocket, h_back = B.FEET['pocket'] - 0.5, B.FEET['h_back'] - 0.5
    assert (pocket, h_back) == pytest.approx((0.5, 14.3))
    monkeypatch.setitem(B.FEET, 'pocket', pocket)
    monkeypatch.setitem(B.FEET, 'h_back', h_back)
    monkeypatch.setitem(B.FEET, 'pad_out', B.L.PAD_T - B.FEET['pocket'])
    assert B.stand_h() == pytest.approx(15.8)
    assert B.tweeter_above_floor() == pytest.approx(905.381, abs=0.005)
    assert B.bolt_head_inside() >= 1.0 and B.pocket_wall() >= 1.5 - 1e-6
    for front in (False, True):
        assert B.FEET['enut_l'] <= B.bolt_past_foot(front) <= B.FEET['bore_depth'] - 0.3 * B.FEET['bore_d']
    assert not B.problems()
    # the guide last, so the numbers above are checked while the guide lags (it is rewritten with the reports, plan Task 8)
    guide = ' '.join(open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8').read().split())
    want = ["set `FEET['pocket']` to %g and `FEET['h_back']` to %g" % (pocket, h_back),
            'the pads stand %g mm out' % B.FEET['pad_out'],
            'feet become %.2f mm (back) and %.2f mm (front) tall' % (B.foot_h(False), B.foot_h(True)),
            'so the box stays %.2f mm up at the back' % B.stand_h()]
    assert not [w for w in want if w not in guide], want
