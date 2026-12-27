"""The printed crossover board (board_layout.py; one board since 2026-12-26, spec 5.2): every stocked part placed once,
nothing over anything, coils apart or at right angles and clear of Rw's plate, feet reachable, the board where
box_layout.py puts it, face up on the floor of the bottom compartment."""
import copy
import math
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import board_layout as BL                                             # noqa: E402
import box_layout as B                                                # noqa: E402


@pytest.fixture(scope='module')
def lay():
    return BL.layout()


def test_no_problems(lay):
    assert BL.problems(lay) == []


def test_every_part_once(lay):
    placed = sorted(p['id'] for d in lay.values() for p in d['parts'])
    want = sorted(it['id'] for it in BL.items() if it['family'] != 'resistor_50w')
    assert placed == want
    assert len(placed) == 11                       # 12 stocked parts (2026-12-27), the 50 W resistor on the heat sink plate
    assert list(lay) == ['X']


def test_text_inside_each_outline(lay):
    for d in lay.values():
        for p in d['parts']:
            assert p['footprint'].buffer(-1.0).contains(p['text_poly']), p['id']


def test_coils_by_hand(lay):
    """the four coils placed by hand on the one board (spec 5.2: their spacing and axes matter), with no problem (the
    outline, Rw's plate, COIL_FAR / COIL_GAP); the iron coil L1 next to a foot, its centre within 50 of it"""
    coils = {p['id']: p for p in lay['X']['parts'] if p['family'].endswith('coil')}
    assert sorted(coils) == ['L1', 'L2', 'L3', 'L4']
    assert all(BL.PLACE[c][0] == 'X' and BL.PLACE[c][1] in ('n', 'u', 'v') for c in coils)
    assert BL.problems(lay) == []
    assert min(math.dist(coils['L1']['centre'], f) for f in lay['X']['feet']) <= 50.0


def test_coil_near_the_plate_is_caught(lay):
    """Review Focus 4: the plate stands on the baffle, the coils lie on the board. L4 lying front to back at the board's
    front edge (its front 15 in from the edge, the plate's inner face 23 in front of the edge) is 38 mm from the plate in
    3D, and problems() says so; 13 mm further back (51 from it) it is not named"""
    it = next(i for i in BL.items() if i['id'] == 'L4')
    for v, caught in ((20.0, True), (33.0, False)):
        d = dict(lay['X'], parts=[p if p['id'] != 'L4' else BL.make_part(it, ('X', 'v', (105.0, v))) for p in lay['X']['parts']])
        probs = [p for p in BL.problems({'X': d}) if 'heat sink plate' in p]
        assert probs == (['L4: 38 mm from the heat sink plate (50 wanted)'] if caught else []), (v, probs)


def test_board_where_the_box_has_it(lay):
    """one board, keyed 'X', the size box_layout gives it; its six feet (four on the blocks, two on the floor) where
    box_layout puts them; board coordinates u across from its left edge, v from its front edge, the face up"""
    d = lay['X']
    assert list(lay) == ['X']
    assert (d['w'], d['h']) == B.XBOARD['size']
    feet = B.board_feet()
    assert len(d['feet']) == 6 and d['feet_on'] == [on for _, _, on in feet]
    for (u, v), (x, y, _) in zip(d['feet'], feet):
        assert BL.to_box('X', u, v)[:2] == pytest.approx((x, y))
    bb = B.board_box()
    assert BL.to_box('X', 0, 0)[2] == bb['z_face']
    assert BL.to_box('X', 0, 0) == pytest.approx((bb['x0'], bb['y0'], bb['z_face']))
    assert BL.to_box('X', d['w'], d['h'], 5.0) == pytest.approx((bb['x1'], bb['y1'], bb['z_face'] + 5.0))
    it = next(i for i in BL.items() if i['id'] == 'L3')
    assert [BL.geometry(it, ('X', a, (100.0, 100.0)))[2] for a in 'nuv'] == ['Z', 'X', 'Y']


def test_wire_holes_where_the_wires_come(lay):
    """spec 5.2: the input at the back edge facing the posts, the driver outputs at the back edge in the middle, where
    their wires come down (x 0); the RW pair at the front edge, under Rw's plate. Each pair's holes side by side"""
    d = lay['X']
    mid = d['w'] / 2
    back = {w['label']: w for w in d['wires'] if w['label'] != 'RW'}
    rz = [w for w in d['wires'] if w['label'] == 'RW']
    assert len(back) == 8 and len(rz) == 2
    assert all(w['v'] >= d['h'] - 12 for w in back.values()) and all(w['v'] <= 12 for w in rz)
    drivers = [w['u'] for k, w in back.items() if not k.startswith('IN')]
    assert (min(drivers) + max(drivers)) / 2 == pytest.approx(mid)
    assert all(abs(back[k]['u'] - mid) <= 40 for k in ('IN+', 'IN-'))
    order = [k for k, _ in sorted(back.items(), key=lambda t: t[1]['u'])]
    for a, c in (('IN+', 'IN-'), ('WOOF+', 'WOOF-'), ('W+', 'W-'), ('T+', 'T-')):
        assert abs(order.index(a) - order.index(c)) == 1, order


def test_feet_stand_off_the_panel():
    """grommet's lower flange 3 + groove 1.6 + the tube above the tab 12: the board's back 16.6 mm off the MDF, the
    rim 8 mm deep leaves 8.6 mm for the wiring under it"""
    assert B.BOARD_FEET_STANDOFF == pytest.approx(16.6)
    assert B.BOARD_FEET_STANDOFF - BL.RIM_H == pytest.approx(8.6)


@pytest.fixture(scope='module')
def built():
    """box/board_report.json, written by build_board.py (Blender)"""
    import json
    with open(os.path.join(HERE, 'board_report.json'), encoding='utf-8') as fh:
        return json.load(fh)


