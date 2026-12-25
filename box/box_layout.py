"""box_layout.py - the MDF box: every panel, joint, brace, hole and cut-out, in pure Python (no bpy).

The drawings (box_drawings.py), the 3D model (build_box.py), the build guide (docs/box-build.md) and the tests read
these. Rulings: docs/superpowers/plans/2026-12-23-box-and-crossover-board.md; build guide: docs/box-build.md (owner's request 2026-12-23: "designs for mdf boxes and
their bracings", "construction instructions", "very specific about the mdf box design, instructions and dimensions").

Two coordinate systems:
- the head's (head/layout.py): X across (0 = centre, -X = left seen from the front), Y back (the front face at
  layout.BAFFLE_Y), Z up (the top face at layout.BOX_TOP_Z). The 3D model uses it, so the head sits where it was built.
- the builder's, from the box's outer faces: `from_left` (seen from the front), `from_front`, `from_bottom`, in mm.
  Every dimension in the drawings and the guide is in these, measured from a named edge.

Fixed by others, read here, never restated: width, depth, wall and baffle thickness, top face, baffle face (head/layout.py,
owner 2026-12-18/22); the head's studs and cable hole (head/layout.py); the guards' sockets (box/guards_report.json); the
woofer (data sheet + SB's 3D model) and the radiators (datasheets/passive_radiators.json); the net volume, 50 L, and the
radiators on the side panels (owner's option A, 2026-12-18); the binding posts (owner 2026-12-23: two 4.5 mm holes in the back).

Prior art checked: the owner's build plan (passive_3_way_speaker_build_plan.md: panel pairs ripped on one fence setting,
window braces, PVA with continuous squeeze-out plus a sealant fillet in every inner corner, threaded inserts for drivers
and radiators, router + circle jig for cut-outs); the head's layout module (same structure); the published bracing and
damping guidance gathered for this design (sources in docs/box-build.md, section 14); plate theory
for panel resonance (Leissa, NASA SP-160, simply supported rectangular plate). No library lays out a cabinet from these
inputs: it is plain arithmetic.
The corner cuts (2026-12-25) take three published methods, each a few lines of numpy, not a dependency: the slab method for a
ray against a box (Kay and Kajiya 1986) for the MDF behind a cut face; inclusion-exclusion for a corner of a simplex inside a
box (Barrow and Smith 1979) for the air; Sutherland-Hodgman clipping against one plane for the drawings. Not used: trimesh (not
installed, and a mesh library for what is one plane against axis-aligned boxes) and shapely (2-D; the tests use it for the head's
pads over the blocks). Blender's booleans make the same cuts in build_box.py, and its mesh volumes check the ledger.
"""
import json
import math
import os
import sys
from typing import NamedTuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'head'))
import layout as L                                                    # noqa: E402

# ---------------------------------------------------------------- the shell (owner's numbers, head/layout.py)
W, D = L.BOX_W, L.BOX_D                 # outer width and depth
T, TB = L.MDF_T, L.BAFFLE_T             # 19 mm walls (18 until the owner's change, 2026-12-23), 22 mm baffle
Y0 = L.BAFFLE_Y                         # front face, head coordinates
ZT = L.BOX_TOP_Z                        # top face, head coordinates
IW, ID = W - 2 * T, D - TB - T          # inside: 222 x 319
# The height: the only free outer size. Set so that the net air is 50 L (net_air_l(), tests); a whole millimetre.
H = 771.0                               # 750, then 760 for the owner's corner blocks (0.55 L), then 771 for the owner's 19 mm walls (2026-12-23)
ZB = ZT - H                             # bottom face, head coordinates
IH = H - 2 * T                          # inside height

# Construction (Claude's call, design §2): top and bottom are caps over everything (one joint-free top under the head);
# the baffle and the back cover the sides' front and back edges (the woofer's frame, Ø234, needs the baffle's full
# width); the sides sit between them. All joints glued butt joints, screwed as clamps.


class Panel(NamedTuple):
    name: str
    t: float            # thickness
    a: float            # first cut size (as cut on the saw): see `along`
    b: float            # second cut size
    along: str          # what a and b run along, in words
    x0: float           # head coordinates of the panel's box (min corner) and size
    y0: float
    z0: float
    dx: float
    dy: float
    dz: float


def panels() -> list:
    zi0, zi1 = ZB + T, ZT - T            # between the caps
    return [
        Panel('top', T, W, D, 'width x depth', -W / 2, Y0, ZT - T, W, D, T),
        Panel('bottom', T, W, D, 'width x depth', -W / 2, Y0, ZB, W, D, T),
        Panel('baffle', TB, W, IH, 'width x height', -W / 2, Y0, zi0, W, TB, IH),
        Panel('back', T, W, IH, 'width x height', -W / 2, Y0 + D - T, zi0, W, T, IH),
        Panel('side_left', T, ID, IH, 'depth x height', -W / 2, Y0 + TB, zi0, T, ID, IH),
        Panel('side_right', T, ID, IH, 'depth x height', W / 2 - T, Y0 + TB, zi0, T, ID, IH),
    ]


def from_front(y: float) -> float:
    return y - Y0


def from_bottom(z: float) -> float:
    return z - ZB


def below_top(z: float) -> float:
    return ZT - z


def from_left(x: float) -> float:
    return x + W / 2


# ---------------------------------------------------------------- the woofer (SB23CACS45-4; the NBACS45-4 is the same frame)
# Data sheet (datasheets/SB23CACS45-4_sbacoustics.pdf): frame Ø234, flange 8.5, 92.4 overall, 80.7 from the flange's
# back to the motor's back, cut-out Ø205, magnet Ø120, 8 holes Ø4.3 on Ø219. SB's 3D model (SB23CACS45.step, read as
# text: circles of the surfaces of revolution, 2026-12-23): motor Ø114 x 5.1 + Ø120 x 20.0 + Ø114 x 6.1 (back plate,
# magnet, top plate) with a Ø33.1 vent through it; the basket's widest part behind the flange Ø198 (so the Ø205 cut-out
# leaves 3.5 mm round it); the cone meets the surround at r 74, 3.1 mm in front of the flange's back, and the dust cap at
# r 28, 20.1 mm behind it, so the cone's dish lies inside the 22 mm baffle (r 67.8 at the baffle face). Surface-mounted:
# the flange's back on the baffle face (as the head's timing and the T guard assume).
WOOFER_X, WOOFER_Z = 0.0, L.WOOFER_Z
WOOFER_FRAME_D, WOOFER_FLANGE_T, WOOFER_CUTOUT_D = 234.0, 8.5, 205.0
WOOFER_BOLT_PCD, WOOFER_BOLT_D, WOOFER_BOLTS = 219.0, 4.3, 8
WOOFER_BEHIND_FLANGE = 80.7             # the flange's back to the motor's back
WOOFER_MOTOR = ((57.0, 5.1), (60.0, 20.0), (57.0, 6.1))   # (radius, length) from the back: back plate, magnet, top plate
WOOFER_VENT_R = 16.55
WOOFER_BASKET_R = 99.0
WOOFER_CONE = dict(r_dustcap=28.0, dustcap_behind_face=20.07, r_at_face=67.8)   # the cone's dish, the baffle face = flange's back
# Fixing (design §4): M4 T-nuts pressed in from behind (flange at most Ø16, barrel in a Ø5.6 hole through the baffle),
# M4 x 30 screws; SB's model puts the 8 holes at 0, 45, 90 ... deg, so the woofer is turned 22.5 deg on its axis: no hole
# on the level line (there a T-nut's flange would reach the side panel's edge, x 112) and every hole at least 29 mm from
# the guard's sockets. No chamfer on the cut-out's back edge (the build plan's air relief): the T-nuts' flanges sit there.
WOOFER_BOLT_ROT = 22.5
TNUT = dict(thread='M4', hole_d=5.6, flange_d=16.0, barrel=8.0)   # hole: McMaster's M4 four-prong tee nut (5.6); measure yours


def woofer_displacement_l() -> dict:
    """Air the woofer takes from the box (+) or gives to it (-), in litres. Inside the box (behind the baffle's inner face):
    the motor less its vent, and the basket's arms (estimate). In the baffle's cut-out: the air there behind the cone is the
    box's, so the cut-out gives air, less the cone's dish (a frustum from the dust cap, r 28 at 20.1 mm behind the flange's
    back, to r 67.8 at the baffle face, read from the 3D model) and the basket's rim in it (estimate)."""
    motor = sum(math.pi * r * r * l for r, l in WOOFER_MOTOR) - math.pi * WOOFER_VENT_R ** 2 * sum(l for _, l in WOOFER_MOTOR)
    arms = 40e3                                                       # estimate: arms, spider, terminals, 40 cm3
    hole = math.pi * (WOOFER_CUTOUT_D / 2) ** 2 * TB
    h = WOOFER_CONE['dustcap_behind_face']
    r1, r2 = WOOFER_CONE['r_dustcap'], WOOFER_CONE['r_at_face']
    dish = math.pi * h / 3 * (r1 * r1 + r1 * r2 + r2 * r2)
    rim = 40e3                                                        # estimate: the basket's rim and arms in the cut-out
    net = (motor + arms - (hole - dish - rim)) * 1e-6
    return dict(motor_l=round(motor * 1e-6, 3), arms_l=0.04, cutout_l=round(hole * 1e-6, 3), cone_dish_l=round(dish * 1e-6, 3),
                rim_l=0.04, net_l=round(net, 3))


