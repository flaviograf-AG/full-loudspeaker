"""the woofer's T guard, the radiators' X guards, their sockets and drilling templates (design:
docs/superpowers/specs/2026-12-19-driver-guards-design.md). Reads box/guards_report.json, written by box/build_guards.py."""
import json
import math
import os
import re
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402


@pytest.fixture(scope='module')
def rep():
    with open(os.path.join(HERE, 'guards_report.json'), encoding='utf-8') as fh:
        return json.load(fh)


def test_woofer_guard_is_a_T_on_three_anchors(rep):
    """side arms 26 deg above level, one straight down, round the woofer 232 mm under the coax (ruling R33, 2026-12-25: 64 deg from
    straight up, clear of the upper front corner cuts; 55 deg, with the woofer 55 mm lower, until then)"""
    w = rep['woofer']
    assert w['azimuths_deg'] == [-64.0, 64.0, 180.0]
    assert w['anchor_r'] == pytest.approx(124.5)
    got = sorted((round(x, 1), round(z, 1)) for x, z in w['anchors_xz'])
    assert got == [(-111.9, 300.2), (0.0, 121.1), (111.9, 300.2)]


def test_radiator_guard_is_an_X_on_four_anchors(rep):
    r = rep['radiator']
    assert r['azimuths_deg'] == [45.0, 135.0, 225.0, 315.0]
    assert r['anchor_r'] == pytest.approx(116.5)
    for x, y in r['anchors_xy']:
        assert abs(x) == pytest.approx(116.5 / math.sqrt(2), abs=0.01) and abs(y) == pytest.approx(116.5 / math.sqrt(2), abs=0.01)


@pytest.mark.parametrize('key, moving', [('woofer', 26.7), ('radiator', 26.3)])
def test_arms_clear_the_moving_parts(rep, key, moving):
    g = rep[key]
    assert g['moving_front_mm'] == pytest.approx(moving)
    assert g['arm_back_from_mdf_mm'] == pytest.approx(31.0)
    assert g['arm_back_from_mdf_mm'] - g['moving_front_mm'] >= 4.0
    assert g['measured_nearest_to_mdf_in_cone_area_mm'] >= 31.0 - 0.01   # measured on the mesh inside the frame's circle


@pytest.mark.parametrize('key', ['woofer', 'radiator'])
def test_feet_and_flanges_stay_off_the_frame(rep, key):
    g = rep[key]
    assert g['foot_to_frame_mm'] >= 1.5
    assert g['flange_to_frame_mm'] >= 0.4


def test_woofer_guard_clear_of_the_head(rep):
    w = rep['woofer']
    assert w['to_head_mm'] >= 3.0
    assert w['overlaps_head'] is False


def test_woofer_holes_inside_the_baffle(rep):
    w = rep['woofer']
    # 5.0 with 18 mm sides; 4.0 with the owner's 19 mm. The box's baffle covers the sides' edges, so the 13 mm hole in the
    # 22 mm baffle never meets a side (the 5 mm rule was for a baffle between the sides: build_guards.BAFFLE_BETWEEN_SIDES)
    # (-5.90 since the arms turned to 64 deg, ruling R33: the hole lies over the side's front edge, 9 mm of baffle behind it)
    assert w['hole_edge_to_side_panel_inner_face_mm'] == pytest.approx(-5.90, abs=0.01)
    assert rep['socket']['hole_depth'] < 22.0                          # blind in the baffle
    assert w['flange_to_box_edge_mm'] == pytest.approx(11.10, abs=0.01)   # FLANGE_EDGE_MIN 10 (21.02 at 55 deg)


def test_woofer_flanges_clear_the_corner_cuts(rep):
    """ruling R33: the T's upper flanges 7.51 mm off the corner cuts' edges on the baffle face, measured on the cut's plane
    (head/layout.py corner_cut); build_guards.FLANGE_CUT_EDGE_MIN 7. At 55 deg they came 2.62 mm off, and their holes left
    5.7 mm of MDF behind the cut face"""
    w = rep['woofer']
    assert w['flange_to_cut_edge_mm'] == pytest.approx(7.51, abs=0.01)
    src = open(os.path.join(HERE, 'build_guards.py'), encoding='utf-8').read()
    assert float(re.search(r'^FLANGE_CUT_EDGE_MIN = ([\d.]+)', src, re.M).group(1)) == 7.0
    assert B.mdf_behind_cut() == pytest.approx(18 / math.sqrt(3), abs=0.01)     # set by the backing block, not the sockets


@pytest.mark.parametrize('part', ['woofer_guard', 'radiator_guard', 'socket', 'woofer_template', 'radiator_template'])
def test_parts_print_without_supports(rep, part):
    p = rep['parts'][part]
    assert p['nonmanifold'] == 0
    assert p['flattest_face_deg'] >= 44.5
    assert p['starts_in_air'] == 0
    assert max(p['size_mm'][:2]) <= 420.0 and p['size_mm'][2] <= 500.0