def test_printed_board_is_closed_and_marked(built):
    """the one board as printed (spec 5.2): 210 x 250, plate 4 + the floor feet's tube 50 + tab 1.6 high; two leads a part
    (11 parts); two tie slots a coil or capacitor (9), none for the 20 W resistors (Rm, Rt), which stand off the board on
    their leads (2026-12-25); ten wire holes; six feet, the four on the corner blocks with tubes 12 long, the two on the
    floor 50 (B.board_foot_tube), in board_layout.json's order. The two old boards' files are gone"""
    assert 'X' in built and not {'W', 'C'} & set(built)
    b = built['X']
    assert b['nonmanifold'] == 0
    assert b['size_mm'] == [210.0, 250.0, 55.6]
    assert b['marks_share'] == pytest.approx(1.0, abs=0.01)        # every mark cut to its full 0.6 mm depth
    assert b['lead_holes'] == 22 and b['tie_slots'] == 18 and b['wire_holes'] == 10 and b['feet'] == 6
    on = [f[2] for f in B.board_feet()]
    assert b['foot_tubes_mm'] == [B.board_foot_tube(o) for o in on] == [12.0] * 4 + [50.0] * 2
    pr = os.path.join(HERE, 'print')
    assert os.path.exists(os.path.join(pr, 'XB_BoardX.stl'))
    assert not any(os.path.exists(os.path.join(pr, 'XB_Board%s.stl' % k)) for k in 'WC')


def test_grommet_test_tab(built):
    t = built['test_tab']
    assert t['holes_mm'] == [3.6, 3.8, 4.0] and t['tab_t'] == 1.6 and t['nonmanifold'] == 0


# --- the joints (2026-12-25): the circuit, the drivers' polarity, the routes under the boards, the guide's tables -------

def ladder(steps, hot, cold, nets, gnd):
    """the nets of one ladder section (analysis/system.py networks_a), from the input node IN+: a series part opens a
    new node, a shunt chain runs from the node through its parts to ground; the load across the last node and ground"""
    cur = 'IN+'
    for kind, parts in steps:
        if kind == 'series':
            nets[cur].add(parts[0])
            cur = 'n%d' % len(nets)
            nets[cur] = {parts[0]}
        else:
            nets[cur].add(parts[0])
            for a, c in zip(parts[:-1], parts[1:]):
                nets['n%d' % len(nets)] = {a, c}
            gnd.add(parts[-1])
    nets[cur].add(hot)
    gnd.add(cold)


# networks_a (analysis/system.py), transcribed: each branch's steps in order. test_ladders_are_networks_a reads the same
# steps off networks_a itself, so a change there fails until this table and the boards follow it.
STEPS = {
    'W': [('series', ['L1']), ('series', ['RW']), ('shunt', ['C1'])],
    'M': [('series', ['Rm']), ('series', ['C2']), ('shunt', ['L2']), ('series', ['L3']), ('shunt', ['C3'])],
    'T': [('series', ['Rt']), ('series', ['C4']), ('shunt', ['L4']), ('series', ['C5'])],
}
X_NAMES = ['L1', 'C1', 'C2', 'L2', 'L3', 'C3', 'Rm', 'Rt', 'C4', 'L4', 'C5', 'Rw']   # networks_a's x, in order


def test_ladders_are_networks_a():
    """networks_a's three branches have STEPS' kinds in STEPS' order, and each part's value moves the step STEPS puts it
    in and no other (each of the 12 values raised 10 % in turn, the steps' impedances compared at 10 Hz and 1 kHz)"""
    import numpy as np
    sys.path.insert(0, os.path.join(HERE, '..', 'analysis'))
    import system
    f = np.array([10.0, 1000.0])
    base = system.networks_a(system.X0)
    assert [[k for k, _ in br] for br in base] == [[k for k, _ in STEPS[b]] for b in ('W', 'M', 'T')]
    want = {('RW' if n == 'Rw' else n): (bi, si) for bi, b in enumerate(('W', 'M', 'T'))
            for si, (_, parts) in enumerate(STEPS[b]) for n in parts}
    for i, name in enumerate(X_NAMES):
        x = list(system.X0)
        x[i] *= 1.1
        moved = [(bi, si) for bi, br in enumerate(system.networks_a(x)) for si, (_, z) in enumerate(br)
                 if not np.allclose(z(f), base[bi][si][1](f))]
        assert moved == [want['RW' if name == 'Rw' else name]], name


def expected_joints():
    """The joints that STEPS make: woofer L1 and Rw series, C1 shunt; mid Rm, C2 series, L2 shunt, L3 series, C3 shunt; tweeter Rt, C4 series,
    L4 shunt, C5 series. Each driver's hot side by the fit's polarity (parts_bom.json rounded.pol: woofer, mid,
    tweeter): + for 1, - for -1. Rw is off the board: its two wires are the RW holes."""
    import json
    with open(os.path.join(HERE, '..', 'analysis', 'parts_bom.json'), encoding='utf-8') as fh:
        pol = json.load(fh)['rounded']['pol']
    assert pol == [1, -1, -1]                     # the coax reversed (docs/sound-design.md); if the fit flips one, rewire
    ends = lambda term, p: (term + '+', term + '-') if p == 1 else (term + '-', term + '+')
    nets, gnd = {'IN+': {'IN+'}}, {'IN-'}         # one board: the three sections share the input node and the ground
    ladder(STEPS['W'], *ends('WOOF', pol[0]), nets, gnd)
    ladder(STEPS['M'], *ends('W', pol[1]), nets, gnd)
    ladder(STEPS['T'], *ends('T', pol[2]), nets, gnd)
    return {frozenset(v) for v in nets.values()} | {frozenset(gnd)}