# ---------------------------------------------------------------- the radiators (2x SB20PFCR-00, one per side panel, facing)
# datasheets/passive_radiators.json: frame Ø218, flange 6.5, 62.7 overall of which 15.3 stands proud of the panel
# (box/build_guards.py RAD_PROUD), basket drawn Ø187 (no cut-out given), 8 holes Ø4.3 on Ø207, Xmech 11 mm, the added
# mass bolted at the rear (M6).
RAD_FRAME_D, RAD_CUTOUT_D, RAD_BASKET_D = 218.0, 190.0, 187.0
RAD_BOLT_PCD, RAD_BOLT_D, RAD_BOLTS = 207.0, 4.3, 8
RAD_BEHIND_OUTER = 62.7 - 15.3           # 47.4 behind the panel's outer face
RAD_XMECH, RAD_MASS_DEPTH = 11.0, 10.0   # inward travel; the added mass's stack at the rear (M6 bolt + washers, estimate)
RAD_KEEP_R = RAD_CUTOUT_D / 2 + 10.0     # inside: nothing within this of the radiator's axis on the panel
RAD_BOLT_ROT = 22.5                      # as the woofer: M4 T-nuts from inside, holes midway between the guard's sockets (45 deg)


def radiator_reach() -> float:
    """how far the radiator, its travel and its mass reach in from the side panel's inner face"""
    return RAD_BEHIND_OUTER - T + RAD_XMECH + RAD_MASS_DEPTH


def radiator_displacement_l() -> dict:
    """per radiator. The flat cone sits about level with the flange (its surround stands 8.8 mm above the flange): the
    cut-out through the 19 mm panel is the box's air, less the basket, spider and mass inside (estimate, 0.12 L). Where
    the cone sits is not on the sheet: if it sat 8 mm deeper the radiator would give 0.2 L less (stated in the design)."""
    hole = math.pi * (RAD_CUTOUT_D / 2) ** 2 * T * 1e-6
    return dict(cutout_l=round(hole, 3), parts_l=0.12, net_l=round(0.12 - hole, 3))


# ---------------------------------------------------------------- braces: two window frames (design §3)
BRACE_T = T
BRACE_RAIL = 35.0                       # rail width: the window 154 x 250 (54 % open)
BRACE_CORNER_R = 6.0                    # the window's corners: a 12 mm straight bit
BRACE_CLEAR = 6.0                       # to the woofer's cut-out, the radiators' keep-out
WIRE_HOLE_D = 10.0                      # through each brace's back rail, for the binding posts' wires


TNUT_BRACE_CLEAR = 2.0                  # the woofer's lowest T-nut flanges above the upper brace (review 2026-12-24: they overlapped it)
# The upper brace's top face, below the box top: a number of its own (spec 2026-12-24-q-head-design.md, section 7). It sat just under
# the woofer's cut-out and lowest T-nuts (upper_brace_top(), 303.5 with the woofer 192 under the top); following the woofer up to 137
# would have pulled the brace, the radiators and the lower brace up with it, Board W into the brace and the heat sink out of the
# side's top section. problems() checks that the woofer's cut-out and T-nuts stay above it
UPPER_BRACE_TOP = 303.5


def lowest_woofer_tnut_flange_z() -> float:
    lows = [WOOFER_Z + WOOFER_BOLT_PCD / 2 * math.cos(math.radians(WOOFER_BOLT_ROT + 360.0 * k / WOOFER_BOLTS)) for k in range(WOOFER_BOLTS)]
    return min(lows) - TNUT['flange_d'] / 2


def braces() -> list:
    """(name, z of the top face, z of the bottom face) in head coordinates. The upper brace UPPER_BRACE_TOP under the top; the
    radiators' centres one keep-out radius below it; the lower brace one keep-out radius below them."""
    top_u = ZT - UPPER_BRACE_TOP
    upper = ('upper', top_u, top_u - BRACE_T)
    top_l = radiator_z() - RAD_KEEP_R - BRACE_CLEAR
    lower = ('lower', top_l, top_l - BRACE_T)
    return [upper, lower]


def radiator_z() -> float:
    return ZT - UPPER_BRACE_TOP - BRACE_T - BRACE_CLEAR - RAD_KEEP_R


RADIATOR_Y = Y0 + TB + ID / 2           # the side panels' middle


def brace_window() -> tuple:
    return IW - 2 * BRACE_RAIL, ID - 2 * BRACE_RAIL


def brace_volume_l() -> float:
    ww, wd = brace_window()
    window = ww * wd - (4 - math.pi) * BRACE_CORNER_R ** 2
    return (IW * ID - window) * BRACE_T * 1e-6


# ---------------------------------------------------------------- the upper front corners: cut, each on a backing block (spec §6)
# Spec 2026-12-24-q-head-design.md, section 6 (owner, 2026-12-24: "a chamfer like that", "on the upper part of the box", then a
# sketch: 45 degrees, about 80 across the top and 80 down the side). In each upper front corner the plane through
# (+-(W/2 - 80), Y0, ZT), (+-W/2, Y0, ZT - 80) and (+-W/2, Y0 + 80, ZT); head/layout.py corner_cut holds it, for the head and the box
# alike. It would open the box: its plane passes 11.5 mm inside the box's inner corner (19 side, 22 baffle, 19 top). So each upper front
# inner corner first gets a backing block, two 19 mm squares glued together and into the corner against the top, the baffle and the
# side (the BoW build plan's strip glued behind its 45-degree cuts, made a block for a three-way corner). 40 square: 60, as the
# floor's corner blocks, would reach over the woofer's cut-out and onto its top T-nuts' flanges.
CUT_LEG = L.CORNER_CUT
CUT_BLOCK = dict(size=40.0, layers=2, t=T)
CUT_BLOCKS = [dict(side=s, x=tuple(sorted((s * (IW / 2 - CUT_BLOCK['size']), s * IW / 2))),
                   y=(Y0 + TB, Y0 + TB + CUT_BLOCK['size']), z=(ZT - T - CUT_BLOCK['layers'] * CUT_BLOCK['t'], ZT - T),
                   layers=CUT_BLOCK['layers']) for s in (-1, 1)]     # each in its inner corner: the ledger relies on that
CUT_FRAME_MIN, CUT_MDF_MIN, CUT_BLOCK_CLEAR = 15.0, 10.0, 4.0        # mm: spec section 6 and check 7


def cut_triangle(side: int) -> tuple:
    """the cut face's three corners on the box's outside (head coordinates): on the top's front edge, on the side's front edge, on the
    top's side edge. side: -1 (left, seen from the front) or +1"""
    s, c = float(side), CUT_LEG
    return (s * (W / 2 - c), Y0, ZT), (s * W / 2, Y0, ZT - c), (s * W / 2, Y0 + c, ZT)


def cut_to_woofer_frame() -> float:
    """the corner cuts' least distance to the woofer's frame (Ø234), on the baffle face: from each cut's front edge (top front edge
    to side front edge) to the frame's circle"""
    out = []
    for s in (-1, 1):
        (ax, _, az), (bx, _, bz), _ = cut_triangle(s)
        ex, ez = bx - ax, bz - az
        t = max(0.0, min(1.0, ((WOOFER_X - ax) * ex + (WOOFER_Z - az) * ez) / (ex * ex + ez * ez)))
        out.append(math.hypot(WOOFER_X - ax - t * ex, WOOFER_Z - az - t * ez) - WOOFER_FRAME_D / 2)
    return min(out)


def _rect_to_point(x0, x1, z0, z1, x, z) -> float:
    return math.hypot(max(x0 - x, 0.0, x - x1), max(z0 - z, 0.0, z - z1))


def cut_block_clearances() -> dict:
    """the backing blocks' least distance, on the baffle's inner face where they are glued, to the woofer's cut-out (Ø205) and to its
    T-nuts' flanges (Ø16, pressed in from behind)"""
    nuts = [h for h in holes() if 'woofer screw' in h.what]
    cut, tn = [], []
    for b in CUT_BLOCKS:
        r = (*b['x'], *b['z'])
        cut.append(_rect_to_point(*r, WOOFER_X, WOOFER_Z) - WOOFER_CUTOUT_D / 2)
        tn += [_rect_to_point(*r, h.x, h.z) - TNUT['flange_d'] / 2 for h in nuts]
    return dict(cutout_mm=min(cut), tnut_flanges_mm=min(tn))


