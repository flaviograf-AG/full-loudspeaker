"""layout.py - the box and every new position and size of the closed head, in pure Python (no bpy).

The build (build_closed_head.py) and the tests read these. Section numbers (§) refer to the design,
docs/superpowers/specs/2026-12-18-closed-head-design.md. Coordinates are TL v2's, in millimetres: X across, Y along
the driver axis (front at -Y), Z up.

Prior art checked: TL v2's parameter block (its values are copied where they apply); no library computes these
positions, they are plain arithmetic.
"""
import json
import math
import os
from typing import NamedTuple

import bubble
import es_profile as es

HERE = os.path.dirname(os.path.abspath(__file__))

Z4 = 477.6013113193157                       # driver axis: TL v2's, pinned (plan, global constraints)

# ---- the flower's edge (TL v2's, build_closed_head.py reads them from here)
RIM_LO, RIM_HI = 160.0, 240.0                # outline: radius in the gaps (up, down, left, right) and at the tips of the petals
RIM_BEND_W, RIM_BEND_R = 45.0, 50.0          # width of the bent edge, square to the outline, and its radius
RIM_T, RIM_SLOPE = 5.0, 2.0                  # thickness of the edge along Y; from there the back falls away this steeply

# ---- clearances to the box (§5)
FACE_GAP, SIDE_GAP, RELIEF = 1.5, 3.0, 3.0


def baffle_y() -> float:
    """the baffle face (§1): as far forward as the flower's lower edge allows. In the lower gap (outline at RIM_LO) the bent
    edge reaches back to the curve at RIM_LO plus the bend, and its back is RIM_T behind that; the head's front face may come
    to that back, and the baffle stands FACE_GAP behind it. Follows the coax's numbers (es_profile; revision 2026-12-19)."""
    bend = RIM_BEND_R - math.sqrt(RIM_BEND_R ** 2 - RIM_BEND_W ** 2)
    return float(es.surface_y(RIM_LO)) + bend + RIM_T + FACE_GAP


# ---- the box (§1, owner 2026-12-18)
BOX_W = float(os.environ.get('CH_BOX_W', 260.0))   # outer width; the next round fixes it (§1)
BOX_D = float(os.environ.get('CH_BOX_D', 360.0))   # outer depth, front face to back (design 2026-12-22, §1)
BOX_W_MIN = 250.0                            # the woofer frame (Ø234) needs at least about this (§1)
BOX_TOP_Z = Z4 - 95.0                        # MDF top face (§1)
BAFFLE_Y = baffle_y()                        # baffle face (§1): -115.26 with the SICA 5.5 at 23 deg (the 6.5: -116.0)
MDF_T = 19.0                                 # every wall but the baffle, which is 22 (owner, 2026-12-18); 18 until the owner's 19 (2026-12-23)
BAFFLE_T = 22.0
FLOOR_Z = BOX_TOP_Z + FACE_GAP               # the floor face, Z4 - 93.5 (§5)
FRONT_Y = BAFFLE_Y - FACE_GAP                # the front contact face (§5)
FLOOR_IN_DROP = 87.5                         # the inner floor below the axis: level with the joint's bore (§7)
FLOOR_IN_Z = Z4 - FLOOR_IN_DROP

# ---- gel pads: TL v2's (§6)
PAD_L, PAD_W, PAD_T, PAD_POCKET, PAD_CLEAR, PAD_SQUEEZE = 32.0, 25.0, 2.0, 1.0, 0.25, 0.5
LAND_MARGIN, LAND_PROUD = 3.0, 1.0           # land = pocket outline + 3 mm, standing 1 mm proud of its face (§5)


class Pad(NamedTuple):
    name: str
    face: str                                # 'top' (on the floor) or 'front' (on the front contact face)
    x: float
    u: float                                 # 'top': y of the centre; 'front': z of the centre
    along: str = 'x'                         # the pad's long side (PAD_L) along x, or along y (the feet's, on the base plate)


# ---- studs and slots (§6), outside the bubble since the revision of 2026-12-22
SLOT_W, SLOT_L = 8.0, 16.0                   # along Y: +-4 mm of play round an M6 stud
STUD_SIDE_MIN, STUD_BAFFLE_MIN = 30.0, 40.0
FOOT_PAD_DY = -30.0                          # each foot's pad sits ahead of its stud, clear of the slot, the nut and the cable


def studs(w: float = BOX_W) -> tuple:
    """the four bolting studs, STUD_SIDE_MIN from the box's sides (§6), the pairs at Y 0 and 90: (x, y) front-left, front-right,
    rear-left, rear-right"""
    x = w / 2 - STUD_SIDE_MIN
    return ((-x, 0.0), (x, 0.0), (-x, 90.0), (x, 90.0))


