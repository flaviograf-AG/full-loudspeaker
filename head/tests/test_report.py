"""Checks on closed_head_report.json: one group per task of the plan (docs/superpowers/plans/2026-12-18-closed-head.md)."""
import os
import sys
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # head/
sys.path.insert(0, HERE)
import layout as L                                              # noqa: E402  (studs, cable holes: head revision Task 4)
Z4 = 477.6013113193157
BAFFLE = -115.2574          # SICA 5.5 at 23 deg (2026-12-19): worked out by hand in test_layout.py; the 6.5 head had -116.0
Y_BOX_BACK = BAFFLE + 360.0                                     # the box's back face (design 2026-12-22, §1: depth 360)
SOCKET_Y0 = L.Y_SEAM - L.SOCKET_L                               # the socket's front face: Y 82 since Task 3 (ruling T3-c9)
RAYS_FLOOR = 4300           # the bubble audit's ray count: 4320 on the first run of the revised head (2026-12-22), rounded down to 100
# the print check's overhangs flatter than 30 degrees from level that are neither the front contact face (head) nor the seam ring
# (tail), nor in the air inside. Limits set from Task 7's first run (2026-12-22):
# - head 2.8 cm2: the four countersinks' front crescents (about 0.2 cm2 each past 45 degrees), the plate's two rear corners at the
#   bed (0.25 each) and the ends of the feet's slots and the pads' pockets (0.1 each). 0.7 on top: a new unsupported face bigger
#   than a fingertip shows. TL v2's head allowed 22.6.
# - tail 12.5 cm2: the O-ring groove's rear ledge (12.55, named in test_seam_overhangs_named) and nothing else. 0.5 on top, so
#   any new unsupported face shows
HEAD_OTHER_CM2 = 3.5
TAIL_OTHER_CM2 = 13.0
# the ribs in the nose-up print (P-T2-6), measured on the mesh in Task 7's first run: the hub ties them 52.6 mm above the bed
# (110 - (Y_APEX + 8)); the two lower ribs (36 and 324 degrees) reach the flat floor at 76.2, the other three the round wall at
# 82.0. Task 2's review said 72 to 76 with the socket's front face at 88; Task 3 moved it to 82, so the knee and the contact rose
RIB_TIED_MM = 52.6
RIB_FREE_MM = {36: 76.2, 108: 82.0, 180: 82.0, 252: 82.0, 324: 76.2}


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
    assert (s['hole_pcr'], s['recess_r'], s['recess_depth'], s['open_r']) == (69.0, 74.5, 6.0, 57.0)
    assert report['params']['Y_SEAT'] == pytest.approx(-114.454 + 6.0, abs=1e-3)   # 8.15 mm deeper than the 6.5's
    r = report['ring']
    assert r['inner_r'] == pytest.approx(61.5) and report['head_info']['es']['seam_r'] == pytest.approx(81.5)
    assert r['pocket_cover_mm'] >= 1.2
    # 6 screws every 60 deg would let the ring on at every 60 deg turn: only its keys may stop it, so each turn is tried
    assert set(r['tried_at_deg']) >= {0.0, 60.0, 120.0, 180.0, 240.0, 300.0} and r['fits_at_deg'] == [0.0]


def test_waveguide_unchanged(report):
    wg = report['audit']['waveguide']
    assert wg['rays'] > 20000
    assert wg['proud_over_0_05mm'] == 0
    assert wg['behind_over_0_3mm'] == 0


# ---- Task 3: the floor and the cut to the box
def test_floor(report):
    f = report['floor']
    assert f['inner_z'] == pytest.approx(Z4 - 87.5, abs=1e-6)
    assert f['thickness_mm'] == pytest.approx(6.0, abs=0.05)


def test_cut(report):
    c = report['cut']
    assert c['block'] == pytest.approx({'x0': -133.0, 'x1': 133.0, 'y0': BAFFLE - 1.5, 'z1': Z4 - 93.5}, abs=1e-3)
    assert c['verts_inside_block'] == 0
    assert c['min_cut_face_to_waveguide_mm'] >= 5.0
    assert c['insert_hole_to_floor_mm'] >= 8.0


