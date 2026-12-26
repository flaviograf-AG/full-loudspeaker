"""The two printed crossover boards (board_layout.py): every stocked part placed once, nothing over anything, coils
apart or at right angles, feet reachable, the boards where box_layout.py puts them."""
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
    assert len(placed) == 13                       # 14 stocked parts (2026-12-24), the 50 W resistor on the heat sink plate
    assert {p['id'] for p in lay['W']['parts']} == {'L1', 'C1', 'Lz', 'Cz'}


def test_text_inside_each_outline(lay):
    for d in lay.values():
        for p in d['parts']:
            assert p['footprint'].buffer(-1.0).contains(p['text_poly']), p['id']


def test_coils_by_hand(lay):
    """the coils' places and axes (the spacing rule depends on them)"""
    got = {p['id']: (p['axis'], tuple(p['centre'])) for d in lay.values() for p in d['parts'] if p['family'].endswith('coil')}
    assert got == {'Lz': ('u', (44.0, 52.0)), 'L1': ('n', (166.0, 50.0)), 'L2': ('n', (45.0, 84.0)),
                   'L3': ('u', (103.0, 90.0)), 'L4': ('v', (165.0, 100.0))}


def test_boards_where_the_box_has_them(lay):
    for n, d in lay.items():
        assert (d['w'], d['h']) == B.BOARDS[n]['size']
        assert d['feet'] == [(10.0, 10.0), (d['w'] - 10.0, 10.0), (10.0, d['h'] - 10.0), (d['w'] - 10.0, d['h'] - 10.0)]
    x, y, z = BL.to_box('W', 10.0, 10.0)
    assert (x, z) in [(fx, fz) for n, fx, fz in B.board_feet() if n == 'W']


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


def test_printed_boards_are_closed_and_marked(built):
    # two leads a part (2026-12-24: 4 and 9 parts); two tie slots a coil or capacitor, none for the 20 W resistors (Rm,
    # Rt), which stand off the board on their leads (2026-12-25)
    for k, n_leads, n_ties in (('W', 8, 8), ('C', 18, 14)):
        b = built[k]
        assert b['nonmanifold'] == 0
        assert b['size_mm'] == [B.BOARDS[k]['size'][0], B.BOARDS[k]['size'][1], 17.6]   # plate 4 + tube 12 + tab 1.6
        assert b['marks_share'] == pytest.approx(1.0, abs=0.01)    # every mark cut to its full 0.6 mm depth
        assert b['lead_holes'] == n_leads and b['tie_slots'] == n_ties and b['wire_holes'] == 6 and b['feet'] == 4
    assert built['W']['mass_g_petg'] == pytest.approx(134, abs=3)
    assert built['C']['mass_g_petg'] == pytest.approx(176, abs=3)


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
    'W': [('series', ['L1']), ('shunt', ['C1']), ('shunt', ['Lz', 'Cz', 'RZ'])],
    'M': [('series', ['Rm']), ('series', ['C2']), ('shunt', ['L2']), ('series', ['L3']), ('shunt', ['C3'])],
    'T': [('series', ['Rt']), ('series', ['C4']), ('shunt', ['L4']), ('series', ['C5'])],
}
X_NAMES = ['L1', 'C1', 'C2', 'L2', 'L3', 'C3', 'Rm', 'Rt', 'C4', 'L4', 'C5', 'Rz', 'Lz', 'Cz']   # networks_a's x, in order


def test_ladders_are_networks_a():
    """networks_a's three branches have STEPS' kinds in STEPS' order, and each part's value moves the step STEPS puts it
    in and no other (each of the 14 values raised 10 % in turn, the steps' impedances compared at 10 Hz and 1 kHz)"""
    import numpy as np
    sys.path.insert(0, os.path.join(HERE, '..', 'analysis'))
    import system
    f = np.array([10.0, 1000.0])
    base = system.networks_a(system.X0)
    assert [[k for k, _ in br] for br in base] == [[k for k, _ in STEPS[b]] for b in ('W', 'M', 'T')]
    want = {('RZ' if n == 'Rz' else n): (bi, si) for bi, b in enumerate(('W', 'M', 'T'))
            for si, (_, parts) in enumerate(STEPS[b]) for n in parts}
    for i, name in enumerate(X_NAMES):
        x = list(system.X0)
        x[i] *= 1.1
        moved = [(bi, si) for bi, br in enumerate(system.networks_a(x)) for si, (_, z) in enumerate(br)
                 if not np.allclose(z(f), base[bi][si][1](f))]
        assert moved == [want['RZ' if name == 'Rz' else name]], name


