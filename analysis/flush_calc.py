"""Flush calculations: the TL v2 flower head standing on the 50 L woofer cabinet.

Owner's decisions (2026-12-18, tasks/todo.md): the lower petals touch the cabinet top and line up with the
cabinet front; the back of the head is closed and ends in a teardrop; the bubble has a flat floor on the
cabinet; short slots absorb small bolt-position errors; the bolt holes are drilled through printed guides.

Inputs (read only):
  - TL v2 head as built, in place: printed-transmission-line-speaker/assembly_tl_v2/parts/TL2_Head.stl
  - TL v2 constants: build_tl_v2.py (parsed, not run), es_profile.py, tl_v2_report.json
  - driver depths: analysis/driver_depths.json (from measure_drawings.py)
  - data-sheet values below, transcribed from datasheets/*.pdf

Coordinates are TL v2's: Y along the driver axis, front is -Y; Z up. "rel" heights are from the driver axis.

Prior art checked: TL v2 model and scripts are the geometry source (reused as data). Acoustic centre at the
middle of the motor's top plate: Elliott, ESP, https://www.sound-au.com/articles/ac-offset.htm. Linkwitz-Riley
summation with a delay is textbook (a few lines of numpy). VituixCAD / XSim (installed) are for the real
crossover from measurements; WinISD (installed) for the passive-radiator box, next round.

Run:  python analysis/flush_calc.py   ->  analysis/flush_calc.json, analysis/charts/*.png
"""
import ast
import json
import math
import os
import runpy
import struct

import numpy as np
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TL_DIR = 'printed-transmission-line-speaker'   # the TL v2 project, checked out in the folder next to this one
TL = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', TL_DIR))
CHARTS = os.path.join(HERE, 'charts')

C_SOUND = 343.0        # m/s, air at 20 C
F_X = 220.0            # Hz, mid/woofer crossover in the build plan
PRINT_H = 500.0        # mm, Kobra 3 Max build height (the TL parts were sized for it)
PETG = 1.27e-6         # kg/mm3, solid PETG (as build_tl_v2.py)

# SB Acoustics SB23NRXS45-4, REV.1 30.04.2026 (preliminary data), transcribed
SB23 = dict(frame_d=234.0, cutout_d=205.0, holes_pcd=219.0, holes=8, hole_d=4.3, flange_t=8.5, depth=92.4,
            magnet_d=120.0, Fs=27.0, Qts=0.30, Qes=0.32, Qms=5.55, Vas_L=87.5, Sd_cm2=216.0, Xmax_mm=6.5,
            Re=3.3, Le_mH=0.29, Mms_g=27.2, Bl=6.9, sens_2v83=92.0)
# SICA Z004102 (6,5 C 1,5 CP), sheet 14/12/23, LF unit, transcribed
SICA = dict(frame_d=175.0, cutout_d=143.0, depth=79.5, Fs=50.8, Qts=0.39, Qes=0.42, Qms=6.09, Vas_L=15.9,
            Sd_cm2=122.7, Xmax_mm=4.5, Re=5.1, mass_kg=1.7)

# proposals for the design step (not owner decisions): floor and bolts
MDF_T = 19.0           # mm, each of the two top layers (18 is the other common European thickness)
RABBET_RIM = 10.0      # mm of MDF kept between the woofer's flush-mount rabbet and the top edge
RABBET_PLAY = 0.5      # mm radial play round the woofer's frame in its rabbet
HOLE_CHAMFER = 8.0     # mm, 45-degree chamfer on the rear edge of the woofer's cut-out (plan 5.A.3)
FLOOR = dict(half_width=100.0, thickness=14.0, y_front=-17.0, y_rear=150.0, bolt_x=70.0,
             bolt_y=(10.0, 120.0), slot_play=4.0, bolt='M6', nut_af=10.0, nut_h=5.0,
             pocket_w=30.0, pocket_h=6.0)   # side pocket: room for a thin 10 mm open-end spanner to turn the nut


# ---------------------------------------------------------------- inputs
def tl_constants(names):
    """Literal assignments from build_tl_v2.py, read with ast (the script itself needs Blender to run)."""
    tree = ast.parse(open(os.path.join(TL, 'build_tl_v2.py'), encoding='utf-8').read())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in names:
                    out[t.id] = ast.literal_eval(node.value)
                elif isinstance(t, ast.Tuple):
                    for i, e in enumerate(t.elts):
                        if isinstance(e, ast.Name) and e.id in names and isinstance(node.value, ast.Tuple):
                            out[e.id] = ast.literal_eval(node.value.elts[i])
    return out


