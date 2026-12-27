"""Checks on closed_head_report.json: one group per task of the plan (docs/superpowers/plans/2026-12-18-closed-head.md)."""
import math
import os
import sys
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # head/
sys.path.insert(0, HERE)
import layout as L                                              # noqa: E402  (studs, cable holes: head revision Task 4)
Z4 = 477.6013113193157
BAFFLE = -116.5195          # Q head (2026-12-24): Q's flat ring plus 1 mm, worked out in test_layout.py (was -115.2574)
Y_BOX_BACK = BAFFLE + 360.0                                     # the box's back face (design 2026-12-22, §1: depth 360)
SOCKET_Y0 = L.Y_SEAM - L.SOCKET_L                               # the socket's front face: Y 82 since Task 3 (ruling T3-c9)
RAYS_FLOOR = 4300           # the bubble audit's ray count: 4320 on the first run of the revised head (2026-12-22), rounded down to 100
# the print check's overhangs flatter than 30 degrees from level that are neither the seam ring (tail) nor in the air inside (the
# head's front contact face, on supports, went with the flower front). Limits set from Task 7's first run (2026-12-22):
# - head 2.8 cm2: the four countersinks' front crescents (about 0.2 cm2 each past 45 degrees), the plate's two rear corners at the
#   bed (0.25 each) and the ends of the feet's slots and the pads' pockets (0.1 each). 0.7 on top: a new unsupported face bigger
#   than a fingertip shows. TL v2's head allowed 22.6. 3.0 since 2026-12-23: two more countersinks (the low seam screws). 3.4 on
#   the Q head (2026-12-25): the stripe's grooves where it runs on Q's 45-degree back at the top tip, Y 60 to 80 (0.54). Since the
#   Q head's seven pads (plan Task 6, ruling R27) the pads' walls are summed apart (pad_walls, below), the old four's (0.9) with
#   them: 2.5 measured, so 1.0 on top (2.9 since 2026-12-27: the roofs of the seam screws' pockets)
# - head pad_walls 4.0 cm2: the seven pads' 1 mm walls that face the bed in the nose-up print, the pockets' front walls and the
#   lands' rear walls (3.51 measured: bean 1.71, each corner oval 0.34, each stud oval 0.28). A 1 mm step prints without supports
# - tail 12.5 cm2: the O-ring groove's rear ledge (12.55, named in test_seam_overhangs_named) and nothing else. 0.5 on top, so
#   any new unsupported face shows
HEAD_OTHER_CM2 = 3.5
PAD_WALLS_CM2 = 4.0
TAIL_OTHER_CM2 = 13.0
# the ribs on their snap-off support in the nose-up print (owner 2026-12-23), measured on the print file's mesh: the support's foot
# on the bed (its plate, r 25.625 to 62.5, and the ring under it, from r 24.625), the band where only the tabs cross the gap (from
# the plate's top at Y 83, 27 mm up, to the rib's rear edge at Y 81, 29 mm up) and where the rib runs whole onto the ring
SUPPORT_FOOT_MM = 62.5 - 24.625
SUPPORT_TABS_ONLY_MM = (27.05, 28.95)


# ---- Task 1: the fork and the round head
def test_source_and_axis(report):
    assert report['source'] == {'repo': 'printed-transmission-line-speaker', 'commit': '7afe734'}
    assert report['params']['Z4'] == pytest.approx(Z4, abs=1e-9)


def test_parts_closed_and_no_tl_body(report):
    for name in ('CH_Head', 'CH_Ring', 'CH_Guard'):
        assert report['parts'][name]['nonmanifold'] == 0
    assert report['booleans']['fallbacks'] == []
    assert not any(n.startswith('TL2_') or n in ('CH_Body', 'CH_RearCap') for n in report['parts'])


def test_driver_seat_is_the_5_5s(report):                       # revision 2026-12-19: SICA 5.5 C 1.5 CP
    s = report['head_info']['seat']
    assert s['hole_az_deg'] == [30.0, 90.0, 150.0, 210.0, 270.0, 330.0]          # 6 holes every 60 deg, none straight down
    assert (s['hole_pcr'], s['recess_r'], s['recess_depth'], s['open_r']) == (69.0, 74.5, 6.0, 56.5)
    assert report['params']['Y_SEAT'] == pytest.approx(-114.454 + 6.0, abs=1e-3)
    r = report['ring']
    assert r['inner_r'] == pytest.approx(61.5) and report['head_info']['es']['seam_r'] == pytest.approx(81.5)
    assert r['pocket_cover_mm'] >= 1.2
    # 6 screws every 60 deg would let the ring on at every 60 deg turn: only its keys may stop it, so each turn is tried
    assert set(r['tried_at_deg']) >= {0.0, 60.0, 120.0, 180.0, 240.0, 300.0} and r['fits_at_deg'] == [0.0]


# ---- Q head (spec 2026-12-24-q-head-design.md), Task 4: the front, where its backs meet the bubble, the cut flush with the box
def test_q_front(report):
    """spec checks 1 and 2: the built front lies on q_profile's within 0.2 mm (the audit's rays square to it, 72 azimuths, 20 points
    a meridian); the driver's front and the box front where they belong; the backs meet the bubble between Y -35.6 (gaps) and 89.3
    (tips), ahead of the seam"""
    q = report['q_front']
    assert q['max_dev_mm'] <= 0.2
    assert q['driver_front_y'] == pytest.approx(-114.4544, abs=1e-3) and q['baffle_y'] == pytest.approx(-116.5195, abs=1e-3)
    assert q['meet_y_min'] == pytest.approx(-35.6, abs=0.5) and q['meet_y_max'] == pytest.approx(89.3, abs=0.5)


def test_q_back_meets_cleanly(report):
    """the wall where Q's backs run into the bubble, and Q's backs kept clear of what stands on the bubble"""
    q = report['q_front']
    assert q['min_wall_at_meet_mm'] >= 2.4
    assert sorted(q['features_clear_mm']) == ['cable_pipes', 'letter_T', 'letter_W', 'low_seam_screws', 'scoops']
    assert all(v >= 2.0 for v in q['features_clear_mm'].values())


# ---- Q head, Task 5: the protector's magnets printed into the head at r 94 on the gaps, magnets in its feet (spec section 5, amended
# 2026-12-25; check 11)
def test_magnets_printed_in(report):
    """spec check 11, on the built mesh: four closed pockets (each a hollow of its own, sealed in the plastic), the roof 2.0 behind the
    front at its most rearward point and 4.5 or less at its most forward, the four roofs at one height in print, 2 mm or more to
    the ring's seam wall and 3 mm or more above the floor. The spec's figures: skin 2.0 to 4.3, web 2.25, floor 16.8"""
    m = report['magnets']
    assert [p['azimuth_deg'] for p in m['pockets']] == [45.0, 135.0, 225.0, 315.0]
    assert m['closed'] is True and all(p['closed'] is True for p in m['pockets'])
    assert m['skin_min_mm'] >= 2.0 and m['skin_max_mm'] <= 4.5                 # strict (Task 5 review): 2.003 as built
    roofs = [p['roof_y'] for p in m['pockets']]
    assert max(roofs) - min(roofs) <= 0.05
    assert m['pause_y'] == pytest.approx(max(roofs), abs=1e-6)
    assert m['seam_web_mm'] >= 2.0 and m['floor_clear_mm'] >= 3.0
    # how closed is decided, pocket by pocket: one shell of its own, closed, facing into the pocket and enclosing the 96-gon's volume,
    # no corner shared with the rest of the part, and inside it; the skin from rays along Y through the roof (490 a pocket)
    for p in m['pockets']:
        assert (p['shells'], p['shell_closed'], p['faces_inward'], p['shares_nothing'], p['inside_the_part']) == (1, True, True, True, True)
        assert p['hollow_cm3'] == pytest.approx(p['pocket_cm3'], rel=0.005) and p['pocket_cm3'] == pytest.approx(2.0779, abs=1e-4)
        assert p['skin_rays'] == 490
    # calibrated on the 2026-12-25 build, as the spec worked them out: roof Y -113.2029, 223.203 above the bed; skin 2.0 (to the mesh's
    # 0.009) to 4.32; web 2.25; the lower pockets 16.78 above the floor. Square to the front the roof's outer edge has 1.89 (the arc
    # falls away beyond r 90): the shape audit's thin-note, above its 1.6 limit
    assert m['pause_y'] == pytest.approx(-113.2029, abs=1e-4) and m['pause_above_bed_mm'] == pytest.approx(223.203, abs=1e-3)
    assert (m['skin_min_mm'], m['skin_max_mm']) == pytest.approx((2.003, 4.317), abs=0.005)
    assert (m['seam_web_mm'], m['floor_clear_mm'], m['wall_min_mm']) == pytest.approx((2.25, 16.782, 1.89), abs=0.005)
    # the magnet test piece: the same pocket, roof and skin, cut from the head; its pause 28.86 mm above its own bed
    t = m['test_piece']
    assert t['closed'] is True and t['skin_mm'] == [m['skin_min_mm'], m['skin_max_mm']]
    assert t['pause_y'] == m['pause_y'] and t['pause_above_bed_mm'] == pytest.approx(28.862, abs=1e-3)


