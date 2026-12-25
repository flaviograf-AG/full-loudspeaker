"""The whole speaker in 3D (build_box.py, Blender): nothing clashes, and the braces' and boards' meshes agree with box_layout's
volume ledger; the STL for GitHub's 3D viewer stays under its 10 MB limit. Reads box/assembly_report.json and box/assembly.stl."""
import json
import math
import os
import struct
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402


@pytest.fixture(scope='module')
def rep():
    with open(os.path.join(HERE, 'assembly_report.json'), encoding='utf-8') as fh:
        return json.load(fh)


def test_no_clash(rep):
    assert rep['problems'] == []
    assert all(v == 0 for v in rep['box_panels_nonmanifold'].values())
    for c in rep['clearances']:
        assert c['gap_mm'] >= c['wanted_mm'], c


def test_tightest_is_the_heads_face_on_its_pads(rep):
    """the head's pad lands 0.5 mm off the box top: the seven gel pads between them, 2 mm thick in 1 mm pockets, squeezed 0.5 mm
    (head/layout.py PAD_SQUEEZE). The Q head rests on the top alone (spec 2026-12-24-q-head-design.md, section 4): nothing rests
    against the box front any more, so the head stands 12 mm off the baffle (until the Q head the tightest pair was the head's
    front face on the baffle, 0.5 mm, its two front pads between)"""
    t = rep['tightest']
    assert (t['a'], t['b']) == ('CH_Head', 'MDF_top') and t['gap_mm'] == pytest.approx(0.5, abs=0.05)
    baffle = [c for c in rep['clearances'] if (c['a'], c['b']) == ('CH_Head', 'MDF_baffle')][0]
    assert baffle['gap_mm'] > 10.0


def test_meshes_agree_with_the_ledger(rep):
    v = rep['volumes_l']
    assert v['braces_mesh'] == pytest.approx(v['braces_ledger'], abs=0.01)
    assert v['boards_mesh'] == pytest.approx(v['boards_ledger'], abs=0.03)
    assert v['corner_blocks_mesh'] == pytest.approx(v['corner_blocks_ledger'], abs=0.01)
    # ruling R30: the backing blocks as cut, plus the inside's corner each cut takes, against the ledger's 'corner cuts and backing
    # blocks'
    assert v['cut_blocks_mesh'] == pytest.approx(v['cut_blocks_ledger'], abs=0.01)


def test_every_part_is_there(rep):
    names = set(rep['parts'])
    for n in ('MDF_top', 'MDF_bottom', 'MDF_baffle', 'MDF_back', 'MDF_side_left', 'MDF_side_right', 'Brace_upper', 'Brace_lower',
              'Woofer', 'W_cone', 'Coax', 'Coax_cone', 'Radiator_left', 'Radiator_right', 'Guard_woofer', 'Guard_radiator_left', 'Guard_radiator_right',
              'Board_W', 'Board_C', 'HeatsinkPlate', 'Rz_HS50', 'Post_plus', 'Post_minus',
              'CH_Head', 'CH_Tail', 'CH_Ring', 'CH_Guard', 'CH_CableGuide', 'CH_CableGuide_inner'):
        assert n in names, n
    assert sum(1 for n in names if n.startswith('Part_')) == 13     # option A's 14 parts, less Rz on the heat-sink plate
    assert sum(1 for n in names if n.startswith('Foot_')) == 4 and sum(1 for n in names if n.startswith('CornerBlock_')) == 4
    assert sum(1 for n in names if n.startswith('CutBlock_')) == 2


def test_view_stl_fits_github(rep):
    """GitHub's file viewer renders .stl files only, and only up to 10 MB (docs.github.com, "Working with non-code files"):
    assembly.stl is a well-formed binary STL (84-byte header and count, 50 bytes a triangle) under that size, and it is the one
    the build reported"""
    path = os.path.join(HERE, 'assembly.stl')
    size = os.path.getsize(path)
    with open(path, 'rb') as fh:
        fh.seek(80)
        (n,) = struct.unpack('<I', fh.read(4))
    assert size == 84 + 50 * n
    assert size < 10_000_000
    assert n == rep['view_stl']['triangles'] and size == rep['view_stl']['bytes']
    assert 100_000 < n <= 150_000                                     # decimated to the build's VIEW_MAX_TRIS, not much below


def test_feet_placed(rep):
    """the four printed feet as placed under the box, measured on their meshes (build_box.py feet()): the pin 20 mm behind each
    bolt, the tall ones at the front, and the foot's lowest point where the tilted bottom face's far edge is"""
    with open(os.path.join(HERE, 'feet_report.json'), encoding='utf-8') as fh:
        half_outline = json.load(fh)['back']['outline_mm'][1] / 2         # the bottom outline's half width along y (33.5)
    feet = rep['feet']
    assert len(feet) == 4
    for f in feet:
        assert f['pin_xy'][1] - f['axis_xy'][1] == pytest.approx(B.FEET['pin_offset'], abs=0.05)   # behind the bolt (Review Focus 4)
        assert f['pin_xy'][0] == pytest.approx(f['axis_xy'][0], abs=0.05)
        assert f['front'] == (f['axis_xy'][1] < B.Y0 + B.D / 2)
        # ruling R2: the bottom face leans TILT_DEG to the top, so the body's lowest point is its far edge, half_outline x tan below
        # the axis' height; the axis point itself lies in the counterbore, with no vertex
        assert f['drop_mm'] == pytest.approx(B.foot_h(f['front']) + half_outline * math.tan(math.radians(B.TILT_DEG)), abs=0.05)
    assert sorted(tuple(round(v, 1) for v in f['pin_xy']) for f in feet) == sorted(tuple(round(v, 1) for v in p) for p in B.pin_xy())
    assert sorted(tuple(round(v, 1) for v in f['axis_xy']) for f in feet) == sorted(tuple(round(v, 1) for v in p) for p in B.feet_xy())