def load_stl(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    return a['v'].reshape(-1, 3).astype(float)


K = tl_constants({'BULB', 'WALL', 'RIM_LO', 'RIM_HI', 'RIM_BEND_W', 'JOINT_Y', 'COLLAR_R', 'FLANGE_DEPTH', 'RIB_FOOT'})
REPORT = json.load(open(os.path.join(TL, 'tl_v2_report.json')))
Z4 = REPORT['params']['Z4']
ES = runpy.run_path(os.path.join(TL, 'es_profile.py'))
DRIVER_FRONT_Y = ES['DRIVER_FRONT_Y']
DEPTHS = json.load(open(os.path.join(HERE, 'driver_depths.json')))
HEAD = load_stl(os.path.join(TL, 'assembly_tl_v2', 'parts', 'TL2_Head.stl'))
BULB = np.array(K['BULB'])
WALL = K['WALL']


def r_out(y):
    return np.interp(y, BULB[:, 0], BULB[:, 1]) + WALL


# ---------------------------------------------------------------- 1. seat
def seat():
    x, y, z = HEAD[:, 0], HEAD[:, 1], HEAD[:, 2] - Z4
    y_front = float(y.min())
    top_rel = float(z.min())
    low = z <= top_rel + 0.5
    sides = {}
    for name, m in (('left (-x)', low & (x < 0)), ('right (+x)', low & (x > 0))):
        sides[name] = dict(x=round(float(np.median(x[m])), 1), y=[round(float(y[m].min()), 1), round(float(y[m].max()), 1)])
    lower = (z < -100) & (np.abs(x) > 40)
    lower_front_y = float(y[lower].min())
    lower_front_z = float(z[lower][np.argmin(y[lower])])
    contact_y = float(np.mean([np.mean(s['y']) for s in sides.values()]))
    i = int(np.argmax(BULB[:, 1]))
    r_max = BULB[i, 1] + WALL
    return dict(
        driver_axis_z_tl=round(Z4, 1),
        cabinet_top_rel_mm=round(top_rel, 1),
        cabinet_front_y=round(y_front, 1),
        petal_contacts=sides,
        petal_contact_behind_front_mm=round(contact_y - y_front, 1),
        lower_petal_front=dict(y=round(lower_front_y, 1), rel=round(lower_front_z, 1)),
        driver_front_y=round(DRIVER_FRONT_Y, 1),
        driver_front_behind_petal_front_mm=round(DRIVER_FRONT_Y - y_front, 1),
        bulb_max_outer_r=round(r_max, 1), bulb_max_at_y=round(BULB[i, 0], 1),
        round_bulb_bottom_rel=round(-r_max, 1),
        floor_below_round_bulb_mm=round(-top_rel - r_max, 1),
    ), contact_y


def floor_and_tail(top_rel, y_front):
    f = FLOOR
    y_tip_max = y_front + PRINT_H
    # printed mouth-up (as TL v2): print height runs along -Y. Where the bottom contour climbs from the floor's
    # rear edge to a tail tip on the axis, the outside faces the bed; 45 degrees is the steepest allowed.
    y_rear_max = y_tip_max - (-top_rel)
    slot_len = 6.5 + 2 * f['slot_play']
    skin_below = 4.0
    skin_above = f['thickness'] - skin_below - f['pocket_h']
    meet = chin_meet(top_rel, f['y_front'])
    yf_hidden = chin_front_limit(top_rel)
    return dict(
        floor=dict(width=2 * f['half_width'], front_edge_y=f['y_front'], rear_edge_y=f['y_rear'],
                   length=f['y_rear'] - f['y_front'], thickness=f['thickness'],
                   skirt_depth_at_front_edge=round(-top_rel - float(r_out(f['y_front'])), 1),
                   skirt_depth_at_rear_edge=round(-top_rel - float(r_out(f['y_rear'])), 1)),
        bolts=dict(size=f['bolt'], positions_xy=[[sx * f['bolt_x'], by] for by in f['bolt_y'] for sx in (-1, 1)],
                   slot='%.1f wide x %.1f long, front to back (+-%.0f mm)' % (6.5, slot_len, f['slot_play']),
                   nut_pockets=('from the floor sides inward, %.0f wide x %.0f high, %.0f mm long: the carriage bolt '
                                'cannot turn, so the nut must; a thin 10 mm open-end spanner turns it 60 degrees a stroke'
                                % (f['pocket_w'], f['pocket_h'], f['half_width'] - f['bolt_x'] + f['pocket_w'] / 2)),
                   plastic_below_nut=skin_below, airtight_plastic_above_nut=round(skin_above, 1)),
        chin=dict(rule=('the bubble drops from its round bottom to the floor; printed mouth-up its front wall may lean '
                        '45 degrees at most, rising forward from the floor front edge'),
                  meets_waveguide_back_at_x0=dict(y=round(meet[0], 1), rel=round(meet[1], 1)),
                  lower_gap_edge_at_x0=dict(y=round(gap_edge_y(), 1), rel=round(-K['RIM_LO'], 1)),
                  floor_front_edge_y_most_forward_hidden=round(yf_hidden, 1),
                  note=('the waveguide back is itself a 45-degree cone (TL v2 RIB_FOOT); with the floor front edge at '
                        'this y or behind it, the chin wall meets that cone at or behind the lower gap edge, so nothing '
                        'shows below the flower')),
        print_mouth_up=dict(bed_height=PRINT_H, tail_tip_y_max=round(y_tip_max, 1),
                            tail_beyond_tl_joint_mm=round(y_tip_max - K['JOINT_Y'], 1),
                            floor_rear_edge_y_max_for_45deg_rise=round(y_rear_max, 1)),
    )


def back_cone_rel(y):
    """Bottom (x = 0) of the waveguide's 45-degree back cone: r = r_foot + (y_foot - y)."""
    yf, rf = K['RIB_FOOT']
    return -(rf + (yf - y))


def gap_edge_y():
    yf, rf = K['RIB_FOOT']
    return yf - (K['RIM_LO'] - rf)


def chin_meet(top_rel, y_f):
    """Where the chin's 45-degree front wall (z = top + (y_f - y)) meets the back cone at x = 0."""
    yf, rf = K['RIB_FOOT']
    y = (top_rel + y_f + rf + yf) / 2       # solves top + (y_f - y) = y - (rf + yf)
    return y, back_cone_rel(y)


def chin_front_limit(top_rel):
    yf, rf = K['RIB_FOOT']
    return 2 * gap_edge_y() - top_rel - rf - yf   # floor front edge whose chin wall meets the cone at the gap edge


# ---------------------------------------------------------------- 3. balance
def balance(contact_y, top_rel, y_front):
    items = {it['name']: it for it in REPORT['mass']['items']}
    base = [(items['TL2_Head']['kg'], items['TL2_Head']['y'], 'TL head as built'),
            (items['TL2_Ring']['kg'], items['TL2_Ring']['y'], 'ring'),
            (items['driver']['kg'], items['driver']['y'], 'driver'),
            (items['dense wool']['kg'], items['dense wool']['y'], 'wool in the cage'),
            (items['seat screws and inserts']['kg'], items['seat screws and inserts']['y'], 'seat screws')]
    f = FLOOR
    y_tip = y_front + PRINT_H - 2.0
    r0 = float(r_out(K['JOINT_Y']))
    L_tail = y_tip - K['JOINT_Y']
    tail_kg = math.pi * r0 * math.hypot(r0, L_tail) * WALL * PETG
    floor_len = f['y_rear'] - f['y_front']
    floor_kg = 2 * f['half_width'] * floor_len * f['thickness'] * PETG * 0.6      # 4 walls + infill: about 60 % solid
    skirt_kg = (2 * floor_len * 70.0 + 2 * 2 * f['half_width'] * 50.0) * WALL * PETG
    collar_kg = math.pi * (K['COLLAR_R'] ** 2 - r0 ** 2) * 10.0 * PETG
    added = [(tail_kg, K['JOINT_Y'] + L_tail / 3, 'teardrop tail (estimate)'),
             (floor_kg, (f['y_front'] + f['y_rear']) / 2, 'flat floor plate (estimate)'),
             (skirt_kg, (f['y_front'] + f['y_rear']) / 2, 'skirt down to the floor (estimate)'),
             (-collar_kg, 200.0, 'rear collar no longer needed (estimate)')]
    allm = base + added
    m = sum(a[0] for a in allm)
    y_g = sum(a[0] * a[1] for a in allm) / m
    shares = []
    for y_f in sorted({-40.0, -25.0, FLOOR['y_front'], 0.0, 20.0, 40.0}):
        share = 0.0 if y_g >= y_f else (y_f - y_g) / (y_f - contact_y)
        shares.append(dict(floor_front_edge_y=y_f, petals_carry_pct=round(100 * share, 0),
                           kg_per_petal=round(m * share / 2, 2)))
    side_tip_deg = math.degrees(math.atan2(f['half_width'], -top_rel))
    return dict(items=[dict(name=a[2], kg=round(a[0], 3), y=round(a[1], 1)) for a in allm],
                total_kg=round(m, 2), cg_y=round(y_g, 1), cg_height_above_top_mm=round(-top_rel, 1),
                petal_contact_y=round(contact_y, 1), petal_load_vs_floor_front=shares,
                sideways_tip_angle_deg_without_bolts=round(side_tip_deg, 0),
                note=('added parts are estimates (+-30 %); the TL report gives the rest. Petal load by the lever rule '
                      'between the petal contacts and the floor front edge: once the floor reaches in front of the '
                      'centre of gravity the head stands on its floor alone and the petals only touch.'))


# ---------------------------------------------------------------- 4. timing
def lr_sum(f, fx, tau, order):
    """Linkwitz-Riley LP (woofer, arriving tau s early) + HP (mid). LR2 has the mid inverted, as it must."""
    s = 1j * f / fx
    if order == 4:
        bw = 1 + math.sqrt(2) * s + s ** 2
        lp, hp = 1 / bw ** 2, s ** 4 / bw ** 2
    else:
        lp, hp = 1 / (1 + s) ** 2, -(s ** 2) / (1 + s) ** 2
    return lp * np.exp(1j * 2 * np.pi * f * tau) + hp


def worst_dev_db(offset_mm, order):
    f = np.geomspace(F_X / 8, F_X * 8, 2000)
    h = lr_sum(f, F_X, offset_mm / 1000 / C_SOUND, order)
    return float(np.max(np.abs(20 * np.log10(np.abs(h)))))


def timing(top_rel, y_front):
    d_mid = DEPTHS['Z004102_LF']['acoustic_centre_mm_behind_flange_front']
    d_mid_lo = DEPTHS['Z004102_LF']['acoustic_centre_if_plate_is_gap_depth_5mm']
    d_woof = DEPTHS['SB23NRXS45-4']['acoustic_centre_mm_behind_flange_front']
    ac_mid = DRIVER_FRONT_Y + d_mid
    ac_woof = y_front + d_woof
    lead = ac_mid - ac_woof                                   # mm the woofer's source sits in front of the mid's
    lead_range = [round(DRIVER_FRONT_Y + d_mid_lo - (y_front + d_woof + 1.0), 1),
                  round(DRIVER_FRONT_Y + d_mid - (y_front + d_woof - 1.0), 1)]
    tau = lead / 1000 / C_SOUND
    phase = 360 * F_X * tau
    # woofer height below the top: the rabbet keeps a rim of MDF; the cut-out (with its rear chamfer) stays under
    # the ceiling formed by the two top layers
    below_rabbet = SB23['frame_d'] / 2 + RABBET_PLAY + RABBET_RIM
    below_ceiling = 2 * MDF_T + SB23['cutout_d'] / 2 + HOLE_CHAMFER
    woof_below_top = max(below_rabbet, below_ceiling)
    ctc = -top_rel + woof_below_top
    lam = C_SOUND * 1000 / F_X
    # level at the crossover off the axis, vertically (far field, both at -6 dB, LR4 in phase on the axis).
    # deg > 0: listener above the coax axis, where the woofer (below) has the longer path; its lead shortens it.
    def lobe(deg):
        dpath = ctc * math.sin(math.radians(deg)) - lead * math.cos(math.radians(deg))
        ph = 2 * math.pi * dpath / lam
        return 20 * math.log10(abs(0.5 + 0.5 * np.exp(1j * ph)))
    listener = []
    for D in (2000.0, 2500.0, 3000.0):
        for ear, label in ((0.0, 'ear at the coax axis'), (-ctc / 2, 'ear halfway between the drivers')):
            p_mid = math.hypot(D + (ac_mid - y_front), ear)
            p_w = math.hypot(D + (ac_woof - y_front), ear + ctc)
            lead_eff = p_w - p_mid
            listener.append(dict(distance_m=D / 1000, ear=label, woofer_lead_mm=round(-lead_eff, 1),
                                 phase_deg_at_220=round(-360 * F_X * lead_eff / 1000 / C_SOUND, 1)))
    return dict(
        method='acoustic centre = middle of the motor top plate (Elliott, ESP); woofer flush-mounted, flange front = cabinet front',
        mid_acoustic_centre=dict(behind_driver_front_mm=round(d_mid, 1), y=round(ac_mid, 1),
                                 behind_petal_front_mm=round(ac_mid - y_front, 1)),
        woofer_acoustic_centre=dict(behind_flange_front_mm=round(d_woof, 1), y=round(ac_woof, 1)),
        woofer_ahead_of_mid_mm=round(lead, 1), woofer_ahead_range_mm=lead_range,
        cabinet_front_for_exact_alignment='%.0f mm behind the petal front' % lead,
        time_us=round(tau * 1e6, 0), phase_deg_at_220=round(phase, 1),
        worst_sum_error_db=dict(LR4=round(worst_dev_db(lead, 4), 2), LR2=round(worst_dev_db(lead, 2), 2)),
        offset_for_1db_error_mm=dict(LR4=offset_for(1.0, 4), LR2=offset_for(1.0, 2)),
        slider_play_mm=FLOOR['slot_play'],
        woofer_centre_below_top_mm=round(woof_below_top, 1),
        woofer_centre_limits=dict(rabbet_rim=round(below_rabbet, 1), cutout_under_ceiling=round(below_ceiling, 1)),
        centre_to_centre_mm=round(ctc, 1),
        wavelength_at_220_mm=round(lam, 0),
        vertical_null=('none: a null needs a path difference of half a wavelength (%.0f mm), more than the %.0f mm '
                       'between the drivers' % (lam / 2, ctc)),
        level_at_crossover_vertical_db={('%+d deg (%s)' % (a, 'above' if a > 0 else 'below' if a < 0 else 'on axis')):
                                        round(lobe(a), 2) for a in (-30, -15, 0, 15, 30)},
        listener=listener,
    )


def offset_for(db, order):
    lo, hi = 0.0, 1000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if worst_dev_db(mid, order) < db:
            lo = mid
        else:
            hi = mid
    return round(lo, 0)


# ---------------------------------------------------------------- 6. the closed head (2026-12-19, replaces 1 and 4)
def closed_head():
    """timing on the closed head as built (head/layout.py): the SICA 5.5 C 1.5 CP in its seat, the woofer surface-mounted
    on the 22 mm baffle, the head's slots +-4 mm along Y"""
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'head'))
    import layout as L
    off = L.acoustic_offset_mm()                              # + = woofer behind the coax
    lead = -off
    ctc = L.Z4 - L.WOOFER_Z
    lam = C_SOUND * 1000 / F_X
    play = (L.SLOT_L - L.SLOT_W) / 2

    def lobe(deg):
        dpath = ctc * math.sin(math.radians(deg)) - lead * math.cos(math.radians(deg))
        return 20 * math.log10(abs(0.5 + 0.5 * np.exp(1j * 2 * math.pi * dpath / lam)))
    listener = []
    for D in (2000.0, 2500.0, 3000.0):
        for ear, label in ((0.0, 'ear at the coax axis'), (-ctc / 2, 'ear halfway between the drivers')):
            p_mid = math.hypot(D + (L.COAX_AC_Y - L.BAFFLE_Y), ear)
            p_w = math.hypot(D + (L.COAX_AC_Y + off - L.BAFFLE_Y), ear + ctc)
            listener.append(dict(distance_m=D / 1000, ear=label, woofer_behind_mm=round(p_w - p_mid, 1),
                                 phase_deg_at_220=round(360 * F_X * (p_w - p_mid) / 1000 / C_SOUND, 1)))
    d = L._woofer_depths()
    return dict(
        method='acoustic centre = middle of the motor top plate (Elliott, ESP); woofer flange on the baffle face (head/layout.py)',
        coax='SICA 5.5 C 1.5 CP (Z002810), 23 deg cone exit (estimate until measured)',
        coax_acoustic_centre_y=round(L.COAX_AC_Y, 2), baffle_y=round(L.BAFFLE_Y, 2),
        woofer_acoustic_centre_y=round(L.BAFFLE_Y - d['flange_t'] + d['ac_behind_front'], 2),
        woofer_behind_coax_mm=round(off, 2), time_us=round(off / 1000 / C_SOUND * 1e6, 1),
        phase_deg_at_220=round(360 * F_X * off / 1000 / C_SOUND, 2),
        worst_sum_error_db=dict(LR4=round(worst_dev_db(lead, 4), 3), LR2=round(worst_dev_db(lead, 2), 3)),
        slot_play_mm=play, phase_of_slot_play_deg=round(360 * F_X * play / 1000 / C_SOUND, 2),
        centre_to_centre_mm=round(ctc, 1),
        vertical_null=('none: a null needs a path difference of half a wavelength (%.0f mm), more than the %.0f mm '
                       'between the drivers' % (lam / 2, ctc)),
        level_at_crossover_vertical_db={('%+d deg (%s)' % (a, 'above' if a > 0 else 'below' if a < 0 else 'on axis')):
                                        round(lobe(a), 2) for a in (-30, -15, 0, 15, 30)},
        listener=listener)