STUDS = studs()


def _pads() -> tuple:
    x = STUDS[1][0]
    # turned with their long side along Y (ruling T4-q2): across, their lands would reach past the base plate's sides
    feet = tuple(Pad('foot_%s_%s' % (row, side), 'top', sx * x, y + FOOT_PAD_DY, 'y')
                 for row, y in (('front', STUDS[1][1]), ('rear', STUDS[3][1])) for side, sx in (('left', -1.0), ('right', 1.0)))
    return (Pad('top_front_left', 'top', -70.0, BAFFLE_Y + 20.0), Pad('top_front_right', 'top', 70.0, BAFFLE_Y + 20.0),  # §6: 20 mm behind the baffle
            Pad('front_left', 'front', -70.0, Z4 - 135.0), Pad('front_right', 'front', 70.0, Z4 - 135.0)) + feet


PADS = _pads()                               # 2 + 2 round the baffle (top, front), one ahead of each foot

# ---- the base plate, the nut stack and the spanner's room (revision 2026-12-22)
Y_SEAM = 110.0                               # the seam between head and tail
PLATE_T, PLATE_SIDE, PLATE_R = 8.0, 12.0, 12.0   # thickness (8 mm under the bolts, owner); edge inside the box side; corner round
NUT_STACK = dict(rubber=3.0, steel=1.6, nut=5.0)
SPANNER = dict(length=110.0, head_r=12.0, half_w=5.5, swing_deg=20.0, margin=5.0)   # 10 mm open-end spanner (DIN 3110), +-20 deg of swing
SCOOP_HALF = SPANNER['head_r'] + SPANNER['margin']   # the front foot's scoop: full depth this far either side of the stud, along Y
SCOOP_ROOF = 4.0                             # full depth up to this far above the spanner band, then the 45-degree roof


def plate(w: float = BOX_W) -> dict:
    """the base plate under the head, on the box top: X half-width, Y from the front contact face to the seam, thickness, corner round"""
    return dict(x=w / 2 - PLATE_SIDE, y0=FRONT_Y, y1=Y_SEAM, t=PLATE_T, r=PLATE_R)


def nut_seat_z() -> float:
    """Z of the nut's seat: the plate's top plus the rubber and the steel washer"""
    return FLOOR_Z + PLATE_T + NUT_STACK['rubber'] + NUT_STACK['steel']


def spanner_band() -> tuple:
    """the three Z planes the spanner moves in: just under the nut, its middle, just over it"""
    z = nut_seat_z()
    return (z - 0.5, z + NUT_STACK['nut'] / 2, z + NUT_STACK['nut'] + 0.5)


def scoop_face_x(w: float = BOX_W) -> float:
    """X of the front foot's scoop face: the stud less the spanner head's reach (its radius plus the margin)"""
    return studs(w)[1][0] - SCOOP_HALF


def scoop_top_z() -> float:
    """Z up to which the scoop has its full depth"""
    return spanner_band()[2] + SCOOP_ROOF


def scoop_facets(xf: float, yf: float, off: float = 0.0) -> list:
    """a front foot's scoop on the +x side, as planes x = c + ay * y + b * z (ay, b, c): its face at xf, its two ends (45 degrees
    along Y, SCOOP_HALF either side of the stud at yf) and its roof (45 degrees, above scoop_top_z()), each moved off along its own
    normal back towards the axis (off = the build's WALL: the inner wall, square to each face). |x| beyond all of them is scooped"""
    zt = scoop_top_z()
    return [(ay, b, xf - ay * yf - abs(ay) * SCOOP_HALF - b * zt - off * math.sqrt(1.0 + ay * ay + b * b))
            for ay in (0.0, 1.0, -1.0) for b in (0.0, 1.0)]


def scoop_x(xf: float, yf: float, y: float, z: float, off: float = 0.0) -> float:
    """|x| of the scoop's face (off 0) or of its inner wall (off WALL) at (y, z): xf + max(0, |y - yf| - SCOOP_HALF) +
    max(0, z - scoop_top_z()), each piece moved off along its own normal. Used by the build and by the audits"""
    return max(c + ay * y + b * z for (ay, b, c) in scoop_facets(xf, yf, off))


