"""The whole speaker in 3D (build_box.py, Blender): nothing clashes, and the braces' and boards' meshes agree with box_layout's
volume ledger. Reads box/assembly_report.json."""
import json
import os

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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
    """the head's face 0.5 mm off the baffle: the two gel pads between them, squeezed 0.5 mm (head/layout.py)"""
    t = rep['tightest']
    assert (t['a'], t['b']) == ('CH_Head', 'MDF_baffle') and t['gap_mm'] == pytest.approx(0.5, abs=0.05)


def test_meshes_agree_with_the_ledger(rep):
    v = rep['volumes_l']
    assert v['braces_mesh'] == pytest.approx(v['braces_ledger'], abs=0.01)
    assert v['boards_mesh'] == pytest.approx(v['boards_ledger'], abs=0.03)
    assert v['corner_blocks_mesh'] == pytest.approx(v['corner_blocks_ledger'], abs=0.01)


def test_every_part_is_there(rep):
    names = set(rep['parts'])
    for n in ('MDF_top', 'MDF_bottom', 'MDF_baffle', 'MDF_back', 'MDF_side_left', 'MDF_side_right', 'Brace_upper', 'Brace_lower',
              'Woofer', 'W_cone', 'Radiator_left', 'Radiator_right', 'Guard_woofer', 'Guard_radiator_left', 'Guard_radiator_right',
              'Board_W', 'Board_C', 'HeatsinkPlate', 'Rz_HS50', 'Post_plus', 'Post_minus',
              'CH_Head', 'CH_Tail', 'CH_Ring', 'CH_Guard', 'CH_CableGuide', 'CH_CableGuide_inner'):
        assert n in names, n
    assert sum(1 for n in names if n.startswith('Part_')) == 18
    assert sum(1 for n in names if n.startswith('Foot_')) == 4 and sum(1 for n in names if n.startswith('CornerBlock_')) == 4