def test_joints_are_the_network():
    """the union of networks_a's ladders, both input nodes merged into 'in' and both grounds into 'gnd'"""
    assert list(BL.JOINTS) == ['X']
    got = [frozenset(m) for _, m in BL.JOINTS['X']]
    assert len(got) == len(set(got))
    assert set(got) == expected_joints()
    j = dict(BL.JOINTS['X'])
    assert j['in'] == ('IN+', 'L1', 'Rm', 'Rt')
    assert j['gnd'] == ('C1', 'WOOF-', 'IN-', 'L2', 'C3', 'L4', 'W+', 'T+')


def test_drivers_polarity(lay):
    """the woofer's hot joint ends at WOOF+; the coax's mid and tweeter hot joints at its - terminals (W-, T-); the note
    that says the reversal is meant sits by the W and T holes"""
    j = dict(BL.JOINTS['X'])
    assert 'WOOF+' in j['W2'] and 'RW' in j['W2'] and j['W1'] == ('L1', 'RW')
    assert 'W-' in j['M3'] and 'L3' in j['M3']
    assert 'T-' in j['T3'] and 'C5' in j['T3']
    assert {'IN-', 'WOOF-', 'W+', 'T+'} <= set(j['gnd'])
    text, (u, v), _ = BL.NOTES['X']
    assert text == 'REVERSED ON PURPOSE'
    wt = [w for w in lay['X']['wires'] if w['label'] in ('W+', 'W-', 'T+', 'T-')]
    assert min(w['u'] for w in wt) <= u <= max(w['u'] for w in wt)
    assert 0 < min(w['v'] for w in wt) - v <= 20.0


def test_every_lead_and_hole_in_one_joint(lay):
    d = lay['X']
    members = [m for _, ms in BL.JOINTS['X'] for m in ms]
    for p in d['parts']:                           # each part's two leads: in two joints
        assert members.count(p['id']) == 2, p['id']
    holes = sorted(w['label'] for w in d['wires'])
    assert holes == sorted(m for m in members if m not in {p['id'] for p in d['parts']})
    assert holes == sorted(['IN+', 'IN-', 'WOOF+', 'WOOF-', 'RW', 'RW', 'W+', 'W-', 'T+', 'T-'])


def test_post_wire():
    """one pair from the binding posts' studs (their inner ends; red + on the left seen from the front) to the IN+ and
    IN- holes: the longer straight distance + 0.1 m, rounded up to 0.05 m"""
    holes = {w[1]: BL.to_box(w[0], w[2], w[3]) for w in BL.WIRES if w[1] in ('IN+', 'IN-')}
    posts = sorted((h for h in B.holes() if h.what == 'binding post'), key=lambda h: h.x)
    far = max(math.dist((h.x, h.y - B.POST_STUD, h.z), holes[k]) for h, k in zip(posts, ('IN+', 'IN-')))
    assert isinstance(BL.POST_WIRE_M, float)
    assert BL.POST_WIRE_M == pytest.approx(math.ceil(round((far / 1000.0 + 0.1) / 0.05, 9)) * 0.05)


# --- the wires that leave the board (spec 5.2, "lengths from the model") and the wiring sheets (board_wiring.py) -------

def far_ends():
    """each wire's far end, head coordinates, by its hole's label: the posts' studs' inner ends (red + on the left, x
    -12.5, to IN+); the woofer's + and - terminals (board_wiring's, from SB's STEP model, checked in test_wire_lengths);
    Rw's tag at the
    nearer end of its body, on the body's middle; the top's cable hole on the top's outer face"""
    import board_wiring as BW
    posts = sorted((h for h in B.holes() if h.what == 'binding post'), key=lambda h: h.x)
    stud = lambda h: (h.x, h.y - B.POST_STUD, h.z)
    (rx0, ry0, rz0), (rx1, ry1, rz1) = B.rw_box()
    cable = next(h for h in B.holes() if h.panel == 'top' and h.what.startswith('cable hole'))
    term = BW.woofer_terminals()
    ends = {'IN+': [stud(posts[0])], 'IN-': [stud(posts[1])], 'WOOF+': [term['+']], 'WOOF-': [term['-']], 'RW': [(rx0, (ry0 + ry1) / 2, (rz0 + rz1) / 2), (rx1, (ry0 + ry1) / 2, (rz0 + rz1) / 2)]}
    for lab in ('W+', 'W-', 'T+', 'T-'):
        ends[lab] = [(cable.x, cable.y, cable.z)]
    return ends


RUNS = {'post_pair': ('IN+', 'IN-'), 'woofer_pair': ('WOOF+', 'WOOF-'), 'rw_pair': ('RW',), 'coax_cords': ('W+', 'W-', 'T+', 'T-')}