def test_edge_relief(report):                                   # review focus 4
    assert report['cut']['relief'] == {'size_mm': 3.0, 'angle_deg': 45.0}
    assert report['cut']['relief_area_mm2'] > 0.9 * 3.0 * 2 ** 0.5 * 266.0 * 0.5   # the face runs across the block


def test_lowest_magnet_after_cut(report):                       # review focus 3
    p = next(p for p in report['guard']['pockets'] if p['azimuth_deg'] == 200.0)
    assert p['clear_behind_opening_after_cut_mm'] >= 30.0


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
        assert h['cage_rim_y'] <= y1 < y2 < h['eyes_at_y'] + 11.0         # the widest hoop's front face: its eyes lie 11 mm ahead


def test_cage_hooks_clear_of_floor(report):                     # design §4: the cage ends on the floor
    # owner 2026-12-19: the wool holder also braces the bubble; alter its shape, never leave parts out. The two hooks
    # whose barbs stood in the floor (bars at 12 and 348 deg) moved along the widest hoop to where they fit. In the 0.75
    # bubble (2026-12-22) the cage shrank with it and every barb clears the floor where it is: none moves.
    h = report['cage_hooks']
    assert h['count'] == 10 and h['left_out_az_deg'] == []
    moved = h['moved']
    assert sorted(round(m['from_deg']) for m in moved) == []
    for m in moved:
        assert abs(m['to_deg']) > 12.0 and m['to_deg'] * m['from_deg'] > 0       # away from the floor, on its own side
        assert m['to_wall_mm'] >= 2.5 and m['to_strut_mm'] >= 2.5


# ---- Task 4: the pad lands and their pockets (head revision Task 4: eight)
def test_eight_pads(report):
    """two front top pads, two on the baffle face and one ahead of each foot; the feet's pads turned with their long side
    along Y (ruling T4-q2), so that their lands stay on the base plate, clear of its sides and of the slots"""
    pads = report['pads']
    assert sorted(p['face'] for p in pads) == ['front'] * 2 + ['top'] * 6
    for p in pads:
        assert p['land_plane'] == pytest.approx(Z4 - 94.5 if p['face'] == 'top' else BAFFLE - 0.5, abs=1e-3)
        assert p['pocket_depth_mm'] == pytest.approx(1.0, abs=0.05)
        assert p['land_on_face'] is True
    feet = [p for p in pads if p['name'].startswith('foot_')]
    assert len(feet) == 4
    for p in feet:
        assert max(abs(x) for x in p['land_x_mm']) <= L.plate()['x'] - 0.3 and p['along'] == 'y'   # inside the plate's side


def test_only_lands_come_closer(report):
    assert report['cut']['verts_inside_block_outside_lands'] == 0


# ---- head revision 2026-12-22, Task 2: the bubble as the 0.75 teardrop, the tail to tip A (old joint, studs and bores gone)
def test_bubble_shape(report):
    s = report['bubble_shape']
    assert s['outer_tip_y'] == pytest.approx(230.8, abs=0.3) and s['inner_end_y'] == pytest.approx(224.8, abs=0.3)
    assert s['belly_outer_d'] == pytest.approx(250.7, abs=0.6) and s['seam_opening_d'] == pytest.approx(141.1, abs=0.2)
    assert s['rib_foot_yr'] == pytest.approx([-12.0, 123.8], abs=0.3)
    assert s['socket'] == pytest.approx({'y0': 82.0, 'y1': 110.0, 'r': 70.55}, abs=0.05)   # 28 long since Task 3 (rulings T3-c1, T3-c9)