# ---- the seam between head and tail: the tail's spigot in the head's socket, an O-ring, six radial screws (four until 2026-12-23)
# The socket is 28 long, from Y 82 to the seam (22 until Task 3; 26 by ruling T3-c1; 28 by T3-c9, 2026-12-22, for the 4 mm ring): a
# screw square to the 28.5-degree surface runs forward on its way in, so the groove has to sit well ahead of the screws for its
# insert holes to keep 3 mm of plastic from the groove's rear corner.
SOCKET_L, SPIGOT_T, SEAM_CLEAR = 28.0, 6.0, 0.2
# Pre-flight ruling B: a screw square to the 28.5-degree taper runs about 6 mm forward on its way in, so at 103 its hole crossed
# the groove at 95. The groove (5.4 wide) sits 2 mm behind the spigot's front end (Y 82, the groove Y 84.0-89.4); the screws at 104.
ORING_Y, SEAM_SCREW_Y = 86.7, 104.0
# degrees from straight down. Not +-100 (the plan's): the bosses inside the spigot, slid on along Y, came 0.8 mm from the ribs'
# legs at 108 and 252 degrees (2.2 at 117.5, 1.7 at 117). +-117.5 is the nearest to 100 that keeps 2 mm (ruling T3-c2), 62.5
# degrees from the cable pipes (+-55) and 32.5 from the screws at +-150.
# +-72 (owner, 2026-12-23: "two more screws low on the flanks"): with the four upper screws alone nothing held the bottom of the
# seam, and the spigot's 0.2 mm play over its 28 mm lets the tail tilt up to about 0.8 degrees (the screws, square to the taper,
# locate the tail and stop it rocking; they do not draw it home: it is pushed home first). 72 lies midway between the
# cage's ribs (36, 108) and 17 degrees beyond the cable pipes (55), whose bosses end 8.5 mm ahead of SEAM_SCREW_Y
# (docs/superpowers/specs/2026-12-23-rear-cap-lower-screws-design.md).
SEAM_SCREW_AZ = (-150.0, -117.5, -72.0, 72.0, 117.5, 150.0)
# The largest stretch of seam between neighbouring screws, at most (Claude's call, 2026-12-23): over 180 degrees a whole half of
# the seam would have no screw (the four upper screws left 235 across the bottom); 150 leaves margin. The layout gives 144.
SEAM_GAP_MAX = 150.0


def seam_largest_gap(az=None) -> float:
    """the largest angle round the seam between neighbouring screws (degrees), SEAM_SCREW_AZ by default"""
    a = sorted(x % 360.0 for x in (SEAM_SCREW_AZ if az is None else az))
    return max([b - c for c, b in zip(a, a[1:])] + [a[0] + 360.0 - a[-1]])
# The O-ring and its groove on the spigot, a static radial (piston) gland. Ring: OD 140 / ID 132 / cs 4.0, the owner's chosen
# supplier ring (2026-12-22, ruling T3-c9); 132 x 4 is not in Trelleborg's preferred table (Table 45). Sources:
# - ERIKS O-Ring Technical Manual, Table 3.C-2, printed p.111 (static radial, cs 4.0: depth 3.20, width 5.40 -0/+0.13, R 0.5):
#   https://o-ring.info/en/technical%20manual/ERIKS%20-%20Technical%20Manual%20-%20O-Ring%20Gland%20Design%20Information.pdf
# - Trelleborg O-Ring catalog (2024): Table 23 pp.59-60 (cs 4.00 static: depth 3.10, width 5.20 +0.25, r 0.6); B.2.3 p.51 (stretch
#   2-8 % static); B.2.4 p.52 and Fig. 18 p.53 (radial static squeeze 10-35 %, the chart about 13-30 %); B.2.5 p.54 (fill 85 % at
#   most); Table 15 p.55 (lead-in 15-20 degrees, Z 4.5 mm or more at 15 for cs up to 5.33); Table 26 (cs tolerance +-0.10):
#   https://www.trelleborg.com/-/media/tss-media-repository/tss_website/pdf-and-other-literature/catalogs/o_ring_gb_en.pdf
# - Parker ORD 5700: download refused (403); not used.
# Depth 3.10 against the drawn bore (Trelleborg), width 5.40 (ERIKS; inside Trelleborg's 5.20 +0.25): oring_gland gives 27.5 / 22.5 /
# 17.5 % squeeze and fill 0.80 / 0.75 / 0.71 with the bore 0.2 small / as drawn / 0.2 large in radius. The ring stretches 2.2 % onto
# the groove. Worst cases, with the bore +-0.2 in radius, cs +-0.10 and the stretch thinning the ring about 1.85 %: squeeze 13.8-27.9 %,
# fill 81.2 % at most (with the ring's volume kept instead it thins 1.1 %: 14.5-28.5 %, fill 82.5 %). The published extrusion gaps
# (0.05-0.15 mm) apply under pressure; this seal sees only acoustic pressure, so the 0.2 radial clearance is no extrusion concern.
ORING = dict(id=132.0, cs=4.0, groove_d=2 * bubble.inner_r(Y_SEAM) - 2 * 3.10, groove_w=5.40,
             part='O-ring 132 x 4 mm (OD 140), the owner\'s chosen supplier ring')
