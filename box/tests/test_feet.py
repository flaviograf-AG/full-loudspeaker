"""the printed feet on gel pads (design: docs/superpowers/specs/2026-12-25-printed-feet-design.md, amended 2026-12-26 by
docs/superpowers/specs/2026-12-26-crossover-on-the-floor-design.md, 5.5 and 8.2: four parts, the beans outboard). Reads
box/feet_report.json, written by box/build_feet.py."""
import json
import math
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402

KINDS = ('front_left', 'front_right', 'back_left', 'back_right')
STLS = ('BX_FootFrontLeft', 'BX_FootFrontRight', 'BX_FootBackLeft', 'BX_FootBackRight')
LETTERS = {'front_left': 'FL', 'front_right': 'FR', 'back_left': 'BL', 'back_right': 'BR'}


@pytest.fixture(scope='module')
def rep():
    with open(os.path.join(HERE, 'feet_report.json'), encoding='utf-8') as fh:
        return json.load(fh)


@pytest.mark.parametrize('kind', KINDS)
def test_foot(rep, kind):
    front, left = kind.startswith('front'), kind.endswith('_left')
    f = rep[kind]
    assert f['h_axis_mm'] == pytest.approx(B.foot_h(front), abs=0.01)
    # the front feet's 60 square, R6 (spec 8.2); the back feet's 33 inboard and 42 outboard of the bolt (2026-12-27: 14.8 tall)
    lo, hi = (-30.0, 30.0) if front else (-33.0, 42.0)
    assert f['top_x_mm'] == ([lo, hi] if left else [-hi, -lo]) and f['top_mm'][1] == 60.0 and f['top_r_mm'] == 6.0
    assert f['outline_mm'] == pytest.approx([99.5, 67.9], abs=0.1)
    # the beans' waist in the print frame (x mirrored against the box): +4.5 on a left foot, -4.5 on a right one (Review Focus 1).
    # build_box.placed() maps print x to box x = bolt x - print x, so on the box they lie 4.5 outboard of the bolt, on its own side
    assert f['beans_x_mm'] == pytest.approx(4.5 if left else -4.5, abs=0.05)
    bolt_x = (min if left else max)(x for x, _ in B.feet_xy())
    assert abs(bolt_x - f['beans_x_mm']) == pytest.approx(abs(bolt_x) + 4.5, abs=0.05)
    assert f['pocket_depth_mm'] == pytest.approx(B.FEET['pocket'], abs=0.01)
    assert f['pocket_wall_mm'] >= 1.5 - 0.01
    assert f['bolt_head_inside_mm'] >= 1.0
    assert f['tilt_deg'] == pytest.approx(4.0, abs=0.01)           # owner, 2026-12-27 (2 until then)
    assert f['bottom_z_front_edge'] > f['bottom_z_back_edge']          # taller at the box's front
    assert f['bolt_past_foot_mm'] == pytest.approx(B.bolt_past_foot(front), abs=0.01)
    # the pin's offset is signed, +y towards the box's back in the print frame: behind the bolt on the front feet, in front of it on
    # the back feet (spec 8.2; Review Focus 1)
    assert f['pin']['offset'] == pytest.approx(B.pin_offset_y(front), abs=0.05)
    assert f['pin']['offset'] == pytest.approx(20.0 if front else -20.0, abs=0.05)
    assert {k: v for k, v in f['pin'].items() if k != 'offset'} == {'hole_d': 6.1, 'depth': 8.0, 'tip': 'cone 90 deg'}
    p = f['parts']
    assert p['nonmanifold'] == 0 and p['starts_in_air'] == 0 and p['flattest_face_deg'] >= 44.5
    # spec 8.2's flattest faces are the body's flare: 47.5 on the back feet, 54.6 on the front ones (calibrated 2026-12-27). The flattest face
    # of all is the pin hole's 90 degree cone, faceted, on every foot (45.1, as on the two parts of 2026-12-25)
    assert p['flattest_side_deg'] == pytest.approx(54.6 if front else 47.5, abs=0.3)
    assert p['flattest_face_deg'] == pytest.approx(45.1, abs=0.3)
    # the narrowing of build_feet.print_checks may drop only the low corners of a pocket's floor (as built: the front pocket's two
    # end tips): before it, exactly two points start in the air, both on a pocket's floor, a pocket's depth inside the bottom face,
    # and either side of the beans' waist (calibrated on the four parts: 2, as on the two of 2026-12-25)
    assert p['starts_in_air_raw'] == 2 and len(p['starts_in_air_raw_at']) == 2
    tan = math.tan(math.radians(B.TILT_DEG))
    for x, y, z in p['starts_in_air_raw_at']:
        assert z == pytest.approx(B.foot_h(front) - y * tan - B.FEET['pocket'], abs=0.02), (x, y, z)
    assert sum(x for x, _, _ in p['starts_in_air_raw_at']) / 2 == pytest.approx(f['beans_x_mm'], abs=0.1)
    # the corner's letters, cut into the top face 18 from the axis on the side away from the pin, 8 tall (spec 8.2)
    assert f['letters'] == LETTERS[kind]
    assert f['letters_depth_mm'] == pytest.approx(0.6, abs=0.02)
    assert f['letters_at_mm'] == pytest.approx([0.0, -18.0 if front else 18.0], abs=0.05)
    assert f['letters_size_mm'][1] == pytest.approx(8.0, abs=0.05) and 8.0 < f['letters_size_mm'][0] < 20.0
    # ruling R1: the letters' roofs (flat, 0.6 above the bed) are left out of the flattest face; each left-out face lies at the
    # letters' depth, so the exclusion hides nothing else
    assert p['engraved_roofs'] > 0
    assert p['engraved_roofs_z'] and all(z == pytest.approx(f['letters_depth_mm'], abs=0.02) for z in p['engraved_roofs_z'])
    assert p['grams'] == pytest.approx(213.2 if front else 92.7, abs=1.0)   # solid PETG (calibrated; 213.1 and 147.8 at the 2 degree tilt)