# ---------------------------------------------------------------- mid in the closed bubble (side note)
def bubble_volume(top_rel, y_front):
    yb = np.linspace(BULB[0, 0], K['JOINT_Y'], 600)
    v_bulb = float(np.trapezoid(np.pi * np.interp(yb, BULB[:, 0], BULB[:, 1]) ** 2, yb))
    r0 = float(np.interp(K['JOINT_Y'], BULB[:, 0], BULB[:, 1]))
    L_tail = (y_front + PRINT_H - 2.0) - K['JOINT_Y'] - WALL
    v_tail = math.pi * r0 ** 2 * L_tail / 3
    seat_y = DRIVER_FRONT_Y + K['FLANGE_DEPTH']
    v_throat = math.pi * 80.0 ** 2 * (BULB[0, 0] - seat_y)
    f = FLOOR
    v_skirt = 0.0
    ys = np.linspace(f['y_front'], f['y_rear'], 200)
    for yy in ys:
        r = float(np.interp(yy, BULB[:, 0], BULB[:, 1]))
        depth = max(0.0, (-top_rel - f['thickness']) - r)
        v_skirt += depth * 2 * (f['half_width'] - WALL) * 0.6 * (ys[1] - ys[0])
    v_driver = 0.45e6
    vb = (v_bulb + v_tail + v_throat + v_skirt - v_driver) / 1e6
    alpha = SICA['Vas_L'] / vb
    return dict(net_litres=round(vb, 1), parts_litres=dict(bulb=round(v_bulb / 1e6, 1), tail=round(v_tail / 1e6, 1),
                throat=round(v_throat / 1e6, 1), skirt=round(v_skirt / 1e6, 1), driver=-0.45),
                Qtc=round(SICA['Qts'] * math.sqrt(1 + alpha), 2), Fc_hz=round(SICA['Fs'] * math.sqrt(1 + alpha), 0),
                note='rough: revolved TL bulb profile + cone tail + skirt; the cage, ribs and wool are left out')