def test_ribs_stand_on_the_bed(report):
    """ruling 2026-12-22: the ribs carry the hub down to the print bed. From the wall a 45-degree edge (r = 60 + (82 - y), the
    socket's front face at 82 since Task 3) to a leg at r 60, straight back to the seam plane; from there a 45-degree edge forward
    to the hub's tip. The leg stands in the socket's opening, inside the spigot's bore, and nothing of the ribs lies behind the seam"""
    assert 'rib_anchor_y' not in report['bubble_shape']['cage']
    r = report['cage_ribs']
    assert r['leg_r'] == 60.0 and r['bed_y'] == 110.0 and r['knee_y'] == 82.0
    assert r['edge_deg'] <= 45.0 + 1e-6                                  # the steepest face facing the bed, measured (Task 3, M3)
    assert r['foot_r'] == pytest.approx([54.625, 60.0], abs=1e-3)        # 2 + (110 - (Y_APEX + 8)) to the leg
    assert r['max_y'] == pytest.approx(110.0, abs=1e-3)                  # they end exactly on the seam plane
    assert r['leg_to_spigot_bore_mm'] >= 4.0
    assert r['knee_to_spigot_corner_mm'] >= 2.0                          # the spigot's front inner corner passes the knee (M4)
    assert r['to_fins_mm'] >= 3.0 and r['to_hooks_mm'] >= 3.0
    assert len(r['meets_wall']) == 5 and all(m['y'] < r['knee_y'] for m in r['meets_wall'])
    assert r['holes_max_y'] < r['knee_y']                                # the leg and the foot are solid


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


# ---- head revision 2026-12-22, Task 3: the seam joint (O-ring on the spigot, four flush M4 screws)
def test_seam(report):
    s = report['seam']
    assert s['outer_step_mm'] <= 0.2 and s['under_groove_mm'] >= 3.0
    assert s['screws'] == 4 and all(sc['flush_mm'] <= 0.2 and sc['through_both'] for sc in s['screw_list'])
    assert all(sc['insert_hole_blind'] and sc['to_stripe_mm'] >= 3.0 for sc in s['screw_list'])
    assert all(sc['to_groove_mm'] >= 1.5 and sc['to_seam_face_mm'] >= 1.5 for sc in s['screw_list'])   # ruling B
    assert all(sc['to_rib_leg_mm'] >= 2.0 for sc in s['screw_list'])     # each boss, slid on, passes the ribs' legs (ruling 2)
    assert all(sc['insert_wall_mm'] >= 2.0 for sc in s['screw_list'])    # plastic round each insert (ruling T3-c3)
    assert all(sc['bore_relief_mm'] >= 0.4 for sc in s['screw_list'])    # the holes' edges in the bore broken for the O-ring (T3-c10)
    assert s['tail_seam_ring_overhang_mm'] == pytest.approx(7.0, abs=1.0)   # printed on outside supports (§4)
    assert s['groove']['front_lip_mm'] >= 1.5                            # the spigot's land ahead of the groove
    assert s['socket_lead']['axial_mm'] >= 4.5                           # Trelleborg Table 15: 4.5 or more at 15 degrees, cs <= 5.33
    assert s['socket_lead']['seam_face_mm'] >= 5.0 and s['socket_lead']['to_screw_holes_mm'] >= 1.5   # ruling T3-c9
    assert s['groove']['width_mm'] == pytest.approx(5.40, abs=0.02) and s['groove']['depth_mm'] == pytest.approx(3.10, abs=0.02)
    for sc in s['screw_list']:                                           # the limits the build raises on (Task 3 review, M6)
        assert sc['flush_min_mm'] >= 0.0 and sc['boss_overhang_deg'] <= 45.0 and sc['relief_to_csk_mm'] >= 2.0
        assert sc['hole_depth_mm'] == pytest.approx(14.0, abs=0.05)
        assert sc['groove_to_insert_mm'] >= 3.0                          # to the insert's outside, not the 5 mm hole (M5)
        # the hole leans 28.5 degrees to the spigot's surface: an insert set flush with its mouth's centre stands this far proud
        # on its front side (M2); the design tells the builder to sink it deeper
        assert sc['insert_proud_if_flush_mm'] == pytest.approx(3.0 * 0.5430, abs=0.05)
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
        assert f['slot'] == {'w': 8.0, 'l': 16.0} and f['seat_flat_d_mm'] >= 22.0 and f['in_the_open'] is True
        # ruling T4-q1: every nut shows from the box's side; only the rear ones from straight above (the front ones sit under
        # the belly, spec section 2). Front and rear by y, not by the list's order
        assert f['seen_from_above'] is (f['y'] >= 50.0)
        assert f['pad_to_slot_mm'] >= 3.0                       # the foot's pad pocket and its slot (feature gaps, 3 mm rule)