@pytest.mark.parametrize('end', ('front', 'back'))
def test_feet_are_mirror_pairs(rep, end):
    """a left foot is the right one turned over across x: the same bounding box with x negated, the same mass but the letters'"""
    lf, rt = rep[end + '_left'], rep[end + '_right']
    x0, x1, y0, y1, z0, z1 = rt['bbox_mm']
    assert lf['bbox_mm'] == pytest.approx([-x1, -x0, y0, y1, z0, z1], abs=0.01)
    assert abs(lf['bbox_mm'][0] + lf['bbox_mm'][1]) > 1.0              # not symmetric across x: the check can tell them apart
    assert abs(lf['parts']['grams'] - rt['parts']['grams']) <= 0.2


def test_feet_stls():
    for n in STLS:
        assert os.path.getsize(os.path.join(HERE, 'print', n + '.stl')) > 10_000
    for n in ('BX_FootBack', 'BX_FootFront'):                          # the two parts of 2026-12-25, replaced by the four
        assert not os.path.exists(os.path.join(HERE, 'print', n + '.stl'))


def test_guide_gives_the_feet_masses(rep):
    """docs/box-build.md names the four parts and their corners' letters (section 2) and quotes the build's masses by hand
    (section 12): a back foot and a front foot, solid; each mirror pair weighs the same (test_feet_are_mirror_pairs)"""
    guide = ' '.join(open(os.path.join(HERE, '..', 'docs', 'box-build.md'), encoding='utf-8').read().split())
    assert not [n for n in STLS if '%s.stl' % n not in guide]
    assert 'lettered %s on their top faces' % ', '.join(LETTERS[k] for k in KINDS) in guide
    for kind in KINDS:
        assert '%g g' % round(rep[kind]['parts']['grams']) in guide
    assert 'a back foot is %g g of PETG and a front foot %g g' % (
        round(rep['back_left']['parts']['grams']), round(rep['front_left']['parts']['grams'])) in guide
