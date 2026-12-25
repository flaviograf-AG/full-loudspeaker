"""the printed feet on gel pads (design: docs/superpowers/specs/2026-12-25-printed-feet-design.md). Reads box/feet_report.json,
written by box/build_feet.py."""
import json
import math
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402


@pytest.fixture(scope='module')
def rep():
    with open(os.path.join(HERE, 'feet_report.json'), encoding='utf-8') as fh:
        return json.load(fh)


@pytest.mark.parametrize('kind, front', [('back', False), ('front', True)])
def test_foot(rep, kind, front):
    f = rep[kind]
    assert f['h_axis_mm'] == pytest.approx(B.foot_h(front), abs=0.01)
    assert f['top_d'] == 60.0 and f['outline_mm'] == pytest.approx([99.5, 67.0], abs=0.1)
    assert f['pocket_depth_mm'] == pytest.approx(B.FEET['pocket'], abs=0.01)
    assert f['pocket_wall_mm'] >= 1.5 - 0.01
    assert f['bolt_head_inside_mm'] >= 1.0
    assert f['tilt_deg'] == pytest.approx(2.0, abs=0.01)
    assert f['bottom_z_front_edge'] > f['bottom_z_back_edge']          # taller at the box's front (Review Focus 3)
    assert f['bolt_past_foot_mm'] == pytest.approx(B.bolt_past_foot(front), abs=0.01)
    # the pin's offset is signed, +y towards the box's back in the print frame: a pin hole on the front side reads -20 (final review,
    # C11; it was reported unsigned)
    assert f['pin']['offset'] == pytest.approx(B.FEET['pin_offset'], abs=0.05)
    assert {k: v for k, v in f['pin'].items() if k != 'offset'} == {'hole_d': 6.1, 'depth': 8.0, 'tip': 'cone 90 deg'}
    p = f['parts']
    assert p['nonmanifold'] == 0 and p['starts_in_air'] == 0 and p['flattest_face_deg'] >= 44.5
    # ruling R1's filter may drop only the low corners of a pocket's floor (as built: the front pocket's two end tips): before it,
    # exactly two points start in the air, and both lie on a pocket's floor, a pocket's depth inside the bottom face (final review, C10)
    assert p['starts_in_air_raw'] == 2 and len(p['starts_in_air_raw_at']) == 2
    tan = math.tan(math.radians(B.TILT_DEG))
    for x, y, z in p['starts_in_air_raw_at']:
        assert z == pytest.approx(B.foot_h(front) - y * tan - B.FEET['pocket'], abs=0.02), (x, y, z)
    assert p['grams'] == pytest.approx({'back': 157.6, 'front': 210.3}[kind], abs=1.0)   # solid PETG, as first built (calibrated)


def test_feet_stls():
    for n, front in (('BX_FootBack', False), ('BX_FootFront', True)):
        assert os.path.getsize(os.path.join(HERE, 'print', n + '.stl')) > 10_000


def test_guide_gives_the_feet_masses(rep):
    """docs/box-build.md, section 12, quotes the build's masses by hand"""
    guide = open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8').read()
    for kind in ('back', 'front'):
        assert '%g g' % round(rep[kind]['parts']['grams']) in guide
