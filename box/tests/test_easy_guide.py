"""docs/easy-guide.md against the model: every size, screw and crossover value it gives is the one the drawings are made from, and its
pictures and links exist"""
import json
import os
import re
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402

DOCS = os.path.join(HERE, '..', 'docs')
TEXT = open(os.path.join(DOCS, 'easy-guide.md'), encoding='utf-8').read()
FLAT = re.sub(r'\s+', ' ', TEXT)


def hole(panel, what):
    return next(h for h in B.holes() if h.panel == panel and what in h.what)


def test_sizes():
    F = B.FEET
    guards = json.load(open(os.path.join(HERE, 'guards_report.json'), encoding='utf-8'))['woofer']
    room = guards['arm_back_from_mdf_mm'] - (B.WOOFER_SURROUND_H - B.WOOFER_INSET) - 12.0
    w, r = hole('baffle', 'woofer cut-out'), hole('side_left', 'radiator cut-out')
    for want in ('%g wide, %g deep, %g tall' % (B.W, B.D, B.H),
                 'leans back %g°' % B.TILT_DEG,
                 '| woofer, in the front | Ø%g, %g deep | Ø%g |' % (B.WOOFER_RECESS_D, B.WOOFER_RECESS, B.WOOFER_CUTOUT_D),
                 '| Ø%g, %g deep | Ø%g |' % (B.RAD_RECESS_D, B.RAD_RECESS, B.RAD_CUTOUT_D),
                 'Woofer centre: %g from the left edge, %g from the bottom edge' % (B.from_left(w.x), w.z - B.ZB - B.T),
                 'Radiator centre: %g from the front edge, %g from the bottom edge' % (r.y - B.Y0 - B.TB, r.z - B.ZB - B.T),
                 '| radiator ring | Ø%g, %g thick |' % (B.RAD_FRAME_D, B.RAD_FLANGE_T),
                 '%g thick' % B.WOOFER_FLANGE_T,
                 '| FL, FR (front) | %.1f | M8 x %g |' % (B.foot_h(True), F['bolt_front_l']),
                 '| BL, BR (back) | %.1f | M8 x %g with' % (B.foot_h(False), F['bolt_back_l']),
                 'stick out %g past the sides' % (F['top_out_back'] - B.FOOT_FROM_SIDE),
                 'still has %.1f mm to its guard' % room,
                 '%g along each edge' % B.CUT_LEG,
                 '| front (baffle) | 1 | %g x %g | %g |' % (B.W, B.H - 2 * B.T, B.TB),
                 '| sides | 2 | %g x %g | %g |' % (B.ID, B.H - 2 * B.T, B.T),
                 '| braces | 2 | %g x %g | %g |' % (B.IW, B.ID, B.BRACE_T)):
        assert want in FLAT, want


def test_crossover_values():
    parts = json.load(open(os.path.join(HERE, '..', 'analysis', 'parts_bom.json'), encoding='utf-8'))['parts']
    rows = dict(re.findall(r'^\| (L\d|C\d|R[mtw]) \| ([\d.]+ (?:mH|µF|Ω))', TEXT, re.M))
    unit = {'mH': 'mH', 'uF': 'µF', 'ohm': 'Ω'}
    assert rows == {p['part']: '%g %s' % (p['value'], unit[p['unit']]) for p in parts}


@pytest.mark.parametrize('doc', ['easy-guide.md', 'box-build.md', 'measuring.md', 'sound-design.md'])
def test_links_and_pictures_exist(doc):
    text = open(os.path.join(DOCS, doc), encoding='utf-8').read()
    for t in re.findall(r'\]\(([^)#\s]+)', text):
        if not t.startswith('http'):
            assert os.path.exists(os.path.join(DOCS, t)), t