# ---------------------------------------------------------------- charts
INK, INK2, GRID = '#191919', '#666666', '#d9d9d9'
BLUE, ORANGE = '#257de0', '#f47230'


def chart_side(s, fl, tm, top_rel, y_front):
    x, y, z = HEAD[:, 0], HEAD[:, 1], HEAD[:, 2] - Z4
    bins = np.arange(y.min(), y.max() + 2, 2.0)
    top, bot, yc = [], [], []
    for a, b in zip(bins[:-1], bins[1:]):
        m = (y >= a) & (y < b)
        if m.any():
            yc.append((a + b) / 2); top.append(z[m].max()); bot.append(z[m].min())
    fig, ax = plt.subplots(figsize=(11, 8.2), dpi=130)
    ax.fill_between(yc, bot, top, color='#c9c9c9', lw=0, label='_')
    ax.text(-60, 60, 'TL v2 head as built\n(side outline)', color=INK2, fontsize=9, ha='center')
    # proposal outline: bubble down to the floor, teardrop tail
    f = FLOOR
    y_tip = y_front + PRINT_H - 2.0
    yy = np.linspace(-45, K['JOINT_Y'], 100)
    up = r_out(yy)
    ty = np.linspace(K['JOINT_Y'], y_tip, 60)
    t = (ty - K['JOINT_Y']) / (y_tip - K['JOINT_Y'])
    r0 = float(r_out(K['JOINT_Y']))
    ax.plot(np.r_[yy, ty], np.r_[up, r0 * (1 - t) * (1 + 0.6 * t)], color=ORANGE, lw=2, ls='--')
    my, mz = chin_meet(top_rel, f['y_front'])
    by = [my, f['y_front'], f['y_rear'], y_tip]
    bz = [mz, top_rel, top_rel, 0.0]
    ax.plot(by, bz, color=ORANGE, lw=2, ls='--')
    ax.text(y_tip - 5, 30, 'proposal: closed teardrop\n(not yet modelled)', color=ORANGE, fontsize=9, ha='right')
    # floor plate and bolts
    ax.add_patch(plt.Rectangle((f['y_front'], top_rel), f['y_rear'] - f['y_front'], f['thickness'],
                               fc='none', ec=ORANGE, lw=1.2))
    for by_ in f['bolt_y']:
        ax.plot([by_, by_], [top_rel - 2 * MDF_T + 6, top_rel + f['thickness']], color=INK, lw=2)
    ax.text((f['y_front'] + f['y_rear']) / 2 + 15, top_rel + f['thickness'] + 22,
            'flat floor %.0f x %.0f, bolts in short slots' % (f['y_rear'] - f['y_front'], 2 * f['half_width']),
            color=INK, fontsize=9, ha='center')
    # cabinet
    yb = y_front + 420
    ax.plot([y_front, yb], [top_rel, top_rel], color=INK, lw=2)
    ax.plot([y_front, y_front], [top_rel, top_rel - 520], color=INK, lw=2)
    ax.plot([y_front, yb], [top_rel - 2 * MDF_T] * 2, color=INK2, lw=0.8, ls=':')
    ax.text(yb, top_rel - 2 * MDF_T - 10, 'two top layers, %.0f mm' % (2 * MDF_T), color=INK2, fontsize=8, ha='right')
    ax.text(y_front - 4, top_rel - 255, 'cabinet front = petal front', color=INK, fontsize=9, rotation=90, ha='right',
            va='center')
    # woofer
    wz = top_rel - tm['woofer_centre_below_top_mm']
    R = SB23['frame_d'] / 2
    ax.add_patch(plt.Rectangle((y_front, wz - R), SB23['flange_t'], 2 * R, fc='#9a9a9a', ec=INK, lw=0.8))
    ax.add_patch(plt.Rectangle((y_front + SB23['flange_t'], wz - SB23['cutout_d'] / 2), 40, SB23['cutout_d'],
                               fc='none', ec=INK2, lw=0.8))
    mot0 = y_front + DEPTHS['SB23NRXS45-4']['top_plate_mm_behind_flange_front'][0]
    ax.add_patch(plt.Rectangle((mot0, wz - 60), 36, 120, fc='#9a9a9a', ec=INK, lw=0.8))
    ax.plot([y_front + SB23['flange_t'] + 40, mot0], [wz + SB23['cutout_d'] / 2, wz + 25], color=INK2, lw=0.8)
    ax.plot([y_front + SB23['flange_t'] + 40, mot0], [wz - SB23['cutout_d'] / 2, wz - 25], color=INK2, lw=0.8)
    # acoustic centres
    acm = tm['mid_acoustic_centre']['y']
    acw = tm['woofer_acoustic_centre']['y']
    for yy_, zz_, lab in ((acm, 0.0, 'coax mid: sound source'), (acw, wz, 'woofer: sound source')):
        ax.plot(yy_, zz_, 'o', ms=9, mfc=BLUE, mec='white', mew=2)
        ax.text(yy_ + 8, zz_ + 10, lab, color=INK, fontsize=9)
    ax.plot([acm, acm], [0, wz], color=BLUE, lw=0.8, ls=':')
    ax.annotate('', xy=(acw, wz - 78), xytext=(acm, wz - 78), arrowprops=dict(arrowstyle='<->', color=BLUE, lw=1.2))
    ax.text(acm + 6, wz - 82, 'woofer %.0f mm ahead' % tm['woofer_ahead_of_mid_mm'], color=INK, fontsize=9,
            ha='left', va='center')
    ax.annotate('', xy=(-235, 0), xytext=(-235, wz), arrowprops=dict(arrowstyle='<->', color=INK2, lw=1))
    ax.text(-240, wz / 2, '%.0f mm' % tm['centre_to_centre_mm'], color=INK, fontsize=9, rotation=90, ha='right',
            va='center')
    ax.annotate('', xy=(-210, 0), xytext=(-210, top_rel), arrowprops=dict(arrowstyle='<->', color=INK2, lw=1))
    ax.text(-215, top_rel / 2, '%.1f' % -top_rel, color=INK, fontsize=9, rotation=90, ha='right', va='center')
    ax.axhline(0, color=GRID, lw=0.8, zorder=0)
    ax.set_xlim(-260, y_front + PRINT_H + 30)
    ax.set_ylim(wz - 160, 230)
    ax.set_aspect('equal')
    ax.set_xlabel('mm along the driver axis (front to the left)', color=INK2)
    ax.set_ylabel('mm from the coax axis', color=INK2)
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=INK2)
    ax.set_title('Flush seat, seen from the left: head on the woofer cabinet', color=INK, loc='left', fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, '01_side_view.png'))
    plt.close(fig)


