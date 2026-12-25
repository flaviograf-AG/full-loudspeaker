"""Checks on the gel pads between the Q head and the box top (spec 2026-12-24-q-head-design.md, section 4 and check 10; plan Task 6):
the bean's outline, the seven pads' layout rules at the box widths, a real bean a little off its drawn outline, and the pads' centre
against the head's centre of gravity. The rules are checked with shapely, as the scratch layout study (pads/pad_layout.py) did."""
import math, os, sys
import pytest

HEAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HEAD)
import layout as L                                              # noqa: E402
import numpy as np                                              # noqa: E402
from shapely.geometry import LineString, Polygon, MultiPoint    # noqa: E402

BAFFLE = -116.5195


def test_bean_shape():
    """the owner's bean (caliper photos, 2026-12-24): 95 long, 24 wide at its ends and 17 at its waist, one long side straight on y = 0,
    centred on x = 0, the other dipping in. Area and area centre worked out from the outline formula (2026-12-25): 71 x 20.5 + pi 12^2
    = 1907.9 mm2, its centre 10.78 behind the straight side"""
    b = L.bean_outline()
    assert b.shape == (120, 2)
    p = Polygon(b)
    assert p.is_valid and p.exterior.is_ccw
    assert p.area == pytest.approx(1907.9, abs=1.0)
    assert p.centroid.x == pytest.approx(0.0, abs=1e-9) and p.centroid.y == pytest.approx(10.78, abs=0.05)
    assert b[:, 1].min() == pytest.approx(0.0, abs=1e-12) and (b[:, 0].min(), b[:, 0].max()) == pytest.approx((-47.5, 47.5), abs=0.01)
    chord = lambda x: p.intersection(LineString([(x, -10.0), (x, 40.0)])).length
    assert chord(0.0) == pytest.approx(17.0, abs=0.01)                          # the waist
    assert chord(-35.5) == pytest.approx(24.0, abs=0.01) and chord(35.5) == pytest.approx(24.0, abs=0.01)   # the ends
    assert b[:, 1].max() == pytest.approx(24.0, abs=0.01)
    straight = b[np.abs(b[:, 1]) < 1e-9]                                        # the straight side lies on y = 0, from end cap to end cap
    assert (straight[:, 0].min(), straight[:, 0].max()) == pytest.approx((-35.5, 35.5), abs=1e-9)
    # in place: its straight side BEAN_BACK behind the box front (ruling R23, see layout.BEAN_BACK), so its area centre lies at Y
    # -116.5195 + 4.25 + 10.779 = -101.49 (the spec's -102.5 with the side 3.25 behind)
    bean = [q for q in L.PADS if q.kind == 'bean']
    assert len(bean) == 1 and (bean[0].x, bean[0].y, bean[0].angle_deg) == pytest.approx((0.0, BAFFLE + 4.25, 0.0), abs=1e-4)
    a, cx, cy = L.outline_area_centre(L.pad_outline(bean[0]))
    assert (cx, cy) == pytest.approx((0.0, -101.49), abs=0.05)


def test_outlines_grow_square_to_themselves():
    """the pockets are the pads' outlines plus PAD_CLEAR and the lands the pockets plus LAND_MARGIN, measured square to the outline"""
    for pad in L.PADS:
        base = Polygon(L.pad_outline(pad))
        for g in (L.PAD_CLEAR, L.PAD_CLEAR + L.LAND_MARGIN):
            grown = Polygon(L.pad_outline(pad, g))
            assert grown.is_valid and grown.contains(base)
            # every grown vertex lies g off the pad's outline, and the grown area is the area plus the perimeter times g plus pi g^2
            d = [base.exterior.distance(MultiPoint([tuple(v)]).geoms[0]) for v in L.pad_outline(pad, g)]
            assert min(d) == pytest.approx(g, abs=0.02) and max(d) == pytest.approx(g, abs=0.02), pad.name
            assert grown.area == pytest.approx(base.area + base.length * g + math.pi * g * g, rel=2e-3), pad.name
    ov = [q for q in L.PADS if q.kind == 'oval'][0]
    pk = L.pad_outline(ov._replace(x=0.0, y=0.0, angle_deg=0.0), L.PAD_CLEAR)
    assert (np.ptp(pk[:, 0]), np.ptp(pk[:, 1])) == pytest.approx((32.5, 26.5), abs=1e-9)       # TL v2's 32 long, the owner's 26 wide


