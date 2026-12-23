"""Proposal drawings and numbers for the head revision of 2026-12-22 (owner's corrections 1, 3 and 4 of 2026-12-19):
the bolting feet outside the bubble, reachable with a spanner; a smaller bubble, the same shape scaled; a tail that
carries the bubble's curve to a point.

It loads the build's own shape functions (build_closed_head.py: the waveguide's front and back, the bulb) without
Blender, by executing the module's pure-numpy part with stand-ins for Blender's modules. Nothing in head/ is written.
Checked against the built head: its section at nut height agrees with slices of print/CH_Head.stl within about 1 mm.

Run from the repository root:  python -I -B head/analysis/revision_2026_12_22.py
Writes docs/superpowers/specs/2026-12-22-head-revision-{side,plan,details}.png and head/analysis/revision_2026_12_22.json.

Prior art checked: trimesh / shapely for the sections (trimesh not installed; the slices here are a few lines of numpy
on the build's own functions); the spanner's size from DIN 3110 open-end spanners (10 mm: head about 24 mm wide,
15-degree head, 30 degrees of swing turns a hex nut with one flip).
"""
import json, math, os, struct, sys, types
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle
from scipy.ndimage import distance_transform_edt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HEAD = os.path.join(ROOT, 'head')
SPECS = os.path.join(ROOT, 'docs', 'superpowers', 'specs')
sys.dont_write_bytecode = True
sys.path.insert(0, HEAD)
for _n in ('bpy', 'bmesh', 'mathutils', 'mathutils.geometry', 'mathutils.bvhtree', 'mathutils.kdtree', 'ornament', 'shells'):
    _m = types.ModuleType(_n); _m.Vector = object; _m.delaunay_2d_cdt = None; _m.BVHTree = object; _m.KDTree = object
    sys.modules[_n] = _m
for _sub in ('geometry', 'bvhtree', 'kdtree'):
    setattr(sys.modules['mathutils'], _sub, sys.modules['mathutils.' + _sub])
_src = open(os.path.join(HEAD, 'build_closed_head.py'), encoding='utf-8').read().splitlines()
_cut = next(i for i, l in enumerate(_src) if l.startswith('def back_path'))
G = {'__file__': os.path.join(HEAD, 'build_closed_head.py'), '__name__': 'bch_geom'}
exec('\n'.join(_src[:_cut]), G)
layout = G['layout']
import bubble as B                                         # the bubble's shape: moved out of this script (2026-12-22, plan Task 1)

Z4, WALL = G['Z4'], G['WALL']
BOX_TOP = 95.0                     # box top below the axis (design §1)
FLOOR_FACE = 93.5                  # the head's underside, 1.5 mm off the MDF
BAFFLE_Y = layout.BAFFLE_Y
BOX_W, BOX_D = layout.BOX_W, 360.0
RIB0 = (-14.1, 125.9)              # the rib's foot before the revision: the build reads bubble.rib_foot() since its Task 2


def today_out_r(y):
    """the bubble's outside before the revision: the bulb grown by a WALL disc in the meridian plane (the build's bulb_out_r until
    the revision's Task 2, which made the build read bubble.outer_r)"""
    best = 0.0
    for j in range(-24, 25):
        d = WALL * j / 24.0
        best = max(best, B.bulb_r(y + d) + math.sqrt(max(WALL * WALL - d * d, 0.0)))
    return best

# ---------------------------------------------------------------- the proposal's parameters
# 0.75: the belly (outside) stays inside the box's 260 mm width. The owner accepts dents in the bubble at the front feet
# (2026-12-22: "front protrusions towards the bubble inner side to accommodate for external bolting space"), so the bubble
# does not have to shrink to 0.68, the size at which the front feet would fit without one.
S, Y_ANCHOR = B.S, B.Y_ANCHOR      # the bubble, scaled (the shape itself is in bubble.py)
Y_SEAM = 110.0                     # head / tail joint
FEET = ((-100.0, 0.0), (100.0, 0.0), (-100.0, 90.0), (100.0, 90.0))     # studs: 30 mm from the box sides (§6 rule)
PLATE_T, PLATE_X, PLATE_R = 8.0, 118.0, 12.0   # the base plate: thickness (owner: 8 mm under the bolts), half-width, corner round
RUBBER, STEEL, NUT_H = 3.0, 1.6, 5.0
NUT_Z0 = -FLOOR_FACE + PLATE_T + RUBBER + STEEL          # nut seat, from the axis (negative: below)
BAND = (NUT_Z0 - 0.5, NUT_Z0 + NUT_H / 2, NUT_Z0 + NUT_H + 0.5)   # planes the spanner moves in
SPANNER_L, SPANNER_HEAD, SPANNER_HALF_W, SWING = 110.0, 12.0, 5.5, 20.0  # 10 mm open-end: length, head radius, handle, +- degrees
MARGIN = 5.0                       # free space round the spanner's head
# the scoop at each front foot: the bubble's lower side pushed in to X SCOOP_X over the spanner head's reach along Y, with
# 45-degree ends along Y (the head prints nose up: inside the bubble nothing may overhang more) and a 45-degree roof
SCOOP_X = 100.0 - SPANNER_HEAD - MARGIN                   # 83
SCOOP_HALF = SPANNER_HEAD + MARGIN                        # 17
SCOOP_TOP = BAND[2] + 4.0                                 # full depth up to here (from the axis); above it the roof
CABLE_AZ, CABLE_BOSS_Y, CABLE_BOSS_OUT = 55.0, 95.0, 15.0   # the cable bosses: azimuth from straight down, foot's Y, height
CABLE = ((-80.0, 125.0), (80.0, 125.0))                   # the box-top cable holes, behind the plate (owner's sketch, 2026-12-22)
PADS_TOP = ((-70.0, -96.0), (70.0, -96.0))                # front top pads, kept (design §6)
FOOT_PAD_DY = -30.0                                       # each foot's pad sits ahead of its slot, clear of slot, nut and cable

