"""layout.py - the box and every new position and size of the closed head, in pure Python (no bpy).

The build (build_closed_head.py) and the tests read these. Section numbers (§) refer to the design,
docs/superpowers/specs/2026-12-18-closed-head-design.md. Coordinates are TL v2's, in millimetres: X across, Y along
the driver axis (front at -Y), Z up.

Prior art checked: TL v2's parameter block (its values are copied where they apply); no library computes these
positions, they are plain arithmetic.
"""
import functools
import json
import math
import os
from typing import NamedTuple

import numpy as np

import bubble
import es_profile as es
import q_profile as q

HERE = os.path.dirname(os.path.abspath(__file__))

Z4 = 477.6013113193157                       # driver axis: TL v2's, pinned (plan, global constraints)

# ---- clearances to the box (§5)
FACE_GAP, SIDE_GAP = 1.5, 3.0                # (RELIEF, the 45-degree notch along the box's top front edge, went with the flower)
RING_GAP = 1.0                               # the box front stands this far behind Q's flat ring (§1)


def baffle_y() -> float:
    """the baffle face, the box's front (spec 2026-12-24-q-head-design.md, §1): the plane of Q's flat ring plus 1 mm, so the box
    front stands 1 mm behind the head's flat front. The head is located to about +-0.3 mm and shrinks up to 0.5 mm in the print,
    so a 1 mm shadow line reads as flush."""
    return q.ring_y() + RING_GAP


# ---- the box (§1, owner 2026-12-18)
BOX_W = float(os.environ.get('CH_BOX_W', 260.0))   # outer width; the next round fixes it (§1)
BOX_D = float(os.environ.get('CH_BOX_D', 360.0))   # outer depth, front face to back (design 2026-12-22, §1)
BOX_W_MIN = 250.0                            # the woofer frame (Ø234) needs at least about this (§1)
BOX_TOP_Z = Z4 - 95.0                        # MDF top face (§1)
BAFFLE_Y = baffle_y()                        # baffle face (§1): -116.5195, Q's ring plus 1 mm
CORNER_CUT = 80.0                            # the upper front corners of the box are cut by a plane with 80 mm legs (§6)
MDF_T = 19.0                                 # every wall but the baffle, which is 22 (owner, 2026-12-18); 18 until the owner's 19 (2026-12-23)
BAFFLE_T = 22.0
FLOOR_Z = BOX_TOP_Z + FACE_GAP               # the floor face, Z4 - 93.5 (§5)
FRONT_Y = BAFFLE_Y - FACE_GAP                # the cut's front plane, FACE_GAP ahead of the baffle face: ahead of all of Q, so no
                                             # face of the head lies on it (Q head, §3; the front contact face went with the flower)
FLOOR_IN_DROP = 87.5                         # the inner floor below the axis: level with the joint's bore (§7)
FLOOR_IN_Z = Z4 - FLOOR_IN_DROP

# ---- gel pads (spec 2026-12-24-q-head-design.md, section 4; plan Task 6)
# Seven pads, no glue: the studs' tension presses them. Each sits in a pocket (its outline plus PAD_CLEAR, PAD_POCKET deep) in a land
# (the pocket's outline plus LAND_MARGIN, standing LAND_PROUD out of the floor), so the land's face is 0.5 mm off the MDF where the rest
# of the head keeps FACE_GAP: a pad 2 mm thick in a 1 mm pocket is squeezed by PAD_SQUEEZE. The ovals are TL v2's 32 long; the owner's
# are 26 wide (TL v2's 25). The bean is the owner's (caliper photos, 2026-12-24): 95 long, 24 wide at its ends, 17 at its waist.
PAD_L, PAD_W, PAD_T, PAD_POCKET, PAD_CLEAR, PAD_SQUEEZE = 32.0, 26.0, 2.0, 1.0, 0.25, 0.5
LAND_MARGIN, LAND_PROUD = 3.0, 1.0           # land = pocket outline + 3 mm, standing 1 mm proud of the floor (§5)
BEAN_L, BEAN_W, BEAN_WAIST = 95.0, 24.0, 17.0
# The bean's straight side, forward, this far behind the box front. The spec's 3.25 put its pocket's front wall (facing the bed in the
# nose-up print) inside the band round the print's pause (PAUSE_BAND either side of pause_y(), Y -113.20); ruling R23 moved the side to
# 4.0 for a wall at -112.52, but the wall is the pocket's, PAD_CLEAR ahead of the side: at 4.0 it lies at -112.77, 0.43 from the
# layer. At 4.25 it lies at -112.52, R23's 0.68 mm clear (Task 6 report). The pocket keeps 4.0 from the MDF's front edge
BEAN_BACK = 4.25
# the corner ovals (spec: (+-80.1, -63.5)): each oval's edge CORNER_PAD_IN inside its cut's edge on the box top (its pocket's 3.0), long
# side along the cut, its front end CORNER_PAD_AT along the cut from the cut's front end (+-(W/2 - 80), Y0): the scratch layout study's
# slide that puts most of the oval over the corner block (pads/pad_layout.py, layout F)
CORNER_PAD_IN, CORNER_PAD_AT = 3.25, 42.75
FOOT_PAD_DY = -30.0                          # each stud's oval sits this far ahead of its stud, clear of the hole, the nut and the cable
EDGE_MIN, HOLE_MIN, POCKET_GAP_MIN, CG_PAD_MAX = 3.0, 2.0, 2.0, 15.0   # check 10: pockets inside the MDF top's edge; lands off the
                                             # stud holes; pockets apart; the pads' area centre to the head's centre of gravity