def expected_joints():
    """The joints that STEPS make: woofer L1 series, C1 shunt, Rz + Lz + Cz in series as a shunt (any order is the
    same circuit: the board's is Lz, Cz, Rz); mid Rm, C2 series, L2 shunt, L3 series, C3 shunt; tweeter Rt, C4 series,
    L4 shunt, C5 series. Each driver's hot side by the fit's polarity (parts_bom.json rounded.pol: woofer, mid,
    tweeter): + for 1, - for -1. Rz is off the board: its two wires are the RZ holes."""
    import json
    with open(os.path.join(HERE, '..', 'analysis', 'parts_bom.json'), encoding='utf-8') as fh:
        pol = json.load(fh)['rounded']['pol']
    assert pol == [1, -1, -1]                     # the coax reversed (docs/sound-design.md); if the fit flips one, rewire
    ends = lambda term, p: (term + '+', term + '-') if p == 1 else (term + '-', term + '+')
    out = {}
    nets, gnd = {'IN+': {'IN+'}}, {'IN-'}
    ladder(STEPS['W'], *ends('WOOF', pol[0]), nets, gnd)
    out['W'] = {frozenset(v) for v in nets.values()} | {frozenset(gnd)}
    nets, gnd = {'IN+': {'IN+'}}, {'IN-'}
    ladder(STEPS['M'], *ends('W', pol[1]), nets, gnd)
    ladder(STEPS['T'], *ends('T', pol[2]), nets, gnd)
    out['C'] = {frozenset(v) for v in nets.values()} | {frozenset(gnd)}
    return out


def test_joints_are_the_network():
    want = expected_joints()
    for b in ('W', 'C'):
        got = [frozenset(m) for _, m in BL.JOINTS[b]]
        assert len(got) == len(set(got))
        assert set(got) == want[b], b


def test_drivers_polarity():
    """the woofer's hot joint ends at WOOF+; the coax's mid and tweeter hot joints at its - terminals (W-, T-)"""
    j = {b: dict(BL.JOINTS[b]) for b in BL.JOINTS}
    assert 'WOOF+' in j['W']['W-A'] and 'L1' in j['W']['W-A']
    assert 'W-' in j['C']['M3'] and 'L3' in j['C']['M3']
    assert 'T-' in j['C']['T3'] and 'C5' in j['C']['T3']
    assert {'IN-', 'W+', 'T+'} <= set(j['C']['C-gnd'])
    assert BL.NOTES['C'][0] == 'REVERSED ON PURPOSE'


def test_every_lead_and_hole_in_one_joint(lay):
    for b, d in lay.items():
        members = [m for _, ms in BL.JOINTS[b] for m in ms]
        for p in d['parts']:                       # each part's two leads: in two joints
            assert members.count(p['id']) == 2, (b, p['id'])
        holes = sorted(w['label'] for w in d['wires'])
        assert holes == sorted(m for m in members if m not in {p['id'] for p in d['parts']}), b
    assert sorted(w['label'] for w in lay['W']['wires']) == sorted(['IN+', 'IN-', 'WOOF+', 'WOOF-', 'RZ', 'RZ'])
    assert sorted(w['label'] for w in lay['C']['wires']) == sorted(['IN+', 'IN-', 'W+', 'W-', 'T+', 'T-'])


@pytest.fixture(scope='module')
def routed(lay):
    return BL.routes(lay)


def test_routes(lay, routed):
    """every joint drawn as one tree of runs (taps on its own runs), none through a foot or near another joint's hole,
    runs of different joints apart, the amplifier's + and - furthest and never crossing; crossings as drawn
    (2026-12-25, after the review: board W none, board C two), none near a hole"""
    assert BL.joint_problems(lay, routed) == []
    for b in ('W', 'C'):
        for j in routed[b]['joints']:
            assert len(j['runs']) == len(j['points']) - 1, (b, j['name'])
    assert len(routed['W']['crossings']) == 0 and len(routed['C']['crossings']) == 2
    kinds = {j['name']: j['kind'] for j in routed['C']['joints']}
    assert all({kinds[x], kinds[y]} != {'plus', 'gnd'} for x, y, _ in routed['C']['crossings'])


def test_clearance_check_bites(lay, routed):
    """the checks find a run laid 2 mm beside another joint's (the review's finding of 2026-12-25: board C's + and -
    runs 2 mm apart for 46 mm), and a crossing of the + and - runs"""
    import copy
    r = copy.deepcopy(routed['C'])
    plus = next(j for j in r['joints'] if j['kind'] == 'plus')
    node = next(j for j in r['joints'] if j['kind'] == 'node')
    run = max(plus['runs'], key=BL._poly_len)
    node['runs'].append([(q[0] + 2.0, q[1] + 2.0) for q in run])
    probs = BL._board_problems('C', lay['C'], r)
    assert any('%s and %s run' % (plus['name'], node['name']) in p or '%s and %s run' % (node['name'], plus['name']) in p
               for p in probs), probs
    r = copy.deepcopy(routed['C'])
    gnd = next(j for j in r['joints'] if j['kind'] == 'gnd')
    r['crossings'].append((plus['name'], gnd['name'], (100.0, 70.0)))
    assert any("+ and - runs cross" in p for p in BL._board_problems('C', lay['C'], r))


