"""The MDF box (box_layout.py): its panels, air, braces, holes and checks. Values calibrated by running it first
(2026-12-23), then asserted."""
import itertools
import json
import math
import os
import sys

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
    # with the crossover refit of 2026-12-25 (its parts 0.03 L smaller)
    assert (B.T, B.TB) == (19.0, 22.0)
    assert (B.W, B.D, B.H) == (260.0, 360.0, 771.0)
    assert B.gross_air_l() == pytest.approx(222 * 319 * 733 * 1e-6, abs=1e-6)
    assert B.net_air_l() == pytest.approx(50.15, abs=0.01)
    assert B.height_for(50.0) == pytest.approx(768.9, abs=0.3)          # 769.3 before the refit of 2026-12-25
    # the cuts take only air the blocks already took: per corner the cut's tetrahedron inside the box has legs of 20 mm, all
    # inside the 40 x 40 x 38 block, so the entry is the blocks' own volume
    led = {i: v for i, v, _ in B.displacement_ledger()}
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
    assert got == {('top', 1, 260.0, 360.0, 19.0), ('bottom', 1, 260.0, 360.0, 19.0), ('baffle', 1, 260.0, 733.0, 22.0),
                   ('back', 1, 260.0, 733.0, 19.0), ('side_left', 1, 319.0, 733.0, 19.0), ('side_right', 1, 319.0, 733.0, 19.0),
                   ('brace', 2, 222.0, 319.0, 19.0), ('corner block', 8, 60.0, 60.0, 19.0), ('backing block', 4, 40.0, 40.0, 19.0)}


def test_cutting_plan_fits_one_sheet():
    """the pair's 19 mm parts on one 2440 x 1220 sheet, none overlapping (kerf between)"""
    parts = BD.cutting_layout()
    assert len(parts) == 14                        # 4 sides, 2 backs, 4 caps, 4 braces
    for _, x, y, w, h in parts:
        assert x >= 0 and y >= 0 and x + w <= 2440 and y + h <= 1220
    for (_, x1, y1, w1, h1), (_, x2, y2, w2, h2) in itertools.combinations(parts, 2):
        assert x1 + w1 + BD.KERF <= x2 + 1e-9 or x2 + w2 + BD.KERF <= x1 + 1e-9 or \
            y1 + h1 + BD.KERF <= y2 + 1e-9 or y2 + h2 + BD.KERF <= y1 + 1e-9