PAUSE_BAND = 0.5                             # mm either side of the print's pause layer where nothing else may start facing the bed
                                             # (analysis/print_check.py reads it)


class Pad(NamedTuple):
    name: str
    kind: str                                # 'oval' (PAD_L x PAD_W, centred on (x, y)) or 'bean' (y: its straight side's Y)
    x: float
    y: float
    angle_deg: float                         # its long side turned this far from +X towards +Y, seen from above


def oval_outline(n: int = 96) -> np.ndarray:
    """an oval pad's outline, PAD_L along x and PAD_W along y, centred on the origin, counter-clockwise, n points (one on each end of
    both axes when n is a multiple of 4)"""
    t = np.linspace(0.0, 2.0 * math.pi, n, endpoint=False)
    return np.c_[PAD_L / 2 * np.cos(t), PAD_W / 2 * np.sin(t)]


def bean_outline(L: float = BEAN_L, W: float = BEAN_W, waist: float = BEAN_WAIST, n: int = 120) -> np.ndarray:
    """the bean's outline (x, y), counter-clockwise, n points: its straight side on y = 0 from cap to cap, centred on x = 0; two half
    circles of radius W/2 for its ends; its far side y = W - (W - waist) sin^2(pi (x + c) / 2c), c = L/2 - W/2, which dips to waist at
    x = 0 and meets the end caps square, so the outline is smooth (C1) all round. Area 2c (W + waist) / 2 + pi (W/2)^2: 71 x 20.5 +
    pi 12^2 = 1907.9 mm2 at the owner's sizes, its centre 10.78 behind the straight side. Points: the straight side's ends and its
    middle, the caps evenly (m edges each, 37 % of the rest: they carry the curvature), the far side evenly in x (n - 2 - 2m edges;
    an even n puts a point on the waist)"""
    r, c = W / 2.0, L / 2.0 - W / 2.0
    m = int(round((n - 2) * 0.37))
    k = n - 2 - 2 * m
    a = np.linspace(-math.pi / 2, math.pi / 2, m + 1)
    right = np.c_[c + r * np.cos(a), r + r * np.sin(a)]                    # (c, 0) round to (c, W)
    u = np.linspace(c, -c, k + 1)[1:-1]
    far = np.c_[u, W - (W - waist) * np.sin(math.pi * (u + c) / (2.0 * c)) ** 2]
    left = np.c_[-c + r * np.cos(a + math.pi), r + r * np.sin(a + math.pi)]  # (-c, W) round to (-c, 0)
    return np.vstack([[(-c, 0.0), (0.0, 0.0)], right, far, left[:-1]])


def grow_outline(xy, d: float) -> np.ndarray:
    """a counter-clockwise outline moved d outwards: each point d along its own normal (the mean of its two edges' normals), so on a
    smooth, densely drawn outline every point lies d off the outline (shapely's buffer would do it, but Blender's Python has no shapely)"""
    P = np.asarray(xy, float)
    e = np.roll(P, -1, axis=0) - P
    nrm = np.c_[e[:, 1], -e[:, 0]] / np.hypot(e[:, 0], e[:, 1])[:, None]  # each edge's outward normal (counter-clockwise outline)
    v = nrm + np.roll(nrm, 1, axis=0)
    return P + d * v / np.hypot(v[:, 0], v[:, 1])[:, None]


def pad_outline(pad: Pad, grow: float = 0.0) -> np.ndarray:
    """a pad's outline in head coordinates (x, y), counter-clockwise, grown by grow (the pocket: PAD_CLEAR; the land: PAD_CLEAR +
    LAND_MARGIN)"""
    local = bean_outline() if pad.kind == 'bean' else oval_outline()
    if grow:
        local = grow_outline(local, grow)
    a = math.radians(pad.angle_deg)
    R = np.array(((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))))
    return local @ R.T + (pad.x, pad.y)


# ---- studs and their holes (§6), outside the bubble since the revision of 2026-12-22
STUD_SIDE_MIN, STUD_BAFFLE_MIN = 30.0, 40.0
STUD_KEYS = ('fl', 'fr', 'rl', 'rr')         # front left (x < 0), front right, rear left, rear right, as studs() lists them
# spec section 4 (plan Task 6): one round hole fixes the head's place, a slot across at the other front stud its turn, the rear pair
# (8 x 16 along Y, +-4 mm round an M6 stud, the slots all four had until then) take the tolerance. 6.4: an M6 clearance hole
STUD_HOLES = {'fl': ('round', 6.4), 'fr': ('slot_x', 6.4, 12.0), 'rl': ('slot_y', 8.0, 16.0), 'rr': ('slot_y', 8.0, 16.0)}