def test_pad_layout_at_260():
    assert L.pad_problems(260.0) == []


def test_pad_layout_other_widths():                              # review focus 1: the cuts, and the corner and stud pads, move with W
    """the spec's layout holds from the narrowest box (250) to 266.5 (pad_floor_problems passes 266.5 and refuses 267). From 267 the
    corner ovals, which follow the box's corners outwards, run off the floor: the floor's front edge there is Q's nose, which ends
    at its widest point (x 97.5 at the floor's height), and beyond it the base plate's front at Y -72. The build refuses those
    widths at once (pad_floor_problems)"""
    assert L.pad_problems(250.0) == []
    assert L.pad_problems(265.0) == [] and L.pad_problems(266.5) == []
    for w in (267.0, 270.0, 300.0):                              # 300: the brief's second width, which the build refuses (next test)
        bad = L.pad_problems(w)
        assert [s.split(':')[0] for s in bad] == ['corner_l', 'corner_r'] and all('off the floor' in s for s in bad), bad
        assert L.pad_floor_problems(w) == bad


def test_build_refuses_a_box_too_wide_for_the_corner_pads_at_once(blender):
    """brief Step 4: each width builds or refuses at once. W 300 refuses right after the width rules, before the head is built, and
    says why (an open question for the owner: Task 6 report, concern 1)"""
    import subprocess
    env = dict(os.environ, CH_BOX_W='300')
    r = subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '3', '--python',
                        os.path.join(L.HERE, 'build_closed_head.py')], env=env, capture_output=True, text=True, timeout=180)
    out = r.stdout + r.stderr
    assert r.returncode == 3
    assert 'box width 300.0: the pads do not fit the floor' in out and 'corner_l: its land runs off the floor' in out
    assert 'corner_r: its land runs off the floor' in out and 'SAVED' not in out


def test_bigger_bean_still_fits(monkeypatch):                    # review focus 5: a real bean 1 mm longer and 1 mm wider than drawn
    orig = L.bean_outline
    monkeypatch.setattr(L, 'bean_outline', lambda *a, **k: orig(L=96.0, W=25.0))
    big = Polygon(L.pad_outline([q for q in L.pads(260.0) if q.kind == 'bean'][0]))
    assert big.bounds[2] - big.bounds[0] == pytest.approx(96.0, abs=0.01)       # the monkeypatch reaches the layout's outlines
    assert L.pad_problems(260.0) == []


def test_pad_problems_finds_a_bad_layout(monkeypatch):
    """each rule of check 10 catches the layout that breaks it, and the print pause's band (ruling R23) its own"""
    p = L.pad_problems
    # the bean's straight side where the spec had it (3.25): its pocket's front wall faces the bed within 0.5 mm of the pause
    monkeypatch.setattr(L, 'BEAN_BACK', 3.25)
    assert [s for s in p(260.0) if 'pause' in s and s.startswith('bean')], p(260.0)
    # at 4.0 (R23 as written) the wall is the pocket's, PAD_CLEAR ahead of the straight side: still 0.43 mm from the layer
    monkeypatch.setattr(L, 'BEAN_BACK', 4.0)
    assert [s for s in p(260.0) if 'pause' in s and s.startswith('bean')], p(260.0)
    monkeypatch.setattr(L, 'BEAN_BACK', 4.25)
    assert p(260.0) == []
    # a corner oval 1 mm nearer its cut: its pocket 2 mm inside the MDF's edge, and its land over the cut
    monkeypatch.setattr(L, 'CORNER_PAD_IN', L.CORNER_PAD_IN - 1.0)
    bad = p(260.0)
    assert [s for s in bad if s.startswith('corner_r') and 'MDF' in s] and [s for s in bad if s.startswith('corner_l') and 'floor' in s], bad
    monkeypatch.undo()
    # the stud ovals 12 mm nearer their studs: their lands run onto the holes
    monkeypatch.setattr(L, 'FOOT_PAD_DY', -18.0)
    bad = p(260.0)
    assert [s for s in bad if s.startswith('stud_rr') and 'hole' in s] and [s for s in bad if s.startswith('stud_fl') and 'hole' in s], bad
    monkeypatch.undo()
    # and a centre of gravity far from the pads' centre
    assert [s for s in p(260.0, cg_xy=(0.0, 0.0)) if 'centre of gravity' in s]


