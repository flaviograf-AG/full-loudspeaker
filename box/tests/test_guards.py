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
    assert w['anchor_r'] == pytest.approx(125.5)
    got = sorted((round(x, 1), round(z, 1)) for x, z in w['anchors_xz'])
    assert got == [(-112.8, 300.6), (0.0, 120.1), (112.8, 300.6)]


def test_radiator_guard_is_an_X_on_four_anchors(rep):
    r = rep['radiator']
    assert r['azimuths_deg'] == [45.0, 135.0, 225.0, 315.0]
    assert r['anchor_r'] == pytest.approx(117.5)                       # 116.5 until the radiators went flush (2026-12-27)
    for x, y in r['anchors_xy']:
        assert abs(x) == pytest.approx(117.5 / math.sqrt(2), abs=0.01) and abs(y) == pytest.approx(117.5 / math.sqrt(2), abs=0.01)
    assert r['socket_hole_to_recess_mm'] >= 3.0 - 0.01


@pytest.mark.parametrize('key, moving', [('woofer', 25.1), ('radiator', 19.8)])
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
    # (-5.90 since the arms turned to 64 deg, ruling R33, -6.80 round the woofer's recess: the hole lies over the side's front edge, 9 mm of baffle behind it)
    assert w['hole_edge_to_side_panel_inner_face_mm'] == pytest.approx(-6.80, abs=0.01)
    assert rep['socket']['hole_depth'] < 22.0                          # blind in the baffle
    assert w['flange_to_box_edge_mm'] == pytest.approx(10.20, abs=0.01)   # FLANGE_EDGE_MIN 10 (21.02 at 55 deg)


def test_woofer_flanges_clear_the_corner_cuts(rep):
    """ruling R33: the T's upper flanges 6.57 mm (7.51 until the woofer's recess) off the corner cuts' edges on the baffle face, measured on the cut's plane
    (head/layout.py corner_cut); build_guards.FLANGE_CUT_EDGE_MIN 6.5. At 55 deg they came 2.62 mm off, and their holes left
    5.7 mm of MDF behind the cut face"""
    w = rep['woofer']
    assert w['flange_to_cut_edge_mm'] == pytest.approx(6.57, abs=0.01)
    assert w['socket_hole_to_recess_mm'] >= 3.0 - 0.01                 # MDF left between a socket and the woofer's recess
    src = open(os.path.join(HERE, 'build_guards.py'), encoding='utf-8').read()
    assert float(re.search(r'^FLANGE_CUT_EDGE_MIN = ([\d.]+)', src, re.M).group(1)) == 6.5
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
    # the lip drops into the driver's empty recess, 0.2 of play, and stops short of its floor (2026-12-27: flush frames)
    recess_d, deep = (B.WOOFER_RECESS_D, B.WOOFER_RECESS) if key == 'woofer_template' else (B.RAD_RECESS_D, B.RAD_RECESS)
    assert t['lip_r'] == pytest.approx(recess_d / 2 - 0.2, abs=0.01) and 3.0 <= t['lip_h'] < deep - 1.0


def test_stl_files():
    for name in ('BX_WooferGuard', 'BX_RadiatorGuard', 'BX_Socket', 'BX_WooferTemplate', 'BX_RadiatorTemplate', 'BX_BraceTemplate'):
        p = os.path.join(HERE, 'print', name + '.stl')
        assert os.path.getsize(p) > 5_000, name


def test_brace_template_matches_the_braces(rep):
    """the braces' router guide (spec 8.3): a 10 mm plate with a 6 x 4 mm lip 0.5 clear of the 222 x 319 brace, the four windows
    cut through it, a O3 mark at the wire hole and BACK cut into the bed face. u runs across from the brace's left edge, v from its
    front edge (x + IW / 2, y - (Y0 + TB)); all of it measured on the mesh"""
    t = rep['brace_template']
    assert t['size_mm'] == pytest.approx([231.0, 328.0, 16.0], abs=0.05)
    # plate, lip, pocket and corner radius are measured on the mesh (the up-facing faces' two levels, the pocket's outline on the plate,
    # the arcs' middle vertices), not echoed from the build's constants
    assert t['plate_t'] == pytest.approx(10.0, abs=0.01)
    assert t['lip'] == pytest.approx(dict(depth=6.0, width=4.0, clear=0.5), abs=0.01)
    assert t['pocket_clear_uv'] == pytest.approx([0.5, 0.5], abs=0.01)                    # the pocket is 223 x 320, round the 222 x 319 brace
    assert t['pocket_uv'] == pytest.approx([-0.5, B.IW + 0.5, -0.5, B.ID + 0.5], abs=0.01)
    assert t['size_mm'][0] == pytest.approx(B.IW + 2 * (0.5 + 4.0)) and t['size_mm'][1] == pytest.approx(B.ID + 2 * (0.5 + 4.0))
    assert t['size_mm'][2] == pytest.approx(t['plate_t'] + t['lip']['depth'])
    want = [[x0 + B.IW / 2, x1 + B.IW / 2, y0 - (B.Y0 + B.TB), y1 - (B.Y0 + B.TB)] for x0, x1, y0, y1 in B.brace_windows()]
    assert len(t['openings']) == 4
    for got, w in zip(t['openings'], want):
        assert got == pytest.approx(w, abs=0.05)
    assert t['opening_corner_r'] == pytest.approx(B.BRACE_CORNER_R, abs=0.05)
    hx, hy = B.wire_hole_xy()
    assert (hx + B.IW / 2, hy - (B.Y0 + B.TB)) == pytest.approx((111.0, 301.5))
    assert t['mark']['d'] == pytest.approx(3.0, abs=0.05)
    assert t['mark']['uv'] == pytest.approx([hx + B.IW / 2, hy - (B.Y0 + B.TB)], abs=0.05)
    assert t['text'] == 'BACK'
    assert t['text_depth_mm'] == pytest.approx(0.6, abs=0.02)
    # beside the mark, clear of every opening and of the lip, and the same side of the plate as the mark (the back rail)
    u0, u1, v0, v1 = t['text_box_uv']
    assert u0 > t['mark']['uv'][0] and v0 < t['mark']['uv'][1] < v1
    assert v1 < B.ID + 0.5 - 1.0 and u1 < B.IW - 1.0
    for ou0, ou1, ov0, ov1 in t['openings']:
        assert u1 < ou0 or u0 > ou1 or v1 < ov0 or v0 > ov1
    assert 'top-bearing pattern bit' in t['bit'] and '12.7' in t['bit']
    p = t['parts']
    assert p['nonmanifold'] == 0 and p['starts_in_air'] == 0 and p['flattest_face_deg'] >= 44.5
    assert p['size_mm'] == pytest.approx(t['size_mm'], abs=0.05)
    assert max(p['size_mm'][:2]) <= 420.0 and p['size_mm'][2] <= 500.0                      # the 420 x 420 bed
    # ruling R1: the letters' roofs, cut 0.6 into the bed face, are left out of the flattest face; each sits at the letters' depth
    assert p['engraved_roofs'] > 0
    assert p['engraved_roofs_z'] and all(z == pytest.approx(0.6, abs=0.02) for z in p['engraved_roofs_z'])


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