def test_drivers_and_braces():
    r = B.report()
    assert r['woofer']['centre_below_top'] == pytest.approx(137.0, abs=0.01)          # 192 until the Q head
    assert r['radiators']['centre_below_top'] == pytest.approx(433.5, abs=0.01)
    assert r['radiators']['centre_from_front'] == pytest.approx(181.5, abs=0.01)
    assert [b['top_below_top'] for b in r['braces']] == pytest.approx([303.5, 544.5], abs=0.01)
    # the upper brace stays where it was while the woofer moved 55 mm up: its lowest T-nut flanges now clear it by 57.3 mm (2.34
    # with the woofer 192 under the top; review 2026-12-24 wanted 2)
    assert B.lowest_woofer_tnut_flange_z() - B.braces()[0][1] == pytest.approx(57.34, abs=0.01)
    assert B.brace_window() == (152.0, 249.0)
    assert r['radiators']['gap_between_mm'] == pytest.approx(123.2, abs=0.1)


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
    flanges 0.5 mm off its frame (build_guards ANCHOR_GAP), their holes 17.0 off its cut-out. The report written for the woofer
    55 mm lower (sockets at (+-101.98, 262.01) and (0, 66.10)) put the two upper flanges 20.7 mm onto the frame and passed:
    problems() now catches a stale report"""
    g = B.guard_socket_clearances()
    assert g['frame_mm'] == pytest.approx(0.5, abs=0.01)
    assert g['cutout_mm'] == pytest.approx(17.0, abs=0.01)
    assert g['off_circle_mm'] <= 0.01
    stale = dict(B.guards(), woofer=[(-101.984, 262.012), (101.984, 262.012), (0.0, 66.101)])
    monkeypatch.setattr(B, 'guards', lambda: stale)
    g = B.guard_socket_clearances()
    assert g['frame_mm'] == pytest.approx(-20.70, abs=0.01) and g['off_circle_mm'] == pytest.approx(55.00, abs=0.01)   # the lower one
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


def test_printed_feet_on_the_corner_blocks():
    """owner, 2026-12-25: printed pedestal feet on two bean gel pads each, M8 bolts into the E-nuts, a steel pin against turning
    (spec docs/superpowers/specs/2026-12-25-printed-feet-design.md, 5.3-5.4)"""
    assert sorted((round(B.from_left(x), 1), round(B.from_front(y), 1)) for x, y in B.feet_xy()) == \
        [(51.0, 52.0), (51.0, 311.0), (209.0, 52.0), (209.0, 311.0)]
    assert sorted((round(B.from_left(x), 1), round(B.from_front(y), 1)) for x, y in B.pin_xy()) == \
        [(51.0, 72.0), (51.0, 331.0), (209.0, 72.0), (209.0, 331.0)]
    # the corner blocks over them, each in an inner corner of the floor (where B03 dashes them and build_box.py puts them), and
    # their air in the ledger (restored from the cones' test: final review, ruling R4)
    assert sorted((round(B.from_left(x), 1), round(B.from_front(y), 1)) for x, y in B.corner_blocks_xy()) == \
        [(49.0, 52.0), (49.0, 311.0), (211.0, 52.0), (211.0, 311.0)]
    led = {i: v for i, v, _ in B.displacement_ledger()}
    assert led['corner blocks under the feet'] == pytest.approx(4 * 2 * 19 * 60 * 60 * 1e-6)
    bottom = [h for h in B.holes() if h.panel == 'bottom']
    assert sorted((h.d, h.depth) for h in bottom) == [(6.5, 11.0)] * 4 + [(9.0, 32.0)] * 4 + [(11.0, 20.0)] * 4
    assert B.feet_span() == pytest.approx(259.0)
    assert B.tilt_front_out() == pytest.approx(9.044, abs=0.001)
    assert (B.foot_h(False), B.foot_h(True)) == pytest.approx((29.0, 38.044), abs=0.001)
    assert B.FEET['pad_out'] == pytest.approx(B.L.PAD_T - B.FEET['pocket'])
    assert B.stand_h() == pytest.approx(30.0)
    assert (B.bolt_past_foot(False), B.bolt_past_foot(True)) == pytest.approx((20.25, 21.206), abs=0.001)
    for front in (False, True):                                       # the E-nut's full 20, the tip inside the bore, past its point
        assert B.FEET['enut_l'] <= B.bolt_past_foot(front) <= B.FEET['bore_depth'] - 0.3 * B.FEET['bore_d']
    assert B.pocket_wall() == pytest.approx(1.5, abs=1e-6)
    assert B.bolt_head_inside() == pytest.approx(1.023, abs=0.001) and B.bolt_head_inside() >= 1.0
    assert B.foot_tip_x() == pytest.approx(126.5)                      # where the pads put the tipping edge (the foot's x 79 + half a bean's length 47.5)
    assert not [p for p in B.problems() if 'foot' in p or 'feet' in p or 'pin' in p]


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


def test_board_feet():
    feet = B.board_feet()
    assert len(feet) == 8
    assert sorted({n for n, _, _ in feet}) == ['C', 'W']
    # placed from the inner top, so a change of height leaves them where they are
    assert {n: b['top_below_inner_top'] for n, b in B.BOARDS.items()} == {'W': 170.5, 'C': 15.0}
    assert {n: b['bottom_from_bottom'] for n, b in B.BOARDS.items()} == {'W': 475.5, 'C': 593.0}
    pilots = [h for h in B.holes() if h.panel == 'back' and h.what.startswith('board ')]
    assert sorted({round(B.from_bottom(h.z) - B.T, 1) for h in pilots}) == [466.5, 552.5, 584.0, 708.0]   # B05b, v on the back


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
    assert len(joints) == 12 and len(braces) == 6
    for through, into, along, pos in joints:
        assert pos[0] >= B.SCREW['edge'] - 1e-9 and len(pos) >= 2
        assert max(b - a for a, b in zip(pos, pos[1:])) <= B.SCREW['pitch'] + 1e-9
    # the corner cuts end three joints at the top's front corners: their screws keep 40 mm from where the cut crosses the row on
    # the face they go in from (it ran through the screws at 40 and 220 into the baffle, 62 into the sides, and the baffle's top
    # pair at 693), so the saw meets none
    at = {(r[0], r[1]): r[3] for r in joints}
    assert at[('top', 'baffle')] == [109.0, 151.0]                  # the cut crosses the row at 69 and 191 from the left
    assert at[('top', 'side_left')] == at[('top', 'side_right')] == [88.5, 183.8, 279.0]          # at 48.5 along the side
    assert at[('baffle', 'side_left')] == at[('baffle', 'side_right')] == [40.0, 160.3, 280.6, 400.9, 521.2, 641.5]   # 681.5
    assert at[('bottom', 'baffle')] == at[('top', 'back')] == [40.0, 130.0, 220.0]                # no cut: as before
    assert at[('back', 'side_left')][-1] == 693.0
    assert sum(len(r[3]) for r in rows) == 59                     # 60 before the cuts
    assert all(r[0] != 'baffle' for r in braces)                      # the show face: no screws into the braces
    assert sorted(p for r in braces if r[0] == 'back' for p in r[3]) == [40.0, 40.0, 182.0, 182.0]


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
        'at 51 and 209 from the left edge and at 52 and 311 from the front edge',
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
        '| %d | panel joints (%d) and braces (12)' % (sum(len(r[3]) for r in B.screw_rows()),
                                                       sum(len(r[3]) for r in B.screw_rows() if not r[1].startswith('brace'))),
    ]
    # the joints' screw rows, as the guide lists them panel by panel (fix round 1, 2026-12-25: the back's heights were given as
    # "the same as the baffle's" after the corner cuts had shortened the baffle's rows only). Both sides of each row must agree:
    # the guide gives one list for "each side edge"
    rows = {(r[0], r[1]): r[3] for r in B.screw_rows()}
    listed = lambda ps: ', '.join(g(p) for p in ps[:-1]) + ' and ' + g(ps[-1])
    for face in ('baffle', 'back'):
        for side in ('side_left', 'side_right'):
            want.append('%s from each side edge, at %s from the bottom edge' % (g(B.T / 2), listed(rows[(face, side)])))
    want.append('into the baffle: %s from the front edge, at %s from the left edge' % (g(B.TB / 2), listed(rows[('top', 'baffle')])))
    want.append('into the back: %s from the back edge, at %s from the left edge' % (g(B.T / 2), listed(rows[('top', 'back')])))
    for side in ('side_left', 'side_right'):
        want.append('into the sides: %s from each side edge, at %s from the front edge' % (
            g(B.T / 2), listed([p + B.TB for p in rows[('top', side)]])))
        want.append('back %s from the back edge, each at %s from the left edge; into the sides %s from each side edge, at %s from the '
                    'front edge' % (g(B.T / 2), listed(rows[('bottom', 'back')]), g(B.T / 2), listed([p + B.TB for p in rows[('bottom', side)]])))
    want.append('into the baffle %s from the front edge and into the' % g(B.TB / 2))
    assert rows[('bottom', 'baffle')] == rows[('bottom', 'back')]        # the guide's "each at"
    want.append('screw through it into all four walls (%d screws)' % sum(len(r) for (a, _), r in rows.items() if a == 'top'))
    for side_h in [h for h in B.holes() if h.panel == 'side_right' and 'T-nut' in h.what]:
        want.append('(%s, %s)' % (g(side_h.y - B.Y0 - B.TB), g(B.from_bottom(side_h.z) - B.T)))
    for baffle_h in [h for h in B.holes() if h.panel == 'baffle' and ('T-nut' in h.what or 'woofer guard' in h.what)]:
        want.append('(%s, %s)' % (g(baffle_h.x + B.W / 2), g(B.from_bottom(baffle_h.z) - B.T)))
    with open(os.path.join(HERE, 'board_report.json'), encoding='utf-8') as fh:
        boards = json.load(fh)
    for n in ('W', 'C'):
        want.append('%g g' % round(boards[n]['mass_g_petg']))
    with open(os.path.join(HERE, '..', 'head', 'closed_head_report.json'), encoding='utf-8') as fh:
        want.append('the head %.1f kg' % json.load(fh)['mass']['total_kg'])      # the feet's load (final review, C7)
    flat = ' '.join(guide.split())                                  # the guide wraps its lines
    missing = [w for w in want if ' '.join(w.split()) not in flat]
    assert not missing, missing


def test_the_tweeter_on_the_printed_feet():
    """owner, 2026-12-24: the tweeter stays at 906 mm; the printed feet hold the box 30.0 up at the back, as 771 assumed"""
    assert B.tweeter_above_floor() == pytest.approx(906.236, abs=0.005)
    assert B.height_for_tweeter() == pytest.approx(770.764, abs=0.01)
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
    monkeypatch.setitem(B.FEET, 'pocket', pocket)
    monkeypatch.setitem(B.FEET, 'h_back', h_back)
    monkeypatch.setitem(B.FEET, 'pad_out', B.L.PAD_T - B.FEET['pocket'])
    guide = ' '.join(open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8').read().split())
    want = ["set `FEET['pocket']` to %g and `FEET['h_back']` to %g" % (pocket, h_back),
            'the pads stand %g mm out' % B.FEET['pad_out'],
            'feet become %.2f mm (back) and %.2f mm (front) tall' % (B.foot_h(False), B.foot_h(True))]
    assert not [w for w in want if w not in guide], want
    assert B.stand_h() == pytest.approx(30.0)
    assert B.tweeter_above_floor() == pytest.approx(906.236, abs=0.005)
    assert B.bolt_head_inside() >= 1.0 and B.pocket_wall() >= 1.5 - 1e-6
    for front in (False, True):
        assert B.FEET['enut_l'] <= B.bolt_past_foot(front) <= B.FEET['bore_depth'] - 0.3 * B.FEET['bore_d']
    assert not B.problems()