# the socket's mouth: a lead-in chamfer, 15 degrees from the axis and 1.3 mm deep radially (4.85 long: Trelleborg Table 15 wants 4.5
# or more at 15 degrees for cs up to 5.33), so the ring, 142.9 across on its groove, is not pinched on its way into the 141.1 bore
SOCKET_LEAD = dict(angle_deg=15.0, depth=1.3)

# ---- the cable bosses on the bubble's flanks, each carrying TL v2's pipe at 45 degrees to the axis
CABLE_AZ, CABLE_TILT_DEG, CABLE_BOSS_OUT, CABLE_BOSS_Y_START, CABLE_PIPE_WALL = 55.0, 45.0, 15.0, 95.0, 2.5

# ---- the cords' way into the box (owner, 2026-12-23: "one entry point at each side. One marked "W" for woofer embossed and the
# other "T" for tweeter"; two printed guides, one on the box top and one inside, "connect with each other through a 12mm hole",
# "a generous lip" glued or siliconed to the MDF, each standing 10 mm off its face). One hole for both cords, in the middle under
# the tail, so it does not follow the box's width (until 2026-12-23: a hole per cord, 20 mm inside each rear stud at Y 135). The
# hole stays bare: a sleeve through 12 mm would leave a 9.2 mm bore, too small for two channels (11.8 across); so each guide seals
# its own face, its lip glued and its channels filled with butyl putty round the cords. Y 165: behind the plate (its rear edge at
# Y_SEAM) by more than the lip's radius, with 47 mm under the tail (Claude's call). W on the left seen from the front, as its pipe.
CABLE_HOLE, CABLE_HOLE_D = (0.0, 165.0), 12.0
CABLE_GUIDE = dict(lip_d=56.0, lip_t=3.0, body_d=36.0, proud=10.0, divider=1.2, merge=3.0, pocket_grow=2.0, pocket_depth=3.0)
# lip_d: 22 mm of glue round the hole (Claude's call for "generous"); body_d: room for the putty pocket and a letter beside it;
# proud: the guide's end face this far off its MDF face, lip included; divider: between the two channels, which end in one opening
# merge mm deep at the MDF face (it fits the hole); pocket: the channels' outline grown by pocket_grow, pocket_depth deep, for putty
CABLE_LETTER_AZ = dict(W=-67.0, T=67.0)     # each letter on the bubble, by its pipe (CABLE_AZ), clear of the low seam screws
CABLE_LETTER_Y, CABLE_LETTER_H, CABLE_LETTER_STROKE, CABLE_LETTER_DEPTH = 84.0, 10.0, 1.6, 0.8
GUIDE_LETTER_H, GUIDE_LETTER_STROKE, GUIDE_LETTER_DEPTH = 5.5, 1.0, 0.8


def oring_gland(bore_d: float, cs: float, groove_d: float, groove_w: float, err: float = 0.0) -> dict:
    """an O-ring of cross-section cs in a groove (diameter groove_d, width groove_w) on the spigot, sealing against a bore of
    diameter bore_d whose radius is err bigger than drawn. squeeze: the share of cs the bore compresses; fill: the ring's
    share of the gland's cross-section (stays under 1 so the rubber has room)"""
    depth = bore_d / 2 + err - groove_d / 2
    return dict(squeeze=(cs - depth) / cs, fill=math.pi * (cs / 2) ** 2 / (groove_w * depth))


def box_back_y(d: float = BOX_D) -> float:
    """Y of the box's back face"""
    return BAFFLE_Y + d


def tip_problems(d: float = BOX_D) -> list:
    """the bubble's tip must stay inside the box's back (owner, 2026-12-22)"""
    tip, back = bubble.tip()['outer_tip_y'], box_back_y(d)
    if tip > back:
        return ['the bubble tip at Y %.1f is %.1f mm behind the box back at Y %.1f' % (tip, tip - back, back)]
    return []