def test_spanner_room_on_the_mesh(report):                      # review focus 4
    assert all(f['obstacles'] == 2 for f in report['feet'])                       # the two cables' routes (Task 5)
    assert all(f['spanner_gap_mm'] >= 5.0 for f in report['feet'])                 # spec section 2: 5 mm, cables included
    assert min(f['spanner_gap_mesh_mm'] for f in report['feet'] if f['y'] > 50) >= 20.0   # ruling D: shell only
    # the cables as the 8 x 4 cord at its widest way round (final review 2026-12-22, I3), measured on the 260 rebuild: the rear
    # feet's room is the cord's, 6.24 (7.74 with a 5 mm round cable), nearest at the spanner's point (+-90, 96.5) in the band's top
    for f in [f for f in report['feet'] if f['y'] > 50]:
        assert f['spanner_gap_mm'] == f['spanner_gap_cable_mm'] == pytest.approx(6.24, abs=0.02)
        assert f['spanner_gap_cable_at'] == pytest.approx([90.0 * (1 if f['x'] > 0 else -1), 96.5, -75.4], abs=0.05)
    # measured in the spanner's band planes (ruling T4-q5): the plate's top lies under the lowest, clear of the spanner
    assert all(f['plate_below_band_mm'] >= 2.0 for f in report['feet'])


def test_scoops(report):
    s = report['scoops']
    assert s['face_x'] == pytest.approx(83.0) and 15.0 <= s['deepest_mm'] <= 25.0
    assert s['wall_min_mm'] >= 6.0 - 0.25 and s['inner_overhang_max_deg'] <= 45.5
    assert s['to_cage_mm'] >= 3.0                               # the dented wall keeps 3 mm from every cage piece (Task 4 ruling 2)
    assert 0.0 < s['air_l'] < 0.1
    # ruling T4-q4b: the cut stops 2 mm past the bubble's outside; outside the bubble it takes only the foot of the petals'
    # blend round, about 0.24 cm3 a side
    assert s['bound_mm'] == pytest.approx(2.0) and all(v < 0.3 for v in s['outside_bubble_cm3'])
    # the relaxed guard's inputs (ruling T7-q2: faces on a scoop's planes where its cut took plastic, an inner wall where it is WALL
    # deep), pinned at 260 from the report (final review 2026-12-22, T7 M4)
    assert s['faces_each'] == [10, 10] and s['wall_faces_each'] == [14, 14]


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
    # each cable runs in the open from its mouth to its own box-top hole, 1 mm clear of the head (Task 5 ruling 3)
    assert len(c['pipe_list']) == 2 and all(p['route_clear_mm'] >= 1.0 for p in c['pipe_list'])
    # the route is the cord's half-width, so the cord numbers move the bore and the route together (final review 2026-12-22, I3);
    # measured on the 260 rebuild it clears the plate's rear top edge by 4.03 (5.53 with a 5 mm round cable)
    assert c['route_r_mm'] == pytest.approx((c['pitch_mm'] + c['lobe_d_mm']) / 2) and c['route_r_mm'] == pytest.approx(4.0)
    assert all(p['route_clear_mm'] == pytest.approx(4.03, abs=0.02) for p in c['pipe_list'])
    assert sorted(tuple(p['route_to_xy']) for p in c['pipe_list']) == sorted(L.BOX_CABLE_HOLES)



def test_cable_holes_follow_the_width():
    """ruling T7-q1: the box top's cable holes move with the rear studs, CABLE_HOLE_IN inside them at CABLE_HOLE_Y, as the studs
    follow the box width (ruling T7-q1b: Y 135)"""
    for w in (250.0, 260.0, 300.0):
        (lx, ly), (rx, ry) = L.cable_holes(w)
        assert rx == -lx and rx == pytest.approx(L.studs(w)[3][0] - L.CABLE_HOLE_IN)
        assert ly == ry == L.CABLE_HOLE_Y
    assert L.cable_holes(260.0) == ((-80.0, 135.0), (80.0, 135.0))                     # ruling T7-q1b
    assert L.BOX_CABLE_HOLES == L.cable_holes(L.BOX_W)