def test_wire_lengths():
    """board_wiring.wire_lengths_m(): the four runs, each the longest modelled wire of it + 0.1 m, rounded up to 0.05 m.
    Each modelled wire runs from its hole on the board's face to its far end; the woofer's pair and the coax's cords up the
    back wall through both braces' Ø16 holes. Each length at least the straight distance between the ends and at most
    0.3 m more; the post pair the one board_layout.json gives, and short (spec 5.2: about 0.2 m)"""
    import json
    import board_wiring as BW
    got = BW.wire_lengths_m()
    assert list(got) == list(RUNS)
    runs = BW.wire_runs()
    assert list(runs) == list(RUNS)
    holes = {}
    for b, lab, u, v in BL.WIRES:
        holes.setdefault(lab, []).append(BL.to_box(b, u, v))
    ends = far_ends()
    wx, wy = B.wire_hole_xy()
    for key, labs in RUNS.items():
        assert sorted(lab for lab, _ in runs[key]) == sorted(lab for lab in labs for _ in holes[lab]), key
        straight, longest, starts = 0.0, 0.0, set()
        for lab, pts in runs[key]:
            start = min(holes[lab], key=lambda q: math.dist(q, pts[0]))
            assert pts[0] == pytest.approx(start) and start not in starts, (key, lab)
            starts.add(start)
            end = min(ends[lab], key=lambda q: math.dist(q, pts[-1]))
            assert pts[-1] == pytest.approx(end), (key, lab)
            if key == 'rw_pair':                       # either RW hole to either tag: each to the nearer one
                assert end == min(ends[lab], key=lambda q: math.dist(q, start))
            straight = max(straight, math.dist(start, end) / 1000.0)
            longest = max(longest, sum(math.dist(p, q) for p, q in zip(pts[:-1], pts[1:])) / 1000.0)
            if key in ('woofer_pair', 'coax_cords'):     # through each brace's wire hole, at its mid-thickness
                for _, top, bot in B.braces():
                    zm = (top + bot) / 2
                    seg = next((p, q) for p, q in zip(pts[:-1], pts[1:]) if min(p[2], q[2]) <= zm <= max(p[2], q[2]))
                    t = (zm - seg[0][2]) / (seg[1][2] - seg[0][2])
                    xy = [seg[0][k] + t * (seg[1][k] - seg[0][k]) for k in (0, 1)]
                    assert math.dist(xy, (wx, wy)) <= B.WIRE_HOLE_D / 2 - 1.5, (key, lab, xy)
        assert got[key] == pytest.approx(math.ceil(round((longest + 0.1) / 0.05, 9)) * 0.05), key
        assert straight <= got[key], (key, straight, got[key])
        # within 0.3 m of the straight line only where the wire goes straight (the posts, Rw). The routed runs go round
        # (the woofer's pair down to the board and up through both braces' holes, the coax's cords up to the top's cable
        # hole): their bound is the route through those waypoints, pinned above (each wire's route to its far end, the
        # holes at mid-thickness, the length that route + 0.1 m rounded up to 0.05 m) and below (the woofer's pair tied down)
        if key in ('post_pair', 'rw_pair'):
            assert got[key] <= straight + 0.3, (key, straight, got[key])
    assert got['post_pair'] <= 0.30
    with open(os.path.join(HERE, 'board_layout.json'), encoding='utf-8') as fh:
        assert got['post_pair'] == json.load(fh)['post_wire_m']
    # the woofer's two terminals (SB's STEP model of the SB23MFCL45-4: a pair of tags 180 degrees apart, each on a bolt hole's
    # angle, 86.0 off the axis and 41.5 behind the flange's back, the flange 8.5 into the baffle): behind the baffle's inner face inside the
    # cut-out, opposite each other on the woofer's bolt holes' angles; the + one 22.5 degrees left of straight down seen
    # from the front (as the red post, on the left), the - one 22.5 degrees right of straight up
    term = BW.woofer_terminals()
    assert list(term) == ['+', '-']
    bolts = [math.atan2(h.x - B.WOOFER_X, h.z - B.WOOFER_Z) for h in B.holes() if h.what.startswith('woofer screw')]
    assert len(bolts) == B.WOOFER_BOLTS
    for x, y, z in term.values():
        assert y == pytest.approx(B.Y0 + B.WOOFER_INSET + 41.5) and B.Y0 + B.TB < y
        assert math.hypot(x - B.WOOFER_X, z - B.WOOFER_Z) == pytest.approx(86.0) and 86.0 < B.WOOFER_CUTOUT_D / 2
        a = math.atan2(x - B.WOOFER_X, z - B.WOOFER_Z)
        assert min(abs(math.remainder(a - b, 2 * math.pi)) for b in bolts) < 1e-9
    (xp, _, zp), (xm, _, zm) = term['+'], term['-']
    assert (xp + xm, zp + zm) == pytest.approx((2 * B.WOOFER_X, 2 * B.WOOFER_Z))
    off = math.radians(B.WOOFER_BOLT_ROT)
    assert (xp, zp) == pytest.approx((B.WOOFER_X - 86.0 * math.sin(off), B.WOOFER_Z - 86.0 * math.cos(off)))
    # the woofer's pair routed along the walls above the upper brace (review of 2026-12-26: no diagonal through the top
    # compartment's air): each leg on the upper brace's top (the front-to-back bar and the front rail), on the baffle's inner
    # face, under the top, or straight up from the braces' wire hole (beside the back wall, with the coax's cords); off them
    # only the last leg, from the baffle at the cut-out's edge to the terminal. The ties stop short of it: the service loop
    # (final review of 2026-12-26), below
    assert wx == 0.0                                      # the hole on the middle, where the front-to-back bar meets the rail
    top_u, yb, zt = B.braces()[0][1], B.Y0 + B.TB, B.ZT - B.T
    for lab, pts in runs['woofer_pair']:
        i = next(k for k, q in enumerate(pts) if q[2] == pytest.approx(top_u))
        assert (pts[i][0], pts[i][1]) == pytest.approx((wx, wy))
        for p, q in zip(pts[i:-2], pts[i + 1:-1]):
            on = [p[2] == pytest.approx(top_u) and q[2] == pytest.approx(top_u),
                  p[1] == pytest.approx(yb) and q[1] == pytest.approx(yb),
                  p[2] == pytest.approx(zt) and q[2] == pytest.approx(zt),
                  (p[0], p[1]) == pytest.approx((wx, wy)) and (q[0], q[1]) == pytest.approx((wx, wy))]
            assert any(on), (lab, p, q)
            if on[2]:                                     # under the top: clear of the inner cable guide's lip
                cable = next(h for h in B.holes() if h.panel == 'top' and h.what.startswith('cable hole'))
                assert BW.seg_dist((cable.x, cable.y), p[:2], q[:2]) >= B.GUIDE_LIP_D / 2 + 1.5, (lab, p, q)
        assert pts[-2][1] == pytest.approx(yb)
        assert math.hypot(pts[-2][0] - B.WOOFER_X, pts[-2][2] - B.WOOFER_Z) == pytest.approx(B.WOOFER_CUTOUT_D / 2)
    # the service loop (final review of 2026-12-26, the controller's ruling): the cuts stay red 0.95 m and black 1.20 m and
    # are not trimmed; the ties stop WOOFER_TIES_STOP (100 mm) of route short of each terminal, and past the route each wire
    # holds what its cut leaves over, at least WOOFER_LOOP_MIN (100 mm): calibrated 103.1 mm red, 123.4 mm black. The red's
    # last tie comes on the upper brace's front rail where the wire turns up the baffle, the black's under the top, 44.9
    # behind the baffle. The check below is a necessary bound, not a margin: each wire's free length (last tie to terminal)
    # exceeds by at least 20 mm the straight line from its last tie to its terminal held 50 mm in front of the baffle's
    # front face. The wire's real path (round the basket and out through the cut-out) is longer than that line, so the
    # 20 mm is not what is left over at the terminal; it shows only that the woofer cannot be held there with less wire
    cuts, loops = BW.wire_cuts_m(), BW.woofer_loops()
    assert (cuts['WOOF+'], cuts['WOOF-']) == (0.95, 1.2)
    assert BW.WOOFER_TIES_STOP == 100.0 and BW.WOOFER_LOOP_MIN == 100.0
    assert sorted(loops) == ['WOOF+', 'WOOF-']
    assert loops['WOOF+']['spare_mm'] == pytest.approx(103.06, abs=0.01)
    assert loops['WOOF-']['spare_mm'] == pytest.approx(123.41, abs=0.01)
    for lab, pts in runs['woofer_pair']:
        lp = loops[lab]
        assert lp['spare_mm'] >= BW.WOOFER_LOOP_MIN, lab
        assert lp['spare_mm'] == pytest.approx(cuts[lab] * 1000.0 - sum(math.dist(p, q) for p, q in zip(pts[:-1], pts[1:])))
        assert lp['free_mm'] == pytest.approx(BW.WOOFER_TIES_STOP + lp['spare_mm'])
        # the last tie on the route, WOOFER_TIES_STOP of it short of the terminal
        k = next(i for i, (p, q) in enumerate(zip(pts[:-1], pts[1:]))
                 if abs(math.dist(p, lp['last_tie']) + math.dist(lp['last_tie'], q) - math.dist(p, q)) < 1e-6)
        rest = math.dist(lp['last_tie'], pts[k + 1]) + sum(math.dist(p, q) for p, q in zip(pts[k + 1:-1], pts[k + 2:]))
        assert rest == pytest.approx(BW.WOOFER_TIES_STOP), lab
        x, y, z = pts[-1]
        assert math.dist(lp['last_tie'], (x, B.Y0 - 50.0, z)) <= lp['free_mm'] - 20.0, lab
    tie_p, tie_m = loops['WOOF+']['last_tie'], loops['WOOF-']['last_tie']
    turn = runs['woofer_pair'][[lab for lab, _ in runs['woofer_pair']].index('WOOF+')][1][-3]     # off the rail, up the baffle
    assert turn[1] == pytest.approx(yb) and turn[2] == pytest.approx(top_u)
    assert tie_p[1] == pytest.approx(yb) and math.dist(tie_p, turn) < 5.0      # 2.5 up the baffle from the turn
    assert tie_m[2] == pytest.approx(zt) and tie_m[1] - yb == pytest.approx(44.90, abs=0.01)


