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
"""
import json
import math
import os
import sys
from typing import NamedTuple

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


def lowest_woofer_tnut_flange_z() -> float:
    lows = [WOOFER_Z + WOOFER_BOLT_PCD / 2 * math.cos(math.radians(WOOFER_BOLT_ROT + 360.0 * k / WOOFER_BOLTS)) for k in range(WOOFER_BOLTS)]
    return min(lows) - TNUT['flange_d'] / 2


def upper_brace_top() -> float:
    """just under the woofer's cut-out, and under its lowest T-nuts' flanges on the baffle's inner face; on a half
    millimetre below the top, for the builder's rule"""
    z = min(WOOFER_Z - WOOFER_CUTOUT_D / 2 - BRACE_CLEAR, lowest_woofer_tnut_flange_z() - TNUT_BRACE_CLEAR)
    return ZT - math.ceil((ZT - z) * 2.0 - 1e-9) / 2.0


def braces() -> list:
    """(name, z of the top face, z of the bottom face) in head coordinates. The upper brace sits just under the woofer's
    cut-out and T-nuts; the radiators' centres one keep-out radius below it; the lower brace one keep-out radius below them."""
    top_u = upper_brace_top()
    upper = ('upper', top_u, top_u - BRACE_T)
    top_l = radiator_z() - RAD_KEEP_R - BRACE_CLEAR
    lower = ('lower', top_l, top_l - BRACE_T)
    return [upper, lower]


def radiator_z() -> float:
    return upper_brace_top() - BRACE_T - BRACE_CLEAR - RAD_KEEP_R


RADIATOR_Y = Y0 + TB + ID / 2           # the side panels' middle


def brace_window() -> tuple:
    return IW - 2 * BRACE_RAIL, ID - 2 * BRACE_RAIL


def brace_volume_l() -> float:
    ww, wd = brace_window()
    window = ww * wd - (4 - math.pi) * BRACE_CORNER_R ** 2
    return (IW * ID - window) * BRACE_T * 1e-6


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
# Feet (owner, 2026-12-23): rubber-metal buffers Ø50 x 30, one side rubber, the other a metal plate with a threaded stud,
# near each corner over a reinforced floor: two glued 19 mm MDF squares 60 x 60 in each inner corner. First M10 x 28
# studs in M10 E-nuts 15 long; then (owner, 2026-12-24) "M8x20mm" with a 2 deg backward tilt: zinc M8 E-nuts 20 long (Ø11
# hole: Accu-Components and McMaster give 11 for M8 x 20), the back feet screwed fully in, the front feet out by the
# span x tan 2 deg (tilt_front_out()), locked with an M8 nut and washer against the bottom. Past the E-nut a Ø9 bore 32 deep
# takes a stud up to 28 long fully in, drill point included (the feet's stud length is the owner's buy; 20 assumed).
FEET = dict(buffer_d=50.0, buffer_h=30.0, stud='M8', stud_l=20.0, enut_l=20.0, enut_drill=11.0, stud_clear_d=9.0,
            bore_depth=32.0, lock_nut=6.5, lock_washer=1.6)
TILT_DEG = 2.0                        # owner, 2026-12-24: backward, the front feet out, the back feet fully in
MIN_ENGAGE = 10.0                     # M8 thread left in the zinc E-nut under a front foot: 1.25 x d
CORNER_BLOCK = dict(size=60.0, layers=2, t=19.0)                    # per inner corner of the floor, glued before assembly
STUD_INSERT_D, STUD_INSERT_DEPTH = 8.5, 15.0                         # the head's M6 E-nuts (head/README: at most 15 deep)


def feet_xy() -> list:
    """(x, y) of the four feet: on the corner blocks' centres"""
    c = CORNER_BLOCK['size'] / 2
    return [(sx * (IW / 2 - c), y) for sx in (-1, 1) for y in (Y0 + TB + c, Y0 + D - T - c)]


def feet_span() -> float:
    """front to back, centre to centre"""
    ys = sorted({y for _, y in feet_xy()})
    return ys[-1] - ys[0]


def tilt_front_out() -> float:
    """how much further the front feet stand out of their E-nuts than the back feet, for TILT_DEG backward"""
    return feet_span() * math.tan(math.radians(TILT_DEG))


def front_engaged() -> float:
    """thread a front foot keeps in its E-nut: the shorter of stud and E-nut, less what stands out"""
    return min(FEET['stud_l'], FEET['enut_l']) - tilt_front_out()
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
    # bottom: the four feet - the stud's clearance through the bottom into the corner blocks, then the E-nut's bore
    for x, y in feet_xy():
        out.append(Hole('bottom', 'foot: stud clearance past the E-nut, into the corner block', FEET['stud_clear_d'], FEET['bore_depth'], x, y, ZB))
        out.append(Hole('bottom', 'foot: M8 E-nut 20 long, flush', FEET['enut_drill'], FEET['enut_l'], x, y, ZB))
    return out