def test_bulb_snaps_and_holds(rep):
    b = rep['bulb']
    assert b['bulb_d'] == pytest.approx(6.6) and b['throat_d'] == pytest.approx(5.4)
    assert b['squeeze_to_pass_mm'] == pytest.approx(0.6)
    assert b['strain_pct'] <= 1.5
    assert b['preload_mm'] == pytest.approx(0.2, abs=0.01)    # measured from the two profiles: bulb cone into the flare
    assert b['cavity_clear_mm'] >= 0.15                       # elsewhere the bulb is free in the cavity
    assert b['foot_to_flange_gap_mm'] == pytest.approx(0.0, abs=0.01)
    assert b['slot_inside_foot_bore'] is True


def test_socket_fits_its_hole(rep):
    s = rep['socket']
    assert s['hole_d'] == 10.0 and s['hole_depth'] == 13.0
    assert s['body_d'] < s['hole_d'] < s['rib_d']
    assert s['rib_d'] - s['hole_d'] == pytest.approx(0.6)
    assert s['body_length'] < s['hole_depth'] <= B.T - 5.0                # 5 mm of the 19 mm side left behind a radiator socket


def test_side_hole_rule_follows_the_box():
    """build_guards enforces its 5 mm side-hole rule only for a baffle between the sides; box_layout's baffle covers them"""
    src = open(os.path.join(HERE, 'build_guards.py'), encoding='utf-8').read()
    flag = re.search(r'^BAFFLE_BETWEEN_SIDES = (True|False)$', src, re.M).group(1) == 'True'
    baffle = [p for p in B.panels() if p.name == 'baffle'][0]
    assert flag == (baffle.a < B.W)


@pytest.mark.parametrize('key, n', [('woofer_template', 3), ('radiator_template', 4)])
def test_templates_put_the_holes_on_the_anchors(rep, key, n):
    t = rep[key]
    assert len(t['bores']) == n
    assert max(t['bore_error_mm']) <= 0.01
    assert t['bore_d'] == pytest.approx(10.2, abs=0.01)
    assert t['ring_inner_r'] == pytest.approx(t['frame_r'] + 0.2)


def test_stl_files():
    for name in ('BX_WooferGuard', 'BX_RadiatorGuard', 'BX_Socket', 'BX_WooferTemplate', 'BX_RadiatorTemplate'):
        p = os.path.join(HERE, 'print', name + '.stl')
        assert os.path.getsize(p) > 5_000, name


def test_pictures_exist():
    """the T in place under the head, the X on its side panel, and a cut through a seated bulb"""
    for name in ('woofer_front', 'woofer_three_quarter', 'radiator_three_quarter', 'bulb_in_socket_section'):
        assert os.path.getsize(os.path.join(HERE, 'renders', 'guard_%s.png' % name)) > 20000


@pytest.mark.parametrize('kind', ['woofer', 'radiator'])
def test_templates_carry_index_marks(rep, kind):
    """final review 2026-12-19: a ring that only hugs the frame can be laid down turned; a pointer marks straight up
    and two notches the level line through the driver's centre, all measured on the template's mesh"""
    m = rep['%s_template' % kind]['index_marks']
    assert m['pointer_deg'] == 0.0 and m['pointer_out_mm'] >= 4.0
    assert m['notches_deg'] == [90.0, 270.0] and min(m['notch_depth_mm']) >= 1.5
    assert abs(m['plain_edge_mm']) < 0.05                               # elsewhere the edge is the plain ring


def blender():
    import shutil
    for p in (os.environ.get('BLENDER'), shutil.which('blender'),
              r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'):
        if p and os.path.exists(p):
            return p
    pytest.skip('Blender not found')


@pytest.mark.parametrize('width, says', [('240', 'under 250'), ('250', 'belly')])
def test_build_refuses_widths_the_guards_do_not_fit(width, says):
    """final review 2026-12-19: W < 250 is refused by the width rule. At W 250 the build stops too: the head's bubble
    stands past the box's sides (until 2026-12-23 the T's 5 mm side-panel rule stopped it first; that rule now applies only
    to a baffle between the sides, build_guards.BAFFLE_BETWEEN_SIDES, and the box's baffle covers them)"""
    import subprocess
    head_model = os.path.join(os.path.dirname(HERE), 'head', 'closed_head.blend')
    if not os.path.exists(head_model):   # the head's build writes it and git ignores it: a fresh clone has none until then
        pytest.skip('head/closed_head.blend not built yet: run the head build first (head/README.md)')
    env = dict(os.environ, CH_BOX_W=width)
    r = subprocess.run([blender(), '-b', head_model, '--python-exit-code',
                        '3', '--python', os.path.join(HERE, 'build_guards.py')], env=env, capture_output=True, text=True,
                       timeout=120, cwd=HERE)
    assert r.returncode == 3
    assert says in r.stdout + r.stderr