def chart_offset(tm, ch):
    offs = np.linspace(-120, 120, 241)
    fig, ax = plt.subplots(figsize=(9, 5), dpi=130)
    ax.axvspan(-ch['woofer_behind_coax_mm'] - ch['slot_play_mm'], -ch['woofer_behind_coax_mm'] + ch['slot_play_mm'],
               color='#eeeeee', lw=0)
    for order, col, lab in ((4, BLUE, 'Linkwitz-Riley 4th order'), (2, ORANGE, 'Linkwitz-Riley 2nd order')):
        dev = [worst_dev_db(o, order) for o in offs]
        ax.plot(offs, dev, color=col, lw=2)
        ax.text(offs[-1] + 3, dev[-1], lab, color=INK, fontsize=9, va='center')
    x0 = tm['woofer_ahead_of_mid_mm']
    ax.axvline(x0, color=INK2, lw=1, ls='--')
    ax.text(x0 + 3, ax.get_ylim()[1] * 0.80 if ax.get_ylim()[1] > 0 else 1, 'first study (replaced): %.0f mm ahead' % x0,
            color=INK2, fontsize=9)
    x1 = -ch['woofer_behind_coax_mm']
    ax.axvline(x1, color=INK, lw=1.5)
    ax.text(x1 + 3, ax.get_ylim()[1] * 0.92 if ax.get_ylim()[1] > 0 else 1, 'closed head: woofer %.1f mm behind' % -x1,
            color=INK, fontsize=9)
    ax.axhline(1.0, color=INK2, lw=0.8, ls=':')
    ax.text(150, 1.02, '1 dB', color=INK2, fontsize=8)
    ax.set_xlabel('woofer source ahead of the mid source, mm (negative: behind)', color=INK2)
    ax.set_ylabel('largest error of the summed response, dB', color=INK2)
    ax.set_title('How much the drivers\' depth offset costs at a 220 Hz crossover', color=INK, loc='left', fontsize=12)
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=INK2)
    ax.grid(axis='y', color=GRID, lw=0.6)
    ax.set_xlim(-120, 175)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, '02_offset_cost.png'))
    plt.close(fig)