def test_wire_cuts_each():
    """board_wiring.wire_cuts_m(): each wire's own cut, by its hole's label: its modelled run (wire_runs) + 0.1 m, rounded up
    to 0.05 m (cut_m, the one rule wire_lengths_m uses too); each run's length is the longest of its wires'. The woofer's two
    wires differ, its terminals sitting opposite each other: red 0.95 m, black 1.20 m (calibrated 2026-12-26)"""
    import board_wiring as BW
    cuts, runs = BW.wire_cuts_m(), BW.wire_runs()
    assert sorted(cuts) == sorted({lab for labs in RUNS.values() for lab in labs})
    for key, labs in RUNS.items():
        assert max(cuts[lab] for lab in labs) == BW.wire_lengths_m()[key], key
        for lab, pts in runs[key]:
            run_m = sum(math.dist(p, q) for p, q in zip(pts[:-1], pts[1:])) / 1000.0
            assert run_m + 0.1 - 1e-9 <= cuts[lab] < run_m + 0.15 + 1e-9, lab
            assert round(cuts[lab] / 0.05, 9) == round(cuts[lab] / 0.05)
    assert (cuts['WOOF+'], cuts['WOOF-']) == (0.95, 1.2)
    assert BW.cut_m(838.4) == 0.95 and BW.cut_m(850.0) == 0.95 and BW.cut_m(850.1) == 1.0


def test_wiring_sheets(tmp_path, monkeypatch):
    """board_wiring.py writes the one board's sheet B10 and the overview B11, nothing else; B11's table gives each run's
    length as wire_lengths_m() has it, 'each' where its wires are cut alike, and the woofer's pair each wire's own cut
    (wire_cuts_m: red 0.95 m, black 1.20 m; the controller's wording point of 2026-12-26: '1.20 m each' overstated the red)"""
    import board_wiring as BW
    monkeypatch.setattr(BW, 'OUT', str(tmp_path))
    BW.main()
    assert sorted(os.listdir(tmp_path)) == ['B10_wiring_board.png', 'B11_wiring_overview.png']
    assert all(os.path.getsize(os.path.join(tmp_path, f)) > 100e3 for f in os.listdir(tmp_path))
    rows = BW.run_rows()
    assert [r[0] for r in rows] == list(RUNS)
    m, cut = BW.wire_lengths_m(), BW.wire_cuts_m()
    assert [r[-1] for r in rows] == ['red %.2f m, black %.2f m' % (cut['WOOF+'], cut['WOOF-']) if k == 'woofer_pair' else
                                     '%.2f m each' % m[k] for k in RUNS]
    assert dict((r[0], r[-1]) for r in rows)['woofer_pair'] == 'red 0.95 m, black 1.20 m'


@pytest.fixture(scope='module')
def routed(lay):
    return BL.routes(lay)