def test_guard_feet(report):
    """the protector (spec section 5): its four feet on the seats at r 94, each 9 deep with a 20 x 3 magnet behind its lip (where the
    steel disc was); no foot touches the head, and the arms keep GUARD_CLEAR in front of the driver's flange"""
    g = report['guard']['guard']
    assert [f['azimuth_deg'] for f in g['feet']] == [45.0, 135.0, 225.0, 315.0]
    assert all(f['seat_r'] == pytest.approx(94.0, abs=1e-4) for f in g['feet'])      # Blender's vectors are single precision
    assert g['foot_t_mm'] == 9.0 and g['magnet_mm'] == [20.0, 3.0]
    assert g['lip']['over_magnet_edge_mm'] == 0.5 and g['plugs']['behind_magnet_mm'] == [20.0, 3.0]
    assert g['nearest_to_head_mm'] >= 0.15
    assert g['arms_in_front_of_flange_mm'] == pytest.approx(22.0, abs=0.05)
    # calibrated on the 2026-12-25 build: the magnets' faces 6.88 apart (5.93 to the steel disc's face); the arms end at r 65.7 (64.9),
    # the plugs 26.3 long (27.3) behind the thicker magnet
    assert g['magnet_gap_mm'] == pytest.approx(6.88, abs=0.01) and all(f['arm_end_r'] == pytest.approx(65.7, abs=0.05) for f in g['feet'])
    assert g['plugs']['length_mm'] == pytest.approx(26.3, abs=0.05) and g['plugs']['cm3_each'] == pytest.approx(8.19, abs=0.01)
    assert g['nearest_to_head_mm'] == pytest.approx(0.29, abs=0.01) and g['plastic_cm3'] == pytest.approx(71.0, abs=0.1)


# ---- Task 3: the floor and the cut to the box
def test_floor(report):
    f = report['floor']
    assert f['inner_z'] == pytest.approx(Z4 - 87.5, abs=1e-6)
    assert f['thickness_mm'] == pytest.approx(6.0, abs=0.05)


def test_cut_flush(report):
    """spec check 3: nothing of the head inside the box grown by the gaps (1.5 mm over the top and over the corner cuts, 3 mm past the
    sides), measured as a volume; the faces left over each corner cut lie on its plane moved out 1.5 mm"""
    c = report['cut']
    assert c['block'] == pytest.approx({'x0': -133.0, 'x1': 133.0, 'y0': BAFFLE - 1.5, 'z1': Z4 - 93.5}, abs=1e-3)
    assert c['inside_box_mm3'] == 0 and c['corner_cut_dev_mm'] <= 0.05
    assert c['insert_hole_to_floor_mm'] >= 8.0


def test_cage_bottom_bars_reach_the_hoops(report):
    """the two bars next to straight down meet the flat floor; they run on the hoops' cone until they do, so the bottom
    corners of hoops 0 and 1 stand on them (print check, 2026-12-19: before, those corners floated 38 and 73 mm). Since the
    bubble shrank with the cage (2026-12-22) the floor comes within a fraction of a mm of the cone at the cage's rim, so the
    bars meet it there: still ahead of the widest hoop, which stands furthest forward"""
    bars, h = report['cage_bars_on_floor'], report['cage_hooks']
    assert sorted(b['azimuth_deg'] for b in bars) == [12.0, 348.0]
    for b in bars:
        assert b['cone_r'] > b['floor_r']
        y1, y2 = b['meets_floor_y']
        assert h['cage_rim_y'] <= y1 < y2 < h['hoop_y']                   # ahead of the widest hoop


def test_cage_gussets(report):
    """owner 2026-12-23: nothing inside may hang free and ring. The ten barbed hooks that hung from the widest hoop became gussets
    in the corner between the hoop and the bar each stood at, joined to both (21.8 mm along the bar's edge), each with its thread
    eye (2 mm of plastic round it, as the hooks had); every one clears the wall, and none comes near the floor (owner 2026-12-19:
    the holder braces the bubble, so its shape is altered, never left out)"""
    h = report['cage_hooks']
    assert h['count'] == 10 and h['kind'] == 'gusset'
    assert h['h_mm'] == 15.0 and h['t_mm'] == 2.4 and h['eye_mm'] == [4.4, 4.0]
    assert h['on_bar_mm'] == pytest.approx(21.8, abs=0.3) and h['width_mm'] == pytest.approx([2.49, 17.32], abs=0.02)
    assert h['fused_probes'] == [50, 50]           # five probes a gusset in its overlaps find the hoop or the bar (review M3)
    assert h['eye_web_mm'] >= 2.0 and h['eye_web_mm'] == pytest.approx(3.1, abs=0.1)
    assert h['to_wall_mm'] >= 2.5
    assert h['eyes_at_y'] == pytest.approx([-36.9], abs=0.3)
    assert all(h['cage_rim_y'] < y < h['hoop_y'] for y in h['eyes_at_y'])     # between the cage's rim and the hoop they hang from


# ---- Q head, Task 6: the gel pads (spec 2026-12-24 section 4, check 10): a bean across the front, an oval on each corner block, one
# ahead of each stud (eight on the flower head, four from Task 4 to Task 6)
def test_seven_pads(report):
    """every pocket the pad's outline plus 0.25 and 1 deep, measured on the mesh by rays at mid-depth: the ovals 32.5 x 26.5 (the
    owner's 26 mm pad), the bean 95.5 long, 24.5 at its ends, 17.5 at its waist; every land on the floor (a ray up from just outside
    it meets the floor 1.5 mm up), the stud pads' lands inside the plate's side"""
    pads = {p['name']: p for p in report['pads']}
    assert sorted(pads) == ['bean', 'corner_l', 'corner_r', 'stud_fl', 'stud_fr', 'stud_rl', 'stud_rr']
    for p in pads.values():
        lp = [q for q in L.PADS if q.name == p['name']][0]
        assert (p['kind'], p['x'], p['y'], p['angle_deg']) == (lp.kind, pytest.approx(lp.x, abs=1e-4), pytest.approx(lp.y, abs=1e-4), lp.angle_deg)
        assert p['land_plane'] == pytest.approx(Z4 - 94.5, abs=1e-3)
        assert p['pocket_depth_mm'] == pytest.approx(1.0, abs=0.05)
        assert p['land_on_face'] is True
        want = dict(length=32.5, width=26.5) if p['kind'] == 'oval' else dict(length=95.5, end_left=24.5, end_right=24.5, waist=17.5)
        assert p['pocket_mm'] == pytest.approx(want, abs=0.02), p['name']
    for k in ('stud_fl', 'stud_fr', 'stud_rl', 'stud_rr'):
        assert max(abs(x) for x in pads[k]['land_x_mm']) <= L.plate()['x'] - 0.3                        # inside the plate's side
    assert pads['bean']['centre'][:2] == pytest.approx([0.0, -101.49], abs=0.05)                            # its area centre


def test_locating_holes(report):
    """spec section 4: front left a round hole 6.4 on its stud, front right a slot 6.4 wide and 12 long across (along X), the rear
    pair 8 x 16 along Y; each measured on the mesh by rays from its stud at the plate's mid-thickness"""
    for f in report['feet']:
        k = L.stud_key(f['x'], f['y'])
        assert f['hole']['kind'] == L.STUD_HOLES[k][0]
        assert (f['hole']['w'], f['hole']['l']) == pytest.approx(L.hole_size(k), abs=0.02), f
    assert sorted(f['hole']['kind'] for f in report['feet']) == ['round', 'slot_x', 'slot_y', 'slot_y']


def test_only_lands_come_closer(report):
    assert report['cut']['verts_inside_block_outside_lands'] == 0


# ---- head revision 2026-12-22, Task 2: the bubble as the 0.75 teardrop, the tail to tip A (old joint, studs and bores gone)
def test_bubble_shape(report):
    s = report['bubble_shape']
    assert s['outer_tip_y'] == pytest.approx(230.8, abs=0.3) and s['inner_end_y'] == pytest.approx(224.8, abs=0.3)
    assert s['belly_outer_d'] == pytest.approx(250.7, abs=0.6) and s['seam_opening_d'] == pytest.approx(141.1, abs=0.2)
    assert s['socket'] == pytest.approx({'y0': 82.0, 'y1': 110.0, 'r': 70.55}, abs=0.05)   # 28 long since Task 3 (rulings T3-c1, T3-c9)


def test_ribs_anchored_along_the_wall(report):
    """owner 2026-12-23: nothing inside may hang free and ring. The ribs' legs, which carried the hub to the print bed, hung from
    the wall like 80 mm flaps; now each rib follows the wall, 2 mm into its plastic, from the cage's rim to the socket's front face
    and 2 mm on into the ring (every buried edge has plastic beyond it). Its rear edge lies 1 mm ahead of the spigot's end (Y 81),
    from the inner 45-degree edge to r 70.77, and a 45-degree step takes it onto the ring's face, 1 mm from the spigot's front
    outer corner: nothing of a rib lies in the socket's bore. The rear edge stands on the snap-off support (next test)"""
    c = report['bubble_shape']['cage']
    assert 'rib_leg_r' not in c and 'rib_anchor_y' not in c
    assert c['rib_rear_y'] == 81.0 and c['support_r_out'] == 62.5 and c['bed_y'] == 110.0
    r = report['cage_ribs']
    assert r['rear_y'] == pytest.approx(SOCKET_Y0 - 1.0, abs=1e-6) and r['rear_clear_mm'] == 1.0 and r['ring_in_mm'] == 2.0
    assert r['outer_edges_fused'] is True and r['not_fused'] == []
    assert r['behind_face_min_r'] == pytest.approx(73.79, abs=0.01)       # behind the socket's front face only in the ring
    assert r['to_spigot_end_mm'] == pytest.approx(1.0, abs=0.01)
    assert r['edge_deg'] <= 45.0 + 1e-6                                  # the steepest face facing the bed but the rear edge
    assert r['to_fins_mm'] == pytest.approx(41.66, abs=0.05) and r['to_hooks_mm'] == pytest.approx(25.44, abs=0.05)
    assert r['holes'] == 25 and r['holes_max_y'] < r['rear_y']           # five lightening holes a rib, none past the rear edge
    assert sorted(rb['azimuth_deg'] for rb in r['ribs']) == [36.0, 108.0, 180.0, 252.0, 324.0]
    for rb in r['ribs']:
        assert rb['outer_edge_y'] == pytest.approx([-50.38, SOCKET_Y0 + 2.0], abs=0.01)
        assert rb['rear_edge_r'] == pytest.approx([25.625, 70.773], abs=0.01)