PANEL_AXIS = dict(top=2, bottom=2, baffle=1, back=1, side_left=0, side_right=0)   # each panel's thickness runs along x (0), y or z
OUTER_IS_HI = dict(top=True, bottom=False, baffle=False, back=True, side_left=False, side_right=True)


def hole_span(h, margin: float = 0.0) -> tuple:
    """a hole's extent through its panel (a0, a1), along the panel's axis (PANEL_AXIS): a through hole the panel's thickness, a
    blind one its depth from the face it is drilled from; margin past the faces it opens on (the 3D model's cutters take 1 mm)"""
    p = {q.name: q for q in panels()}[h.panel]
    k = PANEL_AXIS[h.panel]
    lo = (p.x0, p.y0, p.z0)[k]
    hi = lo + (p.dx, p.dy, p.dz)[k]
    if not h.depth:
        return lo - margin, hi + margin
    if (h.face == 'outer') == OUTER_IS_HI[h.panel]:
        return hi - h.depth, hi + margin
    return lo - margin, lo + h.depth


def face_rect(panel: str, face: str = 'outer') -> list:
    """a panel's face as four corners in head coordinates (counter-clockwise or not: the drawings only fill it)"""
    p = {q.name: q for q in panels()}[panel]
    k = PANEL_AXIS[panel]
    lo, hi = (p.x0, p.y0, p.z0), (p.x0 + p.dx, p.y0 + p.dy, p.z0 + p.dz)
    at = hi[k] if (face == 'outer') == OUTER_IS_HI[panel] else lo[k]
    i, j = [m for m in range(3) if m != k]
    out = []
    for a, b in ((lo[i], lo[j]), (hi[i], lo[j]), (hi[i], hi[j]), (lo[i], hi[j])):
        q = [at] * 3
        q[i], q[j] = a, b
        out.append(tuple(q))
    return out


def cut_off(poly, side: int) -> list:
    """the part of a flat polygon (head coordinates) that the corner cut on side takes off: the polygon clipped to beyond the cut's
    plane (Sutherland and Hodgman's polygon clipping, 1974, against one plane); [] where the cut does not reach it"""
    n, d = L.corner_cut(side, W)
    f = [float(n @ np.array(q)) - d for q in poly]
    out = []
    for k, a in enumerate(poly):
        b, fa, fb = poly[(k + 1) % len(poly)], f[k], f[(k + 1) % len(poly)]
        if fa > 0:
            out.append(tuple(a))
        if (fa > 0) != (fb > 0):
            t = fa / (fa - fb)
            out.append(tuple(a[m] + t * (b[m] - a[m]) for m in range(3)))
    return out


def _ray_box(O, u, lo, hi) -> tuple:
    """rays O + t u (O: (n, 3); u: no zero component) against the box lo..hi: (t0, t1) for each, t0 > t1 where it misses (the slab
    method, Kay and Kajiya 1986)"""
    a, b = (np.asarray(lo) - O) / u, (np.asarray(hi) - O) / u
    return np.minimum(a, b).max(axis=1), np.maximum(a, b).min(axis=1)


def _ray_cylinder(O, u, k, c, r, a0, a1) -> tuple:
    """rays O + t u against the cylinder of radius r round the line through c along axis k, from a0 to a1 along it: (t0, t1)"""
    i, j = [m for m in range(3) if m != k]
    px, pz = O[:, i] - c[i], O[:, j] - c[j]
    qa = u[i] ** 2 + u[j] ** 2
    qb = 2.0 * (px * u[i] + pz * u[j])
    disc = qb * qb - 4.0 * qa * (px * px + pz * pz - r * r)
    sq = np.sqrt(np.maximum(disc, 0.0))
    t0 = np.where(disc >= 0, (-qb - sq) / (2.0 * qa), np.inf)
    t1 = np.where(disc >= 0, (-qb + sq) / (2.0 * qa), -np.inf)
    s0, s1 = (a0 - O[:, k]) / u[k], (a1 - O[:, k]) / u[k]
    return np.maximum(t0, np.minimum(s0, s1)), np.minimum(t1, np.maximum(s0, s1))


def _mdf_depth(P, side: int):
    """for points P (n, 3) on a cut face: the MDF behind each, square to the cut. A ray from each along the cut's inward normal walks
    out of the union of the panels and the backing blocks (each step to the far face of a box it is in); the first hole of a panel it
    meets, if sooner, ends it there"""
    n, _ = L.corner_cut(side, W)
    u = -np.asarray(n, float)
    boxes = [((p.x0, p.y0, p.z0), (p.x0 + p.dx, p.y0 + p.dy, p.z0 + p.dz)) for p in panels()]
    boxes += [tuple(zip(b['x'], b['y'], b['z'])) for b in CUT_BLOCKS]
    spans = [_ray_box(P, u, lo, hi) for lo, hi in boxes]
    t = np.zeros(len(P))
    for _ in range(len(spans)):                       # convex boxes: each is left at most once, so this many steps suffice
        nxt = t
        for t0, t1 in spans:
            nxt = np.where((t0 <= t + 1e-9) & (t1 > t + 1e-9), np.maximum(nxt, t1), nxt)
        if np.array_equal(nxt, t):
            break
        t = nxt
    for h in holes():
        t0, t1 = _ray_cylinder(P, u, PANEL_AXIS[h.panel], (h.x, h.y, h.z), h.d / 2, *hole_span(h))
        hit = (t0 <= t1) & (t1 > 0)
        t = np.where(hit, np.minimum(t, np.maximum(t0, 0.0)), t)
    return t


def mdf_behind_cut(side: int = 0) -> float:
    """the least MDF behind a cut face, measured square to it (spec section 6: 10 mm or more everywhere), sampled on the cut's
    triangle: a grid of 60 steps along each edge, then three finer grids round every sample that could hide a lesser value (the depth
    changes at most sqrt(2) mm per mm along the face where it leaves through a panel's or block's face; the grids end about 0.03 mm
    apart). side 0: the less of the two corners"""
    if not side:
        return min(mdf_behind_cut(-1), mdf_behind_cut(1))
    a, b, c = (np.array(v, float) for v in cut_triangle(side))
    m = 60
    ab = np.array([(i / m, j / m) for i in range(m + 1) for j in range(m + 1 - i)])
    step = 1.0 / m
    reach = math.sqrt(2.0) * CUT_LEG * math.sqrt(2.0) * step / math.sqrt(3.0)   # slope x the farthest a face point lies from the grid
    best = math.inf
    for level in range(4):
        d = _mdf_depth(a + ab[:, :1] * (b - a) + ab[:, 1:] * (c - a), side)
        best = min(best, float(d.min()))
        if level == 3:
            break
        g = np.linspace(-step, step, 9)
        ab = (ab[d <= best + 2.0 * reach][:, None, :] + np.stack(np.meshgrid(g, g), -1).reshape(1, -1, 2)).reshape(-1, 2)
        ab = np.clip(ab, 0.0, 1.0)
        s = ab.sum(axis=1)
        ab[s > 1.0] /= s[s > 1.0, None]                # onto the face's edge
        ab = np.unique(np.round(ab, 9), axis=0)
        step, reach = step / 4.0, reach / 4.0
    return best


# ---------------------------------------------------------------- the crossover board and the hot resistor (design §6)
# The board stands on the back panel's inner face above the upper brace, straight behind the woofer: it goes in and is
# screwed down through the woofer's cut-out. Sizes from analysis/parts_bom.json when present (box/build_board.py);
# these are the fall-back bounds the box is checked against.
# The crossover: two printed boards (board_layout.py has the parts on them), on the back panel's inner face above the
# upper brace, the coax's (C) above the woofer's (W); each passes the woofer's cut-out with its parts on, for service.
BOARD = dict(t=4.0, rim_h=8.0, parts_h=70.0)          # plate, ribs under it, the tallest part allowed off it
BOARDS = {'W': dict(title='WOOFER', size=(210.0, 106.0), top_below_inner_top=170.5),
          'C': dict(title='COAX', size=(210.0, 144.0), top_below_inner_top=15.0)}
for _b in BOARDS.values():          # placed from the top, so a change of height leaves them where they are
    _b['bottom_from_bottom'] = H - T - _b['top_below_inner_top'] - _b['size'][1]
# Feet (owner: "feet connected to the enclosure board with antivibration screw-through pads", the M3 x 6.6 grommets:
# OD 6, top flange 2, groove 1.6 at Ø3.8, lower flange 3): each foot a printed tube standing under the board, its floor a
# 1.6 mm tab with a Ø3.8 hole that the grommet snaps into; the grommet's lower flange on the MDF; an M3 screw from above,
# through a hole in the board, the tube and the grommet, into the MDF.
GROMMET = dict(od=6.0, top=2.0, groove=1.6, groove_d=3.8, lower=3.0)
FOOT = dict(tube_od=12.0, tube_id=8.0, above_tab=12.0, inset=10.0)
BOARD_FEET_STANDOFF = GROMMET['lower'] + GROMMET['groove'] + FOOT['above_tab']   # MDF to the board's underside