def test_cable_pipes_follow_the_cord(blender):                  # review focus 2: a thicker cord still fits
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
    # the O-ring groove on the tail's spigot, closed by the head's socket: the only sealed pocket (head revision, Task 3)
    assert [p.get('name') for p in h['sealed_pockets']] == ['oring_groove']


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
    assert m['top_pads_y'][0] < m['cg_y'] < m['top_pads_y'][1] and abs(m['cg_x']) < 1.0
    assert 'driver 1.7 kg' in m['assumptions'] and '40 mm behind' in m['assumptions']


def test_air_measured_on_the_meshes(report):
    # head revision, Task 6: the head's air stops at the scoops' faces (ruling 1: one shell, no slivers outside them), and the
    # tail's is measured like the head's, so the solids standing in it count out: the ribs' legs (head) and the seam's four insert
    # bosses (tail) (ruling 2)
    b = report['bubble']
    assert b['shells'] == 1 and b['tail_shells'] == 1
    # 0.0156 L as built: the four insert bosses and the ribs' legs. Leaving out the legs (the head's solid in the tail's air) would
    # give about 0.0077, so the floor sits above that (Task 6 review, M3)
    assert 0.012 < b['inside_tail_not_air_l'] < 0.02
    assert b['tail_l'] == pytest.approx(b['tail_gross_l'] - b['inside_tail_not_air_l'], abs=1.5e-3)
    assert b['tail_gross_l'] == pytest.approx(report['tail']['air_l'], abs=1e-3)
    assert b['net_l'] == pytest.approx(b['head_l'] + b['tail_l'] - b['driver_l'], abs=1.5e-3)


def test_mass_extras(report):
    # head revision, Task 6 (ruling 3): the rear joint's bolts went with the joint (Task 2); the seam's screws, inserts and O-ring come
    # in; the hardware counts eight pads (six until the revision), each kind at its parts' centre from layout (coordinator's fix)
    items = {i['name']: i for i in report['mass']['items']}
    assert not any('joint bolts' in n for n in items)
    seam = items['seam screws, inserts, O-ring']
    assert seam['kg'] == pytest.approx(0.0196, abs=1e-6) and seam['y'] == pytest.approx(94.4, abs=1e-6)
    pads, studs = items['8 gel pads'], items['4 studs with their inserts, washers and nuts']
    assert pads['kg'] == pytest.approx(8 * 0.0013823, abs=1e-6) and studs['kg'] == pytest.approx(4 * 0.0354265, abs=1e-6)
    assert pads['kg'] + studs['kg'] == pytest.approx(0.15 + 2 * 0.0013823, abs=1e-6)        # plan Task 8's lump, 2 pads more
    pad_at = [(p.x, p.u if p.face == 'top' else L.FRONT_Y) for p in L.PADS]
    assert (pads['x'], pads['y']) == pytest.approx((0.0, sum(q[1] for q in pad_at) / 8), abs=1e-9)    # Y -45.50
    assert pads['y'] == pytest.approx(-45.504, abs=1e-3)
    assert (studs['x'], studs['y']) == pytest.approx((0.0, 45.0), abs=1e-9)                   # the studs at Y 0 and 90


def test_measured_values_pinned(report):
    # the revised head, measured 2026-12-22 (head revision, Task 6 step 4): the 0.75 teardrop with its tail, the plate, feet, scoops,
    # seam and cable pipes. The head of 2026-12-19 had 14.138 L, 7.666 kg and its centre of gravity at Y -8.67. With the hardware at
    # its parts' places (pads Y -45.5, stud sets Y 45, no longer one lump at Y 0) the centre moved from Y -50.28 to Y -49.40
    assert report['bubble']['net_l'] == pytest.approx(5.995, abs=0.05)
    assert report['mass']['total_kg'] == pytest.approx(6.685, abs=0.05)
    assert report['mass']['cg_y'] == pytest.approx(-49.40, abs=1.0)