def test_routes(lay, routed):
    """every joint drawn as one tree of runs (taps on its own runs), none through a foot or near another joint's hole,
    runs of different joints apart, the amplifier's + and - furthest and never crossing; crossings as found by the hole
    arrangement search (board_layout.py, above WIRES), none near a hole"""
    assert BL.joint_problems(lay, routed) == []
    for j in routed['X']['joints']:
        assert len(j['runs']) == len(j['points']) - 1, j['name']
    assert len(routed['X']['crossings']) == CROSSINGS
    kinds = {j['name']: j['kind'] for j in routed['X']['joints']}
    assert all({kinds[x], kinds[y]} != {'plus', 'gnd'} for x, y, _ in routed['X']['crossings'])


CROSSINGS = 2                                      # as the hole arrangement search found them (board_layout.py, above WIRES)


def test_clearance_check_bites(lay, routed):
    """the checks find a run laid 2 mm beside another joint's (the review's finding of 2026-12-25: board C's + and -
    runs 2 mm apart for 46 mm), here beside the 'in' joint's longest run, and a crossing of the + and - runs"""
    r = copy.deepcopy(routed['X'])
    plus = next(j for j in r['joints'] if j['name'] == 'in')
    assert plus['kind'] == 'plus'
    node = next(j for j in r['joints'] if j['kind'] == 'node')
    run = max(plus['runs'], key=BL._poly_len)
    node['runs'].append([(q[0] + 2.0, q[1] + 2.0) for q in run])
    probs = BL._board_problems('X', lay['X'], r)
    assert any('%s and %s run' % (plus['name'], node['name']) in p or '%s and %s run' % (node['name'], plus['name']) in p
               for p in probs), probs
    r = copy.deepcopy(routed['X'])
    gnd = next(j for j in r['joints'] if j['kind'] == 'gnd')
    r['crossings'].append((plus['name'], gnd['name'], (100.0, 70.0)))
    assert any("+ and - runs cross" in p for p in BL._board_problems('X', lay['X'], r))


def test_layout_json_is_current(lay, routed):
    """box/board_layout.json (what build_board.py, board_wiring.py and render_boards.py read) matches the code"""
    import json
    with open(os.path.join(HERE, 'board_layout.json'), encoding='utf-8') as fh:
        top = json.load(fh)
    js = top['boards']
    assert list(js) == ['X'] and top['post_wire_m'] == BL.POST_WIRE_M
    b = js['X']
    assert [tuple(f) for f in b['feet']] == [tuple(f) for f in lay['X']['feet']] and b['feet_on'] == lay['X']['feet_on']
    assert [(j['name'], j['members']) for j in b['joints']] == [(n, list(m)) for n, m in BL.JOINTS['X']]
    assert [(w['label'], w['u'], w['v']) for w in b['wires']] == [(w['label'], w['u'], w['v']) for w in lay['X']['wires']]
    rnd = lambda runs: [[[round(c, 2) for c in q] for q in r] for r in runs]          # the file keeps 0.01 mm
    assert [rnd(j['runs']) for j in b['joints']] == [rnd(j['runs']) for j in routed['X']['joints']]
    spots = BL.label_spots(lay['X'], routed['X'])
    two = lambda q: None if q is None else [round(q[0], 2), round(q[1], 2)]
    assert [(j['label_at'], j['label_lead']) for j in b['joints']] == [(two(spots[n][0]), two(spots[n][1])) for n, _ in BL.JOINTS['X']]


def test_joint_names_off_their_points(lay, routed):
    """board_layout.label_spots: each joint's name (the sheets' and the renders' tag under the board) on a straight stretch
    of 9 mm or more of its runs, clear of its own solder points; a joint of short runs only (T1: two leads 3.6 mm apart) has
    it 10 mm off along or 12 across, clear of every solder point, with a leader (label_lead) to the middle of its first run,
    which the consumers draw (the review of 2026-12-26: the rule lived in two copies downstream)"""
    spots = BL.label_spots(lay['X'], routed['X'])
    every = [q for j in routed['X']['joints'] for _, q in j['points']]
    led = []
    for j in routed['X']['joints']:
        at, lead = spots[j['name']]
        # a straight stretch of 9 mm or more with a spot on it BL.NAME_CLEAR from the joint's own solder points (every 0.25 mm)
        own = [q for _, q in j['points']]
        long_ = any(math.dist(a, c) >= 9.0 and any(
            min(math.dist((a[0] + t * (c[0] - a[0]), a[1] + t * (c[1] - a[1])), q) for q in own) >= BL.NAME_CLEAR
            for t in [k / (4 * math.dist(a, c)) for k in range(int(4 * math.dist(a, c)) + 1)])
            for run in j['runs'] for a, c in zip(run[:-1], run[1:]))
        assert (lead is None) == long_, j['name']
        assert min(math.dist(at, q) for _, q in j['points']) >= 6.0, j['name']
        if lead is not None:
            led.append(j['name'])
            r0 = j['runs'][0]
            assert lead == pytest.approx(((r0[0][0] + r0[-1][0]) / 2, (r0[0][1] + r0[-1][1]) / 2))
            assert round(math.dist(at, lead), 6) in (10.0, 12.0)
            assert min(math.dist(at, q) for q in every) >= 6.0, j['name']
    assert led == ['T1']


def test_joint_colours(routed):
    """red for the amplifier's + side, black for its -, the palette's slots in order for the rest; eight of those and seven
    slots: the joint that takes a slot again lies far (90 mm or more; 95 calibrated) from the one that had it"""
    cols = BL.joint_colours(routed['X'])
    js = routed['X']['joints']
    assert cols['in'] == BL.PLUS_COL and cols['gnd'] == BL.GND_COL
    nodes = [j for j in js if j['kind'] == 'node']
    assert [cols[j['name']] for j in nodes[:len(BL.NODE_COLS)]] == list(BL.NODE_COLS)
    for a in range(len(nodes)):
        for c in range(a + 1, len(nodes)):
            if cols[nodes[a]['name']] == cols[nodes[c]['name']]:
                gap = min(math.dist(p, q) for _, p in nodes[a]['points'] for _, q in nodes[c]['points'])
                assert gap >= 90.0, (nodes[a]['name'], nodes[c]['name'], gap)