# ---------------------------------------------------------------- the teardrop (bubble.py)
SLOPE, Y_TIP0, SIN_A, R_TIP = B.SLOPE, B.Y_TIP0, B.SIN_A, B.R_TIP


def make_bubble(s, keep=True):
    """inner and outer radius along Y, the inside's end and the outside's end"""
    return B.profile(s, keep)


def rib_foot_on():
    """the rib's foot on the bubble's outside (bubble.rib_foot), from the build's rib today"""
    return B.rib_foot(RIB0)


def back_y(r, th, rib):
    G['RIB_FOOT'] = rib
    try:
        return G['back_y'](r, th)
    finally:
        G['RIB_FOOT'] = RIB0


def scooped(x, y, z, feet, grow=0.0):
    """True where a front foot's scoop takes the bubble away (grow > 0: the scoop's face moved inwards, for its inner wall)"""
    out = np.zeros(np.broadcast(x, y, z).shape, bool)
    for (xf, yf) in feet:
        face =SCOOP_X - grow + np.maximum(0.0, np.abs(y - yf) - SCOOP_HALF) + np.maximum(0.0, z - SCOOP_TOP)
        out |= (np.sign(x) == np.sign(xf)) & (np.abs(x) > face)
    return out


def section(zrel, xs, ys, rout, rib, scoops=()):
    """the head's outside envelope (air in the bubble counted in) in the plane zrel from the axis"""
    X = np.asarray(xs, float)
    r = np.hypot(X, zrel); th = np.arctan2(X, -zrel) % (2 * math.pi)
    fy, by, inside = G['front_y'](r, th), back_y(r, th, rib), r <= G['rim_r'](th)
    ro = np.array([rout(y) for y in ys])
    rows = []
    for i, y in enumerate(ys):
        bub = r <= ro[i]
        if scoops:
            bub &= ~scooped(X, np.full(len(X), y), np.full(len(X), zrel), scoops)
        rows.append((inside & (y >= fy) & (y <= by)) | bub)
    return np.array(rows)


def scoop_air_l(rin, feet, floor=87.5, d=1.0):
    """air the scoops take: points inside the bubble's inner surface, above the inner floor, behind the scoop's inner face"""
    tot = 0.0
    for (xf, yf) in feet:
        for y in np.arange(yf - SCOOP_HALF - 60, yf + SCOOP_HALF + 60, d):
            R = rin(y)
            xx, zz = np.meshgrid(np.arange(0.0, R + d, d) * np.sign(xf), np.arange(-floor, 0.0, d))
            m = (np.hypot(xx, zz) <= R) & scooped(xx, np.full(xx.shape, y), zz, [(xf, yf)], grow=WALL)
            tot += m.sum() * d * d * d
    return tot * 1e-6


def air_l(rin, y_tip, floor=87.5, dy=0.25):
    tot, y = 0.0, Y_ANCHOR
    while y < y_tip:
        R = rin(y)
        if R > floor:
            t = math.acos(floor / R); tot += (math.pi * R * R - (R * R * t - floor * math.sqrt(R * R - floor ** 2))) * dy
        else:
            tot += math.pi * R * R * dy
        y += dy
    return tot * 1e-6


def shell_area(rout, y0, y1, dy=0.5):
    tot, y = 0.0, y0
    while y < y1:
        r0, r1 = rout(y), rout(y + dy); tot += math.pi * (r0 + r1) * math.hypot(dy, r1 - r0); y += dy
    return tot


def spanner(xs, ys, xn, yn):
    X, Y = np.meshgrid(xs, ys)
    m = np.hypot(X - xn, Y - yn) <= SPANNER_HEAD
    out = 1.0 if xn > 0 else -1.0
    for p in np.radians(np.arange(-SWING, SWING + 0.1, 2.0)):
        ux, uy = out * math.cos(p), math.sin(p)
        t = (X - xn) * ux + (Y - yn) * uy; n = -(X - xn) * uy + (Y - yn) * ux
        m |= (t >= 0) & (t <= SPANNER_L) & (np.abs(n) <= SPANNER_HALF_W)
    return m