def test_rib_support(report):
    """owner 2026-12-23 chose snap-off supports: in each rib's plane a 3 mm plate from 2 mm behind the rear edge down to the bed,
    r 25.625 to 62.5, the five tied at the bed by a ring; six 1.6 x 1.6 mm tabs a rib cross the gap, 28 mm in from the seam face,
    each joined to both by its own plastic, and the rear edge bridges at most 8.3 mm (from the last tab to the step). Every tab
    stands inside the tail's spigot bore, so a nub left after snipping (as long as the gap at most) keeps 1.8 mm from the tail
    (review I1: with plates to r 66 the outer tab stood 1 mm in front of the spigot's end). The support meets the head only through
    its tabs and lifts out through the socket. The head's print file is the head joined to it; the finished head never holds it"""
    s = report['rib_support']
    assert s['plates'] == 5 and s['tabs'] == 30 and s['tabs_joined'] == 30 and s['tab_mm'] == [1.6, 1.6]
    assert s['gap_mm'] == pytest.approx(2.0, abs=0.05)
    assert s['plate_mm'] == pytest.approx([25.625, 62.5, 83.0, 110.0], abs=1e-3)
    assert s['ring_mm'] == pytest.approx([24.625, 27.625, 4.0], abs=1e-3)
    assert s['bridges_mm'] == pytest.approx([5.45, 8.27], abs=0.02) and s['bridges_mm'][1] <= 12.0
    assert s['tabs_below_seam_face_mm'] == pytest.approx(28.0, abs=1e-3)
    assert s['lifts_out_mm'] == pytest.approx(8.04, abs=0.02)
    assert s['tab_r_max'] == pytest.approx(62.5, abs=1e-3)
    assert s['tabs_inside_spigot_bore_mm'] == pytest.approx(1.859, abs=0.005) and s['tabs_inside_spigot_bore_mm'] >= 1.5
    assert s['nubs_to_tail_mm'] == pytest.approx(1.821, abs=0.01) and s['nubs_to_tail_mm'] >= 1.0
    assert s['cm3'] == pytest.approx(16.96, abs=0.05) and s['nonmanifold'] == 0
    p = s['print_object']
    assert p['name'] == 'CH_HeadPrint' and p['nonmanifold'] == 0
    # the tabs' ends inside the ribs (30 x 0.3 x 1.6 x 1.6 mm, 0.02 cm3) count once
    assert p['plastic_cm3'] == pytest.approx(report['parts']['CH_Head']['plastic_cm3'] + s['cm3'] - 0.023, abs=0.01)


def test_wool_fins(report):
    """owner 2026-12-23: the hooked fins became solid fins joined along their whole root, the eye low in the fin: five in the neck,
    and three in the tail's cone (it had none). Each stands 12 mm off its wall, with a 6 mm top along it (the neck's 4 mm top left
    2.37 mm round the eye where the wall flares), 2.5 mm of plastic or more round its eye, measured square to the wall (review
    I3: along the radius it read 2.73 on the tail's cone), and no face toward the bed flatter than 45 degrees in print (the tail's
    ramp is steeper: its cone leans 28.4 degrees). The tail's fins keep 3 mm from the seam bosses (review M4)"""
    w = report['wool']
    assert w['summary']['fins'] == 8 and w['summary']['gates'] == 2
    assert w['summary']['added_cm3'] == pytest.approx(3.95, abs=0.05)
    neck, cone = w['gates']
    assert (neck['part'], neck['leg'], cone['part'], cone['leg']) == ('head', 'neck', 'tail', 'cone')
    assert [f['azimuth_deg'] for f in neck['fins']] == [-90.0, -18.0, 54.0, 126.0, 198.0]
    assert [f['azimuth_deg'] for f in cone['fins']] == [60.0, 180.0, 300.0]
    assert (neck['ramp'], cone['ramp']) == (1.5, 1.05)
    for g in (neck, cone):
        assert g['h_mm'] == 12.0 and g['top_mm'] == 6.0
        for f in g['fins']:
            assert f['tip_h_mm'] == pytest.approx(12.0, abs=0.1) and f['overhang_deg'] <= 45.0
            assert f['eye_web_mm'] >= 2.5
    assert [f['eye_web_mm'] for f in neck['fins']] == pytest.approx([3.04, 2.89, 2.89, 2.89, 2.89], abs=0.02)
    assert [f['eye_web_mm'] for f in cone['fins']] == pytest.approx([2.65] * 3, abs=0.02)
    assert [f['to_seam_bosses_mm'] for f in cone['fins']] == pytest.approx([18.01, 21.48, 40.32], abs=0.05)   # longer bosses since 2026-12-27
    assert all(f['to_seam_bosses_mm'] >= 3.0 for f in cone['fins'])
    assert [f['root_mm'] for f in neck['fins']] == pytest.approx([21.9, 15.64, 15.64, 15.64, 15.64], abs=0.05)
    assert all(f['root_mm'] == pytest.approx(35.23, abs=0.05) for f in cone['fins'])
    assert all(f['y_range'][0] == pytest.approx(neck['foot_y_max'], abs=0.05) for f in neck['fins'])
    assert cone['foot_y'] == pytest.approx(cone['cone_from_y'] + 3.0, abs=0.01)
    assert all(f['y_range'] == pytest.approx([124.4, 159.7], abs=0.1) for f in cone['fins'])


def test_tail_is_tip_a(report):
    t = report['tail']
    assert report['parts']['CH_Tail']['nonmanifold'] == 0
    assert t['tip_y'] == pytest.approx(230.8, abs=0.3) and t['tip_y'] <= Y_BOX_BACK
    assert t['inner_overhang_max_deg'] <= 45.5
    assert t['spigot'] == pytest.approx({'r_out': 70.35, 'r_in': 64.35, 'y0': 82.0, 'y1': 110.0}, abs=0.05)


def test_stripe_runs_across_the_seam(report):
    """pre-flight ruling C: the stripe ends on the head within 1 mm of the seam, and goes on along the tail from 3 mm behind the
    seam to 15 mm short of its tip, with 4.5 mm of wall left under it"""
    o, y_seam, tip = report['ornament'], report['params']['Y_SEAM'], report['tail']['tip_y']
    assert y_seam - 1.0 <= o['stripe_head']['to_yz'][0] <= y_seam
    assert o['stripe_tail']['from_yz'][0] == pytest.approx(y_seam + 3.0, abs=0.1)
    assert o['stripe_tail']['to_yz'][0] == pytest.approx(tip - 15.0, abs=0.6)
    assert o['stripe_tail']['wall_left_mm'] >= 4.5


