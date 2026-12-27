"""the hatch in the right side (owner, 2026-12-27; docs/superpowers/specs/2026-12-27-crossover-hatch-design.md): the lid's sizes, its screws, the
crossover board's way in, the joints' screws beside it, the printed router guide and the 3D model's lid"""
import json
import math
import os
import re
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402

DOCS = os.path.join(HERE, '..', 'docs')


def load(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as fh:
        return json.load(fh)


def test_sizes_as_approved():
    size = lambda r: (r[1] - r[0], r[3] - r[2])
    assert B.hatch_rect('recess') == (16.0, 306.0, 8.0, 192.0) and size(B.hatch_rect('recess')) == (290.0, 184.0)
    assert B.hatch_rect('opening') == (32.0, 290.0, 24.0, 176.0) and size(B.hatch_rect('opening')) == (258.0, 152.0)
    assert size(B.hatch_rect('lip')) == (289.0, 183.0) and size(B.hatch_rect('middle')) == (256.0, 150.0)
    assert (B.HATCH['recess_depth'], B.hatch_lip_t(), B.hatch_ledge_t()) == (8.0, 6.5, 11.0)
    assert B.hatch_lip_t() + B.HATCH['foam_squeezed'] == B.HATCH['recess_depth']                 # the lid flush


def test_lid_screws():
    s = B.hatch_screws()
    assert len(s) == len(set(s)) == 10
    u0, u1, v0, v1 = B.hatch_rect('screws')
    assert (u0, u1, v0, v1) == (24.0, 298.0, 16.0, 184.0)
    assert all(u in (u0, u1) or v in (v0, v1) for u, v in s)                                      # all on the ledge's middle
    assert all({(u, v) for u in (u0, u1) for v in (v0, v1)} <= set(s) for _ in [0])
    near = [min(math.dist(a, b) for b in s if b != a) for a in s]
    assert max(near) < 92.0                                                                       # none further than that from the next
    assert B.hatch_screw_reach() == 8.0 and B.hatch_screw_reach() - B.NUT_H['M4'] > B.insert_socket_max()
    assert B.insert_count()['M4'] == dict(hatch=10, plate=4, tie_mounts=12, total=26)


def test_board_passes():
    """worked out here from the board's own box, apart from hatch_board_path(): the real parts (the tallest 46, not the 70 allowed)"""
    b, floor = B.board_box(), B.ZB + B.T
    u0, u1, v0, v1 = B.hatch_rect('opening')
    assert b['y0'] - (B.Y0 + B.TB) - u0 == pytest.approx(4.0) and u1 - (b['y1'] - (B.Y0 + B.TB)) == pytest.approx(4.0)
    lift = v0 + 4.0
    assert v1 - (b['z_parts'] - floor + lift) == pytest.approx(19.4)
    p = B.hatch_board_path()
    assert (p['front'], p['back'], p['over_parts']) == pytest.approx((4.0, 4.0, 19.4))
    assert p['under_brace'] == pytest.approx(34.9) and p['hand_over_parts'] == pytest.approx(47.4)
    tallest = max(q['height'] for q in load('board_layout.json')['boards']['X']['parts'])
    assert tallest <= B.BOARD['parts_h']
    # Rw's heat sink passes too, on its edge
    assert B.HEATSINK['h'] < v1 - v0 and B.HEATSINK['w'] < u1 - u0
    # the long bit down a floor foot's tube, under the lower brace: 75 long, starting on the tube's top
    assert b['z_face'] - floor + 75.0 + 30.0 < B.braces()[1][2] - floor


def test_short_screws_beside_the_hatch():
    short = [(th, p) for th, into, _, pos in B.screw_rows() for p in pos if B.screw_short(th, into, p)]
    assert short == [('bottom', 49.0), ('bottom', 158.0), ('bottom', 267.0), ('baffle', 40.0), ('baffle', 162.6), ('back', 40.0), ('back', 171.2)]
    assert B.screw_count() == dict(long=48, short=7)
    u0, u1, v0, v1 = B.hatch_rect('opening')
    tip = {'baffle': 40.0 - 22.0, 'back': 40.0 - 19.0, 'bottom': 40.0 - 19.0}
    assert (u0 - tip['baffle'], (B.ID - u1) - tip['back'], v0 - tip['bottom']) == (14.0, 8.0, 3.0)
    assert B.SCREW_SHORT['pilot_depth'] < min(tip['back'], tip['bottom'])                         # no pilot into the opening
    # a 50 mm screw would come out in the opening from below
    assert 50.0 - 19.0 > v0
    # the left side keeps its middle-of-the-edge screws, all long
    assert not any(B.screw_short(th, 'side_left', p) for th, into, _, pos in B.screw_rows() if into == 'side_left' for p in pos)
    assert B.screw_from_face('bottom', 'side_left', 49.0) == 9.5 and B.screw_from_face('bottom', 'side_right', 49.0) == 13.0


@pytest.mark.parametrize('key, value, words', [
    ('recess', (16.0, 306.0, 8.0, 174.0), 'through the hatch'), ('recess', (20.0, 306.0, 8.0, 192.0), 'through the hatch'),
    ('recess', (16.0, 306.0, 4.0, 192.0), 'short screw through the bottom'), ('recess', (16.0, 306.0, 8.0, 199.0), 'lower brace'),
    ('ledge', 10.0, 'lid screw'), ('recess_depth', 10.0, 'longer than the ledge')])
def test_problems_catch_a_wrong_hatch(monkeypatch, key, value, words):
    assert B.problems() == []
    monkeypatch.setitem(B.HATCH, key, value)
    assert any(words in p for p in B.hatch_problems()), B.hatch_problems()


def test_router_guide():
    """BX_HatchTemplate and BX_HatchRing, measured on their meshes"""
    t = load('guards_report.json')['hatch_template']
    assert t['window_uv'] == pytest.approx(B.hatch_rect('recess'), abs=0.01)
    assert t['ring_window_uv'] == pytest.approx(B.hatch_rect('opening'), abs=0.01)
    assert t['ring_outer_uv'] == pytest.approx([16.25, 305.75, 8.25, 191.75], abs=0.01)
    assert t['outer_uv'] == pytest.approx([-4.5, B.ID + 4.5, -4.5, 217.0], abs=0.01)
    # the ring, standing in the recess, comes level with the template's top, so the router stands on both
    assert t['ring_t'] == t['plate_t'] + B.HATCH['recess_depth']
    assert B.HATCH['corner_r'] > 12.7 / 2
    for p in t['parts'].values():
        assert p['nonmanifold'] == 0 and p['starts_in_air'] == 0 and p['flattest_face_deg'] >= 44.5
    for name in ('BX_HatchTemplate', 'BX_HatchRing'):
        assert os.path.getsize(os.path.join(HERE, 'print', name + '.stl')) > 5000


def test_lid_in_the_3d_model():
    r = load('assembly_report.json')
    h = r['hatch']
    assert h['proud_outside_mm'] == pytest.approx(0.0, abs=0.01) and h['proud_inside_mm'] == pytest.approx(0.0, abs=0.01)
    assert h['screws'] == 10 and h['gap_to_side_mm'] == pytest.approx(0.5, abs=0.05) and h['gap_to_crossover_mm'] >= 5.0
    assert {'Hatch_lid', 'Hatch_foam'} <= set(r['parts']) and r['problems'] == []


def test_guides_say_what_is_built():
    guide, easy, measuring = (' '.join(open(os.path.join(DOCS, n), encoding='utf-8').read().split()) for n in ('box-build.md', 'easy-guide.md', 'measuring.md'))
    size = lambda w: '%g x %g' % (B.hatch_rect(w)[1] - B.hatch_rect(w)[0], B.hatch_rect(w)[3] - B.hatch_rect(w)[2])
    n = B.screw_count()
    for want in ('**Recess first: %s, %g deep**' % (size('recess'), B.HATCH['recess_depth']), '**Opening: %s**' % size('opening'),
                 'a lip %g thick' % B.hatch_lip_t(), '| hatch lid | 1 | %s | 19 |' % size('lip'), 'middle %s' % size('middle'),
                 '| chipboard screw 4.0 x 50, countersunk | %d |' % n['long'], '| chipboard screw 4.0 x 40, countersunk | %d |' % n['short'],
                 '| countersunk socket screw M4 x %g (ISO 10642), for a %g mm hex key | %d |' % (B.HATCH_SCREW['l'], B.HATCH_SCREW['key'], len(B.hatch_screws())),
                 'BX_HatchTemplate', 'BX_HatchRing', 'only %g deep' % B.SCREW_SHORT['pilot_depth']):
        assert want in guide, want
    for want in ('| hatch lid | 1 | %s | 19 |' % size('lip'), '%s, %g deep' % (size('recess'), B.HATCH['recess_depth']), size('opening')):
        assert want in easy, want
    # nothing left of the side that was screwed on dry and glued last
    for doc in (guide, easy, measuring):
        for gone in ('RIGHT, DRY', 'packing tape', 'slow epoxy', '**slow** epoxy', 'M4 x 30', 'right side off', 'open right side', 'dry right side',
                     'right side is not glued', 'glue the right side with', 'open side', 'final glue-up', 'tape its seams'):
            assert not re.search(r'\b%s\b' % re.escape(gone) if gone[0].isalpha() else re.escape(gone), doc), gone
