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
    for k, n_leads in (('W', 8), ('C', 18)):           # two leads a part (2026-12-24: 4 and 9 parts)
        b = built[k]
        assert b['nonmanifold'] == 0
        assert b['size_mm'] == [B.BOARDS[k]['size'][0], B.BOARDS[k]['size'][1], 17.6]   # plate 4 + tube 12 + tab 1.6
        assert b['marks_share'] == pytest.approx(1.0, abs=0.01)    # every mark cut to its full 0.6 mm depth
        assert b['lead_holes'] == n_leads and b['tie_slots'] == n_leads and b['wire_holes'] == 6 and b['feet'] == 4
    assert built['W']['mass_g_petg'] == pytest.approx(134, abs=3)
    assert built['C']['mass_g_petg'] == pytest.approx(175, abs=3)


def test_grommet_test_tab(built):
    t = built['test_tab']
    assert t['holes_mm'] == [3.6, 3.8, 4.0] and t['tab_t'] == 1.6 and t['nonmanifold'] == 0