def board_box(name) -> dict:
    """head coordinates of a board's outline on the back panel's inner face and of the space its parts may take"""
    w, h = BOARDS[name]['size']
    yb = Y0 + D - T
    z0 = ZB + BOARDS[name]['bottom_from_bottom']
    return dict(x0=-w / 2, x1=w / 2, z0=z0, z1=z0 + h, y_back=yb,
                y_front=yb - BOARD_FEET_STANDOFF - BOARD['t'] - BOARD['parts_h'])


def board_feet() -> list:
    """(board, x, z) in head coordinates: the four feet of each board, their screws into the back panel"""
    i, out = FOOT['inset'], []
    for n in BOARDS:
        bb = board_box(n)
        out += [(n, x, z) for z in (bb['z0'] + i, bb['z1'] - i) for x in (bb['x0'] + i, bb['x1'] - i)]
    return out


HEATSINK = dict(w=140.0, h=150.0, t=3.0, standoff=10.0, side='right', from_front=140.0, centre_below_top=170.0)


# ---------------------------------------------------------------- holes in the panels
class Hole(NamedTuple):
    panel: str
    what: str
    d: float            # diameter
    depth: float        # 0 = through
    x: float            # head coordinates of the hole's centre on the panel's outer face (or inner face: `face`)
    y: float
    z: float
    face: str = 'outer'


POST_SPACING, POST_HOLE_D, POST_FROM_BOTTOM = 25.0, 4.5, 100.0   # owner: two 4.5 mm holes; spacing and height my calls
POST_STUD, POST_INSIDE = 32.0, 32.0 - T                           # the posts' stud (owner's picture): 13 mm inside
# Feet. The owner's choice of 2026-12-25 (replacing the Preffair SP1500 spike cones of 2026-12-24): "design 3d printed
# loudspeaker feet that go screwed to the bottom with an M8 with metal thread insertions into the mdf. The feet bottom to be
# designed to rest on two quarter moon gel pads"; "quarter moon = bean"; of the two shapes offered, "pedestal". Spec
# docs/superpowers/specs/2026-12-25-printed-feet-design.md, 5.1-5.4; the Blender builder is box/build_feet.py. Per foot: two of
# the head's bean gel pads (head/layout.py: BEAN_L, BEAN_W, BEAN_WAIST, PAD_T) in pockets (outline + PAD_CLEAR, `pocket` deep, so
# a pad stands `pad_out` out), a pedestal of PETG with a round top `top_d` across against the box, and one ISO 4762 M8 bolt on a
# DIN 9021 washer up through a Ø25 counterbore into the E-nut. The bolt is tightened by torque only (1.5 Nm, medium threadlocker:
# printed plastic under a constant squeeze creeps), and a steel dowel pin (ISO 8734 Ø6 x 16, `pin_offset` behind the bolt, 8 deep
# in the foot's top, 8 in the MDF) keeps the foot from turning: the tilt is built into its top face. The foot's height `h_back` is
# along the bolt's axis; with a pad's `pad_out` the box stands stand_h() = 30.0 above the floor at the back feet, as the box's 771
# had assumed. The front feet are taller by the tilt (tilt_front_out()). Inserts: zinc M8 E-nuts 20 long in Ø11 holes
# (Accu-Components and McMaster give 11 for M8 x 20), over the corner blocks (two glued 19 mm MDF squares 60 x 60 in each inner
# corner, the owner's of 2026-12-23, kept on 2026-12-24); past the E-nut a Ø9 bore 32 deep for the bolt's tip (a drill point is
# 0.3 d deep). Centres 51 mm from the side faces (spec 5.4: 2 mm inboard of the blocks' centres), front to back on the corner
# blocks' centres. core_d: the slicer's solid cylinder round the bolt (the counterbore plus 2 mm each side).
FEET = dict(model='printed pedestal, PETG', pad='bean gel pad (head/layout.py)', pads_per_foot=2, pad_gap_ends=14.5,
            pocket=1.0, h_back=29.0, top_d=60.0, wall=2.0,
            cbore_d=25.0, cbore_depth=11.25, hole_d=8.5,
            bolt='ISO 4762 M8', bolt_head_d=13.0, bolt_head_h=8.0, washer='DIN 9021 M8', washer_d=24.0, washer_t=2.0,
            bolt_back_l=40.0, bolt_front_l=50.0, torque_nm=1.5, core_d=29.0,
            pin='ISO 8734 6 x 16', pin_d=6.0, pin_l=16.0, pin_in_foot=8.0, pin_offset=20.0,
            pin_hole_foot_d=6.1, pin_hole_mdf_d=6.5, pin_hole_mdf_depth=11.0,     # 9 until the final review: no room for the point
            enut_l=20.0, enut_drill=11.0, bore_d=9.0, bore_depth=32.0)
FEET['pad_out'] = L.PAD_T - FEET['pocket']   # a pad's stand-out, derived: the squash recipe (guide, section 12) edits pocket and h_back
FOOT_FROM_SIDE = 51.0                 # foot centre to the box's side face (spec 5.4, 2026-12-25; the cones' was 28)
TILT_DEG = 2.0                        # owner, 2026-12-24: backward; since 2026-12-25 built into the feet (the front ones taller)
TWEETER_ABOVE_FLOOR = 906.0           # owner, 2026-12-24: "tweeter stays at 906mm"
CORNER_BLOCK = dict(size=60.0, layers=2, t=19.0)                    # per inner corner of the floor, glued before assembly
STUD_INSERT_D, STUD_INSERT_DEPTH = 8.5, 15.0                         # the head's M6 E-nuts (head/README: at most 15 deep)


def corner_blocks_xy() -> list:
    """(x, y) of the four corner blocks' centres, each block in an inner corner of the floor"""
    c = CORNER_BLOCK['size'] / 2
    return [(sx * (IW / 2 - c), y) for sx in (-1, 1) for y in (Y0 + TB + c, Y0 + D - T - c)]


def feet_xy() -> list:
    """(x, y) of the four feet, in the order of corner_blocks_xy(): FOOT_FROM_SIDE from the side faces; front to back on
    the corner blocks' centres"""
    return [((W / 2 - FOOT_FROM_SIDE) * (1 if x > 0 else -1), y) for x, y in corner_blocks_xy()]


def feet_span() -> float:
    """front to back, centre to centre"""
    ys = sorted({y for _, y in feet_xy()})
    return ys[-1] - ys[0]


def tilt_front_out() -> float:
    """how much taller a front foot is than a back foot, for TILT_DEG backward (the tilt is built into the feet)"""
    return feet_span() * math.tan(math.radians(TILT_DEG))


def foot_h(front: bool) -> float:
    """a foot's height from its bottom face to its top face, along the bolt's axis"""
    return FEET['h_back'] + (tilt_front_out() if front else 0.0)


def stand_h() -> float:
    """the box's underside above the floor at the back feet: the foot and the pads' stand-out"""
    return FEET['h_back'] + FEET['pad_out']


def bolt_past_foot(front: bool) -> float:
    """what a foot's bolt has beyond the plastic: its length less the washer less the plastic above the counterbore's seat"""
    bolt = FEET['bolt_front_l'] if front else FEET['bolt_back_l']
    return bolt - FEET['washer_t'] - (foot_h(front) - FEET['cbore_depth'])


def pin_xy() -> list:
    """(x, y) of the four turn-stop pins at the box's underside, in feet_xy() order, pin_offset behind each foot's bolt"""
    return [(x, y + FEET['pin_offset']) for x, y in feet_xy()]


def foot_tip_x() -> float:
    """the pads' outer end across the box: where the speaker tips sideways"""
    return abs(feet_xy()[0][0]) + L.BEAN_L / 2


def pocket_wall() -> float:
    """plastic between the counterbore and a pocket at the waist: half of what is left of the gap between the beans' waists"""
    return (FEET['pad_gap_ends'] + 2 * (L.BEAN_W - L.BEAN_WAIST) - 2 * L.PAD_CLEAR - FEET['cbore_d']) / 2


def bolt_head_inside() -> float:
    """the bolt head's rim to the bottom face at its nearest, the bottom face leaning TILT_DEG to the counterbore's seat"""
    return (FEET['cbore_depth'] - FEET['washer_t'] - FEET['bolt_head_h']
            - FEET['bolt_head_d'] / 2 * math.tan(math.radians(TILT_DEG)))