def studs(w: float = BOX_W) -> tuple:
    """the four bolting studs, STUD_SIDE_MIN from the box's sides (§6), the pairs at Y 0 and 90: (x, y) front-left, front-right,
    rear-left, rear-right"""
    x = w / 2 - STUD_SIDE_MIN
    return ((-x, 0.0), (x, 0.0), (-x, 90.0), (x, 90.0))


STUDS = studs()


def stud_key(x: float, y: float) -> str:
    """which stud (STUD_KEYS) sits at (x, y): the front pair at Y 0, the rear at 90; left at x < 0"""
    return ('f' if y < 45.0 else 'r') + ('l' if x < 0 else 'r')


def hole_size(key: str) -> tuple:
    """a stud's hole (STUD_HOLES) as (size along X, size along Y)"""
    h = STUD_HOLES[key]
    if h[0] == 'round':
        return h[1], h[1]
    return (h[2], h[1]) if h[0] == 'slot_x' else (h[1], h[2])


def in_stud_hole(x: float, y: float, sx: float, sy: float, margin: float = 0.0) -> bool:
    """whether (x, y) lies in the hole of the stud at (sx, sy), grown by margin (a stadium: round ends, its long side along X or Y)"""
    a, b = hole_size(stud_key(sx, sy))
    r, h = min(a, b) / 2 + margin, abs(a - b) / 2
    dx, dy = abs(x - sx), abs(y - sy)
    dx, dy = (max(dx - h, 0.0), dy) if a > b else (dx, max(dy - h, 0.0))
    return math.hypot(dx, dy) <= r


def pads(w: float = BOX_W) -> tuple:
    """the seven pads (spec section 4) for a box of width w: the bean across the front, an oval on each corner block, an oval ahead of
    each stud (their long side along Y: across, their lands would reach past the base plate's sides, ruling T4-q2)"""
    out = [Pad('bean', 'bean', 0.0, BAFFLE_Y + BEAN_BACK, 0.0)]
    for name, s in (('corner_l', -1.0), ('corner_r', 1.0)):
        along = CORNER_PAD_AT + PAD_L / 2                                    # the centre, along the cut from its front end
        inside = CORNER_PAD_IN + PAD_W / 2                                   # and inside it, square to it
        x = s * (w / 2 - CORNER_CUT) + s * (along - inside) / math.sqrt(2.0)
        y = BAFFLE_Y + (along + inside) / math.sqrt(2.0)
        out.append(Pad(name, 'oval', x, y, 45.0 if s > 0 else 135.0))
    for key, (x, y) in zip(STUD_KEYS, studs(w)):
        out.append(Pad('stud_' + key, 'oval', x, y + FOOT_PAD_DY, 90.0))
    return tuple(out)


PADS = pads()

# ---- the base plate, the nut stack and the spanner's room (revision 2026-12-22)
Y_SEAM = 110.0                               # the seam between head and tail
PLATE_T, PLATE_SIDE, PLATE_R = 8.0, 12.0, 12.0   # thickness (8 mm under the bolts, owner); edge inside the box side; corner round
PLATE_TRIM_IN = 0.5                          # the plate stops this far inside Q's front, square to it (spec §4: trimmed to the skin), so
                                             # the two do not share a surface
PLATE_CORNER_IN = 0.1                        # the plate's faces over the corner cuts stand this much nearer the box than the head's
                                             # (FACE_GAP off them) above the box top's plane: no face of the plate lies on the cut's corner
                                             # faces. United after the cut, plate and head shared the floor's plane and the corner faces'
                                             # edge; the booleans then merged faces across them into a floor 0.1 to 4.4 mm out of level
                                             # (first Q build, 2026-12-25). Both read by the build's base_plate and by pad_problems
NUT_STACK = dict(rubber=3.0, steel=1.6, nut=5.0)
SPANNER = dict(length=110.0, head_r=12.0, half_w=5.5, swing_deg=20.0, margin=5.0)   # 10 mm open-end spanner (DIN 3110), +-20 deg of swing
SCOOP_HALF = SPANNER['head_r'] + SPANNER['margin']   # the front foot's scoop: full depth this far either side of the stud, along Y
SCOOP_ROOF = 4.0                             # full depth up to this far above the spanner band, then the 45-degree roof


