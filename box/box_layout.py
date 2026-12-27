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
# 750, then 760 for the owner's corner blocks (0.55 L), then 771 for the owner's 19 mm walls (2026-12-23), then 774 for the
# crossover on the floor (spec 2026-12-26-crossover-on-the-floor-design.md, 5.4: the braces' crosses take 0.36 L)
H = 774.0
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
    zi0 = ZB + T                         # the panels between the caps start on the bottom's inner face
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


# ---------------------------------------------------------------- the woofer (SB23MFCL45-4, the owner's since 2026-12-27)
# Data sheet (datasheets/SB23MFCL45-4_sbacoustics.pdf): frame Ø234, flange 8.5, 137.7 overall, 122.1 from the flange's
# back to the motor's back, 8 holes Ø4.3 on Ø219: the SB23CACS45-4's frame and cut-out, its motor 41 mm deeper. SB's 3D
# model (SB23MFCL45.step, read as text: circles of the surfaces of revolution): motor Ø122 x 10.1 + Ø130 x 40.0 + Ø122 x
# 8.1 (back plate, magnet, top plate; the sheet calls the motor vented,
# but the model does not settle the vent's depth, so its air, under 0.15 L, is not counted), the basket's widest part behind the flange Ø203 (so the Ø205 cut-out
# leaves 1 mm round it: cut it to size, no smaller); the cone meets the surround at r 67.4, 2.1 mm in front of the
# flange's back, and the dust cap at r 30, 26.4 mm behind it, so the cone's dish reaches 4 mm behind the 22 mm baffle
# (r 64.6 at the flange's
# back). Flush (owner, 2026-12-27: "I need the woofer mounted flush to baffle"; on the baffle's face until then): the frame lies in
# a round recess, Ø235 for the sheet's Ø234.25 frame, as deep as the flange and its squeezed foam tape, so 12 mm of the baffle's 22
# stay behind it. The flange's back is then WOOFER_INSET behind the baffle face (the head's timing takes it: head/layout.py).
WOOFER_X, WOOFER_Z = 0.0, L.WOOFER_Z
WOOFER_FRAME_D, WOOFER_FLANGE_T, WOOFER_CUTOUT_D = 234.0, 8.5, 205.0
WOOFER_INSET = L.WOOFER_INSET          # the flange's back behind the baffle face: the flange's thickness, flush
WOOFER_TAPE = 1.5                       # the foam tape under the flange, squeezed (3 as bought)
WOOFER_RECESS_D, WOOFER_RECESS = 235.0, WOOFER_INSET + WOOFER_TAPE
WOOFER_SURROUND_H = 137.7 - 122.1       # the surround's top in front of the flange's back
WOOFER_BOLT_PCD, WOOFER_BOLT_D, WOOFER_BOLTS = 219.0, 4.3, 8
WOOFER_BEHIND_FLANGE = 122.1            # the flange's back to the motor's back
WOOFER_MOTOR = ((61.0, 10.1), (65.0, 40.0), (61.0, 8.1))   # (radius, length) from the back: back plate, magnet, top plate
WOOFER_BASKET_R = 101.5                 # its widest part, 1.5 behind the flange's back, in the cut-out
WOOFER_BASKET_R_INNER = 100.4           # at the baffle's inner face (13.5 behind the flange's back), read between its ribs' corners, where the T-nuts' flanges sit beside it
WOOFER_CONE = dict(r_dustcap=30.0, dustcap_behind_face=26.4, r_at_face=64.6)   # the cone's dish; face: the flange's back
# Fixing (design §4): M4 T-nuts pressed in from behind (flange at most Ø16, barrel in a Ø5.6 hole through the recess's floor),
# M4 x 20 screws; SB's model puts the 8 holes at 0, 45, 90 ... deg, so the woofer is turned 22.5 deg on its axis: no hole
# on the level line (there a T-nut's flange would reach the side panel's edge, x 112) and every hole at least 29 mm from
# the guard's sockets. No chamfer on the cut-out's back edge (the build plan's air relief): the T-nuts' flanges sit there.
WOOFER_BOLT_ROT = 22.5
TNUT = dict(thread='M4', hole_d=5.6, flange_d=16.0, barrel=8.0)   # hole: McMaster's M4 four-prong tee nut (5.6); measure yours


def woofer_displacement_l() -> dict:
    """Air the woofer takes from the box (+) or gives to it (-), in litres. Inside the box (behind the baffle's inner face):
    the motor, and the basket's arms (estimate). In the baffle's cut-out: the air there behind the cone is the
    box's, so the cut-out gives air, less the cone's dish (a frustum from the dust cap, r 30 at 26.4 mm behind the flange's
    back, to r 64.6 at that back, read from the 3D model) and the basket's rim in it (estimate)."""
    motor = sum(math.pi * r * r * l for r, l in WOOFER_MOTOR)
    arms = 40e3                                                       # estimate: arms, spider, terminals, 40 cm3
    hole = math.pi * (WOOFER_CUTOUT_D / 2) ** 2 * (TB - WOOFER_INSET)         # behind the flange, which fills the recess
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
# Flush (owner, 2026-12-27: "I also want the passive radiators flush"; on the panel's face until then): the frame lies in a round
# recess, as the woofer's, its flange level with the side's face; the frame's back is then RAD_INSET behind that face.
RAD_FLANGE_T = 6.5
RAD_INSET, RAD_TAPE = RAD_FLANGE_T, 1.5  # the tape under the flange, squeezed
RAD_RECESS_D, RAD_RECESS = 219.0, RAD_INSET + RAD_TAPE       # 11 of the side's 19 mm stay behind it
RAD_SURROUND_H = 15.3                    # the surround's top in front of the flange's back
RAD_BEHIND_OUTER = 62.7 - RAD_SURROUND_H + RAD_INSET          # 53.9 behind the panel's outer face
RAD_XMECH, RAD_MASS_DEPTH = 11.0, 10.0   # inward travel; the added mass's stack at the rear (M6 bolt + washers, estimate)
RAD_KEEP_R = RAD_CUTOUT_D / 2 + 10.0     # inside: nothing within this of the radiator's axis on the panel
RAD_BOLT_ROT = 22.5                      # as the woofer: M4 T-nuts from inside, holes midway between the guard's sockets (45 deg)


def radiator_reach() -> float:
    """how far the radiator, its travel and its mass reach in from the side panel's inner face"""
    return RAD_BEHIND_OUTER - T + RAD_XMECH + RAD_MASS_DEPTH


def radiator_displacement_l() -> dict:
    """per radiator. The flat cone sits about level with the flange (its surround stands 8.8 mm above the flange): the
    cut-out through the 19 mm panel is the box's air (Ø187 inside the flange, Ø190 behind it), less the basket, spider and mass
    inside (estimate, 0.12 L). Where the cone sits is not on the sheet: if it sat 8 mm deeper the radiator would give 0.2 L less
    (stated in the design). On the panel's face the frame held some 0.2 L more than this counted; flush, nothing is left over."""
    hole = math.pi * ((RAD_BASKET_D / 2) ** 2 * RAD_INSET + (RAD_CUTOUT_D / 2) ** 2 * (T - RAD_INSET)) * 1e-6
    return dict(cutout_l=round(hole, 3), parts_l=0.12, net_l=round(0.12 - hole, 3))


# ---------------------------------------------------------------- braces: two window frames with a "+" (design §3; spec 2026-12-26, 5.4)
# Each brace one 19 mm piece, the inside's full size: rails round its edge, and since 2026-12-26 bars on its centre lines, one
# front to back in the middle and one side to side at mid-depth, in line with the radiators' centres (RADIATOR_Y): they tie the
# middles of opposite walls, where a window brace gives way (owner: '"+" is fine'). Four windows, 40 % open.
BRACE_T = T
BRACE_RAIL = 35.0                       # rail width
BRACE_BAR = 25.0                        # the cross's bars: a 25 x 19 MDF bar is far stiffer along its length than the panels it ties
BRACE_CORNER_R = 6.0                    # the windows' corners: a 12 mm straight bit (a 12.7 mm pattern bit leaves R6.35)
BRACE_CLEAR = 6.0                       # to the woofer's cut-out, the radiators' keep-out
# Through each brace's back rail on the middle, where the front-to-back bar meets it: the woofer's pair and the coax's two flat
# cords come down to the board, and for the measuring a temporary pair runs up from the posts (spec 5.1, 5.2). Ø10
# until 2026-12-26, for the posts' wires going up. WIRE_BUNDLE: the sections passing it, mm2; problems() keeps them to half of it
WIRE_HOLE_D = 16.0
WIRE_BUNDLE = {'two coax cords, flat 8 x 4': 2 * 8.0 * 4.0,
               'the woofer pair, 1.5 mm2, insulated Ø3.0': 2 * math.pi * 1.5 ** 2,
               'the temporary post pair, 1.5 mm2, insulated Ø3.0': 2 * math.pi * 1.5 ** 2}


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
    """one of the four windows, (across, front to back): between a rail and a bar"""
    return IW / 2 - BRACE_RAIL - BRACE_BAR / 2, ID / 2 - BRACE_RAIL - BRACE_BAR / 2