def guide_table():
    """docs/box-build.md section 10.1: the board's joint table as {joint: members} (one board since 2026-12-26)"""
    import re
    with open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8') as fh:
        text = fh.read()
    block = text.split("**The board's joints**", 1)[1].split('\n\n', 2)[1]
    rows = {}
    for line in block.splitlines()[2:]:
        name, what = [c.strip() for c in line.strip('|').split('|')]
        parts = re.findall(r'\b(L\d|C\d|Rm|Rt)\b', what)
        holes = re.findall(r'\(hole ([A-Z]+[+-]?)\)', what)
        rows[name] = sorted(parts + holes)
    return rows


def test_guide_table_matches_the_board():
    assert guide_table() == {n: sorted(m) for n, m in BL.JOINTS['X']}


def test_guide_quotes_the_boards():
    """section 10.1's numbers and polarity words against the program: the depth allowed under the board, the stand-off over
    the corner blocks, the resistors' raise; each multimeter reading against parts_bom.json (a coil's DC resistance, a
    resistor's value) and the woofer's Re (bass_pr); the coax's reversal in the bench check; the woofer's two wires at their
    own lengths (board_wiring.wire_cuts_m), not trimmed (their service loop: test_guide_quotes_the_woofer_loop); the post
    pair, which does not cross since the 12-part layout"""
    import json
    import re
    import board_wiring as BW
    with open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8') as fh:
        text = fh.read().split('### 10.1 The board', 1)[1].split('### 10.2', 1)[0]
    flat = ' '.join(text.split())
    assert 'within %g mm of the board\'s underside: over the corner blocks it stands %.1f mm off them' % (
        BL.UNDER_MAX, B.BOARD_FEET_STANDOFF) in flat
    cut = BW.wire_cuts_m()
    assert 'red %.2f m and black %.2f m' % (cut['WOOF+'], cut['WOOF-']) in flat and 'trim' not in flat.replace(
        'do not trim the wires', '')
    u = {lab: uu for _, lab, uu, _ in BL.WIRES if lab in ('IN+', 'IN-')}          # from the board's left edge, seen from the front
    stud_x = {lab: pts[-1][0] for lab, pts in BW.wire_runs()['post_pair']}       # head x: - is left seen from the front
    assert u['IN+'] < u['IN-'] and stud_x['IN+'] < stud_x['IN-']
    assert 'They do not cross: hole IN+ is left of hole IN- seen from the front, and the red (+) post is the left one too' in flat
    assert 'They stand %g mm off the board' % BL.RESISTOR_RAISE in flat
    assert 'A %g mm offcut' % BL.RESISTOR_RAISE in flat
    with open(os.path.join(HERE, '..', 'analysis', 'parts_bom.json'), encoding='utf-8') as fh:
        bom = {p['part']: p for p in json.load(fh)['parts']}
    ohm = lambda pid: bom[pid]['dcr'] if bom[pid]['unit'] == 'mH' else bom[pid]['items'][0]['value']
    seen = re.findall(r'\| ([0-9.]+) Ω \((L1|L2|L3|L4|Rm|Rt)\)', text)
    assert sorted(pid for _, pid in seen) == sorted(['L1', 'L2', 'L3', 'L4', 'Rm', 'Rt'])
    for val, pid in seen:
        digits = len(val.split('.')[1])
        assert float(val) == pytest.approx(ohm(pid), abs=0.5 * 10 ** -digits + 1e-9), pid
    sys.path.insert(0, os.path.join(HERE, '..', 'analysis'))
    import bass_pr
    re_w = bass_pr.WOOFERS['SB23MFCL45-4']['Re']
    assert 'about %.1f Ω: L1, Rw (%g Ω) and the woofer\'s coil (%g Ω)' % (ohm('L1') + ohm('Rw') + re_w, ohm('Rw'), re_w) in flat
    assert '| joint M2 and the W- hole | %g Ω (L3): the mid\'s hot side goes to its - terminal |' % bom['L3']['dcr'] in text
    assert '| the IN- hole and the W+ hole; the IN- hole and the T+ hole | 0 Ω' in text
    assert 'the marked conductor goes to the W+ or T+ hole here and to the + terminal on the coax' in flat


def guide_flat():
    with open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8') as fh:
        return ' '.join(fh.read().split())