def tweeter_above_floor(h: float = None, stand: float = None) -> float:
    """the tweeter's centre above the floor, tilted: the coax's axis (layout.Z4) at its flange front (es.DRIVER_FRONT_Y),
    the box of height h with its underside `stand` above the floor at the back feet (the foot and the pads' stand-out:
    stand_h(), 30), leaning back TILT_DEG about the back feet's contact"""
    h = H if h is None else h
    stand = stand_h() if stand is None else stand
    y_back = max(y for _, y in feet_xy())
    up = L.Z4 - ZT + h + stand                               # untilted, above the floor
    ahead = y_back - L.es.DRIVER_FRONT_Y                     # in front of the back feet
    t = math.radians(TILT_DEG)
    return up * math.cos(t) + ahead * math.sin(t)


def height_for_tweeter(target: float = TWEETER_ABOVE_FLOOR, stand: float = None) -> float:
    """the box height that puts the tweeter's centre at target above the floor, the box's underside `stand` above the floor at
    the back feet (stand_h() if not given)"""
    return H + (target - tweeter_above_floor(H, stand)) / math.cos(math.radians(TILT_DEG))
GUIDE_LIP_D = L.CABLE_GUIDE['lip_d']


def holes() -> list:
    out = []
    # top: the head's four studs (M6 inserts, drilled through CH_DrillGuide after assembly) and the cable hole
    for x, y in L.STUDS:
        out.append(Hole('top', 'M6 E-nut for a head stud (drill through CH_DrillGuide)', STUD_INSERT_D, STUD_INSERT_DEPTH, x, y, ZT))
    cx, cy = L.CABLE_HOLE
    out.append(Hole('top', 'cable hole (the two coax cords; a printed guide glued on each face)', L.CABLE_HOLE_D, 0.0, cx, cy, ZT))
    # baffle: the woofer's cut-out, its 8 inserts (marked from the woofer), the T guard's 3 sockets
    out.append(Hole('baffle', 'woofer cut-out', WOOFER_CUTOUT_D, 0.0, WOOFER_X, Y0, WOOFER_Z))
    for k in range(WOOFER_BOLTS):
        a = math.radians(WOOFER_BOLT_ROT + 360.0 * k / WOOFER_BOLTS)
        out.append(Hole('baffle', 'woofer screw: M4 T-nut pressed in from behind', TNUT['hole_d'], 0.0,
                        WOOFER_X + WOOFER_BOLT_PCD / 2 * math.sin(a), Y0, WOOFER_Z + WOOFER_BOLT_PCD / 2 * math.cos(a)))
    g = guards()
    for x, z in g['woofer']:
        out.append(Hole('baffle', 'socket for the woofer guard (drill through BX_WooferTemplate)', g['hole_d'], g['hole_depth'], x, Y0, z))
    # sides: each radiator's cut-out and the X guard's 4 sockets
    for side, sx in (('side_left', -1), ('side_right', 1)):
        xs = sx * W / 2
        out.append(Hole(side, 'radiator cut-out', RAD_CUTOUT_D, 0.0, xs, RADIATOR_Y, radiator_z()))
        for k in range(RAD_BOLTS):
            a = math.radians(RAD_BOLT_ROT + 360.0 * k / RAD_BOLTS)
            out.append(Hole(side, 'radiator screw: M4 T-nut pressed in from inside', TNUT['hole_d'], 0.0, xs,
                            RADIATOR_Y + RAD_BOLT_PCD / 2 * math.sin(a), radiator_z() + RAD_BOLT_PCD / 2 * math.cos(a)))
        for dy, dz in g['radiator']:
            out.append(Hole(side, 'socket for the radiator guard (drill through BX_RadiatorTemplate)', g['hole_d'], g['hole_depth'],
                            xs, RADIATOR_Y + dy, radiator_z() + dz))       # the X is symmetric: which offset runs along Y is moot
    # back: the binding posts (red, + on the right seen from behind = on the left seen from the front)
    for sx in (-1, 1):
        out.append(Hole('back', 'binding post', POST_HOLE_D, 0.0, sx * POST_SPACING / 2, Y0 + D, ZB + POST_FROM_BOTTOM))
    # back, inner face: the crossover board's four feet (M3 screws through the grommets, pilot Ø2.5 x 12)
    for n, x, z in board_feet():
        out.append(Hole('back', 'board %s foot: 3.0 x 20 screw through a grommet' % n, 2.0, 14.0, x, Y0 + D - T, z, 'inner'))
    # right side, inner face: the hot resistor's plate, four screws through 10 mm spacers (pilot Ø3 x 12)
    hx = W / 2 - T
    for dy in (-1, 1):
        for dz in (-1, 1):
            out.append(Hole('side_right', 'heat sink plate: 4 x 25 screw through a 10 mm spacer', 3.0, 12.0, hx,
                            Y0 + HEATSINK['from_front'] + dy * (HEATSINK['w'] / 2 - 10), ZT - HEATSINK['centre_below_top'] + dz * (HEATSINK['h'] / 2 - 10), 'inner'))
    # bottom: the four feet - the E-nut's hole, the bore past it for the bolt's tip, the turn-stop pin's hole behind
    for x, y in feet_xy():
        out.append(Hole('bottom', 'foot: bore past the E-nut, into the corner block', FEET['bore_d'], FEET['bore_depth'], x, y, ZB))
        out.append(Hole('bottom', 'foot: M8 E-nut 20 long, flush', FEET['enut_drill'], FEET['enut_l'], x, y, ZB))
    for x, y in pin_xy():
        out.append(Hole('bottom', 'foot: turn-stop pin, Ø6 x 16 steel dowel', FEET['pin_hole_mdf_d'], FEET['pin_hole_mdf_depth'], x, y, ZB))
    return out


def guards() -> dict:
    """the guards' socket positions (box/guards_report.json, written by box/build_guards.py): the woofer's in head (x, z),
    the radiator's as offsets (along Y, along Z) from its centre"""
    with open(os.path.join(HERE, 'guards_report.json'), encoding='utf-8') as fh:
        r = json.load(fh)
    return dict(woofer=[tuple(p) for p in r['woofer']['anchors_xz']], radiator=[tuple(p) for p in r['radiator']['anchors_xy']],
                hole_d=r['socket']['hole_d'], hole_depth=r['socket']['hole_depth'], woofer_anchor_r=r['woofer']['anchor_r'],
                flange_d=r['socket']['flange_d'])


GUARD_FRAME_MIN = 0.4                   # the woofer guard's socket flanges off its frame: build_guards ANCHOR_GAP leaves 0.5, its report
                                        # gives the positions to 0.001 mm


def guard_socket_clearances() -> dict:
    """the woofer guard's sockets (guards_report.json) against the woofer as placed here, on the baffle face: their flanges off its
    frame (Ø234), their holes off its cut-out (Ø205), and the most any stands off the guard's anchor circle round the woofer's centre.
    A report written for another woofer position fails here (ruling R33: the woofer moved up 55 mm and the old report's sockets sat
    on its frame)"""
    g = guards()
    r = [math.hypot(x - WOOFER_X, z - WOOFER_Z) for x, z in g['woofer']]
    return dict(frame_mm=min(r) - WOOFER_FRAME_D / 2 - g['flange_d'] / 2, cutout_mm=min(r) - WOOFER_CUTOUT_D / 2 - g['hole_d'] / 2,
                off_circle_mm=max(abs(v - g['woofer_anchor_r']) for v in r))


# ---------------------------------------------------------------- screws (clamps while the glue sets; design §2)
SCREW = dict(size='4.0 x 50 chipboard screw, countersunk', pilot=3.0, clearance=4.5, edge=40.0, pitch=150.0)


def uncut_along(origin, direction, length: float) -> tuple:
    """(lo, hi): the stretch of the line origin + p direction, 0 <= p <= length, that both corner cuts leave"""
    lo, hi = 0.0, length
    for s in (-1, 1):
        n, d = L.corner_cut(s, W)
        f0, f1 = float(n @ np.array(origin, float)) - d, float(n @ np.array(direction, float))
        if f1 > 1e-12:
            hi = min(hi, -f0 / f1)
        elif f1 < -1e-12:
            lo = max(lo, -f0 / f1)
        elif f0 > 0:
            return 0.0, 0.0
    return lo, hi