def plate(w: float = BOX_W) -> dict:
    """the base plate under the head, on the box top: X half-width, Y from the cut's front plane to the seam, thickness, corner round
    (the build trims it to Q's front and to the corner cuts)"""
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
# The socket is 28 long, from Y 82 to the seam (22 until Task 3; 26 by ruling T3-c1; 28 by T3-c9, 2026-12-22, for the 4 mm ring).
SOCKET_L, SPIGOT_T, SEAM_CLEAR = 28.0, 6.0, 0.2
# The groove (5.4 wide) sits 2 mm behind the spigot's front end (Y 82, the groove Y 84.0-89.4).
# The screws draw the tail home (2026-12-27, the owner's audit). Each leans SEAM_LEAN_DEG back on its way in, from the radial line, and
# crosses the socket's bore at SEAM_BORE_Y: its insert lies behind its head, so its pull on the tail runs outwards and forwards, into the
# socket, up against the seam face. Until then they stood square to the 28.4-degree taper, the insert 6 mm ahead of the head, and
# tightening pushed the tail out with 0.48 of each screw's tension. The heads, flush then, now sit in round pockets.
ORING_Y, SEAM_BORE_Y, SEAM_LEAN_DEG = 86.7, 98.0, 16.0
# degrees from straight down. Not +-100 (the plan's): the bosses inside the spigot, slid on along Y, came 0.8 mm from the ribs'
# legs at 108 and 252 degrees (2.2 at 117.5, 1.7 at 117). +-117.5 is the nearest to 100 that keeps 2 mm (ruling T3-c2), 62.5
# degrees from the cable pipes (+-55) and 32.5 from the screws at +-150.
# +-72 (owner, 2026-12-23: "two more screws low on the flanks"): with the four upper screws alone nothing held the bottom of the
# seam, and the spigot's 0.2 mm play over its 28 mm lets the tail tilt up to about 0.8 degrees. 72 lies midway between the
# cage's ribs (36, 108) and 17 degrees beyond the cable pipes (55), whose bosses end about 2.5 mm ahead of SEAM_BORE_Y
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
CABLE_LETTER_AZ = dict(W=-67.0, T=67.0)     # each letter on the bubble, by its pipe (CABLE_AZ), clear of the low seam screws' pockets (Y 84 until 2026-12-27)
CABLE_LETTER_Y, CABLE_LETTER_H, CABLE_LETTER_STROKE, CABLE_LETTER_DEPTH = 79.5, 10.0, 1.6, 0.8
GUIDE_LETTER_H, GUIDE_LETTER_STROKE, GUIDE_LETTER_DEPTH = 5.5, 1.0, 0.8

# ---- the name (owner, 2026-12-25: '"GRAF" sideways in times new roman at the bubble base, both sides of the bubble'): cut into the
# base plate's top beside the bubble, once on each side, on the studs' line between the front and the rear stud. Read by someone
# standing at that side (Claude's call): the line runs to the reader's right, the letters' tops towards the bubble, so the left one
# reads towards the front and the right one towards the back. The outlines: ornament_letters.json (TL v2's, Times New Roman made
# 0.17 mm bolder, 51.4 x 13.3 mm; ornament_letters.py remakes them). Depth, draft and lean as TL v2 cut the same outlines (its
# NAME_*, but for the lean): the plate's top stands upright in print (the head prints nose up), so the walls under edges facing up in
# print lean. TL v2's 0.42 (40 degrees from flat) leant along the letters' height; here up in print runs along the line, and on the
# left side 0.42 closed the floor of the G's thin lower stroke (ornament.cutter refused it, 2026-12-25). 0.36 passes both sides and
# keeps the depth: 36 degrees from flat, above the 30 the slicer starts supporting at (ornament.py, by STEEP), over 0.36 mm.
NAME_TEXT = 'GRAF'
NAME_X, NAME_Y = 102.0, 43.0                 # the drawing's centre at (+-NAME_X, NAME_Y)
NAME_DEPTH, NAME_DRAFT, NAME_LEAN = 0.5, 0.1, 0.36
NAME_GAP = 3.0                               # least distance to the plate's edge and to a rubber washer's room
NAME_SKY = 8.0                               # no plastic of the head nearer than this above any point of the outline
RUBBER_WASHER_D = 20.0                       # the feet's rubber washers (README: M6, about Ø20 x 3)


def name_point(side: int, u: float, v: float) -> tuple:
    """(x, y) on the plate's top of the name's drawing point (u along the line, v up the letters), side -1 left, +1 right: read
    from outside that side, the line to the reader's right, the tops towards the bubble (both proper rotations, no mirror)"""
    if side < 0:
        return -NAME_X + v, NAME_Y - u
    return NAME_X - v, NAME_Y + u


def name_up_in_print(side: int) -> tuple:
    """the direction up in print (-Y: the head prints nose up) in the drawing's (u, v), on that side"""
    return (1.0, 0.0) if side < 0 else (-1.0, 0.0)


def washer_room_gap(x: float, y: float, w: float = BOX_W) -> float:
    """distance from (x, y) to the nearest rubber washer's room: each washer can sit anywhere its stud can in the plate's hole
    (round, or a slot: the stadium's centre line), RUBBER_WASHER_D across. Negative: under a washer"""
    out = 1e9
    for sx, sy in studs(w):
        a, b = hole_size(stud_key(sx, sy))
        h = abs(a - b) / 2
        dx, dy = abs(x - sx), abs(y - sy)
        dx, dy = (max(dx - h, 0.0), dy) if a > b else (dx, max(dy - h, 0.0))
        out = min(out, math.hypot(dx, dy) - RUBBER_WASHER_D / 2)
    return out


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