def guards() -> dict:
    """the guards' socket positions (box/guards_report.json, written by box/build_guards.py): the woofer's in head (x, z),
    the radiator's as offsets (along Y, along Z) from its centre"""
    with open(os.path.join(HERE, 'guards_report.json'), encoding='utf-8') as fh:
        r = json.load(fh)
    return dict(woofer=[tuple(p) for p in r['woofer']['anchors_xz']], radiator=[tuple(p) for p in r['radiator']['anchors_xy']],
                hole_d=r['socket']['hole_d'], hole_depth=r['socket']['hole_depth'])


# ---------------------------------------------------------------- screws (clamps while the glue sets; design §2)
SCREW = dict(size='4.0 x 50 chipboard screw, countersunk', pilot=3.0, clearance=4.5, edge=40.0, pitch=150.0)


def screw_rows() -> list:
    """(panel screwed through, panel screwed into, along, positions along the joint from its start) - the plan the
    drawings show. Each screw sits on the middle of the receiving edge's thickness."""
    rows = []

    def spaced(length):
        n = max(2, int(math.ceil((length - 2 * SCREW['edge']) / SCREW['pitch'])) + 1)
        step = (length - 2 * SCREW['edge']) / (n - 1)
        return [round(SCREW['edge'] + i * step, 1) for i in range(n)]

    for cap in ('top', 'bottom'):
        rows.append((cap, 'baffle', 'width', spaced(W)))
        rows.append((cap, 'back', 'width', spaced(W)))
        rows.append((cap, 'side_left', 'depth', spaced(ID)))
        rows.append((cap, 'side_right', 'depth', spaced(ID)))
    for face in ('baffle', 'back'):
        rows.append((face, 'side_left', 'height', spaced(IH)))
        rows.append((face, 'side_right', 'height', spaced(IH)))
    # the braces: glued on all four edges, pulled tight by two screws through each side and two through the back (none
    # through the baffle, the show face: glue and clamps there). Positions along the brace's edge, at its mid-thickness.
    for brace in ('upper', 'lower'):
        for side in ('side_left', 'side_right'):
            rows.append((side, 'brace_' + brace, 'depth', [SCREW['edge'], ID - SCREW['edge']]))
        rows.append(('back', 'brace_' + brace, 'width', [SCREW['edge'], IW - SCREW['edge']]))
    return rows


# ---------------------------------------------------------------- volume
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
    cut_bot = WOOFER_Z - WOOFER_CUTOUT_D / 2
    if cut_bot - u1 < 5.0:
        out.append('upper brace %.1f mm under the woofer cut-out' % (cut_bot - u1))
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
    # feet: the buffer inside the bottom's outline, the stud's end inside the corner blocks, the blocks under the lower brace
    for x, y in feet_xy():
        edge = min(W / 2 - abs(x), y - Y0, Y0 + D - y) - FEET['buffer_d'] / 2
        if edge < 10.0:
            out.append('a foot %.1f mm from the box edge (10 wanted)' % edge)
    stack = T + CORNER_BLOCK['layers'] * CORNER_BLOCK['t']
    if FEET['bore_depth'] > stack - 5.0:
        out.append('the feet\'s stud clearance reaches within 5 mm of the corner blocks\' top')
    if FEET['bore_depth'] < max(FEET['enut_l'], FEET['stud_l']) + 2.0:
        out.append('a back foot\'s stud cannot go fully in')
    if FEET['enut_l'] > stack - 10.0:
        out.append('the E-nut leaves under 10 mm of the bottom and blocks above it')
    out_f = tilt_front_out()
    if front_engaged() < MIN_ENGAGE:
        out.append('a front foot keeps %.1f mm of thread engaged (%.0f wanted)' % (front_engaged(), MIN_ENGAGE))
    if FEET['bore_depth'] - 0.3 * FEET['stud_clear_d'] < 28.0 + 1.0:      # a 118 deg drill point is 0.3 d deep
        out.append('the feet\'s bore, less its drill point, does not take a 28 mm stud fully in')
    # the woofer's T-nut flanges (on the baffle's inner face) clear of the upper brace
    if lowest_woofer_tnut_flange_z() - braces()[0][1] < TNUT_BRACE_CLEAR - 1e-6:
        out.append('the woofer\'s lowest T-nut flanges %.2f mm above the upper brace (%.0f wanted)' % (
            lowest_woofer_tnut_flange_z() - braces()[0][1], TNUT_BRACE_CLEAR))
    if out_f < FEET['lock_nut'] + FEET['lock_washer']:
        out.append('no room for the front feet\'s lock nut and washer')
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
        boards={n: dict(BOARDS[n], left_from_left_inner=round(board_box(n)['x0'] + IW / 2, 1),
                        top_below_inner_top=round((ZT - T) - board_box(n)['z1'], 1),
                        parts_to_motor_mm=round(board_box(n)['y_front'] - (Y0 + WOOFER_BEHIND_FLANGE), 1)) for n in BOARDS},
        heatsink=HEATSINK,
        feet=dict(FEET, at_from_left_front=[(round(from_left(x), 1), round(from_front(y), 1)) for x, y in feet_xy()],
                  span_front_back=feet_span(), tilt_deg=TILT_DEG, front_out_mm=round(tilt_front_out(), 2),
                  front_engaged_mm=round(front_engaged(), 2)),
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
