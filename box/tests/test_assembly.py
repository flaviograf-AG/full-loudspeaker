"""The whole speaker in 3D (build_box.py, Blender): nothing clashes, the braces' and the board's meshes agree with box_layout's
volume ledger, the feet and the board sit where the layouts put them; the STL for GitHub's 3D viewer stays under its 10 MB
limit. Reads box/assembly_report.json, box/assembly.stl, box/feet_report.json and box/board_layout.json."""
import json
import math
import os
import struct
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import board_layout as BL                                             # noqa: E402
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
    led = {i: x for i, x, _ in B.displacement_ledger()}             # the ledger's names since 2026-12-26 (spec 5.2, 5.4)
    assert v['braces_ledger'] == pytest.approx(led['two cross braces'], abs=0.0005)
    assert v['boards_ledger'] == pytest.approx(led['crossover board'], abs=0.0005)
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
              'Board_X', 'HeatsinkPlate', 'Rw_HS50', 'Post_plus', 'Post_minus',
              'CH_Head', 'CH_Tail', 'CH_Ring', 'CH_Guard', 'CH_CableGuide', 'CH_CableGuide_inner'):
        assert n in names, n
    assert not [n for n in names if n.startswith('Board_') and n != 'Board_X']   # one board since 2026-12-26 (spec 5.2)
    assert sum(1 for n in names if n.startswith('Part_X_')) == 11   # the 12 parts, less Rw on the heat-sink plate
    assert sum(1 for n in names if n.startswith('Part_')) == 11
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
    """the four printed feet as placed under the box, measured on their meshes (build_box.py feet(); Review Focus 1 of the
    crossover-on-the-floor plan): each foot the kind of its corner, its pin 20 mm towards the box's middle from its bolt (behind it
    on the front feet, in front of it on the back ones), its body reaching outboard on its own side to the beans' outer ends (20
    past the side face) plus the pocket's clearance and wall, the tall ones at the front, and the foot's lowest point where the
    tilted bottom face's far edge is"""
    with open(os.path.join(HERE, 'feet_report.json'), encoding='utf-8') as fh:
        frep = json.load(fh)
    reach = B.foot_tip_x() + B.L.PAD_CLEAR + B.FEET['wall']
    assert reach == pytest.approx(152.25)                              # 150.0 + 0.25 + 2.0
    feet = rep['feet']
    assert len(feet) == 4
    assert sorted(f['kind'] for f in feet) == sorted(('front_left', 'front_right', 'back_left', 'back_right'))
    for f in feet:
        x, y = f['axis_xy']
        front = y < B.Y0 + B.D / 2
        assert f['front'] == front
        assert f['kind'] == ('front' if front else 'back') + ('_left' if x < 0 else '_right'), f
        assert f['pin_xy'][1] - f['axis_xy'][1] == pytest.approx(B.pin_offset_y(front), abs=0.05), f
        assert f['pin_xy'][0] == pytest.approx(f['axis_xy'][0], abs=0.05)
        # a left foot built as a right one puts its beans inboard, under the box: its body then reaches 143.25, 9 mm short
        assert f['outer_x'] == pytest.approx(math.copysign(reach, x), abs=0.05), f
        # ruling R2: the bottom face leans TILT_DEG to the top, so the body's lowest point is its far edge, half_outline x tan below
        # the axis' height; the axis point itself lies in the counterbore, with no vertex
        half_outline = frep[f['kind']]['outline_mm'][1] / 2              # the bottom outline's half width along y (33.95)
        assert f['drop_mm'] == pytest.approx(B.foot_h(front) + half_outline * math.tan(math.radians(B.TILT_DEG)), abs=0.05)
    assert sorted(tuple(round(v, 1) for v in f['pin_xy']) for f in feet) == sorted(tuple(round(v, 1) for v in p) for p in B.pin_xy())
    assert sorted(tuple(round(v, 1) for v in f['axis_xy']) for f in feet) == sorted(tuple(round(v, 1) for v in p) for p in B.feet_xy())


@pytest.fixture(scope='module')
def board():
    with open(os.path.join(HERE, 'board_layout.json'), encoding='utf-8') as fh:
        return json.load(fh)['boards']['X']


def test_board_placed(rep, board):
    """the board face up on the floor (Review Focus 5 of the crossover-on-the-floor plan: on the back wall until 2026-12-26):
    each part's outline as measured on its mesh is to_box() of its footprint's bounds, so not flipped or mirrored; and the
    board's own mesh is where board_box() puts it, its feet down, its lead holes under the parts' leads (a mirrored board would
    put them across)"""
    parts = rep['board_parts']
    assert sorted(parts) == sorted(p['id'] for p in board['parts'])
    for p in board['parts']:
        fp = p['footprint']
        rings = fp[0] if isinstance(fp[0][0][0], list) else fp
        us = [q[0] for r in rings for q in r]
        vs = [q[1] for r in rings for q in r]
        x0, y0, _ = BL.to_box('X', min(us), min(vs))
        x1, y1, _ = BL.to_box('X', max(us), max(vs))
        assert parts[p['id']] == pytest.approx([x0, y0, x1, y1], abs=0.05), p['id']
    bb = B.board_box()
    with open(os.path.join(HERE, 'board_report.json'), encoding='utf-8') as fh:
        depth = json.load(fh)['X']['size_mm'][2]                       # the face to the tallest foot's tab
    assert rep['board_bbox'] == pytest.approx([bb['x0'], bb['x1'], bb['y0'], bb['y1'], bb['z_face'] - depth, bb['z_face']], abs=0.01)
    leads = rep['board_leads']
    for p in board['parts']:
        want = [c for u, v in p['leads'] for c in BL.to_box('X', u, v)[:2]]
        assert [c for q in leads[p['id']] for c in q] == pytest.approx(want, abs=0.05), p['id']


def test_floor_pairs_checked(rep):
    """the floor's parts are checked against what is round them (spec 2026-12-26, 5.2-5.3): the board and its parts 2 mm off the
    corner blocks and the floor, 10 off the binding posts; Rw and its plate 7.5 off the board and its parts; the plate 5 off the
    corner blocks"""
    want = {}
    board = ['Board_X'] + [n for n in rep['parts'] if n.startswith('Part_')]
    blocks = [n for n in rep['parts'] if n.startswith('CornerBlock_')]
    for a in board:
        for b in blocks + ['MDF_bottom']:
            want[(a, b)] = 2.0
        for b in ('Post_plus', 'Post_minus'):
            want[(a, b)] = 10.0
    for a in ('HeatsinkPlate', 'Rw_HS50'):
        for b in board:
            want[(a, b)] = 7.5
    for b in blocks:
        want[('HeatsinkPlate', b)] = 5.0
    got = {(c['a'], c['b']): c['wanted_mm'] for c in rep['clearances']}
    assert {k: got.get(k) for k in want} == want
    assert len(blocks) == 4 and len(board) == 12              # the board and its 11 parts