def screw_rows() -> list:
    """(panel screwed through, panel screwed into, along, positions along the joint from its start) - the plan the
    drawings show. Each screw sits on the middle of the receiving edge's thickness. Where a corner cut crosses a row's line on the
    face the screws go in from, the joint ends at the cut: the screws keep the same SCREW['edge'] from it, so none is sawn through
    (a screw runs into the box from its head, away from the cut, so the head is its nearest point to it)"""
    rows = []

    def spaced(length, line):
        lo, hi = uncut_along(*line, length)
        a, b = lo + SCREW['edge'], hi - SCREW['edge']
        n = max(2, int(math.ceil((b - a) / SCREW['pitch'])) + 1)
        step = (b - a) / (n - 1)
        return [round(a + i * step, 1) for i in range(n)]

    for cap, zf in (('top', ZT), ('bottom', ZB)):                     # each row's line on the cap's outer face
        rows.append((cap, 'baffle', 'width', spaced(W, ((-W / 2, Y0 + TB / 2, zf), (1, 0, 0)))))
        rows.append((cap, 'back', 'width', spaced(W, ((-W / 2, Y0 + D - T / 2, zf), (1, 0, 0)))))
        rows.append((cap, 'side_left', 'depth', spaced(ID, ((-W / 2 + T / 2, Y0 + TB, zf), (0, 1, 0)))))
        rows.append((cap, 'side_right', 'depth', spaced(ID, ((W / 2 - T / 2, Y0 + TB, zf), (0, 1, 0)))))
    for face, yf in (('baffle', Y0), ('back', Y0 + D)):
        rows.append((face, 'side_left', 'height', spaced(IH, ((-W / 2 + T / 2, yf, ZB + T), (0, 0, 1)))))
        rows.append((face, 'side_right', 'height', spaced(IH, ((W / 2 - T / 2, yf, ZB + T), (0, 0, 1)))))
    # the braces: glued on all four edges, pulled tight by two screws through each side and two through the back (none
    # through the baffle, the show face: glue and clamps there). Positions along the brace's edge, at its mid-thickness.
    for brace in ('upper', 'lower'):
        for side in ('side_left', 'side_right'):
            rows.append((side, 'brace_' + brace, 'depth', [SCREW['edge'], ID - SCREW['edge']]))
        rows.append(('back', 'brace_' + brace, 'width', [SCREW['edge'], IW - SCREW['edge']]))
    return rows


# ---------------------------------------------------------------- volume
def _corner_in_box(a: float, sizes) -> float:
    """the volume of the corner {u, v, w >= 0, u + v + w <= a} that lies in the box [0, A] x [0, B] x [0, C] at its corner:
    inclusion-exclusion over the box's three far faces, sum over subsets S of (-1)^|S| max(0, a - sum S)^3 / 6 (the formula for the
    distribution of a sum of uniform variables; Barrow and Smith, 1979)"""
    out = 0.0
    for k in range(8):
        sub = [s for i, s in enumerate(sizes) if k >> i & 1]
        out += (-1) ** len(sub) * max(0.0, a - sum(sub)) ** 3 / 6.0
    return out


def cut_corners_l() -> float:
    """the air the two corner cuts and their backing blocks take, litres: per corner the block, plus the corner of the inside the
    cut's plane takes off (a tetrahedron, legs sqrt(3) x the inside corner's distance behind the plane), less the part of it in the
    block. The block sits in the inside corner, so both are corners of the same (u, v, w) frame"""
    out = 0.0
    for b in CUT_BLOCKS:
        n, d = L.corner_cut(b['side'], W)
        a = math.sqrt(3.0) * max(0.0, float(n @ np.array((b['side'] * IW / 2, Y0 + TB, ZT - T))) - d)
        size = (b['x'][1] - b['x'][0], b['y'][1] - b['y'][0], b['z'][1] - b['z'][0])
        out += math.prod(size) + _corner_in_box(a, (IW, ID, IH)) - _corner_in_box(a, size)
    return out * 1e-6


def displacement_ledger() -> list:
    """(item, litres taken from the air (+) or given to it (-), basis)"""
    wd, rd = woofer_displacement_l(), radiator_displacement_l()
    parts = 0.55                                                      # the boards' parts: from analysis/parts_bom.json when known
    bom = os.path.join(HERE, '..', 'analysis', 'parts_bom.json')
    basis_parts = 'estimate'
    if os.path.exists(bom):
        with open(bom, encoding='utf-8') as fh:
            b = json.load(fh)
        hot = sum(math.prod(it['size'].values()) for p_ in b['parts'] if p_['family'] == 'resistor_50w' for it in p_['items']) * 1e-6
        parts, basis_parts = b['parts_volume_l'] - hot, 'analysis/parts_bom.json (each stocked part\'s own size; the 50 W resistor below)'
    board = 0.0
    for n in BOARDS:                                                  # plate, rim and middle rib, feet
        w, h = BOARDS[n]['size']
        rim = 2 * (w + h) * 3.0 * BOARD['rim_h']
        feet = 4 * math.pi / 4 * (FOOT['tube_od'] ** 2 - FOOT['tube_id'] ** 2) * FOOT['above_tab']
        board += (w * h * BOARD['t'] + rim + feet) * 1e-6
    hs = HEATSINK['w'] * HEATSINK['h'] * HEATSINK['t'] * 1e-6 + 0.03  # plate + resistor
    guide = (math.pi * (GUIDE_LIP_D / 2) ** 2 * L.CABLE_GUIDE['lip_t'] + math.pi * (L.CABLE_GUIDE['body_d'] / 2) ** 2 *
             (L.CABLE_GUIDE['proud'] - L.CABLE_GUIDE['lip_t'])) * 1e-6
    return [
        ('two window braces', 2 * brace_volume_l(), 'the drawing (rails %.0f mm, window %.0f x %.0f)' % ((BRACE_RAIL,) + brace_window())),
        ('woofer', wd['net_l'], 'SB\'s 3D model and data sheet; its cut-out\'s air counts for the box'),
        ('two radiators', 2 * rd['net_l'], 'drawing; their cut-outs\' air counts for the box (cone level with the flange)'),
        ('crossover boards', board, 'board_layout.py: plates %s, ribs, feet' % ', '.join('%g x %g' % BOARDS[n]['size'] for n in BOARDS)),
        ('crossover parts', parts, basis_parts),
        ('hot resistor on its plate', hs, 'plate %.0f x %.0f x %.0f + resistor' % (HEATSINK['w'], HEATSINK['h'], HEATSINK['t'])),
        ('inner cable guide', guide, 'CH_CableGuide outline'),
        ('corner blocks under the feet', 4 * CORNER_BLOCK['layers'] * CORNER_BLOCK['t'] * CORNER_BLOCK['size'] ** 2 * 1e-6,
         'owner: two 19 mm MDF squares 60 x 60 in each corner'),
        ('corner cuts and backing blocks', cut_corners_l(),
         'two 19 mm MDF squares %g x %g in each upper front corner, and the inside the cuts take beyond them' % ((CUT_BLOCK['size'],) * 2)),
        ('wires, binding posts\' studs, screws', 0.04, 'estimate'),
        ('wall lining', 0.0, 'fibre: its fibres take about 1 % of its volume, and it makes the air behave slightly larger; counted as nothing'),
    ]


def gross_air_l() -> float:
    return IW * ID * IH * 1e-6


def net_air_l() -> float:
    return gross_air_l() - sum(v for _, v, _ in displacement_ledger())


def height_for(net_l: float = 50.0) -> float:
    """the outer height that gives net_l of air with today's ledger (the ledger does not depend on the height)"""
    taken = sum(v for _, v, _ in displacement_ledger())
    return (net_l + taken) * 1e6 / (IW * ID) + 2 * T


# ---------------------------------------------------------------- panel resonance (estimate)
# MDF: E 3.5 GPa, density 750 kg/m3, Poisson 0.25 (values and sources in the design note). The lowest mode of a simply
# supported rectangular plate, f = pi/2 sqrt(D / (rho h)) (1/a^2 + 1/b^2) with D = E h^3 / (12 (1 - nu^2)) (Leissa,
# NASA SP-160, ch. 4): a lower bound, since glued edges sit between simply supported and clamped (clamped: about 1.8x
# for these shapes).
MDF_E, MDF_RHO, MDF_NU = 3.5e9, 750.0, 0.25


def plate_f(a_mm: float, b_mm: float, h_mm: float) -> float:
    a, b, h = a_mm * 1e-3, b_mm * 1e-3, h_mm * 1e-3
    dd = MDF_E * h ** 3 / (12 * (1 - MDF_NU ** 2))
    return math.pi / 2 * math.sqrt(dd / (MDF_RHO * h)) * (1 / a ** 2 + 1 / b ** 2)


def panel_spans() -> list:
    """(panel, section, free span a x b, thickness, lowest mode Hz, simply supported)"""
    (_, u1, u0), (_, l1, l0) = braces()
    zi1, zi0 = ZT - T, ZB + T
    secs = [('top section', zi1 - u1), ('middle section', u0 - l1), ('bottom section', l0 - zi0)]
    out = []
    for name, h in secs:
        out.append(('sides', name, ID, h, T, plate_f(ID, h, T)))
        out.append(('back', name, IW, h, T, plate_f(IW, h, T)))
        out.append(('baffle', name, IW, h, TB, plate_f(IW, h, TB)))
    out.append(('top', 'whole', IW, ID, T, plate_f(IW, ID, T)))
    out.append(('bottom', 'whole', IW, ID, T, plate_f(IW, ID, T)))
    return out