# ---- the protector's seats and the head's printed-in magnets (spec 2026-12-24-q-head-design.md, section 5, amended 2026-12-25)
# Owner, 2026-12-25, choosing option 3, "printed in": "prinzed in beacause i can use magnet on waveguide and another on feet to
# compensate for distance": a magnet in the head and one in each foot pull through the roof. A pocket bored from behind, as the
# flower had, runs into the bubble on Q at every azimuth; each head magnet (20 x 6) is printed in instead: a closed pocket with its
# axis along Y, square to the bed of the nose-up print, so the print pauses once where the pockets are done and the magnets drop
# in flat. Q repeats every 90 degrees, so the four pockets on the gaps finish at one layer.
# Prior art checked: a pause at a set height is a standard slicer feature (PrusaSlicer's pause at layer, Cura's Pause at Height,
# firmware M600/M601); embedding magnets with a mid-print pause is a known technique. Plain arithmetic on q_profile otherwise.
GUARD_R = 94.0                               # seat centre: a pocket's rim 2.25 mm off the ring's seam wall (es.R_SEAM 81.5), the lower
                                             # pockets 16.8 mm above the floor (107 on the flower's flanks until the Q head)
GUARD_AZ = (45.0, 135.0, 225.0, 315.0)       # degrees from straight up, positive towards +x: Q's four gaps, the diagonals (the same
                                             # set measured from straight down)
MAG_POCKET_D = 20.5                          # the head magnets' pockets: 0.25 mm of play round a 20 mm magnet
MAG_POCKET_DEPTH = 6.3                       # the 6 mm magnet plus 0.3 mm under the roof's first layer
MAG_ROOF = 2.0                               # the roof: a plane square to Y, this far behind the front's most rearward point over the
                                             # pocket; the front slopes there, so the plastic over the magnet runs 2.0 to 4.3 mm


def magnet_seat(az: float, n: int = 61) -> dict:
    """the printed-in pocket at azimuth az (degrees from straight up, positive towards +x), centred GUARD_R off the axis: its centre
    (x, z), the front's lowest and highest Y over its disc (front_y_min, front_y_max), its roof's underside (roof_y = front_y_max +
    MAG_ROOF) and its back (back_y = roof_y + MAG_POCKET_DEPTH). From r 90 out to the widest point (135 or more) the front rolls back,
    so at each azimuth through the disc its Y rises with r: over the disc it is highest on the disc's outer rim and lowest on its inner
    rim. n azimuths across the disc (q_profile builds a curve for each new azimuth, about 20 ms)"""
    a, rp = math.radians(az), MAG_POCKET_D / 2.0
    half = math.asin(rp / GUARD_R)
    phi = a + np.linspace(-half, half, n)
    d = phi - a
    along, across = GUARD_R * np.cos(d), np.sqrt(np.maximum(rp * rp - (GUARD_R * np.sin(d)) ** 2, 0.0))
    y_out, y_in = q.front_y(along + across, phi), q.front_y(along - across, phi)
    hi, lo = float(np.max(y_out)), float(min(np.min(y_in), np.min(y_out)))
    return dict(az=az, x=GUARD_R * math.sin(a), z=Z4 + GUARD_R * math.cos(a), front_y_min=lo, front_y_max=hi,
                roof_y=hi + MAG_ROOF, back_y=hi + MAG_ROOF + MAG_POCKET_DEPTH)


# ---- woofer and coax (§2, §14)
# the woofer's centre 232 mm under the coax's axis (spec 2026-12-24-q-head-design.md, section 7; owner, 2026-12-24: "I want woofer
# closer"), so its frame top is 20 mm under the box top; Z4 - 287 until the Q head. The box (box/box_layout.py) and the simulation
# (analysis/system.py SPACING_M) read it here
WOOFER_Z, WOOFER_FRAME_R = Z4 - 232.0, 117.0
# SICA 5.5 C 1.5 CP (Z002810) sheet dated 14/12/23 (revision 2026-12-19). Its displacement is not published: 0.40 L is an
# estimate (checked 2026-12-24 against SICA's drawing: the motor, Ø102 x 34, alone 0.28 L; with the basket, the tweeter
# and the air in front of the cone about 0.38-0.42 L)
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
    """'top': Z of the floor's land faces (§5). The front face and its lands went with the flower front (Q head, §4)"""
    if face == 'top':
        return FLOOR_Z - LAND_PROUD
    raise ValueError('face must be top, not %r' % face)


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


WOOFER = 'SB23MFCL45-4'                        # the owner's since 2026-12-27 (SB23CACS45-4 until then)


def _woofer_depths(name: str = WOOFER) -> dict:
    """flange thickness and acoustic centre of a woofer (analysis/driver_depths.json). The SB23NBACS45-4 and SB23CACS45-4 share
    the plan woofer's frame and motor on their sheets, so they take the SB23NRXS45-4's."""
    d = json.load(open(os.path.join(HERE, '..', 'analysis', 'driver_depths.json'), encoding='utf-8'))
    d = d.get(name, d['SB23NRXS45-4'])
    return dict(flange_t=d['flange_thickness_mm'], ac_behind_front=d['acoustic_centre_mm_behind_flange_front'])


WOOFER_INSET = _woofer_depths()['flange_t']     # its flange's back behind the baffle face: the frame lies flush in a recess
#                                                 (owner, 2026-12-27: "I need the woofer mounted flush to baffle"; 0 until then)


def acoustic_offset_mm(name: str = WOOFER) -> float:
    """woofer's acoustic centre behind the coax's, mm (+ = behind): the owner's woofer flush in the baffle (WOOFER_INSET), any
    other as it was fitted, its flange's back on the baffle face (§2)"""
    d = _woofer_depths(name)
    inset = WOOFER_INSET if name == WOOFER else 0.0
    return (BAFFLE_Y + inset - d['flange_t'] + d['ac_behind_front']) - COAX_AC_Y