# ---- woofer and coax (§2, §14)
WOOFER_Z, WOOFER_FRAME_R = Z4 - 287.0, 117.0
# SICA 5.5 C 1.5 CP (Z002810) sheet dated 14/12/23 (revision 2026-12-19). Its displacement is not published: 0.40 L is an
# estimate, the 6.5's 0.55 less its larger cone and basket behind the seat (the motor, Ø102 x 34, is the same)
SICA = dict(vas_l=5.4, qts=0.31, fs_hz=62.0, displacement_l=0.40)


def coax_ac_y() -> float:
    """the coax's acoustic centre (§2): its flange front plus the middle of its motor's top plate, measured on its drawing"""
    d = json.load(open(os.path.join(HERE, '..', 'analysis', 'driver_depths.json'), encoding='utf-8'))['Z002810_LF']
    return es.DRIVER_FRONT_Y + d['acoustic_centre_mm_behind_flange_front']


COAX_AC_Y = coax_ac_y()
SOUND_C = 343.0                              # m/s


def block(w: float = BOX_W) -> dict:
    """what the cut removes: X from x0 to x1, Y from y0 backwards, Z from z1 down (§5)"""
    return dict(x0=-(w / 2 + SIDE_GAP), x1=w / 2 + SIDE_GAP, y0=FRONT_Y, z1=FLOOR_Z)


def land_plane(face: str) -> float:
    """'top': Z of the floor's land faces; 'front': Y of the front face's lands (§5)"""
    if face == 'top':
        return FLOOR_Z - LAND_PROUD
    if face == 'front':
        return FRONT_Y + LAND_PROUD
    raise ValueError('face must be top or front, not %r' % face)


def box_width_problems(w: float) -> list:
    """rules on the box width alone (§1): the woofer frame, and the bubble's belly inside the box's sides (owner, 2026-12-22:
    nothing on the head stands past the box's back or sides unless the owner asks; final review 2026-12-22, I2). No margin: the
    owner measures the finished box and the build takes that width"""
    out = []
    if w < BOX_W_MIN:
        out.append('box width %.1f mm is under %.0f: the woofer frame (Ø234) does not fit' % (w, BOX_W_MIN))
    y, r = bubble.belly()
    if 2.0 * r > w:
        out.append('box width %.1f mm: the bubble\'s belly (Ø%.2f at Y %.1f) stands %.2f mm past each side of the box'
                   % (w, 2.0 * r, y, r - w / 2.0))
    return out


def stud_problems(w: float = BOX_W, stud_xy=None) -> list:
    """each stud at least STUD_SIDE_MIN from the box's outer side faces and STUD_BAFFLE_MIN behind the baffle face (§6);
    by default the studs that follow a box of width w"""
    out = []
    for x, y in (studs(w) if stud_xy is None else stud_xy):
        if w / 2 - abs(x) < STUD_SIDE_MIN:
            out.append('stud (%.0f, %.0f): %.1f mm from the box side, %.0f wanted' % (x, y, w / 2 - abs(x), STUD_SIDE_MIN))
        if y - BAFFLE_Y < STUD_BAFFLE_MIN:
            out.append('stud (%.0f, %.0f): %.1f mm behind the baffle face, %.0f wanted' % (x, y, y - BAFFLE_Y, STUD_BAFFLE_MIN))
    return out


def _woofer_depths() -> dict:
    """flange thickness and acoustic centre of the woofer, measured on its drawing (analysis/driver_depths.json). Option A's
    SB23NBACS45-4 and SB23CACS45-4 share the plan woofer's frame and motor on their sheets."""
    d = json.load(open(os.path.join(HERE, '..', 'analysis', 'driver_depths.json'), encoding='utf-8'))['SB23NRXS45-4']
    return dict(flange_t=d['flange_thickness_mm'], ac_behind_front=d['acoustic_centre_mm_behind_flange_front'])


def acoustic_offset_mm() -> float:
    """woofer's acoustic centre behind the coax's, mm (+ = behind): its flange's back on the baffle face (§2)"""
    d = _woofer_depths()
    return (BAFFLE_Y - d['flange_t'] + d['ac_behind_front']) - COAX_AC_Y


def phase_deg(f_hz: float = 220.0) -> float:
    """the offset as phase at f_hz"""
    return 360.0 * f_hz * acoustic_offset_mm() / 1000.0 / SOUND_C


def qtc(v_l: float) -> float:
    """the SICA's total Q in a sealed v_l litres (§14)"""
    return SICA['qts'] * math.sqrt(1.0 + SICA['vas_l'] / v_l)


def fc(v_l: float) -> float:
    """the SICA's resonance in a sealed v_l litres, Hz (§14)"""
    return SICA['fs_hz'] * math.sqrt(1.0 + SICA['vas_l'] / v_l)