# ---- head revision 2026-12-22, Task 3: the seam joint (O-ring on the spigot, flush M4 screws: four, six since 2026-12-23)
def test_seam(report):
    s = report['seam']
    assert s['outer_step_mm'] <= 0.2 and s['under_groove_mm'] >= 3.0
    assert s['screws'] == 6 and [sc['az_deg'] for sc in s['screw_list']] == list(L.SEAM_SCREW_AZ)
    assert all(0.0 <= sc['flush_min_mm'] <= 0.6 and sc['through_both'] for sc in s['screw_list'])       # in pockets, never proud
    # tightening draws the tail INTO the socket (owner's audit 2026-12-27: square to the taper, the screws pushed it out with 0.48 of
    # their tension): on the meshes each insert's mouth lies behind its pocket, by the lean's sine
    assert all(sc['insert_behind_head_mm'] >= 3.0 for sc in s['screw_list'])
    assert all(sc['pull_home'] == pytest.approx(math.sin(math.radians(L.SEAM_LEAN_DEG)), abs=0.06) for sc in s['screw_list'])
    assert all(sc['seat_wall_mm'] >= 6.0 for sc in s['screw_list'])      # plastic under each screw's head
    # an M4 x 20 with the insert sunk 1 mm: at least 6 of its 8 mm engaged, and clear of the hole's end
    assert all(20.0 - sc['head_to_spigot_mm'] - 1.0 >= 6.0 and 20.0 - sc['head_to_spigot_mm'] <= 13.0 for sc in s['screw_list'])
    assert all(sc['insert_hole_blind'] and sc['to_stripe_mm'] >= 3.0 for sc in s['screw_list'])
    assert all(sc['to_groove_mm'] >= 1.5 and sc['to_seam_face_mm'] >= 1.5 for sc in s['screw_list'])   # ruling B
    assert all(sc['to_rib_mm'] >= 2.0 for sc in s['screw_list'])         # each boss, slid on, passes the ribs (ruling 2)
    assert all(sc['insert_wall_mm'] >= 2.0 for sc in s['screw_list'])    # plastic round each insert (ruling T3-c3)
    assert all(sc['bore_relief_mm'] >= 0.4 for sc in s['screw_list'])    # the holes' edges in the bore broken for the O-ring (T3-c10)
    assert s['tail_seam_ring_overhang_mm'] == pytest.approx(7.0, abs=1.0)   # printed on outside supports (§4)
    # held all round (owner 2026-12-23: the two low screws): no stretch of seam over 150 degrees without a screw
    # (from the countersinks as found on the mesh, each within 0.5 degree of its layout angle)
    assert s['largest_gap_deg'] == pytest.approx(144.5, abs=0.5) and s['largest_gap_deg'] <= s['largest_gap_max_deg'] == 150.0
    assert [sc['az_on_mesh_deg'] for sc in s['screw_list']] == pytest.approx(list(L.SEAM_SCREW_AZ), abs=0.5)
    # a straight 4 mm wide hex driver reaches each screw along its axis, 100 mm clear of the head, the tail, the box and the cables,
    # and its handle (15 mm round the axis, from 75 mm out) clears them too; key_open: nothing met within the rays' 200 mm
    assert s['key'] == dict(width_mm=4.0, reach_mm=100.0, to_cable_min_mm=1.0, ray_cap_mm=200.0, handle_from_mm=75.0, handle_r_mm=15.0)
    assert all(sc['key_clear_mm'] >= 100.0 and sc['key_to_cable_mm'] >= 1.0 for sc in s['screw_list'])
    assert all(sc['key_open'] == (sc['key_clear_mm'] >= 200.0) for sc in s['screw_list'])
    assert all(sc['key_handle_room_mm'] >= 15.0 for sc in s['screw_list'])
    assert s['groove']['front_lip_mm'] >= 1.5                            # the spigot's land ahead of the groove
    assert s['socket_lead']['axial_mm'] >= 4.5                           # Trelleborg Table 15: 4.5 or more at 15 degrees, cs <= 5.33
    assert s['socket_lead']['seam_face_mm'] >= 5.0 and s['socket_lead']['to_screw_holes_mm'] >= 1.5   # ruling T3-c9
    assert s['groove']['width_mm'] == pytest.approx(5.40, abs=0.02) and s['groove']['depth_mm'] == pytest.approx(3.10, abs=0.02)
    for sc in s['screw_list']:                                           # the limits the build raises on (Task 3 review, M6)
        assert sc['flush_min_mm'] >= 0.0 and sc['boss_overhang_deg'] <= 45.0 and sc['relief_to_csk_mm'] >= 2.0
        assert sc['hole_depth_mm'] == pytest.approx(14.0, abs=0.05)
        assert sc['groove_to_insert_mm'] >= 3.0                          # to the insert's outside, not the 5 mm hole (M5)
        # the hole leans SEAM_LEAN_DEG to the spigot's surface: an insert set flush with its mouth's centre stands this far proud
        # on one side (M2); the README tells the builder to sink it 1 mm
        assert sc['insert_proud_if_flush_mm'] == pytest.approx(3.0 * math.tan(math.radians(L.SEAM_LEAN_DEG)), abs=0.05) and sc['insert_proud_if_flush_mm'] < 1.0
    # the plate and its fill lie under the seam round straight down (Task 4, ruling T4-q3): the step is measured elsewhere
    lo, hi = s['outer_step_skipped_under_deg']
    assert -60.0 < lo < 0.0 < hi < 60.0 and s['outer_step_rays'] >= 400


# ---- head revision 2026-12-22, Task 4: the base plate, the four feet outside the bubble, the scoops, the spanner's room
def test_plate_and_feet(report):
    p = report['plate']
    assert p['t_mm'] == pytest.approx(8.0, abs=0.05) and p['under_air_t_mm'] == pytest.approx(6.0, abs=0.05)
    assert p['gap_to_bubble_mm'] == 0.0                         # no slot between plate and bubble behind the floor's end
    feet = report['feet']
    assert sorted((f['x'], f['y']) for f in feet) == sorted(L.STUDS)
    for f in feet:
        assert f['seat_flat_d_mm'] >= 22.0 and f['in_the_open'] is True     # the holes' sizes: test_locating_holes
        # ruling T4-q1: every nut shows from the box's side; only the rear ones from straight above (the front ones sit under
        # the belly, spec section 2). Front and rear by y, not by the list's order
        assert f['seen_from_above'] is (f['y'] >= 50.0)
        assert f['pad_to_hole_mm'] >= 3.0                       # the foot's pad pocket and its hole (feature gaps, 3 mm rule)


def test_spanner_room_on_the_mesh(report):                      # review focus 4
    assert all(f['obstacles'] == 6 for f in report['feet'])        # the two cables' routes, three legs each (Task 5; 2026-12-23)
    assert all(f['spanner_gap_mm'] >= 5.0 for f in report['feet'])                 # spec section 2: 5 mm, cables included
    assert min(f['spanner_gap_mesh_mm'] for f in report['feet'] if f['y'] > 50) >= 20.0   # ruling D: shell only
    # the cables as the 8 x 4 cord at its widest way round (final review 2026-12-22, I3), measured on the 260 rebuild: the rear
    # feet's room is the cord's, 10.69 since the cords run to the one hole under the tail (2026-12-23; 6.24 on the way to the old
    # holes beside the rear studs), nearest at the spanner's point (+-89, 94.5) in the band's top
    for f in [f for f in report['feet'] if f['y'] > 50]:
        assert f['spanner_gap_mm'] == f['spanner_gap_cable_mm'] == pytest.approx(10.69, abs=0.02)
        assert f['spanner_gap_cable_at'] == pytest.approx([89.0 * (1 if f['x'] > 0 else -1), 94.5, -75.4], abs=0.05)
    # measured in the spanner's band planes (ruling T4-q5): the plate's top lies under the lowest, clear of the spanner
    assert all(f['plate_below_band_mm'] >= 2.0 for f in report['feet'])


def test_scoops(report):
    s = report['scoops']
    assert s['face_x'] == pytest.approx(83.0) and 15.0 <= s['deepest_mm'] <= 25.0
    assert s['wall_min_mm'] >= 6.0 - 0.25 and s['inner_overhang_max_deg'] <= 45.5
    assert s['to_cage_mm'] >= 3.0                               # the dented wall keeps 3 mm from every cage piece (Task 4 ruling 2)
    assert 0.0 < s['air_l'] < 0.1
    # ruling T4-q4b: the cut stops 2 mm past the bubble's outside, and takes less than 0.3 cm3 a side outside the bubble's wall. On
    # the Q head (coordinator's ruling, option B) it also stops behind Q's nose (below), so what it takes outside the bubble is
    # counted behind that trim only: 0.0 (the flower's petals' blend round gave 0.236 and 0.235). Q's nose ahead of the trim is not
    # cut at all; its distance to the cut is Q's clearance, q_front.features_clear_mm.scoops, pinned here
    assert s['bound_mm'] == pytest.approx(2.0) and all(v < 0.3 for v in s['outside_bubble_cm3'])
    assert s['outside_bubble_cm3'] == pytest.approx([0.0, 0.0], abs=0.005)
    assert report['q_front']['features_clear_mm']['scoops'] == pytest.approx(2.21, abs=0.03)     # 0.0 untrimmed (Q's first build)
    # the trim (option B): a face radial from the axis, at Y(d) = Q's backs' last points off the bubble grown by SCOOP_Q_CLEAR, its
    # Y falling at most SCOOP_TRIM_SLOPE a degree from where the cutter first reaches Q (anchor, from straight down) to the tip, so
    # it overhangs less than 45 degrees in print (nose up). raised_max: the most the slope limit moved Y(d) behind Q's own shadow
    t = s['q_trim']
    assert (t['clear_mm'], t['slope_mm_per_deg']) == (2.2, 2.3)
    assert t['anchor_deg'] == pytest.approx(50.25, abs=0.1) and t['raised_max_mm'] == pytest.approx(8.2, abs=0.1)
    assert all(n > 100 for n in t['faces_each']) and t['overhang_max_deg'] == pytest.approx(43.4, abs=0.5)
    # each cut took 17.9 cm3 of plastic (24.4 on the flower, where it reached into the nose)
    assert s['taken_cm3'] == pytest.approx([17.89, 17.88], abs=0.05)
    # the relaxed guard's inputs (ruling T7-q2: faces on a scoop's planes where its cut took plastic, an inner wall where it is WALL
    # deep), pinned at 260 from the report (final review 2026-12-22, T7 M4). 11 faces each on the Q head (10 on the flower, 12 on Q
    # untrimmed): the planes' outline now runs along Q's back and the trim face
    assert s['faces_each'] == [11, 11] and s['wall_faces_each'] == [14, 14]