# ---------------------------------------------------------------- checks
def problems() -> list:
    out = []
    (_, u1, u0), (_, l1, l0) = braces()
    if abs(net_air_l() - 50.0) > 0.3:
        out.append('net air %.2f L, 50.0 wanted (height for 50 L: %.1f mm)' % (net_air_l(), height_for()))
    # the woofer's cut-out above the upper brace, which no longer follows it (UPPER_BRACE_TOP)
    cut_bot = WOOFER_Z - WOOFER_CUTOUT_D / 2
    if cut_bot - u1 < 5.0:
        out.append('the woofer\'s cut-out %.1f mm above the upper brace (5 wanted)' % (cut_bot - u1))
    # the corner cuts (spec section 6): clear of the woofer's frame, MDF behind every cut face, the backing blocks clear of the
    # woofer's cut-out and T-nuts
    if cut_to_woofer_frame() < CUT_FRAME_MIN:
        out.append('the corner cuts %.1f mm off the woofer\'s frame (%.0f wanted)' % (cut_to_woofer_frame(), CUT_FRAME_MIN))
    if mdf_behind_cut() < CUT_MDF_MIN:
        out.append('%.1f mm of MDF behind a corner cut\'s face (%.0f wanted)' % (mdf_behind_cut(), CUT_MDF_MIN))
    for what, v in cut_block_clearances().items():
        if v < CUT_BLOCK_CLEAR:
            out.append('a backing block %.1f mm off the woofer\'s %s (%.0f wanted)' % (
                v, 'cut-out' if what == 'cutout_mm' else 'T-nut flanges', CUT_BLOCK_CLEAR))
    gs = guard_socket_clearances()
    if gs['off_circle_mm'] > 0.01 or gs['frame_mm'] < GUARD_FRAME_MIN or gs['cutout_mm'] < 0.0:
        out.append('the woofer guard\'s sockets do not fit the woofer: %.2f mm off the guard\'s circle, flanges %.1f mm off its frame '
                   '(%.1f wanted), holes %.1f mm off its cut-out; rerun build_guards.py' % (
                       gs['off_circle_mm'], gs['frame_mm'], GUARD_FRAME_MIN, gs['cutout_mm']))
    rz = radiator_z()
    if u0 - (rz + RAD_KEEP_R) < 5.0 or (rz - RAD_KEEP_R) - l1 < 5.0:
        out.append('a brace inside the radiators\' keep-out')
    if (RAD_CUTOUT_D / 2 + 0) > (RADIATOR_Y - (Y0 + TB)) - 10 or (Y0 + D - T) - RADIATOR_Y < RAD_CUTOUT_D / 2 + 10:
        out.append('radiator cut-out within 10 mm of the baffle or back')
    if IW - 2 * radiator_reach() < 100.0:
        out.append('the radiators reach within %.0f mm of each other' % (IW - 2 * radiator_reach()))
    # the radiator's frame on the outside: inside the side panel's own face (not over the baffle's or back's edges)
    if RADIATOR_Y - RAD_FRAME_D / 2 < Y0 + TB or RADIATOR_Y + RAD_FRAME_D / 2 > Y0 + D - T:
        out.append('radiator frame over a joint')
    # boards: behind the woofer's motor with room for hands, above the upper brace, under the inner cable guide (its body
    # hangs 10 mm under the top; the boards' top strip carries only wire holes), apart; each passes the woofer's cut-out
    # fed in along its width, with its tallest part on
    motor_back = Y0 + WOOFER_BEHIND_FLANGE
    bbs = {n: board_box(n) for n in BOARDS}
    for n, bb in bbs.items():
        if bb['y_front'] - motor_back < 120.0:
            out.append('board %s: parts %.0f mm behind the woofer\'s motor (120 wanted)' % (n, bb['y_front'] - motor_back))
        if bb['z0'] - u1 < 5.0:
            out.append('board %s %.1f mm above the upper brace (5 wanted)' % (n, bb['z0'] - u1))
        if (ZT - T) - bb['z1'] < 12.0:
            out.append('board %s %.1f mm under the top (12 wanted: the inner cable guide)' % (n, (ZT - T) - bb['z1']))
        if bb['x1'] > IW / 2 - 5:
            out.append('board %s within 5 mm of a side' % n)
        h = BOARDS[n]['size'][1]
        if math.hypot(h, BOARD['t'] + BOARD['rim_h'] + BOARD['parts_h']) > WOOFER_CUTOUT_D - 5:
            out.append('board %s does not pass the Ø%.0f cut-out with its parts on' % (n, WOOFER_CUTOUT_D))
    if bbs['C']['z0'] - bbs['W']['z1'] < 8.0:
        out.append('the boards %.1f mm apart (8 wanted)' % (bbs['C']['z0'] - bbs['W']['z1']))
    # feet: the pads' outer ends inside the side faces, each foot's top inside the outline and its E-nut and pin over its corner
    # block, the bolt's thread in the E-nut and its tip inside the bore, the pockets' wall, the bolt head off the floor
    c = CORNER_BLOCK['size'] / 2
    if W / 2 - foot_tip_x() < 2.0:
        out.append('the feet\'s pads end %.1f mm from the side face (2 wanted)' % (W / 2 - foot_tip_x()))
    for (x, y), (px, py), (bx, by) in zip(feet_xy(), pin_xy(), corner_blocks_xy()):
        edge = min(W / 2 - abs(x), y - Y0, Y0 + D - y) - FEET['top_d'] / 2
        if edge < 2.0:
            out.append('a foot\'s top face %.1f mm from the box edge (2 wanted)' % edge)
        if max(abs(x - bx), abs(y - by)) > c - FEET['enut_drill'] / 2 - 3.0:
            out.append('a foot\'s insert not over its corner block')
        if max(abs(px - bx), abs(py - by)) > c - FEET['pin_hole_mdf_d'] / 2:
            out.append('a foot\'s pin hole not inside its corner block')
    stack = T + CORNER_BLOCK['layers'] * CORNER_BLOCK['t']
    if FEET['bore_depth'] > stack - 5.0:
        out.append('the feet\'s bore reaches within 5 mm of the corner blocks\' top')
    if FEET['bore_depth'] < FEET['enut_l'] + 2.0:
        out.append('a foot\'s bore does not go 2 mm past the E-nut')
    if FEET['enut_l'] > stack - 10.0:
        out.append('the E-nut leaves under 10 mm of the bottom and blocks above it')
    for front, name in ((False, 'back'), (True, 'front')):
        past = bolt_past_foot(front)
        if past < FEET['enut_l']:
            out.append('a %s foot\'s bolt has %.2f mm of thread in the E-nut (%.0f wanted: all of it)' % (name, past, FEET['enut_l']))
        if past > FEET['bore_depth'] - 0.3 * FEET['bore_d']:      # a 118 deg drill point is 0.3 d deep
            out.append('a %s foot\'s bolt tip %.2f mm past the foot reaches the bore\'s drill point' % (name, past))
    pin_out = FEET['pin_l'] - FEET['pin_in_foot']                    # the pin's length out of the foot's top, into the MDF
    if FEET['pin_hole_mdf_depth'] - 0.3 * FEET['pin_hole_mdf_d'] < pin_out + 0.5:
        out.append('a foot\'s pin hole is full width only %.2f deep, past its drill point, for the pin\'s %.1f out of the foot '
                   '(0.5 more wanted)' % (FEET['pin_hole_mdf_depth'] - 0.3 * FEET['pin_hole_mdf_d'], pin_out))
    if pocket_wall() < 1.5 - 1e-6:
        out.append('a foot\'s counterbore %.2f mm from a pad\'s pocket (1.5 wanted)' % pocket_wall())
    if bolt_head_inside() < 1.0:
        out.append('a foot\'s bolt head %.2f mm inside the bottom face (1 wanted)' % bolt_head_inside())
    # the woofer's T-nut flanges (on the baffle's inner face) clear of the upper brace
    if lowest_woofer_tnut_flange_z() - braces()[0][1] < TNUT_BRACE_CLEAR - 1e-6:
        out.append('the woofer\'s lowest T-nut flanges %.2f mm above the upper brace (%.0f wanted)' % (
            lowest_woofer_tnut_flange_z() - braces()[0][1], TNUT_BRACE_CLEAR))
    if l0 - (ZB + stack) < 50.0:
        out.append('corner blocks within 50 mm of the lower brace')
    # binding posts: their studs and wires clear of the lower brace and the bottom
    pz = ZB + POST_FROM_BOTTOM
    if l0 - pz < 40.0:
        out.append('binding posts %.0f mm under the lower brace' % (l0 - pz))
    # the heat sink: on the side's top section, behind the motor, clear of the board and the brace
    hz0 = ZT - HEATSINK['centre_below_top'] - HEATSINK['h'] / 2
    if hz0 - u1 < 10.0 or (ZT - HEATSINK['centre_below_top'] + HEATSINK['h'] / 2) > ZT - T - 10:
        out.append('heat sink plate outside the side\'s top section')
    hy0 = Y0 + HEATSINK['from_front'] - HEATSINK['w'] / 2
    hs_inner_x = IW / 2 - HEATSINK['standoff'] - HEATSINK['t'] - 18.0          # the resistor (14.8 high) and its wires
    over_x = hs_inner_x < max(bb['x1'] for bb in bbs.values())
    motor_r = max(r for r, _ in WOOFER_MOTOR)
    if (hs_inner_x < motor_r + 5 and hy0 - motor_back < 10.0) or \
            (over_x and Y0 + HEATSINK['from_front'] + HEATSINK['w'] / 2 > min(bb['y_front'] for bb in bbs.values()) - 10):
        out.append('heat sink plate against the motor or the board')
    # T-nuts: the woofer's flanges inside x 112 (the side panels' edges) and clear of its basket (r 99); the radiators'
    # flanges clear of their cut-outs
    for h in holes():
        if 'woofer screw' in h.what:
            if abs(h.x) + TNUT['flange_d'] / 2 > IW / 2:
                out.append('woofer T-nut flange over the side panel edge: x %.1f' % h.x)
            if math.hypot(h.x - WOOFER_X, h.z - WOOFER_Z) - TNUT['flange_d'] / 2 < WOOFER_BASKET_R + 1.0:
                out.append('woofer T-nut flange against the basket')
        if 'radiator screw' in h.what:
            if math.hypot(h.y - RADIATOR_Y, h.z - radiator_z()) - TNUT['flange_d'] / 2 < RAD_CUTOUT_D / 2:
                out.append('radiator T-nut flange over the cut-out')
    socks = [h for h in holes() if 'socket' in h.what]
    for h in holes():
        if 'screw: M4 T-nut' in h.what:
            near = min(math.dist((h.x, h.y, h.z), (s_.x, s_.y, s_.z)) for s_ in socks if s_.panel == h.panel)
            if near - TNUT['hole_d'] / 2 - 5.0 < 8.0:
                out.append('T-nut hole %.1f mm from a guard socket (%s)' % (near, h.panel))
    # guard sockets: at least 10 mm from any panel edge
    for h in holes():
        if 'socket' in h.what:
            if h.panel == 'baffle' and (W / 2 - abs(h.x) - h.d / 2 < 10 or abs(from_bottom(h.z)) < 10):
                out.append('woofer guard socket near an edge: %s' % (h,))
            if h.panel.startswith('side') and (h.y - h.d / 2 - (Y0 + TB) < 10 or (Y0 + D - T) - (h.y + h.d / 2) < 10):
                out.append('radiator guard socket within 10 mm of a joint: %s' % (h,))
    return out