def flower_points(rib, dr=1.5, dth_deg=0.5):
    """the flower's solid as polar samples: x, z (from the axis), front y, back y; cut by the box (design §5)"""
    rr, tt = [], []
    for th in np.radians(np.arange(0.0, 360.0, dth_deg)):
        R = float(G['rim_r'](th)); r = np.arange(0.0, R + 1e-9, dr); rr.append(r); tt.append(np.full(len(r), th))
    r, th = np.concatenate(rr), np.concatenate(tt)
    fy, by = G['front_y'](r, th), back_y(r, th, rib)
    x, z = r * np.sin(th), -r * np.cos(th)
    boxed = (np.abs(x) < BOX_W / 2 + layout.SIDE_GAP) & (z < -FLOOR_FACE)
    by = np.where(boxed, np.minimum(by, BAFFLE_Y - layout.FACE_GAP), by)
    return x, z, fy, by


def stl_vertices(name, today_map):
    b = open(os.path.join(HEAD, 'print', name), 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
    v = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))['v']
    return today_map(v.reshape(-1, 3).astype(float))


def main():
    rin, rout, tip_in, tip_out = make_bubble(S)
    rib = rib_foot_on()
    rin1, rout1, _, _ = make_bubble(1.0, keep=False)
    out = dict(scale=S, rib_foot_today=RIB0, rib_foot=rib, seam_y=Y_SEAM, feet=FEET, band_from_axis=BAND)

    # ------------------------------------------------ numbers
    ys = np.arange(-170.0, 280.0, 1.0); xs = np.arange(0.0, 240.0, 1.0)
    front = [f for f in FEET if f[1] == min(ff[1] for ff in FEET)]
    occ = np.zeros((len(ys), len(xs)), bool)
    for z in BAND:
        occ |= section(z, xs, ys, rout, rib, scoops=[f for f in front if f[0] > 0])
    occ1 = np.zeros_like(occ)
    for z in BAND:
        occ1 |= section(z, xs, ys, today_out_r, RIB0)
    D = distance_transform_edt(~occ)
    gaps = []
    for (xf, yf) in FEET:
        m = spanner(xs, ys, abs(xf), yf)
        gaps.append(round(float(D[m].min()), 1))
    out['spanner_least_gap_mm'] = gaps
    air = air_l(rin, tip_in)
    scoop_l = scoop_air_l(rin, front)
    inside_not_air = 0.255 * S ** 2                      # cage, hooks, wool holders: today's 0.255 L, scaled with the walls
    driver = 0.40
    net = air - scoop_l - inside_not_air - driver
    sica = dict(vas_l=5.4, qts=0.31, fs_hz=62.0)
    a = math.sqrt(1 + sica['vas_l'] / net)
    zz = np.arange(-FLOOR_FACE, 0.0, 0.5)
    yf0 = front[0][1]
    depth = [float(np.sqrt(max(rout(yf0) ** 2 - z * z, 0.0)) - (SCOOP_X + max(0.0, z - SCOOP_TOP))) for z in zz]
    top = max((z for z, d_ in zip(zz, depth) if d_ > 0), default=None)
    out['scoop'] = dict(face_x=SCOOP_X, full_depth_half_length_y=SCOOP_HALF, full_depth_up_to_above_box_top=round(SCOOP_TOP + BOX_TOP, 1),
                        deepest_mm=round(max(depth), 1), reaches_above_box_top=round(top + BOX_TOP, 1) if top is not None else None,
                        air_taken_l=round(scoop_l, 3))
    out['bubble'] = dict(air_above_floor_l=round(air, 2), net_l=round(net, 2), qtc=round(sica['qts'] * a, 3),
                         fc_hz=round(sica['fs_hz'] * a, 1), today_net_l=14.139, today_qtc=0.364, today_fc_hz=72.9)
    ymax = max(np.arange(-90, 250, 0.5), key=rout)
    out['shape'] = dict(belly_outer_d=round(2 * rout(ymax), 1), belly_y=float(ymax), inner_tip_y=round(tip_in, 1),
                        outer_tip_y=round(tip_out, 1), seam_opening_d=round(2 * rin(Y_SEAM), 1),
                        seam_outer_d=round(2 * rout(Y_SEAM), 1), today_belly_outer_d=round(2 * max(map(rout1, range(-90, 206))), 1),
                        box_back_y=round(BAFFLE_Y + BOX_D, 1), tip_short_of_box_back=round(BAFFLE_Y + BOX_D - tip_out, 1),
                        tip_ball_d=2 * R_TIP, tip_dome_base_d=round(2 * R_TIP * math.cos(math.asin(SIN_A)), 1),
                        tip_dome_height=round(R_TIP * (1 - SIN_A), 1),
                        head_print_height=round(Y_SEAM - (-157.7), 1), tail_print_height=round(tip_out - (Y_SEAM - 22.0), 1),   # it stands on its 22 mm spigot
                        feet_seen_from_above=[bool(rout(y) < abs(x) - 5) for (x, y) in FEET])
    a_now = shell_area(rout1, -60.0, 205.0); a_new = shell_area(rout, -47.0, tip_out)
    out['shell_area_cm2'] = dict(today_head_bubble=round(a_now / 100), new_bubble_and_tail=round(a_new / 100))

    # ------------------------------------------------ the side view
    x, z, fy, by = flower_points(rib)
    x1, z1, fy1, by1 = flower_points(RIB0)
    YS = np.arange(-180.0, 360.0, 1.0); ZS = np.arange(-230.0, 230.0, 1.0)

    def raster(xv, zv, f, b, lateral):
        img = np.zeros((len(ZS), len(YS)), bool)
        iz = np.clip(np.round(((zv if not lateral else xv) - ZS[0])).astype(int), 0, len(ZS) - 1)
        i0 = np.clip(np.floor(f - YS[0]).astype(int), 0, len(YS) - 1); i1 = np.clip(np.ceil(b - YS[0]).astype(int), 0, len(YS) - 1)
        for k in np.where(b > f)[0]:
            img[iz[k], i0[k]:i1[k] + 1] = True
        return img
    side = raster(x, z, fy, by, False)
    plan = raster(x, z, fy, by, True)
    for j, y in enumerate(YS):
        if Y_ANCHOR - 30 <= y <= tip_out:
            R = rout(y)
            side[(ZS >= -min(R, FLOOR_FACE)) & (ZS <= R), j] = True
            plan[np.abs(ZS) <= R, j] = True
        if BAFFLE_Y - 1.5 <= y <= Y_SEAM:
            side[(ZS >= -FLOOR_FACE) & (ZS <= -FLOOR_FACE + PLATE_T), j] = True
            plan[np.abs(ZS) <= PLATE_X, j] = True

    hv = stl_vertices('CH_Head.stl', lambda v: np.stack([v[:, 0], 204.9 - v[:, 2], v[:, 1]], 1))
    tv = stl_vertices('CH_Tail.stl', lambda v: np.stack([v[:, 0], 205.1 + v[:, 2], 10.25 - v[:, 1]], 1))
    today = np.concatenate([hv[::7], tv[::3]])

    fig, ax = plt.subplots(figsize=(13, 8))
    ax.scatter(today[:, 1], today[:, 2], s=0.05, c='#c9c9c9', rasterized=True, label='today (built head and tail)')
    ax.contourf(YS, ZS, side.astype(float), levels=[0.5, 1.5], colors=['#5b7fa6'], alpha=0.85)
    ax.plot([], [], color='#5b7fa6', lw=8, label='proposal: bubble scaled to %.2f, tail to a %.0f mm ball' % (S, 2 * R_TIP))
    ax.add_patch(Rectangle((BAFFLE_Y, -BOX_TOP - 260), BOX_D, 260, fc='#e9e2d0', ec='#8a7d5c', lw=1.2, zorder=0))
    ax.add_patch(Circle((BAFFLE_Y - 4.3, -287.0), 2, color='k'))
    ax.plot([BAFFLE_Y - 8.6, BAFFLE_Y - 8.6], [-287 - 117, -95 - 1], color='#8a7d5c', lw=2.5)
    ax.text(BAFFLE_Y - 14, -200, 'woofer\n(frame)', ha='right', fontsize=8, color='#6b5f43')
    for (xf, yf) in FEET[1::2]:
        ax.add_patch(Rectangle((yf - 5, NUT_Z0 - RUBBER - STEEL), 10, RUBBER + STEEL + NUT_H, fc='#d4a017', ec='k', lw=0.6, zorder=5))
        ax.plot([yf, yf], [-BOX_TOP - 13, NUT_Z0 + NUT_H + 2], color='k', lw=1.2, zorder=6)
    ax.plot([Y_SEAM, Y_SEAM], [-rout(Y_SEAM) - 4, rout(Y_SEAM) + 4], 'k--', lw=1)
    ax.annotate('seam: head | tail', (Y_SEAM, rout(Y_SEAM) + 4), (Y_SEAM + 20, 140), fontsize=9, arrowprops=dict(arrowstyle='->', lw=0.7))
    ax.annotate('front feet, Y %+.0f' % FEET[1][1], (FEET[1][1], NUT_Z0 + 6), (FEET[1][1] - 140, -150), fontsize=9,
                arrowprops=dict(arrowstyle='->', lw=0.7))
    ax.annotate('rear feet, Y %+.0f' % FEET[3][1], (FEET[3][1], NUT_Z0 + 6), (FEET[3][1] + 25, -135), fontsize=9,
                arrowprops=dict(arrowstyle='->', lw=0.7))
    ax.annotate('base plate, 8 mm', (40, -FLOOR_FACE + 4), (150, -60), fontsize=9, arrowprops=dict(arrowstyle='->', lw=0.7))
    # the cable boss on the near flank (owner's sketch, 2026-12-22): TL v2's pipe, 45 deg to the axis, out, down and back
    c55, yb0 = math.cos(math.radians(CABLE_AZ)), CABLE_BOSS_Y
    foot = np.array([yb0, -rout(yb0) * c55])                       # (Y, Z) of the boss's foot on the surface, side view
    d = np.array([math.sqrt(0.5), -math.sqrt(0.5) * c55]); m = np.array([-math.sqrt(0.5), -math.sqrt(0.5) * c55])
    hw = (8.7 + 2 * 2.5) / 2
    q = [foot - 6 * d - hw * m, foot + CABLE_BOSS_OUT * d - hw * m, foot + CABLE_BOSS_OUT * d + hw * m, foot - 6 * d + hw * m]
    ax.add_patch(Polygon(q, closed=True, fc='#e67e22', ec='k', lw=0.8, zorder=7))
    mouth = foot + CABLE_BOSS_OUT * d
    ax.plot([mouth[0], CABLE[1][1]], [mouth[1], -BOX_TOP], color='#2c3e50', lw=1.4, ls='--', zorder=7)
    ax.annotate('cable boss and pipe (TL v2\'s), one each side;\nthe cable drops behind the plate to its box hole',
                (mouth[0], mouth[1]), (175, -40), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.7))
    yb_ = BAFFLE_Y + BOX_D
    ax.plot([yb_, yb_], [-BOX_TOP, 60], color='#8a7d5c', lw=1, ls='--')
    ax.text(yb_ + 3, 62, "box's back, Y %.0f" % yb_, fontsize=8, color='#6b5f43')
    ax.annotate('tip, Y %.0f' % tip_out, (tip_out, 0), (tip_out + 18, 28), fontsize=9,
                arrowprops=dict(arrowstyle='->', lw=0.7))
    # the tip, enlarged: the outside's ball, the inside's 45-degree point, the box's back
    ins = ax.inset_axes([0.72, 0.03, 0.27, 0.36])
    yy = np.linspace(tip_out - 70, tip_out + 1, 400)
    ro_ = np.array([rout(v) for v in yy]); ri_ = np.array([rin(v) for v in yy])
    ins.fill_between(yy, ri_, ro_, color='#5b7fa6', alpha=0.85); ins.fill_between(yy, -ro_, -ri_, color='#5b7fa6', alpha=0.85)
    yc_ = tip_out - R_TIP
    ins.add_patch(Circle((yc_, 0), R_TIP, fill=False, ls=':', lw=0.9, ec='k'))
    ins.plot([yb_, yb_], [-40, 40], color='#8a7d5c', lw=1.2, ls='--')
    ins.text(yb_ - 1.5, 34, "box's\nback", fontsize=7, ha='right', color='#6b5f43')
    ins.text(yc_ - 3, -38, 'a %.0f mm ball (dotted):\nthe outside ends on it' % (2 * R_TIP), fontsize=7, ha='center')
    ins.text(tip_out - 62, 1.5, "inside: ends in a 45 deg point", fontsize=7, color='#2c3e50')
    ins.axhline(0, color='k', lw=0.3, ls=':')
    ins.set_xlim(tip_out - 72, yb_ + 6); ins.set_ylim(-42, 42); ins.set_aspect('equal')
    ins.tick_params(labelsize=6); ins.set_title('the tip, enlarged', fontsize=8)
    ax.axhline(0, color='k', lw=0.4, ls=':')
    ax.set_aspect('equal'); ax.set_xlim(-185, 355); ax.set_ylim(-330, 215)
    ax.set_xlabel('Y, mm along the axis (front to the left)'); ax.set_ylabel('Z, mm from the coax axis')
    ax.set_title('Side view: today (grey) and the proposal (blue). Flower unchanged; box as in the sound design (W 260, D 360)')
    ax.legend(loc='upper right', fontsize=9); ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(os.path.join(SPECS, '2026-12-22-head-revision-side.png'), dpi=110); plt.close(fig)

    # ------------------------------------------------ the plan at nut height
    fig, ax = plt.subplots(figsize=(11, 12))
    ax.add_patch(Rectangle((-BOX_W / 2, BAFFLE_Y), BOX_W, BOX_D, fc='#e9e2d0', ec='#8a7d5c', lw=1.2, zorder=0))
    ax.add_patch(FancyBboxPatch((-PLATE_X + PLATE_R, BAFFLE_Y - 1.5 + PLATE_R), 2 * (PLATE_X - PLATE_R),
                                Y_SEAM - BAFFLE_Y + 1.5 - 2 * PLATE_R, boxstyle='round,pad=%g' % PLATE_R,
                                fc='#cfd8e3', ec='#5b7fa6', lw=1.0, zorder=1))
    # what is seen from above (whole head, projected), then the section in the spanner's band
    PX = np.arange(-240.0, 240.0, 1.0)
    pl = np.zeros((len(YS), len(PX)), bool)
    zi = np.clip(np.round(ZS - PX[0]).astype(int), 0, len(PX) - 1)
    for j in range(len(YS)):
        pl[j, zi[plan[:, j]]] = True
    ax.contour(PX, YS, pl.astype(float), levels=[0.5], colors=['#5b7fa6'], linewidths=0.9, linestyles='--', zorder=2)
    full = np.concatenate([occ[:, :0:-1], occ], 1); fullx = np.concatenate([-xs[:0:-1], xs])
    full1 = np.concatenate([occ1[:, :0:-1], occ1], 1)
    ax.contourf(fullx, ys, full.astype(float), levels=[0.5, 1.5], colors=['#5b7fa6'], alpha=0.75, zorder=3)
    ax.contour(fullx, ys, full1.astype(float), levels=[0.5], colors=['#9a9a9a'], linewidths=0.9, zorder=3)
    for (xf, yf), g in zip(FEET, gaps):
        m = spanner(np.arange(-240.0, 241.0, 1.0), ys, xf, yf)
        ax.contour(np.arange(-240.0, 241.0, 1.0), ys, m.astype(float), levels=[0.5], colors=['#c0392b'], linewidths=0.8, zorder=4)
        ax.add_patch(FancyBboxPatch((xf - 4 + 4, yf - 8 + 4), 0.01, 16 - 8, boxstyle='round,pad=4', fc='white', ec='k', lw=0.7, zorder=5))
        ax.add_patch(Circle((xf, yf), 10, fc='#d4a017', ec='k', lw=0.6, alpha=0.6, zorder=5))
        hexp = [(xf + 5.77 * math.cos(math.radians(30 + 60 * k)), yf + 5.77 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
        ax.add_patch(Polygon(hexp, fc='#7f8c8d', ec='k', lw=0.6, zorder=6))
        ax.add_patch(Ellipse((xf, yf + FOOT_PAD_DY), 25, 32, fc='none', ec='k', lw=0.7, ls=':', zorder=6))
        ax.text(xf + math.copysign(30, xf), yf - 26, 'gap %.1f' % g, fontsize=7, ha='center', color='#c0392b', zorder=7)
    for (px, py) in PADS_TOP:
        ax.add_patch(Ellipse((px, py), 32, 25, fc='none', ec='k', lw=0.7, ls=':', zorder=6))
    for (cx, cy) in CABLE:
        ax.add_patch(Circle((cx, cy), 6, fc='white', ec='#2c3e50', lw=0.8, zorder=6))
    for (xf, yf) in front:
        ax.annotate('scoop in the\nbubble\'s side', (math.copysign(SCOOP_X + 3, xf), yf + 4), (math.copysign(55, xf), yf + 45),
                    fontsize=8, ha='center', arrowprops=dict(arrowstyle='->', lw=0.7), zorder=8)
    ax.plot([], [], color='#5b7fa6', lw=6, alpha=0.75, label='proposal: the head where the spanner moves (%.0f to %.0f mm above the box top)'
            % (BAND[0] + BOX_TOP, BAND[2] + BOX_TOP))
    ax.plot([], [], color='#9a9a9a', lw=1, label='today: the head at the same height')
    ax.plot([], [], color='#5b7fa6', lw=1, ls='--', label='proposal: outline seen from above')
    ax.plot([], [], color='#c0392b', lw=1, label='10 mm open-end spanner, +-%.0f deg of swing' % SWING)
    ax.plot([], [], color='k', lw=0.8, ls=':', label='gel pads (2 front, one under each foot)')
    ax.plot([], [], color='#2c3e50', lw=0.8, label='cable drop: hole through the plate, over the box-top hole')
    ax.set_aspect('equal'); ax.set_xlim(-245, 245); ax.set_ylim(285, -175)
    ax.set_xlabel('X, mm across'); ax.set_ylabel('Y, mm along the axis (front at the top)')
    ax.set_title('Plan, looking down on the box top: the base plate, the four feet and the spanner\'s room')
    ax.legend(loc='lower center', fontsize=8.5, ncol=1, framealpha=0.95); ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(os.path.join(SPECS, '2026-12-22-head-revision-plan.png'), dpi=110); plt.close(fig)

    # ------------------------------------------------ details: a foot, and the seam
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 6.2))
    z0 = -BOX_TOP
    a1.add_patch(Rectangle((40, z0 - 18), 100, 18, fc='#e9e2d0', ec='#8a7d5c'))
    a1.add_patch(Rectangle((BOX_W / 2 - 0.01, z0 - 40), 0.01, 40, ec='#8a7d5c'))
    a1.add_patch(Rectangle((40, -FLOOR_FACE), SCOOP_X - WALL - 40, WALL, fc='#cfd8e3', ec='#5b7fa6'))      # the bubble's floor
    a1.add_patch(Rectangle((SCOOP_X - WALL, -FLOOR_FACE), PLATE_X - SCOOP_X + WALL, PLATE_T, fc='#cfd8e3', ec='#5b7fa6'))   # the plate
    a1.add_patch(Rectangle((96, -FLOOR_FACE - 0.01), 8, PLATE_T + 0.02, fc='white', ec='k', lw=0.6))
    a1.add_patch(Rectangle((95.5, z0 - 13), 9, 13, fc='#bdc3c7', ec='k', lw=0.5))
    a1.add_patch(Rectangle((97, z0 - 13), 6, 13 + 1.5 + PLATE_T + RUBBER + STEEL + NUT_H + 2, fc='#95a5a6', ec='k', lw=0.5))
    a1.add_patch(Rectangle((90, -FLOOR_FACE + PLATE_T), 20, RUBBER, fc='#2c3e50', ec='k', lw=0.5))
    a1.add_patch(Rectangle((94, -FLOOR_FACE + PLATE_T + RUBBER), 12, STEEL, fc='#ecf0f1', ec='k', lw=0.5))
    a1.add_patch(Rectangle((94.2, NUT_Z0), 11.6, NUT_H, fc='#7f8c8d', ec='k', lw=0.5))
    a1.add_patch(Rectangle((100 - SPANNER_HEAD, NUT_Z0 - 0.3), 2 * SPANNER_HEAD, NUT_H + 0.6, fc='none', ec='#c0392b', lw=1.0, ls='--'))
    a1.add_patch(Rectangle((100 + SPANNER_HEAD, NUT_Z0 + 0.5), 48, NUT_H - 1.0, fc='none', ec='#c0392b', lw=1.0, ls='--'))
    zz = np.linspace(-FLOOR_FACE, -20, 300)
    yb = front[0][1]
    hw = np.sqrt(np.maximum(rout(yb) ** 2 - zz ** 2, 0))
    face = SCOOP_X + np.maximum(0.0, zz - SCOOP_TOP)
    a1.plot(hw, zz, color='#5b7fa6', lw=1.0, ls=':')
    a1.plot(np.minimum(hw, face), zz, color='#5b7fa6', lw=1.8)
    a1.plot(np.minimum(hw, face) - WALL, zz, color='#5b7fa6', lw=0.8)
    a1.text(hw[-1] - 3, -24, 'the bubble\'s side at the front foot:\ndotted as scaled, solid with the scoop', color='#5b7fa6',
            fontsize=8, ha='right')
    a1.text(42, z0 - 12, 'box top, 18 mm MDF', fontsize=8); a1.text(108, -FLOOR_FACE + 2.5, 'base plate, 8 mm', fontsize=8)
    a1.text(106, NUT_Z0 + 6.5, 'spanner (red, dashed)', fontsize=8, color='#c0392b')
    a1.text(100, z0 - 22, 'insert + stud', fontsize=8, ha='center')
    a1.text(52, -FLOOR_FACE + 10, 'bubble\'s air', fontsize=8, color='#5b7fa6')
    a1.set_aspect('equal'); a1.set_xlim(40, 160); a1.set_ylim(z0 - 30, -15); a1.grid(alpha=0.25)
    a1.set_title('A front foot, cut across (X, Z from the axis): the scoop gives the spanner\'s head room', fontsize=10)
    # the seam: head wall, tail spigot, O-ring, radial screw
    r_o = rout(Y_SEAM); r_i = rin(Y_SEAM)
    yy = np.linspace(Y_SEAM - 40, Y_SEAM + 40, 200)
    a2.fill_between(yy[yy <= Y_SEAM], [rin(v) for v in yy[yy <= Y_SEAM]], [rout(v) for v in yy[yy <= Y_SEAM]], color='#5b7fa6', alpha=0.8)
    a2.fill_between(yy[yy >= Y_SEAM], [rin(v) for v in yy[yy >= Y_SEAM]], [rout(v) for v in yy[yy >= Y_SEAM]], color='#7fb08a', alpha=0.8)
    # the head widens going forward from the seam, so it carries a short round socket for the tail's spigot, filled out to its
    # wall (its front face looks up in the nose-up print); the tail's spigot holds the O-ring; screws go in square to the axis
    L_SP, T_SP, CL = 22.0, 4.0, 0.2
    ysock = np.linspace(Y_SEAM - L_SP, Y_SEAM, 60)
    a2.fill_between(ysock, np.full(len(ysock), r_i), [max(r_i, rin(v)) for v in ysock],
                    color='#5b7fa6', alpha=0.8)
    a2.add_patch(Rectangle((Y_SEAM - L_SP, r_i - CL - T_SP), L_SP + 0.5, T_SP, fc='#7fb08a', ec='k', lw=0.5))
    a2.add_patch(Rectangle((Y_SEAM - 15 - 1.6, r_i - CL - 2.4), 3.2, 2.4, fc='white', ec='k', lw=0.4))
    a2.add_patch(Circle((Y_SEAM - 15, r_i - CL - 1.25), 1.25, fc='k'))
    ys_ = Y_SEAM - 7
    a2.add_patch(Rectangle((ys_ - 1.6, r_i - CL - T_SP - 4), 3.2, rout(ys_) - (r_i - CL - T_SP - 4), fc='#bdc3c7', ec='k', lw=0.5))
    a2.add_patch(Rectangle((ys_ - 4, r_i - CL - T_SP - 5), 8, 5, fc='#7fb08a', ec='k', lw=0.5))
    a2.text(Y_SEAM - 15, r_i - 20, "O-ring in a groove\non the tail's spigot\n(seals against the socket)", ha='center', fontsize=8)
    a2.text(ys_ + 2, rout(ys_) + 4, 'flush countersunk M4 screw into an\ninsert in a boss on the spigot (4 round the seam)', ha='center', fontsize=8)
    a2.text(Y_SEAM - 38, r_i + 4, 'socket', fontsize=8, color='white')
    a2.text(Y_SEAM - 38, r_i - 8, "tail's spigot", fontsize=8, color='#2c3e50')
    a2.text(Y_SEAM - 32, r_o - 2, 'head', fontsize=9, color='#2c3e50'); a2.text(Y_SEAM + 18, r_o - 14, 'tail', fontsize=9, color='#2c3e50')
    a2.set_aspect('equal'); a2.set_xlim(Y_SEAM - 45, Y_SEAM + 45); a2.set_ylim(r_i - 25, r_o + 18); a2.grid(alpha=0.25)
    a2.set_xlabel('Y, mm'); a2.set_ylabel('radius, mm')
    a2.set_title('The seam, top of the bubble cut along its axis: the outside runs on unbroken', fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(SPECS, '2026-12-22-head-revision-details.png'), dpi=110); plt.close(fig)

    json.dump(out, open(os.path.join(HEAD, 'analysis', 'revision_2026_12_22.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()


def tip_options():
    """the owner's tip ('something like an almost half of a ping pong ball'): a 40 mm ball on the taper's end, joined at
    polar angle phi on the ball (from the axis). phi = 90 - 28.5 deg: the ball meets the taper without an edge (a shallow
    dome); phi = 90 deg: a full half ball, with a ring where the taper's 28.5 deg meets the ball's equator. Draws each
    option's look (shaded, light from upper left) and its cut, and returns the numbers"""
    t = -SLOPE
    apex_out = Y_ANCHOR + S * (Y_TIP0 - Y_ANCHOR) + WALL / SIN_A
    apex_in = apex_out - WALL / SIN_A
    a_deg = math.degrees(math.atan(t))
    box_back = BAFFLE_Y + BOX_D
    opts = [('A: no edge (as drawn)', 90.0 - a_deg), ('B: almost half a ball', 75.0), ('C: a full half ball', 90.0)]
    fig, axs = plt.subplots(2, 3, figsize=(14, 8.4))
    res = []
    for k, (name, phi) in enumerate(opts):
        p = math.radians(phi)
        rj = R_TIP * math.sin(p); yj = apex_out - rj / t; yc = yj - R_TIP * math.cos(p); tip = yc + R_TIP
        end_in = tip - WALL

        def ro(y):
            return (apex_out - y) * t if y <= yj else math.sqrt(max(R_TIP ** 2 - (y - yc) ** 2, 0.0))

        def ri(y):
            return max(0.0, min((apex_in - y) * t, end_in - y))
        yy = np.linspace(135.0, tip, 1400)
        o = np.array([ro(v) for v in yy]); i_ = np.array([ri(v) for v in yy])
        pts_o = np.stack([yy, o], 1)
        wall = min(float(np.min(np.hypot(pts_o[:, 0] - y, pts_o[:, 1] - r))) for y, r in zip(yy[::4], i_[::4]) if y <= end_in)
        cap_h = R_TIP * (1 - math.cos(p))
        res.append(dict(option=name, ring_angle_deg=round(phi - (90.0 - a_deg), 1), dome_height=round(cap_h, 1),
                        dome_base_d=round(2 * rj, 1), tip_y=round(tip, 1), inside_box_back_mm=round(box_back - tip, 1),
                        least_wall=round(wall, 1)))
        # the look: orthographic, from the side, light from the upper left
        Y, Z = np.meshgrid(np.linspace(140.0, 250.0, 560), np.linspace(-45, 45, 460))
        R = np.interp(Y, yy, o, right=0.0); dR = np.interp(Y, yy, np.gradient(o, yy), right=0.0)
        inside = np.abs(Z) < R
        X = np.sqrt(np.clip(R ** 2 - Z ** 2, 0, None))
        n = np.stack([-dR * R, X, Z], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        L = np.array([-0.45, 0.55, 0.70]); L /= np.linalg.norm(L)
        shade = np.ma.masked_where(~inside, 0.25 + 0.75 * np.clip(n @ L, 0, 1))
        ax = axs[0, k]
        cm = plt.get_cmap('Blues_r').copy(); cm.set_bad('white')
        ax.imshow(shade, extent=(Y.min(), Y.max(), -45, 45), origin='lower', cmap=cm, vmin=0, vmax=1.25)
        ax.set_xlim(140, 250)
        ax.axvline(box_back, color='#8a7d5c', ls='--', lw=1)
        ax.set_title(name, fontsize=11); ax.set_aspect('equal'); ax.set_yticks([]); ax.tick_params(labelsize=7)
        ax = axs[1, k]
        ax.fill_between(yy, i_, o, color='#5b7fa6'); ax.fill_between(yy, -o, -i_, color='#5b7fa6')
        ax.add_patch(Circle((yc, 0), R_TIP, fill=False, ls=':', lw=0.9, ec='k'))
        ax.axvline(box_back, color='#8a7d5c', ls='--', lw=1); ax.axhline(0, color='k', lw=0.3, ls=':')
        if phi > 90.0 - a_deg + 0.1:
            ax.plot([yj, yj], [rj - 4, rj + 4], color='#c0392b', lw=1.5); ax.plot([yj, yj], [-rj - 4, -rj + 4], color='#c0392b', lw=1.5)
        ax.text(142, -43, 'dome %.1f mm tall, %.0f mm across\nring at the join: %s\ntip Y %.0f, %.0f mm inside the box\'s back'
                % (cap_h, 2 * rj, 'none' if phi <= 90.0 - a_deg + 0.1 else '%.0f deg (red)' % (phi - (90.0 - a_deg)), tip, box_back - tip),
                fontsize=8, va='bottom')
        ax.set_xlim(140, 250); ax.set_ylim(-45, 45); ax.set_aspect('equal'); ax.tick_params(labelsize=7)
        ax.set_xlabel('Y, mm (cut along the axis; the dotted circle is a 40 mm ball)', fontsize=8)
    fig.suptitle("The tail's tip: three ways to end the 28.5 deg taper on a 40 mm ball (box's back dashed). "
                 "Top: the look from the side. Bottom: the cut", fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(SPECS, '2026-12-22-head-revision-tip-options.png'), dpi=110); plt.close(fig)
    return res