# ---- head revision 2026-12-22, Task 5: TL v2's cable pipes, tilted 45 degrees on the lower flanks (owner's sketch)
def test_cable_pipes(report):
    c = report['cable']
    assert c['pipes'] == 2 and sorted(c['az_deg']) == pytest.approx([-55.0, 55.0]) and c['part'] == 'CH_Head'
    assert c['tilt_deg'] == pytest.approx(45.0, abs=0.5) and c['pipe_len_mm'] >= 18.0
    assert c['plastic_round_min_mm'] >= 2.5 - 0.05 and c['to_socket_mm'] >= 2.5 and c['feature_gap_mm'] >= 3.0
    # the inner end lies in the air ahead of the socket's front face (the brief's 87.5 was 0.5 mm ahead of the face at 88)
    assert c['inner_end_in_air'] is True and c['inner_end_y_max'] <= SOCKET_Y0 - 0.5 and c['boss_y_max'] <= 109.0
    assert c['overhang_max_deg'] <= 45.5
    assert report['ornament']['stripe_tail']['wall_left_mm'] >= 4.5
    # each cable runs in the open from its mouth to its own channel in the cable guide, 1 mm clear of the head (Task 5 ruling 3;
    # since 2026-12-23 one hole for both, under the tail)
    assert len(c['pipe_list']) == 2 and all(p['route_clear_mm'] >= 1.0 for p in c['pipe_list'])
    # the route is the cord's half-width, so the cord numbers move the bore and the route together (final review 2026-12-22, I3);
    # measured on the 260 rebuild its legs (2026-12-23: back past the seam to a via point, across under the tail to 10 mm over its
    # channel, then down into it) clear every part by 9.81 (4.03 on the way to the old holes beside the rear studs) and the cable
    # guide by 4.75 before the drop; they turn 61.5 degrees at the mouth, 45.4 at the via point and 94.6 down into the channel
    # (final review 2026-12-23, M1: run straight to the channel's top the cord came in at 85 degrees, through the guide's rim)
    assert c['route_r_mm'] == pytest.approx((c['pitch_mm'] + c['lobe_d_mm']) / 2) and c['route_r_mm'] == pytest.approx(4.0)
    for p in c['pipe_list']:
        assert p['route_clear_mm'] == pytest.approx(9.81, abs=0.02) and p['route_bend_deg'] == pytest.approx(61.5, abs=0.1)
        assert p['route_via_bend_deg'] == pytest.approx([45.4, 94.6], abs=0.1) and len(p['route_via_xyz']) == 2
        assert p['route_entry_bend_deg'] == p['route_via_bend_deg'][-1] and p['route_clear_guide_mm'] == pytest.approx(4.75, abs=0.02)
        drop = p['route_via_xyz'][-1]                       # straight above the channel's top
        assert drop[:2] == pytest.approx(p['route_to_xyz'][:2]) and drop[2] - p['route_to_xyz'][2] == pytest.approx(10.0)
    # the left pipe's cable (W) to the left channel, the right one's (T) to the right
    for p in c['pipe_list']:
        assert p['route_to_xy'] == pytest.approx([L.CABLE_HOLE[0] + math.copysign(2.95, p['route_from_xyz'][0]), L.CABLE_HOLE[1]])
        assert p['route_to_xyz'][2] == pytest.approx(L.BOX_TOP_Z + L.CABLE_GUIDE['proud'])



def test_one_cable_hole():
    """owner, 2026-12-23: both cords through one 12 mm hole, a printed guide on each side of the box top. It lies on the middle
    line under the tail, whatever the box width, and the two cords, side by side, pass it"""
    assert L.CABLE_HOLE == (0.0, 165.0) and L.CABLE_HOLE_D == 12.0
    assert not hasattr(L, 'BOX_CABLE_HOLES') and not hasattr(L, 'cable_holes')       # the two holes per cable are gone
    g = L.CABLE_GUIDE
    assert (g['proud'], g['lip_t']) == (10.0, 3.0) and g['lip_d'] - L.CABLE_HOLE_D == 2 * 22.0   # 22 mm of glue round the hole
    assert set(L.CABLE_LETTER_AZ) == {'W', 'T'} and L.CABLE_LETTER_AZ['W'] < 0 < L.CABLE_LETTER_AZ['T']   # W on the left

def test_cable_pipes_follow_the_cord(blender):                  # review focus 2: the pipes follow a thicker cord
    # (--cable-only stops before the cable guide: the 12 mm hole takes 4.18 mm a conductor at most, test_cable_guide's max_lobe_d_mm,
    # so this 4.4 mm cord would stop the whole build there; final review 2026-12-23, I2)
    import subprocess
    r = subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '3', '--python',
                        os.path.join(HERE, 'build_closed_head.py'), '--', '--cable-only'],
                       env=dict(os.environ, CH_CABLE_LOBE_D='4.4'), capture_output=True, text=True, timeout=900)
    assert r.returncode == 0 and 'CABLE_OK' in r.stdout, r.stdout[-2000:]
    import json
    c = json.loads(next(ln for ln in r.stdout.splitlines() if ln.startswith('CABLE_OK '))[len('CABLE_OK '):])
    # the pipes were made for the thicker cord: 4.4 mm per conductor, so the bore 4.4 + 2 x 0.35 wide (Task 5 review, M2)
    assert c['lobe_d_mm'] == 4.4 and c['bore_w_mm'] == pytest.approx(5.1), r.stdout[-2000:]
    # and the route with it: the cord's half-width, (4.0 + 4.4) / 2 (final review 2026-12-22, I3)
    assert c['route_r_mm'] == pytest.approx(4.2), r.stdout[-2000:]


def test_driver_clear(report):                                  # spec checks: 13 mm round the basket, 20 round the motor
    d = report['audit']['driver']
    assert d['basket_mm'] >= 13.0 and d['motor_mm'] >= 20.0


# ---- Task 8: the closed bubble: leak test, walls, woofer clearance, volume and mass
def test_bubble_sealed(shape):
    h = shape['holes']
    assert h['leak'] is False and h['blocked'] is False and h['seed_in_solid'] == []
    assert set(h['seeds'].values()) == {'bubble'}
    # the O-ring groove on the tail's spigot, closed by the head's socket (head revision, Task 3), and the four magnets' pockets printed
    # into the head (Q head, Task 5): the only sealed pockets
    assert sorted(p.get('name') for p in h['sealed_pockets']) == ['magnet_pocket'] * 4 + ['oring_groove']


def test_bubble_walls(report):
    r = report['audit']['bubble_rays']
    assert r['escapes'] == 0 and r['wall_min_mm'] >= 6.0 - 0.25
    assert r['more_than_one_interval'] == 0                  # every air gap behind the wall is a pocket made on purpose
    # the wall begins where the inner wall is, except behind a cable pipe's bore or a seam screw's hole (Task 4 review, M1)
    assert r['wall_starts_late'] == 0 and r['wall_start_limit_mm'] == 5.0
    assert set(r['wall_late_or_missing_on_purpose']) <= {'cable', 'seam_screw'}
    assert r['under_stripe_min_mm'] >= 4.5                  # the engraved stripe takes 1 mm of the 6 (its own check: 4.5)
    assert r['rays'] >= RAYS_FLOOR                           # a floor on the audit's reach, not a pin (pre-flight ruling F)


def test_woofer_clear(report):
    assert report['audit']['woofer']['clear_mm'] >= 3.0


def test_volume_and_mass(report, shape):
    b = report['bubble']
    assert b['net_l'] == pytest.approx(5.9, abs=0.3)                       # spec §1: 5.9 L
    assert b['net_l'] == pytest.approx(shape['holes']['bubble_air_l'] - b['driver_l'], abs=0.15)
    assert b['qtc'] == pytest.approx(0.31 * (1 + 5.4 / b['net_l']) ** 0.5, abs=1e-3)      # SICA 5.5 sheet: Qts 0.31, Vas 5.4 L
    m = report['mass']
    assert m['total_kg'] == pytest.approx(6.4, abs=0.4) and -60.0 < m['cg_y'] < -15.0     # spec §1: about 6.4 kg, Y about -37
    assert abs(m['cg_x']) < 1.0
    # Q head, Task 6: the centre of gravity well inside the pads' support polygon (the convex hull of their outlines), and the pads'
    # area centre within 15 mm of it (spec check 10). Until Task 6 it lay 0.12 mm inside the line of the front stud pads
    s = m['pads']['support']
    assert s['inside'] is True and s['cg_min_mm'] >= 20.0 and m['pads']['to_cg_mm'] <= 15.0
    assert 'driver 1.7 kg' in m['assumptions'] and '44.5 mm behind' in m['assumptions']


def test_air_measured_on_the_meshes(report):
    # head revision, Task 6: the head's air stops at the scoops' faces (ruling 1: one shell, no slivers outside them), and the
    # tail's is measured like the head's, so the solids standing in it count out: the seam's six insert bosses (four until
    # 2026-12-23) and the tail's three wool fins (2026-12-23) (ruling 2). The ribs' legs stood in it too until 2026-12-23
    b = report['bubble']
    assert b['shells'] == 1 and b['tail_shells'] == 1
    # 0.0185 L as built (2026-12-27, the bosses longer for the screws that lean back; 0.0133 before): the six bosses (about 0.0164)
    # and the three fins (0.0021). Leaving the fins out would give about 0.0164, and the legs, if they were back, about 0.0244, so
    # the bounds sit between (Task 6 review, M3)
    assert 0.0175 < b['inside_tail_not_air_l'] < 0.021
    assert b['tail_l'] == pytest.approx(b['tail_gross_l'] - b['inside_tail_not_air_l'], abs=1.5e-3)
    assert b['tail_gross_l'] == pytest.approx(report['tail']['air_l'], abs=1e-3)
    assert b['net_l'] == pytest.approx(b['head_l'] + b['tail_l'] - b['driver_l'], abs=1.5e-3)