def cut_list() -> list:
    """one box; the pair needs twice this. (part, quantity, size a x b x thickness, notes)"""
    ww, wd = brace_window()
    rows = [(p.name, 1, p.a, p.b, p.t, p.along) for p in panels()]
    rows.append(('brace', 2, IW, ID, BRACE_T, 'width x depth; window %.0f x %.0f, corners R%.0f' % (ww, wd, BRACE_CORNER_R)))
    rows.append(('corner block', 4 * CORNER_BLOCK['layers'], CORNER_BLOCK['size'], CORNER_BLOCK['size'], CORNER_BLOCK['t'],
                 'two glued in each inner corner of the floor, under the feet'))
    rows.append(('backing block', len(CUT_BLOCKS) * CUT_BLOCK['layers'], CUT_BLOCK['size'], CUT_BLOCK['size'], CUT_BLOCK['t'],
                 'two glued in each upper front inner corner, against the top, the baffle and the side, behind the corner cut'))
    return rows


def report() -> dict:
    (_, u1, u0), (_, l1, l0) = braces()
    return dict(
        outer_mm=dict(width=W, depth=D, height=H), inner_mm=dict(width=IW, depth=ID, height=IH),
        head_coordinates=dict(front_face_y=Y0, top_face_z=ZT, bottom_face_z=ZB),
        gross_air_l=round(gross_air_l(), 3), net_air_l=round(net_air_l(), 3), height_for_50l_mm=round(height_for(), 1),
        ledger=[dict(item=i, litres=round(v, 3), basis=b) for i, v, b in displacement_ledger()],
        woofer=dict(centre_below_top=round(below_top(WOOFER_Z), 2), centre_from_bottom=round(from_bottom(WOOFER_Z), 2),
                    cutout_d=WOOFER_CUTOUT_D, displacement=woofer_displacement_l()),
        radiators=dict(centre_below_top=round(below_top(radiator_z()), 2), centre_from_bottom=round(from_bottom(radiator_z()), 2),
                       centre_from_front=round(from_front(RADIATOR_Y), 2), cutout_d=RAD_CUTOUT_D, reach_in_mm=round(radiator_reach(), 1),
                       gap_between_mm=round(IW - 2 * radiator_reach(), 1), displacement=radiator_displacement_l()),
        braces=[dict(name=n, top_below_top=round(below_top(a), 2), bottom_below_top=round(below_top(b), 2),
                     top_from_bottom=round(from_bottom(a), 2)) for n, a, b in braces()],
        brace_window=brace_window(), brace_open_pct=round(100 * brace_window()[0] * brace_window()[1] / (IW * ID), 1),
        corner_cuts=dict(leg_mm=CUT_LEG, depth_at_corner_mm=round(CUT_LEG / math.sqrt(3.0), 2),
                         to_woofer_frame_mm=round(cut_to_woofer_frame(), 2), mdf_behind_min_mm=round(mdf_behind_cut(), 2),
                         blocks=[dict(side=b['side'], from_left=[round(from_left(v), 1) for v in b['x']],
                                      from_front=[round(from_front(v), 1) for v in b['y']],
                                      below_top=[round(below_top(v), 1) for v in reversed(b['z'])], layers=b['layers']) for b in CUT_BLOCKS],
                         blocks_clear_mm={k: round(v, 2) for k, v in cut_block_clearances().items()},
                         air_l=round(cut_corners_l(), 4)),
        boards={n: dict(BOARDS[n], left_from_left_inner=round(board_box(n)['x0'] + IW / 2, 1),
                        top_below_inner_top=round((ZT - T) - board_box(n)['z1'], 1),
                        parts_to_motor_mm=round(board_box(n)['y_front'] - (Y0 + WOOFER_BEHIND_FLANGE), 1)) for n in BOARDS},
        heatsink=HEATSINK,
        feet=dict(FEET, at_from_left_front=[(round(from_left(x), 1), round(from_front(y), 1)) for x, y in feet_xy()],
                  pins_at_from_left_front=[(round(from_left(x), 1), round(from_front(y), 1)) for x, y in pin_xy()],
                  span_front_back=feet_span(), tilt_deg=TILT_DEG, front_taller_mm=round(tilt_front_out(), 3),
                  back_h_mm=round(foot_h(False), 3), front_h_mm=round(foot_h(True), 3), stand_mm=round(stand_h(), 3),
                  past_foot_mm=dict(back=round(bolt_past_foot(False), 3), front=round(bolt_past_foot(True), 3)),
                  from_side_mm=FOOT_FROM_SIDE, tip_x_mm=round(foot_tip_x(), 2), pocket_wall_mm=round(pocket_wall(), 3),
                  bolt_head_inside_mm=round(bolt_head_inside(), 3), tweeter_above_floor_mm=round(tweeter_above_floor(), 2),
                  box_height_for_906_mm=round(height_for_tweeter(), 1),
                  note='printed feet: box/build_feet.py, feet_report.json'),
        holes=[dict(h._asdict(), from_left=round(from_left(h.x), 2), from_front=round(from_front(h.y), 2),
                    from_bottom=round(from_bottom(h.z), 2)) for h in holes()],
        panel_modes_hz=[dict(panel=p, section=s, span_mm=[round(a, 1), round(b, 1)], t=t, f_hz=round(f)) for p, s, a, b, t, f in panel_spans()],
        cut_list=[dict(part=p, qty=q, a=a, b=b, t=t, notes=n) for p, q, a, b, t, n in cut_list()],
        problems=problems())


if __name__ == '__main__':
    r = report()
    with open(os.path.join(HERE, 'box_report.json'), 'w', encoding='utf-8') as fh:
        json.dump(r, fh, indent=1)
    print(json.dumps({k: r[k] for k in ('outer_mm', 'gross_air_l', 'net_air_l', 'height_for_50l_mm', 'braces', 'radiators', 'problems')}, indent=1))
    for i in r['ledger']:
        print('  %-40s %7.3f L  %s' % (i['item'], i['litres'], i['basis']))
    for m in r['panel_modes_hz']:
        print('  %-7s %-15s %5.0f x %5.0f x %2.0f  %4d Hz' % (m['panel'], m['section'], m['span_mm'][0], m['span_mm'][1], m['t'], m['f_hz']))