def phase_deg(f_hz: float = 220.0) -> float:
    """the offset as phase at f_hz"""
    return 360.0 * f_hz * acoustic_offset_mm() / 1000.0 / SOUND_C


def qtc(v_l: float) -> float:
    """the SICA's total Q in a sealed v_l litres (§14)"""
    return SICA['qts'] * math.sqrt(1.0 + SICA['vas_l'] / v_l)


def fc(v_l: float) -> float:
    """the SICA's resonance in a sealed v_l litres, Hz (§14)"""
    return SICA['fs_hz'] * math.sqrt(1.0 + SICA['vas_l'] / v_l)


def corner_cut(side: int, w: float):
    """the plane that cuts off each upper front corner of the box (spec §6), in head coordinates (Y0 = BAFFLE_Y, ZT = BOX_TOP_Z).
    side is +1 (+X) or -1 (-X). It passes through (side*(w/2 - 80), Y0, ZT), (side*w/2, Y0, ZT - 80) and (side*w/2, Y0 + 80, ZT):
    45 degrees in every view, 80/sqrt(3) = 46.19 mm deep at the corner, measured square to the cut.
    Returns (n, d): n is the unit normal pointing out of the box, (side, -1, 1)/sqrt(3) (sideways, forward, up), and d the plane's
    offset (n @ p = d on the plane); a point p is cut off when n @ p > d. A caller that wants a clearance round the cut moves d
    (cut_tool: d + FACE_GAP)."""
    n = np.array((float(side), -1.0, 1.0)) / math.sqrt(3.0)
    p = np.array((side * (w / 2.0 - CORNER_CUT), BAFFLE_Y, BOX_TOP_Z))
    return n, float(n @ p)


def cut_tool(w: float = BOX_W) -> list:
    """what the cut to the box takes from the head (spec §3), as planes [(n, d)], a point p inside when n @ p < d for all: the block
    (block(); its back closed at Y 400, its bottom at Z 0, both far beyond the head) where the box is: the two corner cuts' faces moved
    FACE_GAP out of the box, as the block's faces are, so the head keeps that gap off them. Convex. The build cuts with it, the audits
    leave out what it took"""
    b = block(w)
    planes = [((-1.0, 0.0, 0.0), -b['x0']), ((1.0, 0.0, 0.0), b['x1']), ((0.0, -1.0, 0.0), -b['y0']), ((0.0, 1.0, 0.0), 400.0),
              ((0.0, 0.0, -1.0), 0.0), ((0.0, 0.0, 1.0), b['z1'])]
    for side in (-1, 1):
        n, d = corner_cut(side, w)
        planes.append((tuple(float(c) for c in n), d + FACE_GAP))
    return planes


def in_cut_tool(P, e: float = 0.0, w: float = BOX_W):
    """which of the points P (n, 3) lie inside cut_tool, e mm or more inside each of its planes (e < 0: or within -e of it)"""
    P = np.asarray(P, float).reshape(-1, 3)
    return np.all([P @ np.array(n) < d - e for n, d in cut_tool(w)], axis=0)