def brace_windows() -> list:
    """the four windows as (x0, x1, y0, y1) in head coordinates: front left, front right, back left, back right"""
    ww, wd = brace_window()
    xs = ((-IW / 2 + BRACE_RAIL, -IW / 2 + BRACE_RAIL + ww), (IW / 2 - BRACE_RAIL - ww, IW / 2 - BRACE_RAIL))
    yi0, yi1 = Y0 + TB, Y0 + D - T
    ys = ((yi0 + BRACE_RAIL, yi0 + BRACE_RAIL + wd), (yi1 - BRACE_RAIL - wd, yi1 - BRACE_RAIL))
    return [(x0, x1, y0, y1) for y0, y1 in ys for x0, x1 in xs]


def brace_volume_l() -> float:
    """one brace: the inside's section less its four windows (corners R BRACE_CORNER_R), BRACE_T thick"""
    ww, wd = brace_window()
    window = ww * wd - (4 - math.pi) * BRACE_CORNER_R ** 2
    return (IW * ID - 4 * window) * BRACE_T * 1e-6


def wire_hole_xy() -> tuple:
    """the braces' wire hole, (x, y) in head coordinates: on the middle of the back rail"""
    return 0.0, Y0 + D - T - BRACE_RAIL / 2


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
    blind one its depth from the face it is drilled from (the hole's own place along the axis: the panel's face, or the top of a
    corner block standing on it); margin past the faces it opens on (the 3D model's cutters take 1 mm)"""
    p = {q.name: q for q in panels()}[h.panel]
    k = PANEL_AXIS[h.panel]
    lo = (p.x0, p.y0, p.z0)[k]
    hi = lo + (p.dx, p.dy, p.dz)[k]
    if not h.depth:
        return lo - margin, hi + margin
    a = (h.x, h.y, h.z)[k]
    if (h.face == 'outer') == OUTER_IS_HI[h.panel]:
        return a - h.depth, a + margin
    return a - margin, a + h.depth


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


# ---------------------------------------------------------------- the crossover board and the hot resistor (spec 2026-12-26, 5.2-5.3)
# One printed board (board_layout.py has the parts on it; it replaced boards W and C, which stood on the back panel above the
# upper brace) lies face up on the floor of the bottom compartment, solder side down. It goes in through the hatch in the right side
# after the refit (HATCH). Centred across; its front edge front_from_baffle behind the baffle's inner face (room for
# Rw on its plate), its back edge clear of the binding posts' studs. Sizes from analysis/parts_bom.json when present
# (box/build_board.py); these are the bounds the box is checked against.
BOARD = dict(t=4.0, rim_h=8.0, parts_h=70.0)          # plate, ribs under it, the tallest part allowed off it
XBOARD = dict(title='CROSSOVER', size=(210.0, 250.0), front_from_baffle=36.0)   # size: across, front to back
# Feet (owner: "feet connected to the enclosure board with antivibration screw-through pads", the M3 x 6.6 grommets:
# OD 6, top flange 2, groove 1.6 at Ø3.8, lower flange 3): each foot a printed tube standing under the board, its floor a
# 1.6 mm tab with a Ø3.8 hole that the grommet snaps into; the grommet's lower flange on the MDF; an M3 screw from above,
# through a hole in the board, the tube and the grommet, into the MDF. Four stand on the corner blocks' tops, inset from the
# board's corners; two more at mid-length stand on the floor, their tubes the blocks' height longer, so the plate does not sag
# and sing under the iron coils between the blocks.
GROMMET = dict(od=6.0, top=2.0, groove=1.6, groove_d=3.8, lower=3.0)
FOOT = dict(tube_od=12.0, tube_id=8.0, above_tab=12.0, inset=10.0)
BOARD_FEET_STANDOFF = GROMMET['lower'] + GROMMET['groove'] + FOOT['above_tab']   # MDF to the board's underside


def board_box() -> dict:
    """head coordinates of the board's outline and the space its parts may take: x0, x1 across; y0 its front edge, y1 its back
    edge; z_under its underside, z_face its face (the parts' side), z_parts the tallest part's top. Measured from the inner floor
    (on the corner blocks' tops, the feet's standoff above them), so a change of height leaves it where it is above the floor"""
    w, d = XBOARD['size']
    y0 = Y0 + TB + XBOARD['front_from_baffle']
    z_under = ZB + T + BLOCKS_H + BOARD_FEET_STANDOFF
    return dict(x0=-w / 2, x1=w / 2, y0=y0, y1=y0 + d, z_under=z_under, z_face=z_under + BOARD['t'],
                z_parts=z_under + BOARD['t'] + BOARD['parts_h'])


def board_feet() -> list:
    """(x, y, on) in head coordinates, on 'block' or 'floor': the four feet on the corner blocks, FOOT['inset'] from the board's
    corners (front left, front right, back left, back right), then the two on the floor at mid-length (left, right)"""
    bb, i = board_box(), FOOT['inset']
    xs = (bb['x0'] + i, bb['x1'] - i)
    return [(x, y, 'block') for y in (bb['y0'] + i, bb['y1'] - i) for x in xs] + \
        [(x, (bb['y0'] + bb['y1']) / 2, 'floor') for x in xs]


def board_foot_tube(on: str) -> float:
    """a foot's tube above its tab: the floor's feet reach the corner blocks' height further"""
    return FOOT['above_tab'] + {'block': 0.0, 'floor': BLOCKS_H}[on]


# Rw, the 50 W resistor, on a finned heat sink on the baffle's inner face in the bottom compartment, centred across: the one wall
# there with room, and beside the board rather than under it, so its heat rises past the board. Over the front corner blocks and
# under the lower brace; its fins' tips on the baffle, four inserts set on the bench, before the glue-up. Rw on
# its flat base, length across (terminals sideways). Until 2026-12-26 it stood on the right side's top section.
# The heat sink is a stock one, 150 x 60 x 25 (owner, 2026-12-27; a 140 x 135 x 3 plate until then), lying across: its fins run over
# its 60, so they stand upright and the air rises between them. With Rw it is 39.8 deep, more than the 36 in front of the board, so it
# hangs above the board's parts. base, fins and fin_t are read off the seller's picture, not measured: only the picture, the
# aluminium's volume and the estimate of its temperature (docs/box-build.md 10.1) use them.
HEATSINK = dict(w=150.0, h=60.0, t=25.0, base=4.0, fins=24, fin_t=1.3, standoff=0.0, wall='baffle', z0_above_floor=120.0)
RW_FALLBACK = dict(l=72.5, w=29.7, h=14.8)            # the Arcol HS50's body, as analysis/parts_bom.json gives it
BOM_PATH = os.path.join(HERE, '..', 'analysis', 'parts_bom.json')


def _parts_bom():
    """analysis/parts_bom.json, or None where it has not been written"""
    if not os.path.exists(BOM_PATH):
        return None
    with open(BOM_PATH, encoding='utf-8') as fh:
        return json.load(fh)


def heat_sink_box() -> tuple:
    """Rw's heat sink, ((x0, y0, z0), (x1, y1, z1)) in head coordinates: y0 its fins' tips, on the baffle; measured from
    the inner floor, so a change of height leaves it where it is above the floor"""
    hs = HEATSINK
    y0, z0 = Y0 + TB + hs['standoff'], ZB + T + hs['z0_above_floor']
    return (-hs['w'] / 2, y0, z0), (hs['w'] / 2, y0 + hs['t'], z0 + hs['h'])


def rw_size() -> dict:
    """Rw's body, dict(l along its terminals, w, h off its mounting face), from analysis/parts_bom.json (the 50 W resistor), else
    RW_FALLBACK"""
    b = _parts_bom()
    for p in (b or {}).get('parts', []):
        if p['family'] == 'resistor_50w':
            return dict(p['items'][0]['size'])
    return dict(RW_FALLBACK)


def rw_box() -> tuple:
    """Rw, ((x0, y0, z0), (x1, y1, z1)) in head coordinates: on the plate's inner face, centred on it, its length across"""
    (x0, _, z0), (x1, y1, z1) = heat_sink_box()
    s = rw_size()
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    return (xc - s['l'] / 2, y1, zc - s['w'] / 2), (xc + s['l'] / 2, y1 + s['h'], zc + s['w'] / 2)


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
# a pad stands `pad_out` out), a pedestal of PETG with its top face against the box, and one ISO 4762 M8 bolt on a DIN 9021 washer
# up through a Ø25 counterbore into the E-nut. The bolt is tightened by torque only (1.5 Nm, medium threadlocker: printed plastic
# under a constant squeeze creeps), and a steel dowel pin (ISO 8734 Ø6 x 16, `pin_offset` from the bolt towards the box's middle,
# 8 deep in the foot's top, 8 in the MDF) keeps the foot from turning: the tilt is built into its top face. The foot's height
# `h_back` is along the bolt's axis; with a pad's `pad_out` the box stands stand_h() above the floor at the back feet. The front
# feet are taller by the tilt (tilt_front_out()). Inserts: zinc M8 E-nuts 20 long in Ø11 holes (Accu-Components and McMaster give
# 11 for M8 x 20), over the corner blocks (two glued 19 mm MDF squares 60 x 60 in each inner corner, the owner's of 2026-12-23,
# kept on 2026-12-24); past the E-nut a Ø9 bore 32 deep for the bolt's tip (a drill point is 0.3 d deep). core_d: the slicer's
# solid cylinder round the bolt (the counterbore plus 2 mm each side).
# Since 2026-12-26 (spec 2026-12-26-crossover-on-the-floor-design.md, 5.5 and 8.2; owner: "four outrigger feet", "let's go for
# A"): bolts FOOT_FROM_END from the front and back faces and FOOT_FROM_SIDE from the sides; the top face a `top_side` square with
# `top_r` corners, 2.0 inside the box's edges; the beans' outer ends `reach` past the side faces (pad_offset(): their waist moves
# outboard of the bolt), so a left foot is the mirror image of a right one; the beans' ends `pad_gap_ends` apart, which keeps the
# counterbore's wall to the pockets at their new place; `h_back` 26 (25.17 at the 2 degree tilt) keeps the back feet's flare inside 45 degrees
# at 4 degrees, the squash recipe's 25.5 included (superseded the same day, below). The foot's own
# frame (foot_top_outline(), foot_pocket_outlines()): origin on the bolt's axis at the box's underside, +x outboard (towards the
# nearer side face), +y towards the box's back.
# Since 2026-12-27, later (owner: "I was assuming you wouldn't increase the front feet but shorten the rear ones"): the front feet keep
# the 35.5 they had at 2 degrees and the back ones are 14.8. So low, the flare from a 60 square out to the beans would lie 31 degrees
# off the bed: a back foot's top face reaches `top_in_back` inboard and `top_out_back` outboard of the bolt instead (10 past the side
# face), and its bolt has the low DIN 7984 head in a counterbore 8.5 deep, which leaves 6.3 of plastic under the washer.
FEET = dict(model='printed pedestal, PETG', pad='bean gel pad (head/layout.py)', pads_per_foot=2, pad_gap_ends=15.4, reach=20.0,
            pocket=1.0, h_back=14.8, top_side=60.0, top_r=6.0, top_in_back=33.0, top_out_back=42.0, wall=2.0,
            cbore_d=25.0, cbore_front=11.5, cbore_back=8.5, hole_d=8.5,
            bolt_front='ISO 4762 M8', bolt_back='DIN 7984 M8', bolt_head_d=13.0, head_h_front=8.0, head_h_back=5.0, washer='DIN 9021 M8', washer_d=24.0, washer_t=2.0,
            bolt_back_l=30.0, bolt_front_l=50.0, torque_nm=1.5, core_d=29.0,
            pin='ISO 8734 6 x 16', pin_d=6.0, pin_l=16.0, pin_in_foot=8.0, pin_offset=20.0,
            pin_hole_foot_d=6.1, pin_hole_mdf_d=6.5, pin_hole_mdf_depth=11.0,     # 9 until the final review: no room for the point
            enut_l=20.0, enut_drill=11.0, bore_d=9.0, bore_depth=32.0)
FEET['pad_out'] = L.PAD_T - FEET['pocket']   # a pad's stand-out, derived: the squash recipe (guide, section 12) edits pocket and h_back
FOOT_FROM_END = 32.0                  # bolt to the box's front or back face (spec 5.5, 2026-12-26; on the corner blocks' centres until then)
FOOT_FROM_SIDE = 32.0                 # bolt to the box's side face (spec 8.2, 2026-12-26; 51 from 2026-12-25, the cones' 28)
TILT_DEG = 4.0                        # owner, 2026-12-27: "if possible 4 degrees" backward (2 from 2026-12-24); built into the feet
TWEETER_ABOVE_FLOOR = 905.38          # 906 at 2 degrees (owner, 2026-12-24); 4 degrees on the low back feet put it 0.6 under that
CORNER_BLOCK = dict(size=60.0, layers=2, t=19.0)                    # per inner corner of the floor, glued before assembly
BLOCKS_H = CORNER_BLOCK['layers'] * CORNER_BLOCK['t']               # the corner blocks' height above the inner floor
STUD_INSERT_D, STUD_INSERT_DEPTH = 8.5, 15.0                         # the head's M6 E-nuts (head/README: at most 15 deep)


def corner_blocks_xy() -> list:
    """(x, y) of the four corner blocks' centres, each block in an inner corner of the floor: left front, left back, right front,
    right back"""
    c = CORNER_BLOCK['size'] / 2
    return [(sx * (IW / 2 - c), y) for sx in (-1, 1) for y in (Y0 + TB + c, Y0 + D - T - c)]


def feet_xy() -> list:
    """(x, y) of the four feet's bolts, in the order of corner_blocks_xy() (left front, left back, right front, right back):
    FOOT_FROM_SIDE from the side faces, FOOT_FROM_END from the front and back faces"""
    return [(sx * (W / 2 - FOOT_FROM_SIDE), y) for sx in (-1, 1) for y in (Y0 + FOOT_FROM_END, Y0 + D - FOOT_FROM_END)]


def _is_front(y: float) -> bool:
    """a foot at y (head coordinates) is a front one"""
    return y < Y0 + D / 2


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
    return bolt - FEET['washer_t'] - (foot_h(front) - foot_cbore(front))


def foot_cbore(front: bool) -> float:
    """the counterbore's depth from the foot's bottom face, along the bolt's axis"""
    return FEET['cbore_front'] if front else FEET['cbore_back']


def foot_head_h(front: bool) -> float:
    """the height of a foot's bolt head"""
    return FEET['head_h_front'] if front else FEET['head_h_back']


def foot_top_x(front: bool) -> tuple:
    """the foot's top face across the box, in its own frame: (inboard edge, outboard edge) from the bolt"""
    h = FEET['top_side'] / 2
    return (-h, h) if front else (-FEET['top_in_back'], FEET['top_out_back'])


def pin_offset_y(front: bool) -> float:
    """the turn-stop pin's place along y from its foot's bolt, towards the box's middle so that it lands in the corner block: behind
    the bolt on the front feet (+), in front of it on the back feet (-; behind it, at 32 from the back face, it would land under
    the back panel)"""
    return FEET['pin_offset'] if front else -FEET['pin_offset']


def pin_xy() -> list:
    """(x, y) of the four turn-stop pins at the box's underside, in feet_xy() order"""
    return [(x, y + pin_offset_y(_is_front(y))) for x, y in feet_xy()]


def pad_offset() -> float:
    """how far the beans' waist lies outboard of the bolt: their outer ends FEET['reach'] past the side face"""
    return W / 2 + FEET['reach'] - L.BEAN_L / 2 - abs(feet_xy()[0][0])


def foot_tip_x() -> float:
    """the pads' outer end across the box: where the speaker tips sideways"""
    return abs(feet_xy()[0][0]) + pad_offset() + L.BEAN_L / 2


def foot_top_outline(front: bool, n: int = 12) -> np.ndarray:
    """the foot's top face in its own frame (FEET's note): foot_top_x() across, top_side front to back, top_r corners, square to the
    bolt, counter-clockwise, (n, 2) with n edges on each corner's quarter circle"""
    h, r = FEET['top_side'] / 2 - FEET['top_r'], FEET['top_r']
    lo, hi = foot_top_x(front)
    lo, hi = lo + r, hi - r
    arcs = []
    for k, (cx, cy) in enumerate(((hi, -h), (hi, h), (lo, h), (lo, -h))):     # from the front outboard corner, counter-clockwise
        a = np.linspace((k - 1) * math.pi / 2, k * math.pi / 2, n + 1)
        arcs.append(np.c_[cx + r * np.cos(a), cy + r * np.sin(a)])
    return np.vstack(arcs)


def foot_pocket_outlines(grow: float = 0.0) -> list:
    """the two beans' outlines in the foot's own frame, (n, 2) each, counter-clockwise, [back, front]: as build_feet.py placed them
    centred on the bolt (straight sides outward at y +-(pad_gap_ends / 2 + BEAN_W), hollow sides facing), moved pad_offset()
    outboard; grown by grow as L.grow_outline (PAD_CLEAR: the pockets; PAD_CLEAR + FEET['wall']: the foot's bottom outline)"""
    bean = L.bean_outline()                                            # straight side on y = 0, hollow side towards +y
    if grow:
        bean = L.grow_outline(bean, grow)
    half, dx = FEET['pad_gap_ends'] / 2 + L.BEAN_W, pad_offset()
    back = np.c_[bean[:, 0] + dx, half - bean[:, 1]][::-1]             # mirrored, so reversed to stay counter-clockwise
    front = np.c_[bean[:, 0] + dx, bean[:, 1] - half]
    return [back, front]


def _point_to_outline(p, xy) -> float:
    """the least distance from the point p to a closed outline's edges: each edge's nearest point by projection onto it"""
    a = np.asarray(xy, float)
    e = np.roll(a, -1, axis=0) - a
    q = np.asarray(p, float) - a
    t = np.clip((q * e).sum(axis=1) / (e * e).sum(axis=1), 0.0, 1.0)
    return float(np.hypot(*(q - t[:, None] * e).T).min())


def pocket_wall() -> float:
    """plastic between the counterbore and the nearer pocket, at the beans' place along x: the least distance from the bolt's axis
    to either pocket (outline + PAD_CLEAR), less the counterbore's radius"""
    return min(_point_to_outline((0.0, 0.0), o) for o in foot_pocket_outlines(L.PAD_CLEAR)) - FEET['cbore_d'] / 2


def foot_top_gap(x: float, y: float) -> float:
    """the least distance from (x, y) on the box's underside to the nearest foot's top face, negative inside one: the signed
    distance to a rounded rectangle (Quilez's 2-D distance functions, sdRoundedBox), each square to the box"""
    h, r = FEET['top_side'] / 2 - FEET['top_r'], FEET['top_r']
    out = math.inf
    for fx, fy in feet_xy():
        lo, hi = foot_top_x(_is_front(fy))
        qx = abs(math.copysign(1.0, fx) * (x - fx) - (lo + hi) / 2) - ((hi - lo) / 2 - r)
        qy = abs(y - fy) - h
        out = min(out, math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r)
    return out


def bolt_head_inside() -> float:
    """the bolt head's rim to the bottom face at its nearest (front and back feet), the bottom face leaning TILT_DEG to the
    counterbore's seat"""
    return (min(foot_cbore(f) - foot_head_h(f) for f in (True, False)) - FEET['washer_t']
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


# ---------------------------------------------------------------- threaded inserts where a screw went into MDF (owner, 2026-12-26)
# Owner: "I prefer not to insert screws directly onto mdf but via wood inserts like these" (an AliExpress listing of zinc
# flanged inserts, https://de.aliexpress.com/item/32867372203.html, M4 and up), then the inserts chosen: ALL-NUT B063, 304
# stainless, hex drive, for wood, M3x6 to M10x26 (https://de.aliexpress.com/item/1005007131126638.html). Where, the owner's
# answers: the board's six feet, Rw's heat sink, the cable-tie mounts and, since the hatch (2026-12-27), its lid's 10 screws; the board
# stays as printed, its M3 grommets kept ("M3 inserts elsewhere"). The joints' screws are chipboard screws in pilots; the drivers, the feet and the head were on T-nuts and E-nuts already.
# hole_d is a START, not the seller's figure: neither listing gives a hole or an outside diameter. Accu-Components' pilot-hole
# chart for comparable inserts in wood gives about 4.6-4.8 for M3 and 6.0-6.2 for M4 (`chart`;
# https://accu-components.com/de/p/505-selftapping-threaded-insert-pilot-hole-size-charts-for-metal-plastic-wood): the middle of
# each, to be settled by a test insert in an off-cut (box-build guide, section 5), as the guide's M8 E-nut. Depth (insert_depth):
# the insert's length + INSERT_PAST (a drill's point takes 0.3 d, 1.8 at Ø6.1), past a screw's tip where it goes beyond the insert.
INSERT = {'M3': dict(l=8.0, hole_d=4.7, chart=(4.6, 4.8)), 'M4': dict(l=10.0, hole_d=6.1, chart=(6.0, 6.2))}
INSERT_MAKE = 'ALL-NUT B063, 304 stainless, hex drive'
INSERT_PAST = 2.0
REACH_MIN = 0.5         # "most of the insert": each screw reaches through more than this share of it (problems())
# The screws into them, each length from what it passes through, so that it reaches through most of the insert and its tip stays
# clear of the hole's bottom (problems() checks each). Each figure is the screw's REACH into the insert, not its engaged thread:
# a hex-drive insert's socket takes the top few millimetres of its bore, unthreaded, and the listing gives no threaded length,
# so the guide tells the builder to check it on the inserts they get before choosing the screw length (fix round 1, 2026-12-26).
# - the board's feet: an ISO 7045 M3 pan head (cross recess PH1, head dk 6.0) on an ISO 7089 M3 washer (0.5 thick, Ø7, inside the
#   foot's Ø8 tube), through the grommet (2 + 1.6 + 3): M3 x 14 reaches 6.9 into the 8 mm insert, its tip inside it
# - Rw's heat sink: an ISO 7045 M4 pan head (PH2) through its base and between two fins (25 in all): M4 x 35 reaches 10 into the
#   10 mm insert, its tip 2 short of the hole's end
# - the tie mounts: an ISO 7045 M4 pan head through the mount's base, whose thickness is the mount's: the base + 7 to 10 (`reach`;
#   7 at least, as Rw's heat sink screw, so that one socket depth, insert_socket_max(), holds for every screw: fix round 1)
# - the hatch's lid: ISO 10642 M4 countersunk socket screws (2.5 mm key, head Ø8.96), HATCH below
BOARD_SCREW = dict(size='M3 x 14 pan head (ISO 7045, PH1)', l=14.0, head_d=6.0, drive='PH1',
                   washer='M3 washer (ISO 7089, 0.5 thick, Ø7)', washer_t=0.5, washer_d=7.0)
PLATE_SCREW = dict(size='M4 x 35 pan head (ISO 7045, PH2)', l=35.0, drive='PH2')
TIE_SCREW = dict(size='M4 pan head (ISO 7045, PH2)', reach=(7.0, 10.0))
HATCH_SCREW = dict(size='M4 x 16 countersunk socket screw (ISO 10642)', l=16.0, head_d=8.96, head_h=2.48, key=2.5, clearance=4.5)


def insert_depth(size: str, tip: float = 0.0) -> float:
    """an insert's hole depth, to the drill's tip: INSERT_PAST past the insert, or past a screw's tip that goes beyond it"""
    return max(INSERT[size]['l'], tip) + INSERT_PAST


# The least thread a screw should hold on inside its insert, below the insert's unthreaded hex socket: as much as a standard
# nut gives it, the nut's height in ISO 4032 (m max), 2.4 for M3 and 3.2 for M4. From each screw's reach this gives the deepest
# socket its length allows (insert_socket_max()), the figure the builder measures (box-build guide, section 5)
NUT_H = {'M3': 2.4, 'M4': 3.2}


def insert_socket_max() -> float:
    """the deepest unthreaded socket an insert may have with these screw lengths: each screw's reach less a nut's height of
    thread (NUT_H), the least over the board's feet, Rw's heat sink, the tie mounts (their shortest) and the hatch's lid"""
    reaches = [(board_screw_reach(), 'M3'), (plate_screw_reach(), 'M4'), (TIE_SCREW['reach'][0], 'M4'),
               (hatch_screw_reach(), 'M4')]
    return round(min(r - NUT_H[size] for r, size in reaches), 2)


def board_screw_reach() -> float:
    """how far the board's foot screw reaches into its insert: its length less the washer and the grommet (uncompressed: 'until
    the washer just meets the rubber')"""
    return BOARD_SCREW['l'] - BOARD_SCREW['washer_t'] - (GROMMET['top'] + GROMMET['groove'] + GROMMET['lower'])


def plate_screw_reach() -> float:
    """how far Rw's heat sink's screw reaches into its insert: its length less the heat sink's depth"""
    return PLATE_SCREW['l'] - HEATSINK['t'] - HEATSINK['standoff']


# ---------------------------------------------------------------- the hatch beside the crossover (owner, 2026-12-27; option A)
# The right side is glued like the left; a lid low in it opens the bottom compartment (spec 2026-12-27-crossover-hatch-design.md).
# (u, v) on the right side: u from its front edge, v from its bottom edge (the inner floor). A recess in the outer face, an opening
# through the recess's floor, the ledge between them; the lid a stepped 19 mm MDF plate, flush outside and inside, on a foam strip
HATCH = dict(recess=(16.0, 306.0, 8.0, 192.0), recess_depth=8.0, ledge=16.0, foam=(3.0, 10.0), foam_squeezed=1.5,
             lip_gap=0.5, middle_gap=1.0, corner_r=8.0, screws=(3, 2))           # screws: spaces along the long and the short edges
# The joints' screws beside the hatch are shorter and sit further in, clear of the recess's floor and of the opening
SCREW_SHORT = dict(size='4.0 x 40 chipboard screw, countersunk', l=40.0, from_face=13.0, pilot_depth=20.0)
HATCH_WEB = 3.0         # mm of MDF at least between a joint's screw and the hatch's recess, opening and inserts


def hatch_rect(what: str) -> tuple:
    """(u0, u1, v0, v1) of the hatch's 'recess', 'opening', the lid's 'lip' or its 'middle', or the 'screws' line"""
    u0, u1, v0, v1 = HATCH['recess']
    k = dict(recess=0.0, opening=HATCH['ledge'], lip=HATCH['lip_gap'], middle=HATCH['ledge'] + HATCH['middle_gap'],
             screws=HATCH['ledge'] / 2)[what]
    return u0 + k, u1 - k, v0 + k, v1 - k


def hatch_corner_r(what: str) -> float:
    """the corners' radius: the lid's follow the recess's and the opening's, the gap less"""
    return HATCH['corner_r'] - dict(recess=0.0, opening=0.0, lip=HATCH['lip_gap'], middle=HATCH['middle_gap'])[what]


def hatch_lip_t() -> float:
    """the lid's lip: with the squeezed foam under it, as thick as the recess is deep, so the lid lies flush"""
    return HATCH['recess_depth'] - HATCH['foam_squeezed']


def hatch_ledge_t() -> float:
    return T - HATCH['recess_depth']


def hatch_screws() -> list:
    """(u, v) of the lid's screws, on the middle of the ledge: one in each corner, evenly between"""
    u0, u1, v0, v1 = hatch_rect('screws')
    nu, nv = HATCH['screws']
    us, vs = [u0 + (u1 - u0) * i / nu for i in range(nu + 1)], [v0 + (v1 - v0) * i / nv for i in range(nv + 1)]
    return [(u, v) for v in (v0, v1) for u in us] + [(u, v) for u in (u0, u1) for v in vs[1:-1]]


def hatch_screw_reach() -> float:
    """how far a lid's screw reaches into its insert (set flush with the ledge): its length less the lip and the squeezed foam"""
    return HATCH_SCREW['l'] - hatch_lip_t() - HATCH['foam_squeezed']


def hatch_xyz(u: float, v: float, depth: float = 0.0) -> tuple:
    """a point of the right side in head coordinates, depth in from its outer face"""
    return W / 2 - depth, Y0 + TB + u, ZB + T + v


def hatch_board_path() -> dict:
    """the crossover board going in sideways through the opening, its floor feet on it, lifted over the opening's sill: the room
    left (mm) in front of it, behind it, under its longest feet, over its tallest part, and there under the lower brace"""
    u0, u1, v0, v1 = hatch_rect('opening')
    b, floor = board_box(), ZB + T
    front, back = b['y0'] - (Y0 + TB) - u0, u1 - (b['y1'] - (Y0 + TB))
    sill = 4.0                                                        # the floor feet's ends over the sill: a finger's lift
    lift = v0 + sill                                                  # they stand on the floor when it is in place
    top = b['z_parts'] - floor + lift
    return dict(front=front, back=back, sill=sill, over_parts=v1 - top, under_brace=braces()[1][2] - floor - top,
                hand_over_parts=v1 - (b['z_parts'] - floor))


def holes() -> list:
    out = []
    # top: the head's four studs (M6 inserts, drilled through CH_DrillGuide after assembly) and the cable hole
    for x, y in L.STUDS:
        out.append(Hole('top', 'M6 E-nut for a head stud (drill through CH_DrillGuide)', STUD_INSERT_D, STUD_INSERT_DEPTH, x, y, ZT))
    cx, cy = L.CABLE_HOLE
    out.append(Hole('top', 'cable hole (the two coax cords; a printed guide glued on each face)', L.CABLE_HOLE_D, 0.0, cx, cy, ZT))
    # baffle: the woofer's cut-out, its 8 inserts (marked from the woofer), the T guard's 3 sockets
    out.append(Hole('baffle', 'woofer cut-out', WOOFER_CUTOUT_D, 0.0, WOOFER_X, Y0, WOOFER_Z))
    out.append(Hole('baffle', 'woofer recess, for its frame to lie flush: rout it before the cut-out', WOOFER_RECESS_D, WOOFER_RECESS,
                    WOOFER_X, Y0, WOOFER_Z))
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
        out.append(Hole(side, 'radiator recess, for its frame to lie flush: rout it before the cut-out', RAD_RECESS_D, RAD_RECESS,
                        xs, RADIATOR_Y, radiator_z()))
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
    # the hatch's lid: M4 x 10 inserts right through the ledge, set flush with it, their inner ends closed with epoxy
    for u, v in hatch_screws():
        out.append(Hole('side_right', 'hatch lid: M4 x 10 insert, right through the ledge', INSERT['M4']['hole_d'], 0.0,
                        *hatch_xyz(u, v)))
    # baffle, inner face: Rw's heat sink, four M4 x 10 inserts 10 in from its corners, set on the bench before the glue-up (at the
    # refit until the hatch, 2026-12-27: a drill does not reach them through it); the refit may change Rw, not its plate
    (px0, _, pz0), (px1, _, pz1) = heat_sink_box()
    for x in (px0 + 10, px1 - 10):
        for z in (pz0 + 10, pz1 - 10):
            out.append(Hole('baffle', 'heat sink: M4 x 10 insert (M4 x 35 between two fins)',
                            INSERT['M4']['hole_d'], insert_depth('M4'), x, Y0 + TB, z, 'inner'))
    # bottom, inner face: the crossover board's six feet, M3 x 8 inserts set on the bench before the glue-up (M3 screws through the
    # grommets; wood screws in Ø2 x 14 pilots until 2026-12-26), in board_feet() order: four in the corner blocks' tops, two in the floor
    for x, y, on in board_feet():
        into, z = ('corner block', ZB + T + BLOCKS_H) if on == 'block' else ('floor', ZB + T)
        out.append(Hole('bottom', 'board foot: M3 x 8 insert in the %s (M3 x 14 through a grommet)' % into,
                        INSERT['M3']['hole_d'], insert_depth('M3'), x, y, z, 'inner'))
    # bottom: the four feet - the E-nut's hole, the bore past it for the bolt's tip, the turn-stop pin's hole towards the middle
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


GUARD_FRAME_MIN = 0.4                   # the woofer guard's socket flanges off its frame: build_guards WOOFER_ANCHOR_GAP leaves 1.5, its report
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
# The joints' screws, all chipboard screws in Ø3 pilots drilled at the dry fit; the right side's beside the hatch are SCREW_SHORT
SCREW = dict(size='4.0 x 50 chipboard screw, countersunk', pilot=3.0, clearance=4.5, head_d=8.0, edge=40.0, pitch=150.0)
# The bottom's screws keep their heads this far off every foot's top face (spec 2026-12-26, 5.5 and 8.2: the square tops reach
# over where the rows used to start); problems() checks every one
FOOT_SCREW_CLEAR = 5.0
# The baffle's top pair keeps this from where the corner cut crosses its line, not SCREW['edge']: 35 above the woofer's level line,
# so that 3.5 mm of MDF stay between the screws' heads and the woofer's recess (0.9 at 40; 2026-12-27)
BAFFLE_TOP_KEEP = 31.5
RECESS_WEB_MIN = 3.0       # mm of MDF between the recess and any screw head or socket hole in the baffle's face


def screw_short(through: str, into: str, p: float) -> bool:
    """whether the screw at p along this joint is one beside the hatch (SCREW_SHORT): into the right side's front, back or bottom
    edge, level with the hatch's recess"""
    if into != 'side_right' or through == 'top':
        return False
    u0, u1, v0, v1 = HATCH['recess']
    lo, hi = (u0, u1) if through == 'bottom' else (v0, v1)
    return lo - SCREW['head_d'] < p < hi + SCREW['head_d']


def screw_from_face(through: str, into: str, p: float) -> float:
    """how far a joint's screw sits from the receiving panel's outer face: the middle of its edge, or SCREW_SHORT's place"""
    if screw_short(through, into, p):
        return SCREW_SHORT['from_face']
    return {q.name: q for q in panels()}[into].t / 2


def screw_count() -> dict:
    """one box's joint screws, by length"""
    short = sum(screw_short(th, into, p) for th, into, _, pos in screw_rows() for p in pos)
    return dict(long=sum(len(r[3]) for r in screw_rows()) - short, short=short)


def bottom_screw_keep(end: bool) -> float:
    """how far the bottom's rows keep their first screw from the box's faces: the side rows from the front and back faces (end),
    the baffle's and back's rows from the side faces; the foot's place, its top face's reach, the clearance and the screw's head.
    Both rows across keep to the back feet's wider top"""
    return (FOOT_FROM_END + FEET['top_side'] / 2 if end else FOOT_FROM_SIDE + FEET['top_in_back']) + FOOT_SCREW_CLEAR + SCREW['head_d'] / 2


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
    drawings show. Each screw sits on the middle of the receiving edge's thickness, but for those beside the hatch (screw_from_face()). Where a corner cut crosses a row's line on the
    face the screws go in from, the joint ends at the cut: the screws keep the same SCREW['edge'] from it, so none is sawn through
    (a screw runs into the box from its head, away from the cut, so the head is its nearest point to it). The bottom's rows keep
    clear of the feet instead: bottom_screw_keep() from the box's faces (the side rows' positions run from the baffle's inner face)"""
    rows = []

    def spaced(length, line, keep_lo=SCREW['edge'], keep_hi=SCREW['edge']):
        lo, hi = uncut_along(*line, length)
        a, b = lo + keep_lo, hi - keep_hi
        n = max(2, int(math.ceil((b - a) / SCREW['pitch'])) + 1)
        step = (b - a) / (n - 1)
        return [round(a + i * step, 1) for i in range(n)]

    for cap, zf in (('top', ZT), ('bottom', ZB)):                     # each row's line on the cap's outer face
        across = along = ()                                           # the top's: SCREW['edge'] from the joint's ends or cuts
        if cap == 'bottom':
            k_side, k_end = bottom_screw_keep(False), bottom_screw_keep(True)
            across, along = (k_side, k_side), (k_end - TB, k_end - T)
        if cap == 'bottom':                                           # none through the top into the baffle's top edge: there the
            # woofer's cut-out leaves 16 to 18 mm of MDF and its recess 0.5 to 2.4 (glue and clamps, and the backing blocks). Until
            # 2026-12-27 two 4 x 50 screws went there: since the woofer moved up (2026-12-25) they would have come out in the cut-out
            rows.append((cap, 'baffle', 'width', spaced(W, ((-W / 2, Y0 + TB / 2, zf), (1, 0, 0)), *across)))
        rows.append((cap, 'back', 'width', spaced(W, ((-W / 2, Y0 + D - T / 2, zf), (1, 0, 0)), *across)))
        rows.append((cap, 'side_left', 'depth', spaced(ID, ((-W / 2 + T / 2, Y0 + TB, zf), (0, 1, 0)), *along)))
        rows.append((cap, 'side_right', 'depth', spaced(ID, ((W / 2 - T / 2, Y0 + TB, zf), (0, 1, 0)), *along)))
    for face, yf in (('baffle', Y0), ('back', Y0 + D)):
        ends = (SCREW['edge'], BAFFLE_TOP_KEEP if face == 'baffle' else SCREW['edge'])
        rows.append((face, 'side_left', 'height', spaced(IH, ((-W / 2 + T / 2, yf, ZB + T), (0, 0, 1)), *ends)))
        rows.append((face, 'side_right', 'height', spaced(IH, ((W / 2 - T / 2, yf, ZB + T), (0, 0, 1)), *ends)))
    # the braces: glued on all four edges, pulled tight by two screws through each side and two through the back (none
    # through the baffle, the show face: glue and clamps there). Positions along the brace's edge, at its mid-thickness.
    for brace in ('upper', 'lower'):
        for side in ('side_left', 'side_right'):
            rows.append((side, 'brace_' + brace, 'depth', [SCREW['edge'], ID - SCREW['edge']]))
        rows.append(('back', 'brace_' + brace, 'width', [SCREW['edge'], IW - SCREW['edge']]))
    return rows


def bottom_screws() -> list:
    """(x, y, head Ø) in head coordinates of every screw through the bottom, from screw_rows(): each on the middle of the edge it
    goes into"""
    line = dict(baffle=lambda p: (-W / 2 + p, Y0 + TB / 2), back=lambda p: (-W / 2 + p, Y0 + D - T / 2),
                side_left=lambda p: (-W / 2 + T / 2, Y0 + TB + p), side_right=lambda p: (W / 2 - screw_from_face('bottom', 'side_right', p), Y0 + TB + p))
    return [(*line[into](p), SCREW['head_d']) for through, into, _, pos in screw_rows() if through == 'bottom' for p in pos]


def bottom_screws_xy() -> list:
    """(x, y) of every screw through the bottom (bottom_screws())"""
    return [(x, y) for x, y, _ in bottom_screws()]


TIE_MOUNTS = 12         # about: the screw-in cable-tie mounts, every 100 to 150 along the woofer's pair and the cords (guide, 10.1)


def insert_count() -> dict:
    """the threaded inserts for one speaker, by size and where they go (the tie mounts' TIE_MOUNTS is about)"""
    board = len(board_feet())
    plate = sum(1 for h in holes() if 'heat sink' in h.what)
    lid = len(hatch_screws())
    return dict(M3=dict(board_feet=board, total=board),
                M4=dict(hatch=lid, plate=plate, tie_mounts=TIE_MOUNTS, total=lid + plate + TIE_MOUNTS))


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
    parts = 0.55                                                      # the board's parts: from analysis/parts_bom.json when known
    basis_parts = 'estimate'
    b = _parts_bom()
    if b:
        hot = sum(math.prod(it['size'].values()) for p_ in b['parts'] if p_['family'] == 'resistor_50w' for it in p_['items']) * 1e-6
        parts, basis_parts = b['parts_volume_l'] - hot, 'analysis/parts_bom.json (each stocked part\'s own size; the 50 W resistor below)'
    w, d = XBOARD['size']                                             # plate, rim, feet (four on the blocks, two on the floor)
    tube = math.pi / 4 * (FOOT['tube_od'] ** 2 - FOOT['tube_id'] ** 2)
    feet = [on for _, _, on in board_feet()]
    board = (w * d * BOARD['t'] + 2 * (w + d) * 3.0 * BOARD['rim_h'] + tube * sum(board_foot_tube(on) for on in feet)) * 1e-6
    k = HEATSINK                                                      # its aluminium (base and fins) + the resistor
    hs = k['h'] * (k['w'] * k['base'] + k['fins'] * k['fin_t'] * (k['t'] - k['base'])) * 1e-6 + 0.03
    guide = (math.pi * (GUIDE_LIP_D / 2) ** 2 * L.CABLE_GUIDE['lip_t'] + math.pi * (L.CABLE_GUIDE['body_d'] / 2) ** 2 *
             (L.CABLE_GUIDE['proud'] - L.CABLE_GUIDE['lip_t'])) * 1e-6
    return [
        ('two cross braces', 2 * brace_volume_l(), 'the drawing (rails %g mm, bars %g mm, four windows %g x %g, corners R%g)' % (
            (BRACE_RAIL, BRACE_BAR) + brace_window() + (BRACE_CORNER_R,))),
        ('woofer', wd['net_l'], 'SB\'s 3D model and data sheet; its cut-out\'s air counts for the box'),
        ('two radiators', 2 * rd['net_l'], 'drawing; their cut-outs\' air counts for the box (cone level with the flange)'),
        ('crossover board', board, 'board_layout.py: plate %g x %g, rim, %d feet (%d of them %g long, on the floor)' % (
            w, d, len(feet), feet.count('floor'), board_foot_tube('floor'))),
        ('crossover parts', parts, basis_parts),
        ('hot resistor on its heat sink', hs, 'heat sink %.0f x %.0f x %.0f + resistor' % (HEATSINK['w'], HEATSINK['h'], HEATSINK['t'])),
        ('inner cable guide', guide, 'CH_CableGuide outline'),
        ('corner blocks under the feet', 4 * CORNER_BLOCK['layers'] * CORNER_BLOCK['t'] * CORNER_BLOCK['size'] ** 2 * 1e-6,
         'owner: two 19 mm MDF squares 60 x 60 in each corner'),
        ('corner cuts and backing blocks', cut_corners_l(),
         'two 19 mm MDF squares %g x %g in each upper front corner, and the inside the cuts take beyond them' % ((CUT_BLOCK['size'],) * 2)),
        ('hatch in the right side', 0.0, 'its lid is flush inside; the gap round it gives 0.01 L, counted as nothing'),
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
# The net air may miss 50 L by this: the deeper, flush woofer leaves 49.45 at the owner's height (774; the tweeter 905.4 above the
# floor), which moves the tuning by under 0.1 Hz (docs/sound-design.md, section 3). 0.3 until 2026-12-27
NET_TOL_L = 0.6


def problems() -> list:
    out = []
    (_, u1, u0), (_, l1, l0) = braces()
    if abs(net_air_l() - 50.0) > NET_TOL_L:
        out.append('net air %.2f L, 50.0 wanted (height for 50 L: %.1f mm)' % (net_air_l(), height_for()))
    # the woofer's cut-out above the upper brace, which no longer follows it (UPPER_BRACE_TOP)
    cut_bot = WOOFER_Z - WOOFER_CUTOUT_D / 2
    if cut_bot - u1 < 5.0:
        out.append('the woofer\'s cut-out %.1f mm above the upper brace (5 wanted)' % (cut_bot - u1))
    # the woofer's recess: MDF left behind it for the T-nuts' barrels, and between it and every screw head and socket in the face
    if TB - WOOFER_RECESS < TNUT['barrel'] + 2.0:
        out.append('%.1f mm of MDF behind the woofer\'s recess (%.0f wanted)' % (TB - WOOFER_RECESS, TNUT['barrel'] + 2.0))
    face = [(h.x, h.z, h.d) for h in holes() if h.panel == 'baffle' and h.face == 'outer' and 'socket' in h.what]
    face += [((-1 if into == 'side_left' else 1) * (W / 2 - screw_from_face(th, into, p)), ZB + T + p, SCREW['head_d'])
             for th, into, _, pos in screw_rows() if th == 'baffle' for p in pos]
    web = min(math.hypot(x - WOOFER_X, z - WOOFER_Z) - d / 2 for x, z, d in face) - WOOFER_RECESS_D / 2
    if web < RECESS_WEB_MIN - 1e-6:
        out.append('%.2f mm of MDF between the woofer\'s recess and a screw or socket (%.0f wanted)' % (web, RECESS_WEB_MIN))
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
    if RADIATOR_Y - RAD_RECESS_D / 2 < Y0 + TB or RADIATOR_Y + RAD_RECESS_D / 2 > Y0 + D - T:
        out.append('radiator frame over a joint')
    # its recess: MDF behind it for the T-nuts' barrels, and between it and the guard's sockets
    if T - RAD_RECESS < TNUT['barrel'] + 2.0:
        out.append('%.1f mm of MDF behind the radiators\' recesses (%.0f wanted)' % (T - RAD_RECESS, TNUT['barrel'] + 2.0))
    web = min(math.hypot(h.y - RADIATOR_Y, h.z - rz) - h.d / 2 for h in holes() if h.panel.startswith('side') and 'socket' in h.what) - RAD_RECESS_D / 2
    if web < RECESS_WEB_MIN - 1e-3:
        out.append('%.2f mm of MDF between a radiator\'s recess and a guard socket (%.0f wanted)' % (web, RECESS_WEB_MIN))
    # the braces' wire hole: what passes it fills at most half of it (spec 2026-12-26, 5.2)
    hole_a = math.pi * (WIRE_HOLE_D / 2) ** 2
    if sum(WIRE_BUNDLE.values()) > 0.5 * hole_a:
        out.append('the braces\' wire hole Ø%g is %.0f %% full (50 wanted at most)' % (WIRE_HOLE_D, 100 * sum(WIRE_BUNDLE.values()) / hole_a))
    # the board on the floor (spec 2026-12-26, 5.2): clear of the sides, of Rw and of the posts' studs, room under the lower brace;
    # its feet on the corner blocks well inside them, those on the floor clear of them
    c, stack = CORNER_BLOCK['size'] / 2, T + BLOCKS_H                # the corner blocks' half size; their tops above the bottom face
    bb = board_box()
    if IW / 2 - max(-bb['x0'], bb['x1']) < 5.0:
        out.append('the board %.1f mm from a side (5 wanted)' % (IW / 2 - max(-bb['x0'], bb['x1'])))
    # Rw's heat sink hangs above the board's parts, or stands clear in front of the board; air under the lower brace to leave its fins
    for what, (lo, hi) in (('Rw', rw_box()), ('Rw\'s heat sink', heat_sink_box())):
        if bb['y0'] - hi[1] < 8.0 and lo[2] - bb['z_parts'] < 5.0:
            out.append('%s: %.1f mm in front of the board (8 wanted) and %.1f above its parts (5 wanted)' % (what, bb['y0'] - hi[1], lo[2] - bb['z_parts']))
    if l0 - heat_sink_box()[1][2] < 10.0:
        out.append('Rw\'s heat sink %.1f mm under the lower brace (10 wanted)' % (l0 - heat_sink_box()[1][2]))
    if (Y0 + D - T) - bb['y1'] < POST_INSIDE + 10.0:
        out.append('the board\'s back edge %.1f mm from the back (%.0f wanted: the posts\' studs and nuts)' % (
            (Y0 + D - T) - bb['y1'], POST_INSIDE + 10.0))
    if l0 - bb['z_parts'] < 50.0:
        out.append('the board\'s tallest parts %.1f mm under the lower brace (50 wanted)' % (l0 - bb['z_parts']))
    for x, y, on in board_feet():
        if on == 'block':                                             # the grommet inside the block it stands on
            inside = max(c - max(abs(x - bx), abs(y - by)) for bx, by in corner_blocks_xy()) - GROMMET['od'] / 2
            if inside < 3.0:
                out.append('a board foot\'s grommet %.1f mm inside its corner block (3 wanted)' % inside)
        else:                                                         # the tube clear of every block it stands beside
            off = min(_rect_to_point(bx - c, bx + c, by - c, by + c, x, y) for bx, by in corner_blocks_xy()) - FOOT['tube_od'] / 2
            if off < 3.0:
                out.append('a board foot on the floor %.1f mm off a corner block (3 wanted)' % off)
    # Rw's heat sink on the baffle (spec 2026-12-26, 5.3): over the front corner blocks, under the lower brace, clear of the sides
    (hx0, _, hz0), (hx1, _, hz1) = heat_sink_box()
    if hz0 - (ZB + stack) < 5.0 or l0 - hz1 < 5.0:
        out.append('Rw\'s plate %.1f mm above the corner blocks and %.1f mm under the lower brace (5 wanted)' % (hz0 - (ZB + stack), l0 - hz1))
    if max(-hx0, hx1) > IW / 2 - 10.0:
        out.append('Rw\'s plate %.1f mm from a side (10 wanted)' % (IW / 2 - max(-hx0, hx1)))
    # feet: each foot's top face inside the box's edges (the beans reach past the side faces by design), its E-nut and pin over its
    # corner block, the bottom's screws clear of every foot, the bolt's thread in the E-nut and its tip inside the bore, the
    # pockets' wall, the bolt head off the floor
    for (x, y), (px, py), (bx, by) in zip(feet_xy(), pin_xy(), corner_blocks_xy()):
        ends = min(y - Y0, Y0 + D - y) - FEET['top_side'] / 2          # the top is square to the box; a back foot's reaches past
        edge = min(ends, W / 2 - abs(x) - foot_top_x(True)[1]) if _is_front(y) else ends          # the side face by design
        if edge < 2.0:
            out.append('a foot\'s top face %.1f mm from the box edge (2 wanted)' % edge)
        if max(abs(x - bx), abs(y - by)) > c - FEET['enut_drill'] / 2 - 3.0:
            out.append('a foot\'s insert not over its corner block')
        if max(abs(px - bx), abs(py - by)) > c - FEET['pin_hole_mdf_d'] / 2:
            out.append('a foot\'s pin hole not inside its corner block')
    for x, y, head_d in bottom_screws():
        gap = foot_top_gap(x, y) - head_d / 2
        if gap < FOOT_SCREW_CLEAR - 1e-6:
            out.append('a bottom screw at (%.1f, %.1f) from the left and front edges, its head %.1f mm off a foot\'s top face '
                       '(%.0f wanted): under a foot' % (from_left(x), from_front(y), gap, FOOT_SCREW_CLEAR))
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
        out.append('a foot\'s pocket wall %.2f mm, its counterbore to a pad\'s pocket (1.5 wanted)' % pocket_wall())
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
    # T-nuts: the woofer's flanges inside x 112 (the side panels' edges) and clear of its basket there; the radiators'
    # flanges clear of their cut-outs
    for h in holes():
        if 'woofer screw' in h.what:
            if abs(h.x) + TNUT['flange_d'] / 2 > IW / 2:
                out.append('woofer T-nut flange over the side panel edge: x %.1f' % h.x)
            if math.hypot(h.x - WOOFER_X, h.z - WOOFER_Z) - TNUT['flange_d'] / 2 < WOOFER_BASKET_R_INNER + 1.0:
                out.append('woofer T-nut flange against the basket')
        if 'radiator screw' in h.what:
            if math.hypot(h.y - RADIATOR_Y, h.z - radiator_z()) - TNUT['flange_d'] / 2 < RAD_CUTOUT_D / 2:
                out.append('radiator T-nut flange over the cut-out')
    # the threaded inserts (owner, 2026-12-26): each screw reaching through most of its insert (REACH_MIN), its tip inside the insert
    # or clear of the hole's bottom by INSERT_PAST; the board's washer and screw head down the foot's tube; no hole through its panel
    for name, reach, size in (('the board\'s foot screw', board_screw_reach(), 'M3'), ('Rw\'s plate screw', plate_screw_reach(), 'M4')):
        if not REACH_MIN * INSERT[size]['l'] < reach <= INSERT[size]['l']:
            out.append('%s reaches %.1f mm into its %s x %g insert (through more than half, tip inside, wanted)' % (
                name, reach, size, INSERT[size]['l']))
    if max(BOARD_SCREW['washer_d'], BOARD_SCREW['head_d']) >= FOOT['tube_id']:
        out.append('the board\'s foot screw\'s washer or head does not pass the foot\'s Ø%g tube' % FOOT['tube_id'])
    out += hatch_problems()
    if insert_depth('M3') >= T or insert_depth('M4') >= T:
        out.append('an insert\'s hole goes through a %g mm panel' % T)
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


def hatch_problems() -> list:
    out = []
    path = hatch_board_path()
    for k, least in (('front', 3.0), ('back', 3.0), ('over_parts', 5.0), ('under_brace', 5.0)):
        if path[k] < least:
            out.append('the crossover board through the hatch: %.1f mm %s (%.0f wanted)' % (path[k], k, least))
    reach = hatch_screw_reach()
    if not REACH_MIN * INSERT['M4']['l'] < reach <= INSERT['M4']['l']:
        out.append('the lid\'s screws reach %.1f mm into their inserts' % reach)
    if INSERT['M4']['l'] > hatch_ledge_t():
        out.append('the lid\'s inserts longer than the ledge is thick')
    if hatch_lip_t() - HATCH_SCREW['head_h'] < 3.5:
        out.append('%.1f mm of lip under the lid\'s screw heads (3.5 wanted)' % (hatch_lip_t() - HATCH_SCREW['head_h']))
    r_in = INSERT['M4']['hole_d'] / 2
    lip, opening = hatch_rect('lip'), hatch_rect('opening')
    edge = lambda q, r: min(abs(q[0] - r[0]), abs(r[1] - q[0]), abs(q[1] - r[2]), abs(r[3] - q[1]))
    for q in hatch_screws():
        if edge(q, lip) < HATCH_SCREW['head_d'] / 2 + 2.5 or edge(q, opening) < r_in + HATCH_WEB:
            out.append('a lid screw at (%.1f, %.1f) too near the lip\'s edge or the opening' % q)
    # the joints' short screws, as lines in (u, v) from the panel's edge to their tips: off the opening, off the lid's inserts, and
    # under the recess's floor
    r_s = 2.0
    tip = {th: SCREW_SHORT['l'] - {q.name: q.t for q in panels()}[th] for th in ('baffle', 'back', 'bottom')}
    if SCREW_SHORT['from_face'] - r_s - HATCH['recess_depth'] < HATCH_WEB - 1e-6:
        out.append('the short screws under %.0f mm behind the hatch\'s recess' % HATCH_WEB)
    ends = dict(baffle=opening[0], back=ID - opening[1], bottom=opening[2])
    for th, into, _, pos in screw_rows():
        for p in pos:
            if not screw_short(th, into, p):
                continue
            if ends[th] - tip[th] < HATCH_WEB - 1e-6:
                out.append('a short screw through the %s ends %.1f mm from the hatch\'s opening' % (th, ends[th] - tip[th]))
            a, b = dict(baffle=((0, p), (tip[th], p)), back=((ID, p), (ID - tip[th], p)), bottom=((p, 0), (p, tip[th])))[th]
            for q in hatch_screws():
                near = tuple(min(max(q[i], min(a[i], b[i])), max(a[i], b[i])) for i in (0, 1))
                if math.dist(q, near) < r_in + r_s + HATCH_WEB - 0.1:
                    out.append('a short screw through the %s at %.1f runs into a lid insert at (%.1f, %.1f)' % ((th, p) + q))
    # the braces' screws through the face, and the radiator's recess, over the hatch
    top = HATCH['recess'][3]
    if braces()[1][2] + BRACE_T / 2 - (ZB + T) - SCREW['head_d'] / 2 - top < HATCH_WEB:
        out.append('the lower brace\'s screws too near the hatch')
    if radiator_z() - RAD_RECESS_D / 2 - (ZB + T) - top < 10.0:
        out.append('the hatch too near the radiator\'s recess')
    return out


def cut_list() -> list:
    """one box; the pair needs twice this. (part, quantity, size a x b x thickness, notes)"""
    ww, wd = brace_window()
    rows = [(p.name, 1, p.a, p.b, p.t, p.along) for p in panels()]
    rows.append(('brace', 2, IW, ID, BRACE_T, 'width x depth; four windows %g x %g, corners R%g, between rails %g and bars %g on '
                 'the centre lines; a Ø%g hole through the back rail on the middle, %g from the back edge' % (
                     ww, wd, BRACE_CORNER_R, BRACE_RAIL, BRACE_BAR, WIRE_HOLE_D, (Y0 + D - T) - wire_hole_xy()[1])))
    rows.append(('corner block', 4 * CORNER_BLOCK['layers'], CORNER_BLOCK['size'], CORNER_BLOCK['size'], CORNER_BLOCK['t'],
                 'two glued in each inner corner of the floor, under the feet'))
    rows.append(('backing block', len(CUT_BLOCKS) * CUT_BLOCK['layers'], CUT_BLOCK['size'], CUT_BLOCK['size'], CUT_BLOCK['t'],
                 'two glued in each upper front inner corner, against the top, the baffle and the side, behind the corner cut'))
    (a0, a1, b0, b1), (c0, c1, d0, d1) = hatch_rect('lip'), hatch_rect('middle')
    rows.append(('hatch lid', 1, a1 - a0, b1 - b0, T, 'stepped: the lip %g thick all round, the middle %g x %g at full thickness; '
                 'cut after the opening, to fit it (drawing B06l)' % (hatch_lip_t(), c1 - c0, d1 - d0)))
    return rows


def report() -> dict:
    (_, u1, u0), (_, l1, l0) = braces()
    ww, wd = brace_window()
    bb, yi0, floor = board_box(), Y0 + TB, ZB + T
    rnd = lambda box: [[round(v, 2) for v in p] for p in box]
    bundle = sum(WIRE_BUNDLE.values())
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
        brace_window=brace_window(), brace_windows=[[round(v, 2) for v in w_] for w_ in brace_windows()],
        brace_open_pct=round(100 * 4 * ww * wd / (IW * ID), 1),
        wire_hole=dict(d=WIRE_HOLE_D, xy=[round(v, 2) for v in wire_hole_xy()],
                       from_back_inner=round((Y0 + D - T) - wire_hole_xy()[1], 2),
                       bundle_mm2={k: round(v, 1) for k, v in WIRE_BUNDLE.items()},
                       fill_pct=round(100 * bundle / (math.pi * (WIRE_HOLE_D / 2) ** 2), 1)),
        corner_cuts=dict(leg_mm=CUT_LEG, depth_at_corner_mm=round(CUT_LEG / math.sqrt(3.0), 2),
                         to_woofer_frame_mm=round(cut_to_woofer_frame(), 2), mdf_behind_min_mm=round(mdf_behind_cut(), 2),
                         blocks=[dict(side=b['side'], from_left=[round(from_left(v), 1) for v in b['x']],
                                      from_front=[round(from_front(v), 1) for v in b['y']],
                                      below_top=[round(below_top(v), 1) for v in reversed(b['z'])], layers=b['layers']) for b in CUT_BLOCKS],
                         blocks_clear_mm={k: round(v, 2) for k, v in cut_block_clearances().items()},
                         air_l=round(cut_corners_l(), 4)),
        board=dict(XBOARD, box={k: round(v, 2) for k, v in bb.items()},
                   left_from_left_inner=round(bb['x0'] + IW / 2, 1), back_from_back_inner=round((Y0 + D - T) - bb['y1'], 1),
                   under_above_floor=round(bb['z_under'] - floor, 2), parts_top_above_floor=round(bb['z_parts'] - floor, 2),
                   parts_under_lower_brace_mm=round(l0 - bb['z_parts'], 2),
                   feet=[dict(from_left=round(from_left(x), 1), from_baffle=round(y - yi0, 1), on=on, tube=board_foot_tube(on))
                         for x, y, on in board_feet()]),
        heatsink=dict(HEATSINK, box=rnd(heat_sink_box()), rw_size=rw_size(), rw_box=rnd(rw_box()),
                      rz_top_from_baffle=round(rw_box()[1][1] - yi0, 2), board_past_rz_mm=round(bb['y0'] - rw_box()[1][1], 2)),
        feet=dict(FEET, at_from_left_front=[(round(from_left(x), 1), round(from_front(y), 1)) for x, y in feet_xy()],
                  pins_at_from_left_front=[(round(from_left(x), 1), round(from_front(y), 1)) for x, y in pin_xy()],
                  pin_offset_y=[pin_offset_y(_is_front(y)) for _, y in feet_xy()],
                  span_front_back=feet_span(), tilt_deg=TILT_DEG, front_taller_mm=round(tilt_front_out(), 3),
                  back_h_mm=round(foot_h(False), 3), front_h_mm=round(foot_h(True), 3), stand_mm=round(stand_h(), 3),
                  past_foot_mm=dict(back=round(bolt_past_foot(False), 3), front=round(bolt_past_foot(True), 3)),
                  from_side_mm=FOOT_FROM_SIDE, from_end_mm=FOOT_FROM_END, pad_offset_mm=round(pad_offset(), 3),
                  tip_x_mm=round(foot_tip_x(), 2), pocket_wall_mm=round(pocket_wall(), 3),
                  bottom_screw_keep_mm=dict(side=round(bottom_screw_keep(False), 2), end=round(bottom_screw_keep(True), 2)),
                  bottom_screws_clear_mm=round(min(foot_top_gap(x, y) - hd / 2 for x, y, hd in bottom_screws()), 2),
                  bolt_head_inside_mm=round(bolt_head_inside(), 3), tweeter_above_floor_mm=round(tweeter_above_floor(), 2),
                  box_height_for_906_mm=round(height_for_tweeter(), 1),
                  note='printed feet: box/build_feet.py, feet_report.json'),
        inserts=dict(make=INSERT_MAKE, sizes=INSERT, past=INSERT_PAST, depth=dict(M3=insert_depth('M3'), M4=insert_depth('M4')),
                     count=insert_count(), board_screw=dict(BOARD_SCREW, reach_mm=round(board_screw_reach(), 2)),
                     plate_screw=dict(PLATE_SCREW, reach_mm=round(plate_screw_reach(), 2)), tie_screw=TIE_SCREW,
                     hatch_screw=dict(HATCH_SCREW, reach_mm=round(hatch_screw_reach(), 2)), nut_h=NUT_H, socket_max_mm=insert_socket_max(),
                     note='hole_d a start (Accu-Components\' chart for comparable inserts), settled by a test insert in an off-cut'),
        screws=screw_count(),
        hatch=dict(HATCH, opening=hatch_rect('opening'), lip=hatch_rect('lip'), middle=hatch_rect('middle'), lip_t=hatch_lip_t(),
                   ledge_t=hatch_ledge_t(), screws_uv=[[round(a, 2) for a in q] for q in hatch_screws()],
                   board_path_mm={k: round(v, 2) for k, v in hatch_board_path().items()}),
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
