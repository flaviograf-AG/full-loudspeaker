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
    # 750, then 760 for the corner blocks under the feet, then 771 for the owner's 19 mm walls (2026-12-23)
    assert (B.T, B.TB) == (19.0, 22.0)
    assert (B.W, B.D, B.H) == (260.0, 360.0, 771.0)
    assert B.gross_air_l() == pytest.approx(222 * 319 * 733 * 1e-6, abs=1e-6)
    assert B.net_air_l() == pytest.approx(50.05, abs=0.01)
    assert B.height_for(50.0) == pytest.approx(770.3, abs=0.3)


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
                   ('brace', 2, 222.0, 319.0, 19.0), ('corner block', 8, 60.0, 60.0, 19.0)}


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
    assert r['woofer']['centre_below_top'] == pytest.approx(192.0, abs=0.01)
    assert r['radiators']['centre_below_top'] == pytest.approx(433.5, abs=0.01)
    assert r['radiators']['centre_from_front'] == pytest.approx(181.5, abs=0.01)
    assert [b['top_below_top'] for b in r['braces']] == pytest.approx([303.5, 544.5], abs=0.01)
    # the upper brace clears the woofer's lowest T-nut flanges by 2 mm (review 2026-12-24: they overlapped it by 0.66)
    assert B.lowest_woofer_tnut_flange_z() - B.braces()[0][1] == pytest.approx(2.34, abs=0.01)
    assert B.brace_window() == (152.0, 249.0)
    assert r['radiators']['gap_between_mm'] == pytest.approx(123.2, abs=0.1)


def test_holes_follow_the_head_and_the_guards():
    hs = B.holes()
    cable = [h for h in hs if h.panel == 'top' and h.what.startswith('cable hole')]
    assert len(cable) == 1 and cable[0].d == 12.0
    assert B.from_front(cable[0].y) == pytest.approx(280.26, abs=0.01)
    studs = sorted((round(B.from_left(h.x), 2), round(B.from_front(h.y), 2)) for h in hs if 'head stud' in h.what)
    assert studs == [(30.0, 115.26), (30.0, 205.26), (230.0, 115.26), (230.0, 205.26)]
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


def test_feet_on_the_corner_blocks():
    """owner: rubber-metal buffers Ø50 x 30 over two 19 mm squares 60 x 60 per corner; (2026-12-24) M8 x 20 E-nuts and a 2 deg
    backward tilt, the back feet fully in, the front feet out by the actual span x tan 2 deg"""
    assert sorted((round(B.from_left(x), 1), round(B.from_front(y), 1)) for x, y in B.feet_xy()) == \
        [(49.0, 52.0), (49.0, 311.0), (211.0, 52.0), (211.0, 311.0)]
    feet = [h for h in B.holes() if h.panel == 'bottom']
    assert sorted((h.d, h.depth) for h in feet) == [(9.0, 32.0)] * 4 + [(11.0, 20.0)] * 4
    stack = B.T + B.CORNER_BLOCK['layers'] * B.CORNER_BLOCK['t']
    assert stack - B.FEET['bore_depth'] == pytest.approx(25.0)      # the stud's bore ends 25 mm under the blocks' top
    assert B.FEET['bore_depth'] - 0.3 * B.FEET['stud_clear_d'] >= 28.0 + 1.0   # a 28 mm stud fully in, past the drill point
    assert B.feet_span() == pytest.approx(259.0)
    assert B.tilt_front_out() == pytest.approx(9.04, abs=0.01)       # 259 x tan 2 deg (the owner's 300 would need 10.5)
    assert B.front_engaged() == pytest.approx(10.96, abs=0.01)
    led = {i: v for i, v, _ in B.displacement_ledger()}
    assert led['corner blocks under the feet'] == pytest.approx(4 * 2 * 19 * 60 * 60 * 1e-6)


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
        assert pos[0] == pytest.approx(B.SCREW['edge']) and len(pos) >= 3
        assert max(b - a for a, b in zip(pos, pos[1:])) <= B.SCREW['pitch'] + 1e-9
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
        'Ø%g, %g deep: through the bottom' % (B.FEET['stud_clear_d'], B.FEET['bore_depth']),
        'Ø%g, %g deep: the E-nut\'s bore' % (B.FEET['enut_drill'], B.FEET['enut_l']),
        'until %.1f mm of stud shows' % B.tilt_front_out(),
        '%g mm of thread stays in the E-nut' % round(B.front_engaged()),
        'is %g Hz' % round(min(f for *_, f in B.panel_spans())),
    ]
    for side_h in [h for h in B.holes() if h.panel == 'side_right' and 'T-nut' in h.what]:
        want.append('(%s, %s)' % (g(side_h.y - B.Y0 - B.TB), g(B.from_bottom(side_h.z) - B.T)))
    with open(os.path.join(HERE, 'board_report.json'), encoding='utf-8') as fh:
        boards = json.load(fh)
    for n in ('W', 'C'):
        want.append('%g g' % round(boards[n]['mass_g_petg']))
    flat = ' '.join(guide.split())                                  # the guide wraps its lines
    missing = [w for w in want if ' '.join(w.split()) not in flat]
    assert not missing, missing