if __name__ == '__main__':
    os.makedirs(CHARTS, exist_ok=True)
    s, contact_y = seat()
    top_rel, y_front = s['cabinet_top_rel_mm'], s['cabinet_front_y']
    fl = floor_and_tail(top_rel, y_front)
    bal = balance(contact_y, top_rel, y_front)
    tm = timing(top_rel, y_front)
    bub = bubble_volume(top_rel, y_front)
    ch = closed_head()
    out = dict(inputs=dict(tl_repo='../' + TL_DIR, Z4=round(Z4, 2), driver_front_y=round(DRIVER_FRONT_Y, 2), SB23NRXS45_4=SB23,
                           Z004102=SICA, mdf_layer_mm=MDF_T, crossover_hz=F_X, speed_of_sound=C_SOUND),
               closed_head=ch,
               replaced='2026-12-19: seat, floor_and_tail, balance, timing and mid_bubble are the first study (TL v2 head, '
                        'SICA 6.5, flush woofer in two 19 mm layers); closed_head holds the timing as built',
               seat=s, floor_and_tail=fl, balance=bal, timing=tm, mid_bubble=bub)
    with open(os.path.join(HERE, 'flush_calc.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    chart_side(s, fl, tm, top_rel, y_front)
    chart_offset(tm, ch)
    print(json.dumps(out, indent=1))