def test_layout_json_is_current(lay, routed):
    """box/board_layout.json (what build_board.py, board_wiring.py and render_boards.py read) matches the code"""
    import json
    with open(os.path.join(HERE, 'board_layout.json'), encoding='utf-8') as fh:
        js = json.load(fh)['boards']
    for b in ('W', 'C'):
        assert [(j['name'], j['members']) for j in js[b]['joints']] == [(n, list(m)) for n, m in BL.JOINTS[b]]
        assert [(w['label'], w['u'], w['v']) for w in js[b]['wires']] == [(w['label'], w['u'], w['v']) for w in lay[b]['wires']]
        rnd = lambda runs: [[[round(c, 2) for c in q] for q in r] for r in runs]      # the file keeps 0.1 mm
        assert [rnd(j['runs']) for j in js[b]['joints']] == [rnd(j['runs']) for j in routed[b]['joints']]


def guide_tables():
    """docs/box-build.md section 10.1: each board's joint table as {joint: members}"""
    import re
    with open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8') as fh:
        text = fh.read()
    out = {}
    for b, head in (('W', '**Board W (woofer)**'), ('C', '**Board C (coax)**')):
        block = text.split(head, 1)[1].split('\n\n', 2)[1]
        rows = {}
        for line in block.splitlines()[2:]:
            name, what = [c.strip() for c in line.strip('|').split('|')]
            parts = re.findall(r'\b(L\d|C\d|Lz|Cz|Rm|Rt)\b', what)
            holes = re.findall(r'\(hole ([A-Z]+[+-]?)\)', what)
            rows[name] = sorted(parts + holes)
        out[b] = rows
    return out


def test_guide_tables_match_the_boards():
    g = guide_tables()
    for b in ('W', 'C'):
        assert g[b] == {n: sorted(m) for n, m in BL.JOINTS[b]}, b


def test_guide_quotes_the_boards():
    """section 10.1's numbers and polarity words against the program: the depth allowed under a board, the stand-off,
    the resistors' raise; each multimeter reading against parts_bom.json (a coil's DC resistance, a resistor's value) and
    the woofer's Re (bass_pr); the coax's reversal in the bench check"""
    import json
    import re
    with open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8') as fh:
        text = fh.read().split('### 10.1 Boards', 1)[1].split('### 10.2', 1)[0]
    flat = ' '.join(text.split())
    assert 'within %g mm of the board\'s back: the back panel is %.1f mm away' % (BL.UNDER_MAX, B.BOARD_FEET_STANDOFF) in flat
    assert 'They stand %g mm off the board' % BL.RESISTOR_RAISE in flat
    assert 'A %g mm offcut' % BL.RESISTOR_RAISE in flat
    with open(os.path.join(HERE, '..', 'analysis', 'parts_bom.json'), encoding='utf-8') as fh:
        bom = {p['part']: p for p in json.load(fh)['parts']}
    ohm = lambda pid: bom[pid]['dcr'] if bom[pid]['unit'] == 'mH' else bom[pid]['items'][0]['value']
    seen = re.findall(r'\| ([0-9.]+) Ω \((L1|Lz|L2|L3|L4|Rm|Rt)\)', text)
    assert sorted(pid for _, pid in seen) == sorted(['L1', 'Lz', 'L2', 'L3', 'L4', 'Rm', 'Rt'])
    for val, pid in seen:
        digits = len(val.split('.')[1])
        assert float(val) == pytest.approx(ohm(pid), abs=0.5 * 10 ** -digits + 1e-9), pid
    sys.path.insert(0, os.path.join(HERE, '..', 'analysis'))
    import bass_pr
    re_w = bass_pr.WOOFERS['SB23CACS45-4']['Re']
    assert 'about %.1f Ω: L1 and the woofer\'s coil (%g Ω)' % (ohm('L1') + re_w, re_w) in flat
    assert '| joint M2 and the W- hole | %g Ω (L3): the mid\'s hot side goes to its - terminal |' % bom['L3']['dcr'] in text
    assert '| the IN- hole and the W+ hole; the IN- hole and the T+ hole | 0 Ω' in text
    assert 'the marked conductor goes to the W+ or T+ hole here and to the + terminal on the coax' in flat