def test_mass_extras(report):
    # head revision, Task 6 (ruling 3): the rear joint's bolts went with the joint (Task 2); the seam's screws, inserts and O-ring come
    # in; the hardware counts the pads (eight until the Q head, four from its Task 4, seven since its Task 6: the bean and the corner
    # ovals), each kind at its parts' centre from layout (coordinator's fix); a pad's mass by its outline's area, 2 mm of gel at 1.1
    items = {i['name']: i for i in report['mass']['items']}
    assert not any('joint bolts' in n for n in items)
    seam = items['seam screws, inserts, O-ring']                     # six screws and inserts since 2026-12-23 (four: 0.0196 at 94.4)
    assert seam['kg'] == pytest.approx(0.0260, abs=1e-6) and seam['y'] == pytest.approx(95.4, abs=1e-6)
    pads, studs = items['7 gel pads'], items['4 studs with their inserts, washers and nuts']
    area, cx, cy = L.pads_area_centre()
    assert pads['kg'] == pytest.approx(area * 2.0 * 1.1e-6, abs=1e-9) and pads['kg'] == pytest.approx(0.012816, abs=2e-6)
    assert studs['kg'] == pytest.approx(4 * 0.0354265, abs=1e-6)     # plan Task 8's lump (0.15 kg) less its six 32 x 25 pads, a quarter each
    assert len(L.PADS) == 7 and report['mass']['hardware_kg'] == pytest.approx(pads['kg'] + studs['kg'], abs=1e-9)
    assert (pads['x'], pads['y'], pads['z']) == pytest.approx((cx, cy, L.FLOOR_Z), abs=1e-9)
    assert pads['y'] == pytest.approx(-40.740, abs=0.005)              # the pads' area centre (15.0 with the four stud pads, -45.5 with eight)
    assert (studs['x'], studs['y']) == pytest.approx((0.0, 45.0), abs=1e-9)                   # the studs at Y 0 and 90


def test_measured_values_pinned(report):
    # the revised head, measured 2026-12-22 (head revision, Task 6 step 4): the 0.75 teardrop with its tail, the plate, feet, scoops,
    # seam and cable pipes. The head of 2026-12-19 had 14.138 L, 7.666 kg and its centre of gravity at Y -8.67. With the hardware at
    # its parts' places (pads Y -45.5, stud sets Y 45, no longer one lump at Y 0) the centre moved from Y -50.28 to Y -49.40.
    # 2026-12-23, the two low seam screws (their bosses, screws and inserts) and the magnet mark: 5.992 L, 6.694 kg, Y -49.19.
    # 2026-12-23, the anchored wool holder (ribs along the wall, gussets, solid fins, three in the tail): 5.992 L, 6.693 kg, Y -49.24
    # 2026-12-24, SICA's figures (owner): the opening Ø113 (was 114) and the driver's centre of gravity 44.5 mm behind the seat
    # face (was 40): 5.987 L, 6.700 kg, Y -48.14
    # 2026-12-25, the Q head (plan Task 4): Q's solid nose (counted at 25 % infill) in place of the flower, cut flush with the box,
    # the front pads gone, the scoops trimmed behind the nose: 5.987 L, 6.499 kg, Y -29.31
    # 2026-12-25, the protector's magnets printed in (plan Task 5): four pockets (8.31 cm3 of plastic out) and the four 20 x 6
    # magnets in them (0.0565 kg at Y -110.05): 5.987 L, 6.545 kg, Y -29.88
    # 2026-12-25, the bean and oval pads (plan Task 6): seven lands and pockets in place of four, the round hole and the cross slot in
    # place of two long slots, the pads' gel 0.0128 kg (was 0.0055): 5.987 L, 6.555 kg, Y -29.95
    assert report['bubble']['net_l'] == pytest.approx(5.987, abs=0.05)
    assert report['mass']['total_kg'] == pytest.approx(6.555, abs=0.05)
    assert report['mass']['cg_y'] == pytest.approx(-29.95, abs=1.0)
    # the finished head without the ribs' support (16.96 cm3, about 0.021 kg, below the tolerances above): pinned tight, so the
    # support cannot leak into the weight or the parts' volumes unseen (review M2)
    # with the seam screws' pockets (2026-12-27): 5171.15; with the name on the plate (2026-12-25, 0.18 cm3 cut): 5173.08; before it, with the seven pads' lands and pockets and the smaller
    # stud holes: 5173.27 (5170.92 with the magnets' pockets, Q head 5179.23,
    # 7556.44 on the flower, 7551.22 with the Ø114 opening); in the mass its nose (q_nose) counts at 25 %, less the pockets' air
    assert report['parts']['CH_Head']['plastic_cm3'] == pytest.approx(5171.15, abs=0.05)
    items = {i['name']: i for i in report['mass']['items']}
    assert items['CH_Head']['kg'] == pytest.approx(4.0462, abs=1e-3)      # 4.0487 before the seam screws' pockets, 4.0489 before the name, 4.0459 before the pads, 4.0563 before the magnets' pockets
    mg = items['4 magnets 20 x 6 in the head']                                                # NdFeB at 7.5 g/cm3, in the pockets' middles
    assert mg['kg'] == pytest.approx(4 * math.pi / 4 * 20.0 ** 2 * 6.0 * 7.5e-6, abs=1e-9) and mg['y'] == pytest.approx(-110.0529, abs=1e-3)
    assert (mg['x'], mg['z']) == pytest.approx((0.0, L.Z4), abs=1e-6)


def test_cable_letters(report):
    """owner, 2026-12-23: W for the woofer's pipe and T for the tweeter's, cut in ("embossed": tasks/lessons.md). Each beside its
    pipe, on that pipe's side, cut as deep as drawn all over, with plastic left behind it, clear of the seam screws and the boss"""
    let = report['cable']['letters']
    assert sorted(let) == ['T', 'W']
    for ch, l_ in let.items():
        assert l_['az_deg'] == L.CABLE_LETTER_AZ[ch] and l_['y'] == L.CABLE_LETTER_Y
        assert (l_['cap_h_mm'], l_['stroke_mm'], l_['depth_mm']) == (L.CABLE_LETTER_H, L.CABLE_LETTER_STROKE, L.CABLE_LETTER_DEPTH)
        assert l_['floor_below_surface_mm'] == pytest.approx([0.8, 0.8], abs=0.08) and l_['wall_left_mm'] >= 4.5
        assert 0.6 < l_['volume_share'] < 1.02
        assert l_['to_seam_screw_mm'] >= 3.0 and l_['to_cable_boss_mm'] >= 3.0
        pipe = [p for p in report['cable']['pipe_list'] if p['route_from_xyz'][0] * l_['centre_xyz'][0] > 0]
        assert len(pipe) == 1                                        # on its own pipe's side: W left (-X), T right
    assert let['W']['centre_xyz'][0] < 0 < let['T']['centre_xyz'][0]
    # calibrated on the 2026-12-27 build (the letters 4.5 further forward, clear of the screws' pockets)
    assert let['W']['to_cable_boss_mm'] == pytest.approx(5.61, abs=0.1) and let['T']['to_cable_boss_mm'] == pytest.approx(6.26, abs=0.1)
    assert let['W']['to_seam_screw_mm'] == pytest.approx(3.02, abs=0.1) and let['T']['to_seam_screw_mm'] == pytest.approx(4.63, abs=0.1)


def test_plate_name(report):
    """owner, 2026-12-25: "GRAF" in Times New Roman at the bubble's base, both sides. Cut into the plate's top (spec
    2026-12-25-graf-name-design.md), as deep as drawn all over, with the plate behind it, clear of the plate's edge, the washers
    and the head above it; read from each side without a mirror"""
    n = report['name']
    assert sorted(n) == ['left', 'right']
    for side, l_ in n.items():
        assert (l_['text'], l_['font'], l_['width_mm'], l_['height_mm']) == (L.NAME_TEXT, 'Times New Roman', 51.4, 13.29)
        assert l_['depth_mm'] == L.NAME_DEPTH and l_['lean_mm'] == L.NAME_LEAN and l_['draft_mm'] == L.NAME_DRAFT
        assert l_['floor_below_surface_mm'] == pytest.approx([0.5, 0.5], abs=0.05) and l_['wall_left_mm'] >= 4.5
        assert 0.6 < l_['volume_share'] < 1.02
        assert min(l_['to_plate_edge_mm'], l_['to_washer_room_mm']) >= L.NAME_GAP and l_['plastic_above_mm'] >= L.NAME_SKY
    assert n['left']['centre_xy'] == [-L.NAME_X, L.NAME_Y] and n['right']['centre_xy'] == [L.NAME_X, L.NAME_Y]
    assert (n['left']['reads_towards'], n['right']['reads_towards']) == ('front', 'back')
    assert (n['left']['up_in_print'], n['right']['up_in_print']) == ([1.0, 0.0], [-1.0, 0.0])      # -Y, along each line
    # calibrated on the 2026-12-25 build: 222.7 mm2 of letters, 0.09 cm3 cut on each side, 82.5 % of area x depth (the walls lean
    # in), 7.5 mm of plate behind the floor, the head's plastic 15.9 (left) and 14.2 (right) above the outline
    for side, above in (('left', 15.9), ('right', 14.2)):
        l_ = n[side]
        assert l_['area_mm2'] == pytest.approx(222.7, abs=0.2) and l_['removed_cm3'] == pytest.approx(0.09, abs=0.01)
        assert l_['volume_share'] == pytest.approx(0.825, abs=0.01) and l_['wall_left_mm'] == pytest.approx(7.5, abs=0.05)
        assert l_['plastic_above_mm'] == pytest.approx(above, abs=0.2)