def test_guide(report):
    # plan Task 9; head revision Task 4: the studs where layout has them, and a 3 mm pilot bore at each box-top cable hole
    g = report['guide']
    want = list(L.STUDS) + list(L.BOX_CABLE_HOLES)
    got = sorted(map(tuple, g['bores_xy']))
    assert len(got) == 6 and all(a == pytest.approx(b, abs=0.01) for a, b in zip(got, sorted(want)))
    assert g['bore_axis_err_mm'] <= 0.01 and g['lip_plane_err_mm'] <= 0.01
    assert g['bore_d_mm'] == pytest.approx(8.8, abs=0.01) and g['pilot_d_mm'] == pytest.approx(3.0, abs=0.01)
    assert g['bore_length_mm'] == pytest.approx(20.0)
    assert g['lip_face_y'] == pytest.approx(BAFFLE, abs=0.01)
    assert g['side_clear_mm'] == pytest.approx(0.4)                     # final review 2026-12-19: room for MDF and shrinkage
    assert g['side_faces_x'] == pytest.approx([-130.4, 130.4], abs=0.01)
    assert report['parts']['CH_DrillGuide']['nonmanifold'] == 0


def test_print_fit(printing, report):
    for part in ('head', 'tail', 'drill_guide', 'ring', 'guard', 'guard_plugs', 'magnet_test', 'foot_test', 'corner_test', 'seam_test'):
        assert printing[part]['fit']['fits'] is True
    # head revision, Task 7: the head stands nose up on its seam face (Y 110) and reaches to the flower's front; the tail stands tip
    # up on its spigot's front end (Y 82, ruling T3-c9) and reaches to its tip: 148.85
    h, t = printing['head'], printing['tail']
    assert h['bed_model_y'] == pytest.approx(L.Y_SEAM, abs=1e-3)
    assert h['fit']['height_mm'] == pytest.approx(268.0, abs=1.0) and h['fit']['height_mm'] <= 270.0
    assert t['bed_model_y'] == pytest.approx(report['tail']['spigot']['y0'], abs=1e-3) and t['bed_model_y'] == pytest.approx(SOCKET_Y0)
    assert t['fit']['height_mm'] == pytest.approx(148.85, abs=0.1) and t['fit']['height_mm'] <= 151.0
    # the seam test piece: the head's ring stands on its seam face, the tail's (turned over) on its spigot's end, laid apart on one bed
    s = printing['seam_test']
    assert s['bed_model_y'] == pytest.approx(L.Y_SEAM, abs=1e-3)
    bb = report['test_pieces']['CH_SeamTest']['bbox']                    # the tail's ring is the taller: Y 82 to 113
    assert s['fit']['height_mm'] == pytest.approx(bb[3] - bb[2], abs=0.05) and bb[3] - bb[2] == pytest.approx(31.0, abs=0.05)


def test_head_supports_only_under_front_face(printing):
    h, t = printing['head'], printing['tail']
    assert h['inside_bubble_over_45_cm2'] == 0.0
    assert t['inside_over_45_cm2'] == 0.0                                 # nothing in the tail's air either (spec §4)
    assert h['front_face_overhang_cm2'] == pytest.approx(180.0, rel=0.25)
    # the tail's seam face overhangs its spigot by about 7 mm all round and prints on supports outside the part (spec §4)
    assert t['seam_ring_overhang_cm2'] == pytest.approx(32.6, abs=1.0)
    # what is left: the seam's two named spots (next test) and a few small faces; limits from Task 7's first run, reasons at the top
    assert h['other_overhang_cm2'] <= HEAD_OTHER_CM2
    assert t['other_overhang_cm2'] <= TAIL_OTHER_CM2