def test_guide_quotes_the_woofer_loop():
    """the woofer's service loop (final review of 2026-12-26, the controller's ruling) as the guide gives it, against
    board_wiring.woofer_loops. Section 10.1, step 10: the ties stop WOOFER_TIES_STOP short of each terminal and the wires
    are not trimmed; the red's last mount on the upper brace's front rail, the black's under the top so far behind the
    baffle; what each wire has to spare past its route (to the 10 mm), folded at the last mount and held by one tie; the
    mounts on bare MDF. Section 7: the mounts' places marked and the felt cut away there before it goes on, the black
    wire's line under the top (GUIDE_CLEAR past the inner cable guide's lip, right of the middle seen from the front, as
    the woofer's - terminal) and its last mount. 10.6: the woofer out on its wires"""
    import board_wiring as BW
    flat = guide_flat()
    s7 = flat.split('## 7. Glue-up', 1)[1].split('## 8. ', 1)[0]
    s101 = flat.split('### 10.1 The board', 1)[1].split('### 10.2', 1)[0]
    s106 = flat.split('### 10.6 ', 1)[1].split('## 11. ', 1)[0]
    loops = BW.woofer_loops()
    behind = round(loops['WOOF-']['last_tie'][1] - (B.Y0 + B.TB))
    x_line = loops['WOOF-']['last_tie'][0]
    cable = next(h for h in B.holes() if h.panel == 'top' and h.what.startswith('cable hole'))
    assert x_line == pytest.approx(cable.x + B.GUIDE_LIP_D / 2 + BW.GUIDE_CLEAR) and x_line > 0      # right, seen from the front
    assert BW.woofer_terminals()['-'][0] > 0
    want101 = ['**Stop the ties %g mm short of each terminal, and do not trim the wires:**' % BW.WOOFER_TIES_STOP,
               "the red's last mount is on the upper brace's front rail, where the wire turns up the baffle, and the black's "
               "under the top, %d behind the baffle" % behind,
               "with about %d mm (red) and %d mm (black) to spare: the woofer's service loop" % (
                   round(loops['WOOF+']['spare_mm'], -1), round(loops['WOOF-']['spare_mm'], -1)),
               'hold it with one tie through that mount, clear of the cone and the basket',
               # owner 2026-12-26: each mount on an M4 insert in bare MDF; fix round 1: the inserts set at step 5, before the
               # board goes in (no chips on the wired board), the mounts screwed on here
               'Each mount is screwed into the M4 x 10 insert set for it at step 5, in bare MDF, with its M4 pan-head screw',
               'nothing is drilled now',
               'in the squares cut out of the felt for it (section 7)']
    # the controller's wording point of 2026-12-26: the black's loop laid flat along the top's underside, toward the back
    # wall. Under its last tie, on its line (x_line right of the middle), the basket's widest part (Ø203, WOOFER_BASKET_R) tops
    # out 22 mm lower (calibrated 22.36; 25.02 with the ceramic woofer's Ø198); its spare (123 mm)
    # folded in two would hang about 60 mm
    tie_z = loops['WOOF-']['last_tie'][2]
    gap = tie_z - (B.WOOFER_Z + math.sqrt(B.WOOFER_BASKET_R ** 2 - (x_line - B.WOOFER_X) ** 2))
    assert gap == pytest.approx(22.36, abs=0.01)
    hang = loops['WOOF-']['spare_mm'] / 2
    assert hang > gap and round(hang, -1) == 60
    want101 += ["the black's laid flat along the top's underside, folded back toward the back wall",
                "The black's last tie sits only %d mm above the top of the basket's widest part (Ø%g) on its line" % (
                    round(gap), 2 * B.WOOFER_BASKET_R),
                'about %d mm folded in two, would drop about %d mm, onto the basket' % (
                    round(loops['WOOF-']['spare_mm'], -1), round(hang, -1))]
    want7 = ["each screwed into an M4 insert set in bare MDF: on 10 mm of felt a mount would not sit firm",
             "cut a square the size of a mount's base out of the felt there",
             "under the top on the black wire's line, %g right of the middle seen from the front, from the back forward every "
             "100 to 150 to the last one, %d behind the baffle" % (x_line, behind)]
    missing = [w for w in want101 if w not in s101] + [w for w in want7 if w not in s7]
    missing += [w for w in ['The woofer comes out on its wires', 'tuck each loop back under its tie'] if w not in s106]
    assert not missing, missing


def test_guide_quotes_the_wire_to_buy():
    """section 2: about 3.5 m of each colour holds every cut of it (board_wiring: the post pair's, the woofer's red or black,
    both Rw wires counted in the one colour) and the measuring's temporary pair and short lead as the same row gives them;
    with 0.3 m or more to spare (calibrated: black 3.15 m of 3.5)"""
    import re
    import board_wiring as BW
    flat = guide_flat()
    row = re.search(r'\| wire 1\.5 mm² \(about 15 AWG\), red and black \| about ([0-9.]+) m each \|([^|]*)\|', flat)
    each = float(row.group(1))
    temp = float(re.search(r"a temporary pair from the posts to the woofer's cut-out, about ([0-9.]+) m each", row.group(2)).group(1))
    lead = float(re.search(r"two short leads on the woofer's terminals, about ([0-9.]+) m", row.group(2)).group(1))
    m, cut = BW.wire_lengths_m(), BW.wire_cuts_m()
    need = {lab: m['post_pair'] + cut[lab] + 2 * m['rw_pair'] + temp + lead for lab in ('WOOF+', 'WOOF-')}
    assert each == 3.5 and need['WOOF-'] == pytest.approx(3.15) and max(need.values()) <= each - 0.3 + 1e-9


def test_guide_quotes_the_cords_spare():
    """section 10.1, step 7: the coax's cords leave 134 to 148 mm past their modelled runs (their cut, 0.85 m, against each
    conductor's run), so the board they are soldered to comes out of the open side only about 5 to 10 cm: with the cords
    taut and the board level with the floor, its back edge's holes reach 119 mm past the box's side face (the strip at each
    end and some slack come off that)"""
    import board_wiring as BW
    cut, runs = BW.wire_cuts_m(), BW.wire_runs()['coax_cords']
    spare = {lab: cut[lab] * 1000.0 - sum(math.dist(p, q) for p, q in zip(pts[:-1], pts[1:])) for lab, pts in runs}
    lo, hi = min(spare.values()), max(spare.values())
    assert (round(lo), round(hi)) == (134, 148)
    reach = []
    for lab, pts in runs:                                  # the hole moved straight out sideways, at the board's face
        hole, up = pts[0], pts[1]
        r = math.dist(hole, up) + spare[lab]
        reach.append(up[0] + math.sqrt(r ** 2 - (hole[1] - up[1]) ** 2 - (hole[2] - up[2]) ** 2) - B.W / 2)
    assert min(reach) == pytest.approx(119.4, abs=0.1) and max(reach) == pytest.approx(min(reach))
    flat = guide_flat().split('### 10.1 The board', 1)[1].split('### 10.2', 1)[0]
    assert 'Each cord leaves only %d to %d mm to spare past its run' % (round(lo), round(hi)) in flat
    assert "the holes on its back edge stand about 5 to 10 cm past the side's plane" in flat