def test_cable_guide(report, printing):
    """owner, 2026-12-23: a printed guide on each side of the box top round the one 12 mm hole, a generous lip to glue, 10 mm proud,
    a channel for each cord, W and T cut into it. Measured on the mesh by the build"""
    g = report['cable_guide']
    assert g['hole_xy'] == list(L.CABLE_HOLE) and g['hole_d_mm'] == L.CABLE_HOLE_D
    assert g['proud_mm'] == pytest.approx(10.0, abs=1e-3) and g['bed_z'] == pytest.approx(L.BOX_TOP_Z, abs=1e-3)
    # lip and body measured on the mesh (final review 2026-12-23, I3), and the part's extent and its print footprint and volume
    assert g['lip_d_mm'] == pytest.approx(56.0, abs=0.01) and g['body_d_mm'] == pytest.approx(36.0, abs=0.01)
    assert g['lip_t_mm'] == 3.0 and g['glue_land_mm'] == pytest.approx(22.0)
    part = report['parts']['CH_CableGuide']
    assert part['bbox'] == pytest.approx([-28.0, 28.0, L.CABLE_HOLE[1] - 28.0, L.CABLE_HOLE[1] + 28.0, L.BOX_TOP_Z, L.BOX_TOP_Z + 10.0], abs=1e-3)
    assert part['plastic_cm3'] == pytest.approx(13.45, abs=0.02)
    assert printing['cable_guide']['fit']['footprint_mm'] == [56.0, 56.0]
    # each channel the pipes' bore (the cord's 8 x 4 with 0.35 all round), W at -X, measured by rays from its axis; both open from
    # end to end, the divider up to the putty pocket's floor
    assert g['channel_mm'] == pytest.approx([8.7, 4.7]) and g['channel_x'] == pytest.approx([-2.95, 2.95])
    assert all(ch == pytest.approx([8.7, 4.7], abs=0.05) for ch in g['channels_measured_mm']) and len(g['channels_measured_mm']) == 2
    assert g['channels_through'] is True and g['divider_from_z'] == pytest.approx(10.0 - g['pocket_depth_mm'], abs=0.02)
    # the opening at the MDF face lies inside the hole, and the two cords side by side (four wires at +-2, +-2) pass the hole
    assert g['opening_r_mm'] == pytest.approx(5.434, abs=0.01) and g['opening_margin_mm'] >= 0.4
    assert g['cords_r_mm'] == pytest.approx(2 * 2 ** 0.5 + 2.0, abs=1e-3) and g['cords_margin_mm'] == pytest.approx(1.172, abs=1e-3)
    # the thickest cord the 12 mm hole takes at the 4 mm pitch, the opening kept 0.4 inside it: 4.18 mm a conductor (I2)
    assert g['max_lobe_d_mm'] == pytest.approx(4.18)
    for ch, x in (('W', -12.6), ('T', 12.6)):
        l_ = g['letters'][ch]
        assert l_['centre_xy'] == pytest.approx([x, L.CABLE_HOLE[1]]) and l_['floor_below_surface_mm'] == pytest.approx([0.8, 0.8], abs=0.08)
        assert min(l_['to_pocket_mm'], l_['to_edge_mm']) >= 1.2 and 0.6 < l_['volume_share'] < 1.02
    # room round it: 37.5 mm up to the tail (25 wanted), 27 mm behind the plate, the inside one's lip 31.5 mm from the box's back
    # (32.7 until the Q head: the box front, and with it the back, moved 1.26 mm forward to Q's flat ring plus 1, layout Task 3)
    assert g['room_to_tail_mm'] == pytest.approx(37.5, abs=0.2) and g['lip_behind_plate_mm'] == pytest.approx(27.0, abs=0.1)
    assert min(g['inside_lip_to_walls_mm'].values()) == pytest.approx(31.5, abs=0.1)
    assert report['parts']['CH_CableGuide']['nonmanifold'] == 0


def test_guide(report, printing):
    # plan Task 9; head revision Task 4: the studs where layout has them, and a 3 mm pilot bore at the box top's cable hole
    # (one since 2026-12-23)
    g = report['guide']
    want = list(L.STUDS) + [L.CABLE_HOLE]
    got = sorted(map(tuple, g['bores_xy']))
    assert len(got) == 5 and all(a == pytest.approx(b, abs=0.01) for a, b in zip(got, sorted(want)))
    assert g['bore_axis_err_mm'] <= 0.01 and g['lip_plane_err_mm'] <= 0.01
    assert g['bore_d_mm'] == pytest.approx(8.8, abs=0.01) and g['pilot_d_mm'] == pytest.approx(3.0, abs=0.01)
    assert g['bore_length_mm'] == pytest.approx(20.0)
    assert g['lip_face_y'] == pytest.approx(BAFFLE, abs=0.01)
    assert g['side_clear_mm'] == pytest.approx(0.4)                     # final review 2026-12-19: room for MDF and shrinkage
    assert g['side_faces_x'] == pytest.approx([-130.4, 130.4], abs=0.01)
    assert report['parts']['CH_DrillGuide']['nonmanifold'] == 0
    # Q head, Task 6 (spec section 4): the box's upper front corners are cut, 80 mm along each edge, so the front lip stays between
    # the cuts and the side lips behind them, each 2 mm clear; measured on the lips' faces against the box
    w2 = report['params']['BOX_W'] / 2
    assert max(abs(x) for x in g['front_lip_x_mm']) <= w2 - 80.0 - 2.0 + 1e-3
    assert g['front_lip_x_mm'] == pytest.approx([-(w2 - 82.0), w2 - 82.0], abs=0.01)
    assert min(g['side_lip_y_mm']) >= BAFFLE + 80.0 + 2.0 - 1e-3
    assert g['side_lip_y_mm'] == pytest.approx([BAFFLE + 82.0, BAFFLE + 82.0 + 120.0], abs=0.01)
    # it prints upside down, the frame's top on the bed, with nothing that faces the bed
    assert printing['drill_guide']['overhangs']['45']['cm2'] == {'from_bed': 0.0, 'over_part': 0.0, 'bridges': 0.0}


def test_pad_test_piece(report, printing):
    """CH_PadTest replaces CH_CornerTest (spec section 4): the head's floor round the bean's pocket and round the right corner oval's,
    cut from the finished head and laid side by side on one bed, printed as the head prints (nose up), to try the real pads in their
    pockets before the head. Each pocket measured on the piece as on the head"""
    t = report['test_pieces']['CH_PadTest']
    assert 'CH_CornerTest' not in report['test_pieces'] and 'CH_CornerTest' not in report['parts']
    head = {p['name']: p for p in report['pads']}
    assert [c['pad'] for c in t['chunks']] == ['bean', 'corner_r']
    for c in t['chunks']:
        assert c['pocket_depth_mm'] == pytest.approx(1.0, abs=0.05)
        assert c['pocket_mm'] == pytest.approx(head[c['pad']]['pocket_mm'], abs=0.01)
        assert c['cm3'] >= 5.0
    assert t['nonmanifold'] == 0 and t['bed_y'] == pytest.approx(t['bbox'][3], abs=1e-3)          # both chunks on one bed (nose up)
    assert printing['pad_test']['fit']['fits'] is True and printing['pad_test']['bed_model_y'] == pytest.approx(t['bed_y'], abs=1e-3)


def test_print_fit(printing, report):
    for part in ('head', 'tail', 'drill_guide', 'cable_guide', 'ring', 'guard', 'guard_plugs', 'magnet_test', 'foot_test',
                 'pad_test', 'seam_test'):                       # the pad test piece in place of the corner one (Q head, Task 6)
        assert printing[part]['fit']['fits'] is True
    # head revision, Task 7: the head stands nose up on its seam face (Y 110) and reaches to its front, Q's flat ring at Y -117.52
    # (268 to the flower's front until the Q head); the tail stands tip up on its spigot's front end (Y 82, ruling T3-c9) and
    # reaches to its tip: 148.85
    h, t = printing['head'], printing['tail']
    assert h['bed_model_y'] == pytest.approx(L.Y_SEAM, abs=1e-3)
    assert h['fit']['height_mm'] == pytest.approx(L.Y_SEAM - (BAFFLE - 1.0), abs=0.05) and h['fit']['height_mm'] <= 270.0
    assert t['bed_model_y'] == pytest.approx(report['tail']['spigot']['y0'], abs=1e-3) and t['bed_model_y'] == pytest.approx(SOCKET_Y0)
    assert t['fit']['height_mm'] == pytest.approx(148.85, abs=0.1) and t['fit']['height_mm'] <= 151.0
    # the seam test piece: the head's ring stands on its seam face, the tail's (turned over) on its spigot's end, laid apart on one bed
    s = printing['seam_test']
    assert s['bed_model_y'] == pytest.approx(L.Y_SEAM, abs=1e-3)
    bb = report['test_pieces']['CH_SeamTest']['bbox']                    # the tail's ring is the taller: Y 82 to 113
    assert s['fit']['height_mm'] == pytest.approx(bb[3] - bb[2], abs=0.05) and bb[3] - bb[2] == pytest.approx(31.0, abs=0.05)


def test_head_supports_only_the_wool_holder(printing):
    """spec check 4: the head prints without supports but the wool holder's snap-off support (counted apart, on_support): the front
    contact face that printed on supports went with the flower front"""
    h, t = printing['head'], printing['tail']
    assert 'front_face_overhang_cm2' not in h
    assert h['inside_bubble_over_45_cm2'] == 0.0
    assert t['inside_over_45_cm2'] == 0.0                                 # nothing in the tail's air either (spec §4)
    # the tail's seam face overhangs its spigot by about 7 mm all round and prints on supports outside the part (spec §4)
    assert t['seam_ring_overhang_cm2'] == pytest.approx(32.6, abs=1.0)
    # what is left: the seam's two named spots (next test) and a few small faces; limits from Task 7's first run, reasons at the top
    assert h['other_overhang_cm2'] <= HEAD_OTHER_CM2
    assert t['other_overhang_cm2'] <= TAIL_OTHER_CM2