def test_seam_overhangs_named(printing):
    """the seam's two overhangs (Task 3 review, P-T3-3), named in the print check so the owner knows where to look: on the tail
    (tip up) the O-ring groove's rear ledge faces the bed, flat; on the head (nose up) each countersink's front crescent leans
    about 73 degrees. Both print on the seam test ring first. The tail's 2 mm lip in front of the groove is named too"""
    g = printing['tail']['seam_spots']['groove_rear_ledge']
    assert g['steepest_deg'] == pytest.approx(90.0, abs=0.5) and g['width_mm'] == pytest.approx(2.9, abs=0.1)
    assert g['model_y'] == pytest.approx(89.4, abs=0.05)
    c = printing['head']['seam_spots']['countersink_front_crescents']
    assert len(c['each']) == 4 and c['steepest_deg'] == pytest.approx(73.4, abs=1.0)
    assert all(0.0 < e['cm2'] < 0.5 for e in c['each'])
    assert printing['tail']['front_lip']['mm'] == pytest.approx(2.0, abs=0.05)
    s = printing['seam_test']['seam_spots']                              # the test ring prints both, as the parts do
    assert s['groove_rear_ledge']['cm2'] == pytest.approx(g['cm2'], rel=0.02)
    assert s['countersink_front_crescents']['cm2'] == pytest.approx(c['cm2'], rel=0.02)


def test_ribs_free_standing_in_print(printing, report):
    """Task 2 review, P-T2-6: the five ribs stand on the bed in the socket's opening, each on a narrow foot, tied to each other only
    by the hub until they reach the wall. Measured on the head's mesh, slice by slice up from the bed; the slicer check watches
    their first layers (README)"""
    ribs = printing['head']['ribs']
    assert sorted(r['azimuth_deg'] for r in ribs) == pytest.approx([36.0, 108.0, 180.0, 252.0, 324.0], abs=0.5)
    for r in ribs:
        n = r['narrowest']
        assert n['width_mm'] == pytest.approx(report['cage_ribs']['foot_r'][1] - report['cage_ribs']['foot_r'][0], abs=0.3)
        assert n['thickness_mm'] == pytest.approx(3.0, abs=0.1) and n['at_height_mm'] < 1.0
        assert r['tied_by_hub_at_mm'] == pytest.approx(RIB_TIED_MM, abs=1.0)
        assert r['tied_by_hub_at_mm'] < r['free_height_mm']
        assert r['free_height_mm'] == pytest.approx(RIB_FREE_MM[round(r['azimuth_deg'])], abs=1.0)



def test_slicer_files(report):
    """ruling T7-q3: the slicer files the owner loads (analysis/slicer_check/) match the revision. The head and the tail print with
    supports from the bed only: the head's under its front contact face, the tail's under its seam ring, with the O-ring groove left
    empty because its ledge stands over the part (the 2 mm lip). The head's support blocker covers the socket's mouth on the bed
    (its bore and lead-in) with 5 mm to spare all round, and stays inside the seam face's outer edge"""
    import re
    import bubble
    def ini(part):
        with open(os.path.join(HERE, 'analysis', 'slicer_check', part + '.ini'), encoding='utf-8') as f:
            text = f.read()
        return text, dict(line.split(' = ', 1) for line in text.splitlines() if line and not line.startswith('#'))
    for part in ('head', 'tail'):
        _, k = ini(part)
        assert [k.get(n) for n in ('support_material', 'support_material_auto', 'support_material_buildplate_only')] == ['1'] * 3, part
    text, _ = ini('head')
    d = float(re.search(r'support blocker: cylinder D = ([\d.]+) mm', text).group(1))
    mouth = 2 * (report['tail']['spigot']['r_out'] + L.SEAM_CLEAR + report['seam']['socket_lead']['depth_mm'])
    assert mouth + 2 * 5.0 <= d <= 2 * bubble.outer_r(L.Y_SEAM)

def test_stl_files():
    names = ('CH_Head', 'CH_Tail', 'CH_Ring', 'CH_Guard', 'CH_GuardPlugs', 'CH_MagnetTest', 'CH_DrillGuide',
             'CH_FootTest', 'CH_CornerTest', 'CH_SeatTest', 'CH_SeamTest')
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
    assert not os.path.exists(os.path.join(HERE, 'renders', '34_nut_slots_head_from_above.png'))