# ---- the pads' layout checked (spec section 4, check 10; plan Task 6)
# Prior art checked: shapely (used by the tests already) for the polygons' containment and distances in pad_problems, imported there
# alone: Blender's Python has numpy but neither shapely nor scipy, and the build reads this module. So the outlines grow along their own
# normals (grow_outline, not shapely's buffer), the floor's front is sampled adaptively (midpoint refinement, the usual way to draw a
# curve with a steep stretch), and the hull is Andrew's monotone chain as published (A. M. Andrew, 1979; ten lines), checked against
# shapely's convex_hull in tests/test_pads.py.
def outline_area_centre(xy) -> tuple:
    """(area, cx, cy) of a counter-clockwise outline (the shoelace formula)"""
    P = np.asarray(xy, float)
    x, y = P[:, 0], P[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    a = cr.sum() / 2.0
    return float(a), float(((x + x1) * cr).sum() / (6.0 * a)), float(((y + y1) * cr).sum() / (6.0 * a))


def pads_area_centre(w: float = BOX_W) -> tuple:
    """(area, cx, cy): the seven pads' outlines taken together"""
    parts = [outline_area_centre(pad_outline(p)) for p in pads(w)]
    a = sum(p[0] for p in parts)
    return a, sum(p[0] * p[1] for p in parts) / a, sum(p[0] * p[2] for p in parts) / a


def convex_hull(P) -> np.ndarray:
    """the convex hull of points P (n, 2), counter-clockwise, no three points in a line (Andrew's monotone chain)"""
    pts = np.unique(np.asarray(P, float), axis=0)                         # sorted by x, then y

    def chain(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    lower, upper = chain(pts), chain(pts[::-1])
    return np.array(lower[:-1] + upper[:-1])


def support(cg_xy, w: float = BOX_W) -> dict:
    """the pads' support polygon (the convex hull of their outlines) and the point cg_xy against it: its sides from the front one round
    counter-clockwise, each the run of hull edges on one pad's outline or the edge that bridges two pads, with cg_xy's least distance to
    it (positive inside); the least of those"""
    outlines = [(p.name, pad_outline(p)) for p in pads(w)]
    P = np.vstack([o for _, o in outlines])
    names = [n for n, o in outlines for _ in range(len(o))]
    H = convex_hull(P)
    lab = [names[int(np.argmin(np.hypot(P[:, 0] - h[0], P[:, 1] - h[1])))] for h in H]
    g = np.asarray(cg_xy, float)
    edges = []
    for i in range(len(H)):
        a, b = H[i], H[(i + 1) % len(H)]
        t = b - a
        d = (t[0] * (g[1] - a[1]) - t[1] * (g[0] - a[0])) / math.hypot(t[0], t[1])
        edges.append(dict(pads=sorted({lab[i], lab[(i + 1) % len(H)]}), a=[round(float(c), 2) for c in a],
                          b=[round(float(c), 2) for c in b], cg_mm=round(float(d), 2)))
    k = int(np.argmin([e['a'][1] + e['b'][1] for e in edges]))           # the front edge first
    sides = []
    for e in edges[k:] + edges[:k]:
        if sides and sides[-1]['pads'] == e['pads']:
            sides[-1].update(b=e['b'], cg_mm=min(sides[-1]['cg_mm'], e['cg_mm']))
        else:
            sides.append(dict(e))
    return dict(inside=bool(all(e['cg_mm'] > 0 for e in sides)), cg_min_mm=min(e['cg_mm'] for e in sides), edges=sides)


@functools.lru_cache(maxsize=1)
def pause_y() -> float:
    """Y of the layer where the head's print pauses for its magnets: the highest of the pockets' roofs (the build's pause_y)"""
    return max(magnet_seat(a)['roof_y'] for a in GUARD_AZ)


def floor_front_y(x: float) -> float:
    """Y of the floor's front edge at x: Q's front at the floor's height (the nose's solid is cut there) out to its widest point;
    beyond it the base plate's front, PLATE_TRIM_IN behind that point and not ahead of the baffle face, where the plate starts (ruling
    T4-q7). Each new x builds a q_profile curve (about 20 ms)"""
    dz = FLOOR_Z - Z4
    phi, r = math.atan2(x, -dz), math.hypot(x, dz)
    rw = q.widest_r(phi)
    return float(q.front_y(r, phi)) if r <= rw else max(float(q.front_y(rw, phi)) + PLATE_TRIM_IN, BAFFLE_Y)


@functools.lru_cache(maxsize=1)
def _floor_front(x_max: float = 150.0, step: float = 1.0, rise: float = 0.5, tol: float = 0.05, dx_min: float = 0.01) -> np.ndarray:
    """the floor's front edge as a polyline (x, y), x from -x_max to x_max (it is symmetric): every step mm, and each interval that
    rises more than rise halved until its midpoint lies within tol of the chord (adaptive sampling: towards Q's widest point the edge
    turns to run along Y, and 1 mm steps alone missed it by 3.3 mm). Beyond that point it follows q_profile's widest point, whose Y
    steps by up to 0.25 mm between neighbouring azimuths (its 0.25 mm points along a profile that runs along Y there), as the build's
    plate trim does. Made once (about 7 s)"""
    xs = list(np.arange(0.0, x_max + step / 2, step))
    ys = [floor_front_y(x) for x in xs]
    i = 0
    while i < len(xs) - 1:
        if abs(ys[i + 1] - ys[i]) > rise and xs[i + 1] - xs[i] > dx_min:
            xm = (xs[i] + xs[i + 1]) / 2
            ym = floor_front_y(xm)
            if abs(ym - (ys[i] + ys[i + 1]) / 2) > tol:
                xs.insert(i + 1, xm); ys.insert(i + 1, ym)
                continue
        i += 1
    xs, ys = np.array(xs), np.array(ys)
    return np.c_[np.r_[-xs[:0:-1], xs], np.r_[ys[:0:-1], ys]]


def in_floor(P, w: float = BOX_W) -> np.ndarray:
    """which points P (n, 2) lie on the floor, the flat face the lands stand on: behind its front edge (_floor_front), inside the
    floor's edge over each corner cut (the plate's face there, PLATE_CORNER_IN nearer the box than the cut's tool) and inside the
    base plate's outline (its sides, its rear edge and round rear corners). numpy alone, so the build can ask before it models"""
    P = np.asarray(P, float).reshape(-1, 2)
    x, y = P[:, 0], P[:, 1]
    f = _floor_front()
    ok = y >= np.interp(x, f[:, 0], f[:, 1])
    for side in (-1, 1):
        n, d = corner_cut(side, w)
        ok &= side * x - y <= math.sqrt(3.0) * (d + FACE_GAP - PLATE_CORNER_IN) - FLOOR_Z   # n @ (x, y, FLOOR_Z) within the face
    pl = plate(w)
    xp, y1, r = pl['x'], pl['y1'], pl['r']
    ax = np.abs(x)
    ok &= (ax <= xp) & (y <= y1)
    return ok & ((ax <= xp - r) | (y <= y1 - r) | (np.hypot(ax - (xp - r), y - (y1 - r)) <= r))


def pad_floor_problems(w: float = BOX_W) -> list:
    """the pads whose lands do not lie wholly on the floor (in_floor on each land's outline, points about 1 mm apart), as text"""
    out = []
    for p in pads(w):
        ld = pad_outline(p, PAD_CLEAR + LAND_MARGIN)
        off = ld[~in_floor(ld, w)]
        if len(off):
            out.append('%s: its land runs off the floor at %d of its %d outline points, e.g. (%.1f, %.1f)' % (p.name, len(off), len(ld), *off[0]))
    return out


def pad_problems(w: float = 260.0, cg_xy=None) -> list:
    """spec check 10 on the pads for a box of width w, as text, empty when it holds: each pocket EDGE_MIN or more inside the MDF top
    (its front edge and the corner cuts); each land on the floor (the base plate's outline, behind Q's front at the floor's height,
    inside the floor's edge over each corner cut) and HOLE_MIN or more off every stud's hole; the pockets POCKET_GAP_MIN apart; the
    pads' area centre within CG_PAD_MAX of the head's centre of gravity in plan (cg_xy, by default the last build report's); and no
    pocket or land wall that faces the bed in the nose-up print (its outline's normal within 45 degrees of +Y for a land, of -Y for a
    pocket) within PAUSE_BAND of the print's pause. The floor's rule is pad_floor_problems (numpy, which the build asks at its start);
    the rest is shapely's"""
    from shapely.geometry import LineString, Point, Polygon
    out, Y0 = [], BAFFLE_Y
    c = w / 2 - CORNER_CUT
    mdf = Polygon([(-c, Y0), (c, Y0), (w / 2, Y0 + CORNER_CUT), (w / 2, box_back_y()), (-w / 2, box_back_y()), (-w / 2, Y0 + CORNER_CUT)])
    out += pad_floor_problems(w)
    holes = {}
    for key, (sx, sy) in zip(STUD_KEYS, studs(w)):
        a, b = hole_size(key)
        h = abs(a - b) / 2
        line = [(sx - h, sy), (sx + h, sy)] if a > b else [(sx, sy - h), (sx, sy + h)]
        holes[key] = (LineString(line) if h else Point(sx, sy)).buffer(min(a, b) / 2, 64)
    P = pads(w)
    pocket = {p.name: pad_outline(p, PAD_CLEAR) for p in P}
    land = {p.name: pad_outline(p, PAD_CLEAR + LAND_MARGIN) for p in P}
    py, c45 = pause_y(), math.cos(math.radians(45.0))
    for p in P:
        pk, ld = Polygon(pocket[p.name]), Polygon(land[p.name])
        if not mdf.contains(pk):
            out.append('%s: its pocket runs past the MDF top\'s edge' % p.name)
        elif mdf.exterior.distance(pk) < EDGE_MIN - 1e-6:
            out.append('%s: its pocket %.2f mm inside the MDF top\'s edge, %.1f wanted' % (p.name, mdf.exterior.distance(pk), EDGE_MIN))
        for key, hole in holes.items():
            if ld.distance(hole) < HOLE_MIN - 1e-6:
                out.append('%s: its land %.2f mm from the %s stud\'s hole, %.1f wanted' % (p.name, ld.distance(hole), key, HOLE_MIN))
        for what, xy, sign in (('pocket', pocket[p.name], -1.0), ('land', land[p.name], 1.0)):
            e = np.roll(xy, -1, axis=0) - xy
            down = sign * -e[:, 0] / np.hypot(e[:, 0], e[:, 1]) > c45       # the outline's outward normal's y is -e_x / |e|
            for i in np.flatnonzero(down):
                lo, hi = sorted((xy[i, 1], xy[(i + 1) % len(xy), 1]))
                gap = max(lo - py, py - hi, 0.0)
                if gap <= PAUSE_BAND:
                    out.append('%s: its %s\'s wall facing the bed in print reaches Y %.2f, %.2f mm from the print\'s pause at Y %.2f (more '
                               'than %.1f wanted)' % (p.name, what, lo if lo > py else hi, gap, py, PAUSE_BAND))
                    break
    for i, a in enumerate(P):
        for b in P[i + 1:]:
            d = Polygon(pocket[a.name]).distance(Polygon(pocket[b.name]))
            if d < POCKET_GAP_MIN - 1e-6:
                out.append('%s and %s: their pockets %.2f mm apart, %.1f wanted' % (a.name, b.name, d, POCKET_GAP_MIN))
    if cg_xy is None:
        m = json.load(open(os.path.join(HERE, 'closed_head_report.json'), encoding='utf-8'))['mass']
        cg_xy = (m['cg_x'], m['cg_y'])
    _, cx, cy = pads_area_centre(w)
    d = math.hypot(cx - cg_xy[0], cy - cg_xy[1])
    if d > CG_PAD_MAX:
        out.append('pads: their area centre (%.1f, %.1f) lies %.1f mm from the head\'s centre of gravity (%.1f, %.1f), %.0f at most'
                   % (cx, cy, d, cg_xy[0], cg_xy[1], CG_PAD_MAX))
    return out