def test_pad_walls_counted_apart(printing):
    """ruling R27 (Task 6 review): the pads' 1 mm walls that face the bed in the nose-up print (flatter than 30 degrees from level:
    the pockets' front walls, the lands' rear walls) are summed apart, each pad's as its outline gives it, so that the catch-all
    above still shows any new unsupported face"""
    h = printing['head']
    c30 = math.cos(math.radians(30.0))
    want = {}
    for p in L.PADS:
        a = 0.0
        for grow, sign, height in ((L.PAD_CLEAR, -1.0, L.PAD_POCKET), (L.PAD_CLEAR + L.LAND_MARGIN, 1.0, L.LAND_PROUD)):
            xy = L.pad_outline(p, grow)
            for (x0, y0), (x1, y1) in zip(xy, list(xy[1:]) + [xy[0]]):
                ln = math.hypot(x1 - x0, y1 - y0)
                if sign * -(x1 - x0) / ln > c30:               # the outline's outward normal's y is -e_x / |e|; a pocket's wall
                    a += ln * height / 100.0                   # faces against it, a land's with it
        want[p.name] = a
    assert sorted(h['pad_walls_by_pad']) == sorted(want)
    for k, v in want.items():
        assert h['pad_walls_by_pad'][k] == pytest.approx(v, abs=0.01), k
    assert h['pad_walls_cm2'] == pytest.approx(sum(want.values()), abs=0.02)
    assert h['pad_walls_cm2'] == pytest.approx(3.51, abs=0.01) and h['pad_walls_cm2'] <= PAD_WALLS_CM2
    assert h['overhangs']['30']['cm2']['pad_walls'] == pytest.approx(h['pad_walls_cm2'], abs=0.05)


def test_pause_layer_clean(printing, report):
    """plan review focus 4 (Task 5): the print pauses once, where the four magnets' pockets are done and their roofs begin; the roofs
    are accepted as bridges across the pocket (20.5), and nothing else of the head starts facing the bed within 0.5 mm of that layer.
    The magnet test piece pauses the same way, at its own height"""
    for part in ('head', 'magnet_test'):
        p = printing[part]['pause']
        assert p['other_starts'] == [], (part, p['other_starts'][:5])
        assert p['band_mm'] == 0.5
        assert all(r['span_mm'] == pytest.approx(20.5, abs=0.05) for r in p['roofs'])
    h, t = printing['head']['pause'], printing['magnet_test']['pause']
    assert len(h['roofs']) == 4 and len(t['roofs']) == 1
    # one height for all four, on the print file's faces (the build's roofs_spread_mm is the construction's: Task 5 review)
    roofs = [r['roof_y'] for r in h['roofs']]
    assert max(roofs) - min(roofs) <= 0.05
    assert h['layer_y'] == pytest.approx(report['magnets']['pause_y'], abs=0.01)
    assert h['height_above_bed_mm'] == pytest.approx(L.Y_SEAM - h['layer_y'], abs=1e-3)
    assert h['height_above_bed_mm'] == pytest.approx(report['magnets']['pause_above_bed_mm'], abs=1e-3)
    assert t['height_above_bed_mm'] == pytest.approx(report['magnets']['test_piece']['pause_above_bed_mm'], abs=1e-3)
    # the roofs are summed apart from the bridges: 4 x 3.30 cm2 (the 96-gon of 20.5) on the head, one on the test piece
    assert printing['head']['overhangs']['45']['cm2']['magnet_roofs'] == pytest.approx(13.2, abs=0.05)
    assert printing['magnet_test']['overhangs']['45']['cm2']['magnet_roofs'] == pytest.approx(3.3, abs=0.05)


def test_seam_overhangs_named(printing):
    """the seam's two overhangs (Task 3 review, P-T3-3), named in the print check so the owner knows where to look: on the tail
    (tip up) the O-ring groove's rear ledge faces the bed, flat; on the head (nose up) each screw's
    seat leans 29 degrees since the screws lean back (2026-12-27; about 73 until then), so none of it passes 45. Both print on the seam test ring first. The tail's 2 mm lip in front of
    the groove is named too"""
    g = printing['tail']['seam_spots']['groove_rear_ledge']
    assert g['steepest_deg'] == pytest.approx(90.0, abs=0.5) and g['width_mm'] == pytest.approx(2.9, abs=0.1)
    assert g['model_y'] == pytest.approx(89.4, abs=0.05)
    c = printing['head']['seam_spots']['countersink_front_crescents']
    assert [e['az_deg'] for e in c['each']] == list(L.SEAM_SCREW_AZ) and c['cm2'] == 0.0      # six
    lean = 45.0 - L.SEAM_LEAN_DEG
    assert all(e['seat_faces'] > 50 and e['seat_lean_deg'] == pytest.approx(lean, abs=0.5) for e in c['each'])   # seen, not missed
    assert printing['tail']['front_lip']['mm'] == pytest.approx(2.0, abs=0.05)
    s = printing['seam_test']['seam_spots']                              # the test ring prints both, as the parts do
    assert s['groove_rear_ledge']['cm2'] == pytest.approx(g['cm2'], rel=0.02)
    assert [e['seat_lean_deg'] for e in s['countersink_front_crescents']['each']] == [e['seat_lean_deg'] for e in c['each']]


def test_ribs_on_their_support_in_print(printing, report):
    """owner 2026-12-23: each rib's rear edge stands on the snap-off support. Cut every 0.1 mm up the head's print file along each
    rib's plane: the support's foot on the bed, then only the six tabs across the gap (1.6 mm each way), then the rib whole from
    its rear edge's inner end to the bore. The rear edges' faces are counted apart from the overhangs (on_support): 5 ribs x 3 mm
    x 45.1 mm, less the 30 tabs' ends"""
    ribs = printing['head']['rib_supports']
    assert sorted(r['azimuth_deg'] for r in ribs) == pytest.approx([36.0, 108.0, 180.0, 252.0, 324.0], abs=0.5)
    for r in ribs:
        assert r['foot_width_mm'] == pytest.approx(SUPPORT_FOOT_MM, abs=0.05)
        assert r['tabs'] == 6 and r['tab_width_mm'] == pytest.approx([1.6, 1.6], abs=0.05)
        assert r['tab_thickness_mm'] == pytest.approx(1.6, abs=0.05)
        assert r['tabs_only_mm'] == pytest.approx(SUPPORT_TABS_ONLY_MM, abs=0.06)
        assert r['rib_whole_at_mm'] == pytest.approx(L.Y_SEAM - report['cage_ribs']['rear_y'], abs=0.1)
    on = printing['head']['overhangs']['45']['cm2']['on_support']
    assert on == pytest.approx((5 * 3.0 * (70.773 - 25.625) - 30 * 1.6 * 1.6) / 100.0, abs=0.15)


def test_slicer_files():
    """ruling T7-q3: the slicer files the owner loads (analysis/slicer_check/) match the revision. Ruling R39: the head prints without
    supports (spec 2026-12-24, goal 6 and check 4), so head.ini turns them off, as guide.ini does, and needs no support blocker. The
    tail prints with supports from the bed only, under its seam ring, with the O-ring groove left empty because its ledge stands over
    the part (the 2 mm lip)"""
    def ini(part):
        with open(os.path.join(HERE, 'analysis', 'slicer_check', part + '.ini'), encoding='utf-8') as f:
            text = f.read()
        return text, dict(line.split(' = ', 1) for line in text.splitlines() if line and not line.startswith('#'))
    text, k = ini('head')
    assert [k.get(n) for n in ('support_material', 'support_material_auto')] == ['0'] * 2
    assert 'support_material_buildplate_only' not in k and 'blocker:' not in text
    _, k = ini('tail')
    assert [k.get(n) for n in ('support_material', 'support_material_auto', 'support_material_buildplate_only')] == ['1'] * 3


def test_stl_files():
    names = ('CH_Head', 'CH_Tail', 'CH_Ring', 'CH_Guard', 'CH_GuardPlugs', 'CH_MagnetTest', 'CH_DrillGuide', 'CH_CableGuide',
             'CH_FootTest', 'CH_PadTest', 'CH_SeatTest', 'CH_SeamTest')       # CH_PadTest in place of CH_CornerTest (Q head, Task 6)
    for n in names:
        assert os.path.getsize(os.path.join(HERE, 'print', n + '.stl')) > 10000, n
    # and nothing else: no print file of a piece the build no longer makes (CH_FloorTest went with the floor, Task 4)
    assert sorted(os.listdir(os.path.join(HERE, 'print'))) == sorted(n + '.stl' for n in names)


def test_pictures_exist():
    """plan Task 11: the head on its box from the side and the front, the section at X = 0, and the parts apart; head revision,
    Task 7: the feet from the box's side, in place of the nut slots seen from above (they went with the floor)"""
    for name in ('side', 'front', 'section', 'exploded'):
        assert os.path.getsize(os.path.join(HERE, 'renders', 'closed_head_%s.png' % name)) > 20000
    assert os.path.getsize(os.path.join(HERE, 'renders', '34_feet_from_the_side.png')) > 20000
    for name in ('37_cable_entry_left_W', '37_cable_entry_right_T', '38_cable_guide_from_above',   # 2026-12-23 (review I1)
                 '39_rib_support_section', '40_rib_support_from_behind', '41_tail_fins'):          # the anchoring, 2026-12-23
        assert os.path.getsize(os.path.join(HERE, 'renders', name + '.png')) > 20000
    assert not os.path.exists(os.path.join(HERE, 'renders', '34_nut_slots_head_from_above.png'))