def test_pad_problems_pocket_past_the_edge_and_pockets_too_close(monkeypatch):
    """the two branches of check 10 the cases above leave alone (final review 2026-12-25; run, recorded, asserted). The corner ovals
    with their edges on their cuts' edges (CORNER_PAD_IN 0): each pocket runs 0.25 mm past the MDF top's edge, reported in place of
    its distance to the edge, and each land runs off the floor. The corner ovals slid to 15 mm from their cuts' front ends
    (CORNER_PAD_AT 15, 42.75 built): their pockets come 1.88 mm from the bean's, 2.0 wanted. The centre of gravity is given, so the
    report of the last build does not enter, and in the second case it is put under the moved pads' centre, so only the gap speaks"""
    p = L.pad_problems
    monkeypatch.setattr(L, 'CORNER_PAD_IN', 0.0)
    bad = p(260.0, cg_xy=(0.0, -29.95))
    assert [s for s in bad if 'pocket' in s] == ["corner_l: its pocket runs past the MDF top's edge",
                                                 "corner_r: its pocket runs past the MDF top's edge"], bad
    assert len(bad) == 4 and [s.split(':')[0] for s in bad if 'its land runs off the floor' in s] == ['corner_l', 'corner_r'], bad
    monkeypatch.undo()
    monkeypatch.setattr(L, 'CORNER_PAD_AT', 15.0)
    _, cx, cy = L.pads_area_centre()
    assert p(260.0, cg_xy=(cx, cy)) == ['bean and corner_l: their pockets 1.88 mm apart, 2.0 wanted',
                                        'bean and corner_r: their pockets 1.88 mm apart, 2.0 wanted']


def test_pads_centre_on_cg(report):
    """spec section 4 and check 10: the pads' area centre in plan within 15 mm of the head's centre of gravity (the last build's). In
    the scratch layout F it was 7 mm from the flower head's (Y -48.1); the Q head's lies at Y -29.9"""
    a, cx, cy = L.pads_area_centre()
    m = report['mass']
    d = math.hypot(cx - m['cg_x'], cy - m['cg_y'])
    assert d <= L.CG_PAD_MAX == 15.0
    assert cx == pytest.approx(0.0, abs=1e-6) and cy == pytest.approx(-40.740, abs=0.005)
    assert a == pytest.approx(sum(Polygon(L.pad_outline(q)).area for q in L.PADS), rel=1e-9)
    assert a == pytest.approx(6 * math.pi / 4 * 32.0 * 26.0 + 1907.9, abs=5.0)       # the outlines' sampling loses about 3 mm2


def test_support_polygon_holds_the_cg(report):
    """the pads' support polygon (the convex hull of their outlines, layout's own hull checked against shapely's) and the head's
    centre of gravity well inside it: its distance to every edge (the build reports the same in its mass block)"""
    pts = np.vstack([L.pad_outline(q) for q in L.PADS])
    hull = L.convex_hull(pts)
    assert Polygon(hull).area == pytest.approx(MultiPoint([tuple(v) for v in pts]).convex_hull.area, rel=1e-9)
    m = report['mass']
    s = L.support((m['cg_x'], m['cg_y']))
    assert s['inside'] is True and s['cg_min_mm'] >= 20.0
    assert s['cg_min_mm'] == pytest.approx(min(e['cg_mm'] for e in s['edges']))
    assert [e['pads'] for e in s['edges']][0] == ['bean']                       # starting from the bean's straight front side
