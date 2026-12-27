"""build_closed_head.py - forked from printed-transmission-line-speaker/build_tl_v2.py @ 7afe734 (code MIT, design CC BY-SA 4.0).

The closed Q head of the passive 3-way speaker (docs/superpowers/specs/2026-12-18-closed-head-design.md): the SICA
coax sits in a sealed bubble that rests on the plain MDF woofer box. No transmission line is built: TL v2 supplies only
the head's shape. Its body, rear cap and amplifier bay are gone.

Run headless, from head/:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python build_closed_head.py

Writes closed_head.blend and closed_head_report.json next to this script (CH_OUT changes the prefix; CH_BOX_W the box
width, default 260). Never opens an existing .blend.

Units are millimetres. X = width, Y = depth (front is -Y), Z = up. The driver axis is at Z4, TL v2's value, pinned.

Prior art checked: TL v2's build script (forked, not imported: its build_head is tangled with the body); Blender's
boolean solvers (used: MANIFOLD, fallback EXACT), as in TL v2.

How it is built
  Head     : one closed wall outline in (y, r) per azimuth, joined into a skin (column_mesh). Its front is Q (q_profile.py,
             spec 2026-12-24-q-head-design.md): flat from the seam to r 90, rolled back to the widest point, then the petal back
             at 45 degrees onto the bubble; the nose between them is solid, printed as infill (see BACK_FILL). Cage, ribs:
             unions. Since the revision of 2026-12-22 the bubble is bubble.py's 0.75 teardrop: the head carries it to a socket
             that ends at the seam (layout.Y_SEAM), the tail from its spigot in that socket to tip A. Then the head is cut flush
             with the box (cut_to_box: its top grown by the gaps, with the two corner cuts).
  Ring, protector: as in TL v2; the ring flat since the Q head. The protector's four magnets are printed into the head
             (printed_magnet_pockets: closed pockets, one print pause), its feet hold magnets too.
"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from math import pi, sin, cos, tan, sqrt, radians, hypot, copysign, atan2
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ornament                                            # noqa: E402  (the engraved pattern)
import es_profile as es                                    # noqa: E402  (the driver's numbers and the ring over its screws)
import layout                                              # noqa: E402  (the box and the new positions, 2026-12-18)
import shells                                             # noqa: E402  (normals that keep hollows hollow, 2026-12-19)
import bubble                                             # noqa: E402  (the bubble's 0.75 teardrop and tip A, 2026-12-22)
import q_profile as qp                                    # noqa: E402  (the Q front, 2026-12-24)

# ============================== parameters ==============================
WALL = 6.0
# the front (Q head, 2026-12-24): flat at the ring's height (q_profile.z_ring) from the frame's top edge (es.R_S) out to r 90, then
# rolled back to the outline (four petals, 180 at the tips, 135 in the gaps), and a 45-degree back onto the bubble. Its definition
# is q_profile.py's, shared with the audits and the simulation's skin. From r 61.5 to the seam at r 81.5 it is a separate ring
# (CH_Ring) that hides the driver's screws; the head carries it from the seam outwards. The seat does not move.
# driver seat, SICA 5.5 C 1.5 CP (Z002810), sheet dated 14/12/23 (revision 2026-12-19): flange Ø148 x 6.0;
# cut-out Ø113 (sheet and web page; the basket is Ø112 on the drawing); 6 holes on Ø138 every 60 deg (its web page: Ø139;
# holes Ø4.2 on the sheet, Ø5 on the web page). The drawing also shows a 0.5 mm layer over the whole flange front (probably a
# gasket): the 6.0 is the flange alone (measured on the sheet, 2026-12-24: 6.16 mm from the flange front, 6.67 from the top).
RB = 87.5                        # TL v2's bore radius (its run 3): kept for the revolve's steps
FLANGE_DEPTH = 6.0               # recess depth = driver front to back of flange, so the driver's front is flush
RECESS_R = es.LEDGE_R0           # Ø149: 0.5 mm clearance on the Ø148 flange
# the driver's front, flush with the recess edge (2026-12-07). Since 2026-12-17 the head's surface ends at the seam (es.R_SEAM):
# a wall goes back from the curve to a flat ledge at the driver's front, and the ring rests on the ledge and the flange.
RECESS_FRONT = es.DRIVER_FRONT_Y
Y_SEAT = RECESS_FRONT + FLANGE_DEPTH   # seat face: the back of the flange rests here
OPEN_R = 56.5                    # Ø113 opening: SICA's cut-out (owner, 2026-12-24), the Ø112 basket passes with 0.5 mm all round
# behind the seat face the ring opens into the bulb along a round (2026-12-08: free air flow towards
# the back of the driver, while the ring stays thick enough to hold it rigidly): an arc of SEAT_ROUND_R from the seat face's
# inner edge out to 45 degrees (the head prints mouth-up, so 45 is the most the inside may overhang), a straight
# 45-degree run, and a small concave round into the bulb's first knot. The arc was the largest opening that kept
# HOLE_WALL_MIN round the first (M8-outer) inserts; with the M6-outer inserts of 2026-12-08 it leaves about 3.1 mm.
# It replaces a 12 mm cylinder at Ø144 and a 43-degree chamfer.
# SICA 5.5 (2026-12-19): its opening is 15 mm narrower and its seat 7.7 mm further back, so the 45-degree line no longer reaches
# the bulb ahead of its first knot: it runs on until it meets the bulb's own curve (about Y -33), and the plastic between it and
# the bulb's front is printed as infill with Q's nose (back_fill_props; the space behind the flare until the Q head). The arc is 20, not 30: a larger arc
# moves the line further in (30 would add 470 g of plastic, 20 adds about 50 g as infill); 20 keeps 2.3 mm to the inserts.
SEAT_ROUND_R = 20.0
SEAT_OUT_R = 102.0
HOLE_PCR = es.HOLE_PCR
# blind holes for self-tapping threaded inserts, M4 inside and M6 outside, for M4 screws (2026-12-08; SICA's 2023 sheet gives the driver's
# holes as Ø4.2, which an M5 screw does not pass). Hole Ø5.0: the 5 mm drill, the standard tap drill for M6 x 1.0.
# Replaces M5/M8 x 1.25 inserts in Ø7.3 holes (2026-12-07). At least 10 deep; 14 leaves room below the insert.
# Printed holes come out a little small: test-print the seat and set one insert before printing the head.
INSERT_OD, HOLE_R, HOLE_DEPTH, HOLE_CHAMFER, HOLE_WALL_MIN = 6.0, 2.5, 14.0, 0.5, 2.0
HOLE_AZ = (30.0, 90.0, 150.0, 210.0, 270.0, 330.0)   # deg from straight down (TL v2: "towards the body"): none straight down, at the floor
# seat groove (2026-12-17): the silicone bead goes into a groove in the seat face between the opening and the insert holes,
# so the flange lands on plastic and the driver's front stays exactly at RECESS_FRONT (docs/sealing.md, section 3)
SEAT_BEAD_D = 1.5                # the bead, as applied
SEAT_GROOVE_W, SEAT_GROOVE_DEPTH = 2.5, 1.0     # holds 1.4 times the bead
SEAT_GROOVE_REPORT = {}
# the bubble (revision 2026-12-22): bubble.py's 0.75 teardrop (BULB scaled about Y -87.5, air r 75 or more to the motor's back,
# a straight taper, tip A). The head carries it to a socket that ends at the seam; the tail's spigot fills the socket.
Y_CLIP0 = -88.0                  # the seat ring blends into the bulb up to this y (TL v2 trimmed the head towards its body behind it)
SOCKET_Y0 = layout.Y_SEAM - layout.SOCKET_L          # 82 (88 until Task 3): the socket's front face, where the spigot's end sits
SOCKET_R = bubble.inner_r(layout.Y_SEAM)             # 70.55: the socket bore, the bubble's opening at the seam
SPIGOT_R_OUT = SOCKET_R - layout.SEAM_CLEAR          # 70.35
SPIGOT_R_IN = SPIGOT_R_OUT - layout.SPIGOT_T         # 64.35
SOCKET_LEAD_Y = layout.Y_SEAM - layout.SOCKET_LEAD['depth'] / tan(radians(layout.SOCKET_LEAD['angle_deg']))  # 105.15: the chamfer starts
GAP = 1.0                        # TL v2's air between head and body
D_AX = 2 * (RB + WALL) + GAP     # 188: TL v2's distance from the head's axis to run 3's; only the revolve's steps use it
# cage. Version 3 (2026-12-12): 25 mm deeper (point at Y 95, was 70) and its hooks on the widest hoop instead of the middle
# one, so it takes about three times the rockwool. The open ring between wool and wall stays wider than the mouth. The ribs
# reached to Y 192 because their lower edge may lean 45 degrees at most in print.
# Revision 2026-12-22: the cage shrinks with the bubble, y' = -87.5 + 0.75 (y + 87.5) (bubble_map). Hook, eye, fin and bar sizes
# stay: they hold wool, not air. The ribs' mapped anchor (Y 122.1) lies in the tail, and ended at the socket's front face (then Y 88)
# their lower edge leaned 69.6 degrees. They are the hub's only support in the nose-up print, so they now carry it down to the
# print bed (ruling 2026-12-22, replaced 2026-12-23): from the hub's tip a 45-degree edge back and out to a foot on the bed (the
# seam plane), inside the socket's opening; a leg at r 60 up to the socket's front face (SOCKET_Y0); and from there a 45-degree
# edge forward and out to the wall.
# Owner 2026-12-23: nothing inside may hang free and ring. The leg and the knee hung from the wall like an 80 mm flap, so each rib
# now follows the wall (2 mm into its plastic) back to the socket's front face and runs into the thick ring there; its rear edge
# lies RIB_REAR_CLEAR ahead of the spigot's end and stands, in print, on a snap-off support (build_rib_support, owner's choice):
# five plates and a ring at the bed, each plate tied to its rib by SUP_TABS tabs across SUP_GAP, snipped off and lifted out.
def bubble_map(y):
    """a Y of the old bubble on the new one: scaled by bubble.S about the bulb's start"""
    return bubble.Y_ANCHOR + bubble.S * (y - bubble.Y_ANCHOR)


Y_CAGE_BASE, Y_APEX = bubble_map(-38.0), bubble_map(95.0)
Y_BED = layout.Y_SEAM            # the head prints nose up standing on its seam face: the support's feet stand on the same plane
RIB_REAR_CLEAR = 1.0             # the ribs' rear edge this far ahead of the spigot's end (SOCKET_Y0): the tail meets the seam, not the ribs
RIB_RING_IN = 2.0                # how far the ribs run into the ring behind the socket's front face
RIB_STEP_CLEAR = 1.0             # the ribs' 45-degree step down onto the ring: this far from the spigot's front outer corner
SUP_GAP = 2.0                    # snap-off support: the air between its plates and the ribs' rear edges, crossed only by the tabs
SUP_TABS, SUP_TAB, SUP_TAB_IN = 6, (1.6, 1.6), 0.3   # tabs per rib; their width along the rib and thickness; how far into rib and plate
SUP_R_OUT = 62.5                 # the plates' and tabs' outer edge, inside the tail's spigot bore (SPIGOT_R_IN 64.35) by more than
SUP_BORE_CLEAR = 1.5             # this: a nub left on a rib after snipping stands in the tail's open bore, never in front of the
                                 # spigot's end (review 2026-12-23, I1: at 66 the outer tab sat 1 mm in front of it); 8 mm inside
                                 # the socket's bore, so the support lifts out through it
SUP_RING = (3.0, 4.0)            # the ring that ties the plates at the bed: radial width and height
SUP_REPORT = {}
RIB_T, BAR_T, HOOP_FR = 3.0, 2.5, (0.26, 0.51, 0.76)
RIB_REPORT = {}
RIB_PLATES = []                  # (name, outline, V, W, azimuth, rear edge y) of each main rib: the cable and seam bosses keep clear of them
# cage hooks, with a hole for nylon thread since 2026-12-10: each arrowhead now carries a diamond eye, so it grew from 7 x 10.5 x 2 mm to 10.8 x 16 x 2.4 mm.
# Owner 2026-12-23: no barbs and nothing hanging free; each hook is now a gusset in the corner between the widest hoop and the bar
# it stands at, joined to both, its eye in the middle (HOOK_H along Y from the hoop's front face).
HOOK_T, HOOK_EYE, HOOK_MIN_WEB = 2.4, (2.2, 2.0), 2.0   # thickness; the eye's half-diagonals along Y and radially; plastic round it
HOOK_H = 15.0                    # the gusset's height along Y in front of the hoop
HOOK_REPORT = {}
BAR_REPORT = []                  # bars that meet the flat floor: clipped to it, on the hoops' cone above it
# Q's nose (2026-12-24): the space between the rolled-back front and its 45-degree back is solid. Printed nose up, the arc to 110
# degrees and the 45-degree back need no support; the slicer fills the nose with sparse infill, which carries the acoustic surface
# (back_fill_props measures it, beyond a WALL-thick skin under the front).
Y_FIX = 106.0                    # the bubble's outside: the same points at every azimuth behind this y. Q's backs end on the bubble at
                                 # Y 103.23 at most (the tips, 16 mm along the profile past where they meet it at 89.17), and the seam
                                 # face is at Y 110 (ruling R8; back_path raises if a back ends behind it)
FRONT_N, BACK_N, OUT_N = 64, 52, 64   # points on Q's front (seam to widest point), on its back (widest point to the bubble), and on
                                 # the bubble from Y_FIX forward to where the back ends (2 mm apart in the gaps, as PROFILE_DY_FAIR)
BACK_FILL = 0.25                 # share of the nose counted as plastic in the mass: 15 % infill plus the skins
PROFILE_DY_FAIR = 2.0            # bulb profile step along Y: 6 mm left a row of teeth where the bulb's edge runs over the pipe
# speaker cable bores (TL v2, 2026-12-10): two flat 14 AWG pairs ("zip cord": two round insulated conductors side by side),
# one for each driver of the coax. Each bore is an oval just large enough for the cable. Sized for the thickest common 14 AWG
# zip cord: a 1.85 mm 19-strand conductor (Liberty 14-2C-P data sheet) in up to 1.07 mm of PVC (Southwire 14-2 CL2 zip,
# 3.99 mm per conductor), so 4.0 x 8.0 mm. Measure the cable before printing and set CABLE_LOBE_D and CABLE_PITCH (CH_CABLE_LOBE_D
# sets the lobe for one build: review focus 2). The head revision's Task 5 carries them in TL v2's pipes, tilted on the bubble's lower
# flanks (owner's sketch, 2026-12-22): see cable_bosses.
# Prior art checked (TL v2): cable glands (PG7 / M12) - rejected: round, for round cable, and a threaded hole in a printed wall.
CABLE_LOBE_D = float(os.environ.get('CH_CABLE_LOBE_D', 4.0))   # one insulated conductor's diameter
CABLE_PITCH = 4.0                                # spacing of the two (touching)
CABLE_CLEAR = 0.35                               # clearance all round
CABLE_BORE_L = CABLE_PITCH + CABLE_LOBE_D + 2 * CABLE_CLEAR      # 8.7 long (TL v2: along Y; here in the plane through the bubble's axis)
CABLE_BORE_W = CABLE_LOBE_D + 2 * CABLE_CLEAR                     # 4.7 wide (across that plane)
# wool holders (TL v2, 2026-12-08): rings of small fins standing out of the wall, which hold the absorbing material and
# anchor nylon thread through a diamond eye. TL v2's fins were one-way catches with a hook at the free edge; owner 2026-12-23:
# nothing may hang free, so each fin is now solid, joined along its whole root, the eye low in it. Two rings here: five fins in
# the bulb's neck and three in the tail's cone (TL v2 also had rings in its cap and body).
WOOL_T, WOOL_RAMP = 3.0, 1.5                      # thickness; ramp rise along the print direction per mm inwards
WOOL_EYE = (3.0, 2.5)                             # eye: half-diagonals along Y and inwards (a 6 x 5 mm diamond)
WOOL_MIN_WEB = 2.5                                # plastic round the eye, at least
# each ring of fins: part, name, fin azimuths, print direction along Y (the head prints -Y up, the tail +Y up), ramp, height
# above the wall and length of the top along the wall. Owner 2026-12-23: solid fins joined along their whole root, no hooks
WOOL_GATES = (dict(part='head', leg='neck', azs=(-90.0, -18.0, 54.0, 126.0, 198.0), sg=-1.0, ramp=WOOL_RAMP, h=12.0, top=6.0),
              dict(part='tail', leg='cone', azs=(60.0, 180.0, 300.0), sg=1.0, ramp=1.05, h=12.0, top=6.0))
# the tail's three fins (owner 2026-12-23): on its inner cone, which leans 28.4 degrees in towards the tip as the tail prints
# (+Y up), so a ramp no steeper than 45 degrees (1.05: 43.6) climbs only 0.41 mm off the wall per mm. Their foot TAIL_FIN_FOOT
# behind the place where the cone meets the spigot's bore (tail_bore_end_y)
TAIL_FIN_FOOT = 3.0
# Version 3 (2026-12-12): five fins in the bulb's neck, half-way between the cage's five ribs, for loose wool in the last
# 5 cm before the rear joint. The head prints mouth-up, so these fins are the mirror image of the others: the ramp
# faces the joint (the wool is pushed in over it from there); since 2026-12-23 they have no hook.
# Revision 2026-12-22: the eyes' place is mapped with the bubble (272 mm from the seat before); behind the socket's front face the
# head has no bubble wall, so where the mapped place leaves a fin's foot behind it the fin moves forward until it fits (add_wool_gates).
WOOL_NECK_S = bubble_map(Y_SEAT + 272.0) - Y_SEAT  # the neck's thread net (the fins' eyes) and so its wool starts here, mm from the seat
WOOL_FOOT_MARGIN = 0.5                            # a fin's foot stays this far ahead of the socket's front face
WOOL_RAY_R0 = 10.0                                # the fins' wall rays start this far out from the axis, beyond the cage's hub (r 6,
                                                  # Y 43 to 59): with the socket's front face at 82 (Task 3) the fins reach forward past
                                                  # the hub's tip, and a ray from the axis met the hub instead of the wall
WOOL_REPORT = []
# lightening holes in the internal ribs (2026-12-08): diamonds with their long axis along the print
# direction (Y, for head and body alike), so each hole's roof leans 35 deg off the print axis and prints without
# supports. A rim of RIB_HOLE_RIM runs round every rib's outline (the outline lies 2 mm inside the walls, so 7 mm of rib
# stay along each wall) and at least RIB_HOLE_WEB is left between two holes: the ribs still tie the walls together.
RIB_HOLE_RIM, RIB_HOLE_WEB, RIB_HOLE_ASPECT = 9.0, 6.0, 1.4
RIB_HOLE_B = (20.0, 16.0, 13.0, 10.0, 8.0)      # half-widths across the print direction, largest tried first
RIB_HOLES = []                                   # report: each holed rib, its plane and its holes
PETG = 1.27e-6                   # kg per mm3, solid walls
DRIVER_KG, DRIVER_CG_BEHIND_SEAT = 1.7, 44.5                   # SICA 5.5 net weight (sheet); centre of gravity behind the seat face:
                                                               # an estimate from SICA's drawing and weights (owner, 2026-12-24: use
                                                               # them): the motor, Ø102 x 34 from 39 behind the flange front, with
                                                               # the 515 g magnet, holds most of the 1.7 kg; 44-45 (was 40)
# the wool scales with the bubble's volume (0.75 cubed) and moves with it; the rear joint's bolts went with the joint (2026-12-22)
# The seam's hardware (head revision, Task 6 ruling 3), from the parts on the model: six M4 x 20 countersunk screws (ISO 10642, steel
# 7.85 g/cm3: the head's cone, k 2.48 and dk 8.96, less its 2.5 hex socket, and the shank at the thread's pitch diameter: 1.97 g each,
# centred 8.2 mm down its axis from the surface: Y 100.1), six inserts of the seat's type, self-tapping, M4 inside
# and M6 outside (counted as brass, 8.5 g/cm3; INSERT_OD 6 x 8 long, the bore at the pitch diameter, sunk 1.8 mm: 1.25 g each, Y 95.7;
# in steel, 7.85 g/cm3, 0.1 g less each) and the O-ring (132 x 4, 5.37 cm3, NBR at 1.25 g/cm3: 6.7 g at
# ORING_Y 86.7; in FKM, 1.85 g/cm3, 9.9 g). 26.0 g at Y 95.4 (in FKM: 29.2 g at Y 94.4). With four screws (until 2026-12-23) it was
# 19.6 g at Y 94.4; the plan's 0.02 kg at Y 103 put it all at the screws' heads, 8.6 mm behind the parts' centre, so the parts' value
# is used. (Those places are for the screws square to the taper, until 2026-12-27; leaning back they come to Y 95.1. Kept: 0.3 mm on 26 g
# moves the head's centre by about 0.001 mm)
EXTRAS = [('dense wool', 0.10 * bubble.S ** 3, bubble_map(-45.0)), ('light fill', 0.15 * bubble.S ** 3, bubble_map(170.0)),
          ('loose wool in the neck', 0.025 * bubble.S ** 3, bubble_map(180.0)), ('seat screws and inserts', 0.03, Y_SEAT + 5.0),
          ('seam screws, inserts, O-ring', 0.0260, 95.4)]
N_TH = 96                        # steps of the revolve


def lerp(a, b, t):
    return a + (b - a) * t
Z4 = 477.6013113193157           # head (driver) axis: TL v2's Z3 + D_AX, pinned


def hit_plane(theta, dist):
    c = cos(theta)
    return dist / c if c > 1e-9 else float('inf')


def head_rho(y, r, kind, theta):
    """radius of a head vertex; theta = 0 points straight down. Outside, the head is round (TL v2 trimmed it here towards
    its body). Inside, the bulb is clipped flat at the inner floor, FLOOR_IN_DROP below the axis (design §7)."""
    if kind == 'in':
        return min(r, hit_plane(theta, layout.FLOOR_IN_DROP))
    return r


def revolve_angles():
    """uniform steps, plus steps that are even along the two clearance cylinders (avoids chords cutting into the body)"""
    out = set(round(2 * pi * j / N_TH, 9) for j in range(N_TH))
    for rc in (RB + WALL + GAP, RB + WALL + GAP + WALL):
        graze = math.asin(rc / D_AX)
        psi_max = pi / 2 - graze
        n = int(math.degrees(psi_max) / 3.0) + 1
        for i in range(-n, n + 1):
            psi = psi_max * i / n * 0.999
            th = math.atan2(rc * sin(psi), D_AX - rc * cos(psi))
            out.add(round(th % (2 * pi), 9))
        for g in (graze, -graze):
            out.add(round((g * 1.0005) % (2 * pi), 9))
    for j in range(-60, 61):     # 1-degree steps where the head follows the body: chords stay well inside the gap
        out.add(round(radians(j) % (2 * pi), 9))
    out = sorted(out)
    keep = [out[0]]
    for t in out[1:]:
        if t - keep[-1] > 1e-4:
            keep.append(t)
    return keep


THETAS = revolve_angles()


def head_inner_rho(y, theta):
    return head_rho(y, bubble.inner_r(y), 'in', theta)


def seat_groove():
    """the bead's groove in the seat face: centred between the opening and the insert holes"""
    rm = (OPEN_R + HOLE_PCR - max(HOLE_R + HOLE_CHAMFER, INSERT_OD / 2)) / 2
    return dict(r_in=rm - SEAT_GROOVE_W / 2, r_out=rm + SEAT_GROOVE_W / 2, depth=SEAT_GROOVE_DEPTH)


SEAT_JOIN_TL = 8.0               # tangent length of the round where the 45-degree line meets the bulb's curve (2026-12-19)
_SEAT_ROUND = []


def seat_round():
    """inside of the driver ring behind the seat face, [(y, r)] from the seat face's inner edge to just before the
    bubble starts (bulb_y0()): arc of SEAT_ROUND_R (tangent to the axis at the seat face) out to 45 degrees, a 45-degree line,
    and a round into the bubble (_seat_join_curve). Since 2026-12-22 the line meets the bubble's r 75 run (bubble.KEEP_R) at
    about Y -82."""
    if _SEAT_ROUND:
        return list(_SEAT_ROUND)
    out = [(Y_SEAT + SEAT_ROUND_R * sin(radians(a)), OPEN_R + SEAT_ROUND_R * (1 - cos(radians(a)))) for a in range(0, 46, 3)]
    ya, ra = out[-1]
    out += _seat_join_curve(ya, ra)
    _SEAT_ROUND.extend(out)
    return list(out)


_BULB_Y0 = []


def _seat_join_curve(ya, ra):
    """the 45-degree line from (ya, ra) to where it meets the bubble's inside (bubble.inner_r), and a round into it: a quadratic
    Bezier whose control point is the meeting point, from SEAT_JOIN_TL before it on the line to SEAT_JOIN_TL after it along
    the bubble (tangent to the line at its start; at its end along the bubble). Points every 2 mm along the line; the bubble
    starts at the round's end (bulb_y0())."""
    c = ra - ya                                  # the line: r = y + c
    y = bubble.Y_ANCHOR
    if bubble.inner_r(y) - y <= c:
        raise RuntimeError('seat round: the 45-degree line lies outside the bubble where it starts')
    while bubble.inner_r(y) - y > c:
        y += 0.5
        if y > SOCKET_Y0:
            raise RuntimeError('seat round: the 45-degree line never meets the bubble')
    lo, hi = y - 0.5, y
    for _ in range(50):
        mid = 0.5 * (lo + hi); lo, hi = (mid, hi) if bubble.inner_r(mid) - mid > c else (lo, mid)
    yx = 0.5 * (lo + hi); rx = yx + c
    p0 = (yx - SEAT_JOIN_TL / sqrt(2.0), rx - SEAT_JOIN_TL / sqrt(2.0))
    if p0[0] <= ya + 1.0:
        raise RuntimeError('seat round: the line is too short for the round into the bubble')
    s, ye = 0.0, yx                              # walk SEAT_JOIN_TL along the bubble from the meeting point
    while s < SEAT_JOIN_TL:
        yn = ye + 0.05; s += hypot(0.05, bubble.inner_r(yn) - bubble.inner_r(ye)); ye = yn
    p2 = (ye, bubble.inner_r(ye))
    n = max(2, int((p0[0] - ya) * sqrt(2.0) / 2.0))
    out = [(ya + (p0[0] - ya) * k / n, ra + (p0[1] - ra) * k / n) for k in range(1, n + 1)]
    out += [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * yx + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * rx + t * t * p2[1])
            for t in (k / 8 for k in range(1, 8))]
    _BULB_Y0.append(p2[0])
    return out


def bulb_y0():
    """where the bubble's own curve starts inside the head: the end of the seat's round from the 45-degree line"""
    if not _BULB_Y0:
        seat_round()
    return _BULB_Y0[0]


def inner_r(y):
    """the bubble's inner radius at y behind the seat face, before the floor clip: the seat's round, then bubble.inner_r"""
    if y >= bulb_y0():
        return bubble.inner_r(y)
    pts = seat_round() + [(bulb_y0(), bubble.inner_r(bulb_y0()))]      # the round starts at (Y_SEAT, OPEN_R)
    for (ya_, ra_), (yb_, rb_) in zip(pts, pts[1:]):
        if ya_ <= y <= yb_:
            return ra_ + (rb_ - ra_) * (y - ya_) / (yb_ - ya_) if yb_ > ya_ else max(ra_, rb_)
    return OPEN_R


def back_path(th):
    """outside of the head at azimuth th from Y_FIX forward, [(y, r, kind)]: the bubble from Y_FIX to where Q's back ends on it, then
    Q's back (q_profile.profile) out to the widest point, which the front carries. The same number of points at every azimuth.
    Raises if a back ends behind Y_FIX or off the bubble"""
    back = qp.profile(th, FRONT_N, BACK_N)[1]
    r_end, y_end = float(back[-1, 0]), float(back[-1, 1])
    if y_end > Y_FIX:
        raise RuntimeError('Q: its back ends on the bubble at Y %.2f at %.2f degrees, behind Y_FIX %.1f' % (y_end, math.degrees(th), Y_FIX))
    if abs(r_end - head_outer_r(y_end)) > 0.01:                        # 0.0011 at most (32.6 degrees from a tip): the cut's interpolation
        raise RuntimeError('Q: its back ends at r %.3f at %.2f degrees, off the bubble (r %.3f)' % (r_end, math.degrees(th), head_outer_r(y_end)))
    return [(float(y), float(head_outer_r(float(y))), 'out') for y in np.linspace(Y_FIX, y_end, OUT_N)[:-1]] + \
           [(float(y), float(r), 'back') for r, y in back[::-1][:-1]]


def seat_wedge_props():
    """volume (mm3) and centroid y of the plastic between the seat's 45-degree line and the bubble's front (SICA 5.5, 2026-12-19),
    beyond WALL square to the line and above the floor plate: it joins Q's nose and is printed as infill too.
    About zero for the 0.75 bubble (2026-12-22), whose r 75 run lies within WALL of the line."""
    d, vol, my = 1.0, 0.0, 0.0
    y = bubble.Y_ANCHOR + d / 2
    while y < bulb_y0():
        r0, r1 = inner_r(y) + WALL * sqrt(2.0), bubble.inner_r(y)
        r = r0 + d / 2
        while r < r1:
            # above the floor plate: the share of the turn where r cos(theta) < FLOOR_IN_DROP
            share = 1.0 if r <= layout.FLOOR_IN_DROP else 1.0 - math.acos(layout.FLOOR_IN_DROP / r) / pi
            dv = 2 * pi * r * d * d * share
            vol += dv; my += dv * y
            r += d
        y += d
    return vol, (my / vol if vol else 0.0)


_FILL = []


def back_fill_props():
    """volume (mm3) and centre (x, y, z) of Q's nose, which is printed as infill: cells of 1 mm by 1 degree outside the bubble's
    outside (or ahead of the seat face), beyond the seat ring (SEAT_OUT_R), more than WALL from the front, ahead of the back, and
    not in what the cut to the box takes (in_cut_tool) nor in the magnets' pockets (air, taken off the mesh already: Q head, plan
    Task 5); with the seat's wedge (seat_wedge_props, on the axis). Measured once"""
    if _FILL:
        return _FILL[0]
    pk = magnet_seats()
    d, cells = 1.0, {}
    vol, mom = 0.0, np.zeros(3)
    for k in range(360):
        th = radians(k + 0.5)
        a = round(abs((k + 0.5 + 45.0) % 90.0 - 45.0), 6)              # degrees from the nearest tip: Q is the same there
        if a not in cells:
            front, back = qp.profile(radians(a), 600, 400)
            ra = np.arange(SEAT_OUT_R + d / 2, front[-1, 0], d)
            ya = np.arange(math.floor(front[:, 1].min()) + d / 2, back[:, 1].max(), d)
            R, Y = (g.ravel() for g in np.meshgrid(ra, ya, indexing='ij'))
            ro = np.array([head_outer_r(float(y)) for y in ya])
            keep = (Y > qp.front_y(R, radians(a))) & (Y < qp.back_y(R, radians(a))) & ((Y < Y_SEAT) | (R > np.interp(Y, ya, ro)))
            kd = KDTree(len(front))
            for i, (r_, y_) in enumerate(front):
                kd.insert((r_, y_, 0.0), i)
            kd.balance()
            idx = np.flatnonzero(keep)
            keep[idx] = [kd.find((R[i], Y[i], 0.0))[2] > WALL for i in idx]
            cells[a] = (R[keep], Y[keep])
        R, Y = cells[a]
        P = np.c_[R * sin(th), Y, Z4 - R * cos(th)]
        P = P[~in_cut_tool(P)]
        for s in pk:
            P = P[~((np.hypot(P[:, 0] - s['x'], P[:, 2] - s['z']) < MAG_POCKET_D / 2) & (P[:, 1] > s['roof_y']) & (P[:, 1] < s['back_y']))]
        dv = radians(1.0) * np.hypot(P[:, 0], P[:, 2] - Z4) * d * d
        vol += dv.sum(); mom += (P * dv[:, None]).sum(0)
    wv, wy = seat_wedge_props()
    _FILL.append((vol + wv, (mom + wv * np.array([0.0, wy, Z4])) / (vol + wv)))
    return _FILL[0]


def head_column(th):
    """closed wall outline [(y, r, kind)] of the head at azimuth th; the same number of points everywhere. The front is Q's
    (q_profile.profile), from its widest point in to the seam"""
    front = qp.profile(th, FRONT_N, BACK_N)[0]
    P = [(float(y), float(r), 'front') for r, y in front[::-1]]           # acoustic surface, widest point -> seam
    P += [(RECESS_FRONT, es.R_SEAM, 'x'), (RECESS_FRONT, RECESS_R, 'x')]   # the seam wall, the ledge under the ring (2026-12-17)
    P += HEAD_INSIDE()
    P += back_path(th)
    return P


_INSIDE = []


def HEAD_INSIDE():
    """the part of the outline that is the same all round: seat, the bubble inside up to the socket's front face (SOCKET_Y0), the
    socket bore (SOCKET_R) to its lead-in chamfer at the mouth (layout.SOCKET_LEAD, Task 3), the seam face, and the bubble outside
    as far forward as Y_FIX (revision 2026-12-22)"""
    if _INSIDE:
        return _INSIDE
    g = seat_groove()
    P = [(Y_SEAT, RECESS_R, 'x'), (Y_SEAT, g['r_out'], 'x'), (Y_SEAT + g['depth'], g['r_out'], 'x'),      # seat face with the bead's
         (Y_SEAT + g['depth'], g['r_in'], 'x'), (Y_SEAT, g['r_in'], 'x')]                                    # groove (2026-12-17)
    P += [(yy, rr, 'in') for (yy, rr) in seat_round()]                    # then the round ('in': clipped at the inner floor, 2026-12-19)
    y = bulb_y0()                                                         # the round ends where the bubble starts
    ys = []
    while y < SOCKET_Y0 - 1e-6:
        ys.append(y); y += PROFILE_DY_FAIR
    ys.append(SOCKET_Y0)
    P += [(yy, bubble.inner_r(yy), 'in') for yy in ys]                    # the bubble, inside
    ye, r_seam = layout.Y_SEAM, bubble.outer_r(layout.Y_SEAM)
    P += [(SOCKET_Y0, SOCKET_R, 'x'), (SOCKET_LEAD_Y, SOCKET_R, 'x'),              # the socket's front face and bore,
          (ye, SOCKET_R + layout.SOCKET_LEAD['depth'], 'x'), (ye, r_seam, 'x')]  # the lead-in chamfer, the seam face
    yo = [yy for yy in np.arange(ye - PROFILE_DY_FAIR, Y_FIX + 0.5 - 1e-9, -PROFILE_DY_FAIR)]
    P += [(float(yy), bubble.outer_r(float(yy)), 'out') for yy in yo]     # the bubble, outside: WALL square to the inside
    _INSIDE.extend(P)
    return _INSIDE


# ============================== mesh helpers ==============================
def new_object(name, bm):
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    area_in = sum(f.calc_area() for f in ngons)
    tri = bmesh.ops.triangulate(bm, faces=ngons)
    area_out = sum(f.calc_area() for f in tri['faces'])
    if area_out > area_in * (1 + 1e-6) + 0.01:   # a fold-over adds area (stray triangles outside the outline); 0.01 mm2 = float32 noise
        raise RuntimeError('%s: n-gon triangulation folded over (%.3f mm2 too much)' % (name, area_out - area_in))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-6)
    shells.orient_shells(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def sweep_mesh(name, rings, cap=True):
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((vr[k][i], vr[k][j], vr[k + 1][j], vr[k + 1][i]))
    if cap:
        bm.faces.new(vr[0]); bm.faces.new(list(reversed(vr[-1])))
    return new_object(name, bm)


def box_mesh(name, lo, hi):
    return sweep_mesh(name, [[(x, lo[1], lo[2]), (x, hi[1], lo[2]), (x, hi[1], hi[2]), (x, lo[1], hi[2])] for x in (lo[0], hi[0])])


def column_mesh(name, cols_, ths, z0, toward=-1.0, ridge=()):
    """closed outlines [(y, r, kind)], one for each azimuth in ths (ascending, one turn, same number of points), joined into a skin.
    ridge: see revolve_mesh. (Until the Q head a field of the flower's surfaces chose the diagonals of its slantwise creases; Q has
    none.)"""
    bm = bmesh.new()
    cols = [[bm.verts.new((r * sin(th), y, z0 + toward * r * cos(th))) for (y, r, _) in col] for th, col in zip(ths, cols_)]
    n, nth = len(cols_[0]), len(ths)
    for j in range(nth):
        j2 = (j + 1) % nth
        for k in range(n):
            k2 = (k + 1) % n
            f = bm.faces.new((cols[j][k], cols[j][k2], cols[j2][k2], cols[j2][k]))
            ka, kb = cols_[j][k][2], cols_[j][k2][2]
            if ka in ridge and kb in ridge:
                a, b, c, d = f.verts[:]
                out = lambda p, q: math.hypot(p.co.x + q.co.x, p.co.z + q.co.z - 2.0 * z0) / 2.0
                da, db = out(a, c), out(b, d)
                if abs(da - db) > 0.02:
                    bmesh.utils.face_split(f, *((a, c) if da > db else (b, d)))
    return new_object(name, bm)


def revolve_mesh(name, prof, z0, toward=-1.0, rho_fn=None, thetas=None, ridge=()):
    """closed profile [(y, r, kind)] revolved about the axis (x = 0, z = z0); theta = 0 points to z0 + toward.
    With thetas (ascending, one turn) the result is a polygon with a corner at each of them, straight between.
    ridge: profile kinds whose faces are split along the diagonal that stands further out. Where the radius is the lesser of
    two surfaces their edge runs slantwise across the faces; a fixed diagonal left it as a row of teeth (2026-12-12)."""
    ths = THETAS if thetas is None else thetas
    cols = [[(y, rho_fn(y, r, kind, th) if rho_fn else r, kind) for (y, r, kind) in prof] for th in ths]
    return column_mesh(name, cols, ths, z0, toward, ridge)


def plate_mesh(name, poly, origin, U, V, W, t):
    """prism: 2-D polygon [(u, v)] in the plane (origin, U, V), thickness t along W.
    Both caps share one constrained Delaunay triangulation of the outline (Blender's delaunay_2d_cdt):
    bmesh's own n-gon triangulation folded concave outlines over on one cap and left zero-thickness sheets."""
    n = len(poly)
    vs, _, tris, orig, _, _ = delaunay_2d_cdt([Vector(p) for p in poly], [(i, (i + 1) % n) for i in range(n)],
                                              [list(range(n))], 1, 1e-7)
    if len(vs) != n:                              # points merged or added: the outline touches or crosses itself
        raise RuntimeError('%s: outline is not a simple polygon (%d points became %d)' % (name, n, len(vs)))
    k_of = {i: k for k, src in enumerate(orig) for i in src}
    bm = bmesh.new()
    lo, hi = [], []
    for (u, v) in vs:
        base = [origin[i] + u * U[i] + v * V[i] for i in range(3)]
        lo.append(bm.verts.new([base[i] - 0.5 * t * W[i] for i in range(3)]))
        hi.append(bm.verts.new([base[i] + 0.5 * t * W[i] for i in range(3)]))
    for i in range(n):
        a, b = k_of[i], k_of[(i + 1) % n]
        bm.faces.new((lo[a], lo[b], hi[b], hi[a]))
    for (a, b, c) in tris:
        bm.faces.new((lo[a], lo[b], lo[c])); bm.faces.new((hi[c], hi[b], hi[a]))
    return new_object(name, bm)


def _pt_seg_d(P, A, B):
    """distances (n, m) from points P (n, 2) to the segments A[j]-B[j] (m, 2)"""
    AB = B - A
    L = (AB ** 2).sum(1)
    L[L == 0] = 1e-12
    AP = P[:, None, :] - A[None, :, :]
    t = np.clip((AP * AB[None]).sum(2) / L[None], 0.0, 1.0)
    return np.sqrt(((AP - t[..., None] * AB[None]) ** 2).sum(2))


def _inside_np(P, poly):
    """crossing-number test of points P (n, 2) against a polygon (m, 2)"""
    x, y = P[:, 0:1], P[:, 1:2]
    x1, y1 = poly[None, :, 0], poly[None, :, 1]
    x2, y2 = np.roll(poly[:, 0], -1)[None], np.roll(poly[:, 1], -1)[None]
    with np.errstate(divide='ignore', invalid='ignore'):
        xi = (x2 - x1) * (y - y1) / (y2 - y1) + x1
    return (((y1 > y) != (y2 > y)) & (x < xi)).sum(1) % 2 == 1


def rib_holes(poly, keep=None, step=2.0):
    """diamond lightening holes inside a rib outline [(u, v)], u along the print direction: largest size first, row
    by row, each at least RIB_HOLE_RIM from the outline and RIB_HOLE_WEB from the others. 'keep(u, v)' must hold at
    every corner. A diamond whose inscribed circle clears the outline by the rim cannot have an outline edge cross it
    as long as its long half-axis is under twice the rim divided by 0.42 (B <= 30 here), so corner distances suffice."""
    assert max(RIB_HOLE_B) * RIB_HOLE_ASPECT * 0.419 < 2 * RIB_HOLE_RIM
    Pp = np.array(poly, float); P1 = np.roll(Pp, -1, axis=0)
    (umin, vmin), (umax, vmax) = Pp.min(0), Pp.max(0)
    G = np.array([(u, v) for u in np.arange(umin, umax, step) for v in np.arange(vmin, vmax, step)])
    G = G[_inside_np(G, Pp)]
    dist = _pt_seg_d(G, Pp, P1).min(1)
    holes = []
    for B in RIB_HOLE_B:
        A = RIB_HOLE_ASPECT * B
        din = A * B / hypot(A, B)
        for (u, v), dc in zip(G, dist):
            if dc < din + RIB_HOLE_RIM:
                continue
            D = np.array([(u - A, v), (u, v - B), (u + A, v), (u, v + B)])
            if keep is not None and not all(keep(q[0], q[1]) for q in D):
                continue
            clash = False
            for (hu, hv, hA, hB, H) in holes:
                if abs(hu - u) < hA + A + RIB_HOLE_WEB and abs(hv - v) < hB + B + RIB_HOLE_WEB:
                    # same-shaped diamonds overlap only if a corner of one lies in the other
                    if _inside_np(D, H).any() or _inside_np(H, D).any() or \
                            min(_pt_seg_d(D, H, np.roll(H, -1, 0)).min(), _pt_seg_d(H, D, np.roll(D, -1, 0)).min()) < RIB_HOLE_WEB:
                        clash = True; break
            if clash:
                continue
            if dc < A + RIB_HOLE_RIM:                 # not clear by the circle round it: check corners and outline points
                if not _inside_np(D, Pp).all() or _pt_seg_d(D, Pp, P1).min() < RIB_HOLE_RIM or \
                        _pt_seg_d(Pp, D, np.roll(D, -1, 0)).min() < RIB_HOLE_RIM:
                    continue
            holes.append((float(u), float(v), A, B, D))
    return [[(float(q[0]), float(q[1])) for q in h[4]] for h in holes]


def holed_plate(name, poly, origin, U, V, W, t, keep=None, part='', where=None):
    """plate_mesh with diamond lightening holes cut through it; checks that every hole came out whole"""
    ob = plate_mesh(name, poly, origin, U, V, W, t)
    holes = rib_holes(poly, keep)
    if not holes:
        return ob
    bm = bmesh.new()
    for h in holes:
        tmp = plate_mesh(name + '_h', h, origin, U, V, W, t + 2.0)
        bm.from_mesh(tmp.data)
        me = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(me)
    cut = new_object(name + '_holes', bm)
    v0 = volume(ob)
    boolean(ob, cut, 'DIFFERENCE')
    area = sum(0.5 * abs(sum(h[i][0] * h[(i + 1) % 4][1] - h[(i + 1) % 4][0] * h[i][1] for i in range(4))) for h in holes)
    removed = v0 - volume(ob)
    if abs(removed - area * t) > 0.005 * area * t + 1.0:
        raise RuntimeError('%s: holes removed %.0f mm3, expected %.0f' % (name, removed, area * t))
    RIB_HOLES.append(dict(part=part, rib=name, t=t, where=where, holes=holes, area_mm2=round(area, 1), removed_cm3=round(removed / 1000.0, 2)))
    return ob


def nonmanifold(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    n = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    return n


def volume(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    v = bm.calc_volume(signed=True)
    bm.free()
    return v


def bbox(ob):
    xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]; zs = [v.co.z for v in ob.data.vertices]
    return [min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)]


BOOL_LOG = []


def boolean(target, tool, op, keep_tool=False):
    """apply a boolean; fall back to the EXACT solver if the result is not a closed mesh"""
    done = False
    for solver in ('MANIFOLD', 'EXACT'):
        backup = target.data.copy()
        m = target.modifiers.new('b', 'BOOLEAN')
        m.operation = op; m.object = tool; m.solver = solver; m.material_mode = 'TRANSFER'     # only the ornament's grooves have a colour
        bpy.context.view_layer.update()
        for o in bpy.context.scene.objects:
            o.select_set(False)
        target.select_set(True)
        bpy.context.view_layer.objects.active = target
        try:
            bpy.ops.object.modifier_apply(modifier=m.name)
            nm = nonmanifold(target)
        except Exception:                             # solver refused the input
            nm = -1
            if target.modifiers:
                target.modifiers.clear()
        if nm == 0 and len(target.data.polygons) > 0:
            bpy.data.meshes.remove(backup)
            BOOL_LOG.append((target.name, tool.name, op, solver, 'ok'))
            done = True
            break
        old = target.data
        target.data = backup
        bpy.data.meshes.remove(old)
        BOOL_LOG.append((target.name, tool.name, op, solver, 'non-manifold %s' % nm))
    if not keep_tool:
        me = tool.data
        bpy.data.objects.remove(tool)
        bpy.data.meshes.remove(me)
    if not done:
        raise RuntimeError('boolean failed: %s %s %s' % (target.name, op, tool.name))


def head_outer_r(y):
    """outer radius of the head's wall behind the front: seat ring, then the bubble's outside (bubble.outer_r: the inside grown by
    a WALL disc in the meridian plane, so the wall is WALL square to the surface)"""
    if y <= -100.0:
        return SEAT_OUT_R
    if y <= Y_CLIP0:
        return lerp(SEAT_OUT_R, bubble.outer_r(Y_CLIP0), (y + 100.0) / (Y_CLIP0 + 100.0))
    return bubble.outer_r(y)


def part_bvh(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    t = BVHTree.FromBMesh(bm); bm.free()
    return t


def is_inside(bvh, p):
    """ray parity in three directions, majority vote (closed meshes)"""
    votes = 0
    for d in (Vector((1.0, 0.0, 0.0)), Vector((0.0, 0.0, 1.0)), Vector((0.5774, 0.5774, 0.5774))):
        n, o = 0, p.copy()
        for _ in range(200):
            h = bvh.ray_cast(o, d, 5000.0)
            if h[0] is None:
                break
            n += 1; o = h[0] + d * 1e-3
        votes += n % 2
    return votes >= 2


def check_seat_pattern():
    """the insert holes must match the driver's hole pattern, and the head's front must meet the ring on its flat face at the seam"""
    a = sorted(az % 360.0 for az in HOLE_AZ)
    gaps = [round((a[(i + 1) % len(a)] - a[i]) % 360.0, 6) for i in range(len(a))]
    if len(a) != 6 or gaps != [60.0] * 6 or 0.0 in a or abs(2 * HOLE_PCR - 138.0) > 0.01:
        raise RuntimeError('driver holes %s on PCD %.1f do not follow the SICA 5.5 pattern (6 holes on 138, every 60 deg, '
                           'none straight down)' % (a, 2 * HOLE_PCR))
    # blind: the insert's outer thread must stay HOLE_WALL_MIN clear of the inside (opening, ledge chamfer, bulb)
    inner = seat_round() + [(yy, bubble.inner_r(yy)) for yy in (bulb_y0(), bulb_y0() + 6.0)]     # the round starts at (Y_SEAT, OPEN_R)
    box = [(Y_SEAT + HOLE_DEPTH * i / 20, HOLE_PCR - INSERT_OD / 2) for i in range(21)] + \
          [(Y_SEAT + HOLE_DEPTH, HOLE_PCR - INSERT_OD / 2 + INSERT_OD * i / 10) for i in range(11)]
    def seg_dist(p, a_, b_):
        vy, vr = b_[0] - a_[0], b_[1] - a_[1]
        t_ = max(0.0, min(1.0, ((p[0] - a_[0]) * vy + (p[1] - a_[1]) * vr) / (vy * vy + vr * vr)))
        return sqrt((p[0] - a_[0] - t_ * vy) ** 2 + (p[1] - a_[1] - t_ * vr) ** 2)
    wall = min(seg_dist(p_, inner[i], inner[i + 1]) for p_ in box for i in range(len(inner) - 1))
    if wall < HOLE_WALL_MIN:
        raise RuntimeError('insert holes leave only %.2f mm to the inside (need %.1f)' % (wall, HOLE_WALL_MIN))
    # the head's acoustic surface is Q's and meets the ring at the seam on its flat face (Q head, 2026-12-24)
    fr = [p_ for p_ in head_column(0.0) if p_[2] == 'front']
    if abs(fr[-1][1] - es.R_SEAM) > 1e-9:
        raise RuntimeError("the head's acoustic surface ends at r %.2f, not at the seam (%.1f)" % (fr[-1][1], es.R_SEAM))
    if max(abs(fr[-1][0] - qp.ring_y()), abs(float(qp.front_y(es.R_SEAM, 0.0)) - qp.ring_y())) > 1e-6:
        raise RuntimeError('the head does not meet the ring on its flat face: Y %.4f at the seam, the ring %.4f' % (fr[-1][0], qp.ring_y()))
    # the groove for the silicone bead in the seat face: plastic on both sides, room for the whole bead
    g = seat_groove()
    to_open, to_holes = g['r_in'] - OPEN_R, (HOLE_PCR - max(HOLE_R + HOLE_CHAMFER, INSERT_OD / 2)) - g['r_out']
    if min(to_open, to_holes) < HOLE_WALL_MIN:
        raise RuntimeError('seat groove: %.2f mm to the opening, %.2f to the insert holes (need %.1f)' % (to_open, to_holes, HOLE_WALL_MIN))
    rm = (g['r_in'] + g['r_out']) / 2
    vol, bead = 2 * pi * rm * (g['r_out'] - g['r_in']) * g['depth'], pi * (SEAT_BEAD_D / 2) ** 2 * 2 * pi * rm
    if vol < bead:
        raise RuntimeError('seat groove holds %.0f mm3, the bead is %.0f' % (vol, bead))
    SEAT_GROOVE_REPORT.update(g, wall_to_inserts_mm=round(to_holes, 2), wall_to_opening_mm=round(to_open, 2), volume_mm3=round(vol),
                              bead_mm3=round(bead))
    return wall


# ============================== build ==============================


def cylinder(name, x, y, r, z0, z1, n=32):
    return sweep_mesh(name, [[(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for i in range(n)] for z in (z0, z1)])


FIT_PIECES = []                  # (kind, name, bmesh) of each cage piece (hub, bar, hoop, hook, wool fin) before it joins the head: the
                                 # ribs keep clear of the hooks and fins (check_ribs), the scoops' inner wall of all of them (scoops)


def mesh_bm(ob):
    """a copy of the object's mesh as a bmesh (the build's objects carry their vertices in world coordinates)"""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    return bm


def _edge_samples(bm, step=0.5):
    """every vertex, and points every step mm along every edge"""
    pts = [v.co.copy() for v in bm.verts]
    for e in bm.edges:
        a, b = e.verts[0].co, e.verts[1].co
        n = int((b - a).length / step)
        pts += [a.lerp(b, i / (n + 1)) for i in range(1, n + 1)]
    return pts


def mesh_gap(bm1, bm2):
    """least distance between two closed meshes that lie apart, 0 if they overlap: the points of _edge_samples of each to the
    other's surface (the nearest pair between two plates at an angle to each other lies on an edge of one of them)"""
    t1, t2 = BVHTree.FromBMesh(bm1, epsilon=0.0), BVHTree.FromBMesh(bm2, epsilon=0.0)
    if t1.overlap(t2):
        return 0.0
    return min(min(t2.find_nearest(p)[3] for p in _edge_samples(bm1)), min(t1.find_nearest(p)[3] for p in _edge_samples(bm2)))


def check_ribs(rib_plates, org, U, head):
    """the ribs' fit (owner 2026-12-23: anchored along the wall), measured on each rib's plate without its holes (holes only take
    plastic away, so the gaps are if anything larger) and on the head they joined: every buried edge of the outline (along the wall
    and into the ring) has the head's plastic 0.3 mm beyond it, so the outer edge is fused from the cage's rim to the ring; nothing
    of a rib lies in the socket's bore behind its front face; the spigot's front end keeps RIB_REAR_CLEAR from every rib; no exposed
    face toward the bed (outward normal towards +Y: the head prints with -Y up) leans more than 45 degrees from the print axis,
    except the rear edge, which stands on the snap-off support; each rib keeps 3 mm from every wool fin and every gusset; and no
    lightening hole comes within the rim of the rear edge. Raises if any of that fails."""
    fins = [bm for kind, _, bm in FIT_PIECES if kind == 'fin']
    hooks = [bm for kind, _, bm in FIT_PIECES if kind == 'hook']
    if len(fins) != 5 or len(hooks) != 10:
        raise RuntimeError('ribs: %d wool fins and %d gussets to keep clear of (5 and 10 expected)' % (len(fins), len(hooks)))
    hb = part_bvh(head)
    spigot_end = [Vector(((SPIGOT_R_IN + (SPIGOT_R_OUT - SPIGOT_R_IN) * j / 12) * sin(radians(a_ / 4.0)), SOCKET_Y0,
                          Z4 - (SPIGOT_R_IN + (SPIGOT_R_OUT - SPIGOT_R_IN) * j / 12) * cos(radians(a_ / 4.0))))
                  for j in range(13) for a_ in range(1440)]
    edge, to_fin, to_hook, to_spigot, behind_r, not_fused, ribs = 0.0, 99.0, 99.0, 99.0, 999.0, [], []
    for name, poly, V, W, th, y_rear in rib_plates:
        ob = plate_mesh(name + '_fit', poly, org, U, V, W, RIB_T)
        bm = mesh_bm(ob); me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        Vv, Uu, O = Vector(V), Vector(U), Vector(org)
        sgn = 1.0 if sum(p_[0] * q_[1] - q_[0] * p_[1] for p_, q_ in zip(poly, poly[1:] + poly[:1])) > 0 else -1.0
        n_ = len(poly)
        buried = range(1, n_ - 4)                     # from the cage's rim along the wall into the ring, to the step's top end
        for i in range(n_):
            (u1, v1), (u2, v2) = poly[i], poly[(i + 1) % n_]
            L_ = hypot(u2 - u1, v2 - v1)
            nu, nv = sgn * (v2 - v1) / L_, -sgn * (u2 - u1) / L_            # outward normal of the outline
            if i in buried:
                q = O + Uu * (0.5 * (u1 + u2) + 0.3 * nu) + Vv * (0.5 * (v1 + v2) + 0.3 * nv)
                if not is_inside(hb, q):
                    not_fused.append(dict(rib=name, y=round(0.5 * (u1 + u2), 1), r=round(0.5 * (v1 + v2), 1)))
                continue
            if i == n_ - 3 or i == n_ - 1:            # the rear edge (on the support) and the closing edge in the hub
                continue
            if nu > 1e-12:                            # from the outline in double precision (the mesh's float32 corners move a
                edge = max(edge, math.degrees(math.asin(min(1.0, nu))))      # 45-degree face by about 1e-4 degrees)
        behind_r = min([behind_r] + [hypot(v.co.x, v.co.z - Z4) for v in bm.verts if v.co.y > SOCKET_Y0 + 1e-6])
        tree = BVHTree.FromBMesh(bm, epsilon=0.0)
        near = [p for p in spigot_end if abs((math.atan2(p.x, -(p.z - Z4)) - th + pi) % (2 * pi) - pi) < radians(8.0)]
        to_spigot = min([to_spigot] + [tree.find_nearest(p)[3] for p in near])
        to_fin = min([to_fin] + [mesh_gap(bm, b) for b in fins])
        to_hook = min([to_hook] + [mesh_gap(bm, b) for b in hooks])
        ribs.append(dict(azimuth_deg=round(math.degrees(th), 1), outer_edge_y=[round(poly[1][0], 2), round(poly[n_ - 5][0], 2)],
                         rear_edge_r=[round(poly[n_ - 2][1], 3), round(poly[n_ - 3][1], 3)]))
        bm.free()
    holes = [h for r_ in RIB_HOLES if r_['part'] == 'head' and r_['rib'] in [p_[0] for p_ in rib_plates] for h in r_['holes']]
    holes_max_y = max((q[0] for h in holes for q in h), default=None)
    y_rear = rib_plates[0][5]
    RIB_REPORT.update(ribs=ribs, rear_y=round(y_rear, 3), rear_clear_mm=RIB_REAR_CLEAR, ring_in_mm=RIB_RING_IN,
                      edge_deg=round(edge, 4), outer_edges_fused=not not_fused, not_fused=not_fused[:10],
                      behind_face_min_r=round(behind_r, 3), to_spigot_end_mm=round(to_spigot, 3),
                      to_fins_mm=round(to_fin, 2), to_hooks_mm=round(to_hook, 2), holes=len(holes),
                      holes_max_y=None if holes_max_y is None else round(holes_max_y, 2))
    if not_fused:
        raise RuntimeError('ribs: %d buried edges have air behind them, e.g. %s' % (len(not_fused), not_fused[:3]))
    if behind_r < SOCKET_R + 0.5:
        raise RuntimeError('ribs: a rib reaches r %.2f behind the socket\'s front face, into the bore (r %.2f)' % (behind_r, SOCKET_R))
    if to_spigot < RIB_REAR_CLEAR - 0.01:
        raise RuntimeError('ribs: the spigot\'s front end comes %.3f mm from a rib (%.1f wanted)' % (to_spigot, RIB_REAR_CLEAR))
    if edge > 45.0 + 1e-6:
        raise RuntimeError('ribs: a face towards the bed leans %.4f degrees from the print axis (45 at most)' % edge)
    if to_fin < 3.0 or to_hook < 3.0:
        raise RuntimeError('ribs: %.2f mm to a wool fin, %.2f mm to a gusset (3 wanted)' % (to_fin, to_hook))
    if holes_max_y is not None and holes_max_y >= y_rear:
        raise RuntimeError('ribs: a lightening hole reaches Y %.2f, past the rear edge' % holes_max_y)


def build_head():
    hole_wall = check_seat_pattern()
    ths = sorted({round(t, 9) for t in THETAS} | {round(radians(q), 9) for q in range(360)})     # every degree, and the revolve's steps
    ths = [t for i, t in enumerate(ths) if i == 0 or t - ths[i - 1] > 1e-4]
    cols = [[(y, head_rho(y, r, k, th), k) for y, r, k in head_column(th)] for th in ths]
    head = column_mesh('CH_Head', cols, ths, Z4, -1.0, ridge=('in', 'out'))
    print('head shell: non-manifold', nonmanifold(head), 'volume cm3', round(volume(head) / 1000, 1))
    org = (0.0, 0.0, Z4)

    def radial(theta):           # in-plane radial V and plate normal W for azimuth theta (0 = towards body)
        return (sin(theta), 0.0, -cos(theta)), (cos(theta), 0.0, sin(theta))

    def wall(y, theta):          # inner wall radius at this azimuth
        return head_inner_rho(y, theta)

    U = (0.0, 1.0, 0.0)
    rib_az = [radians(36 + 72 * m) for m in range(5)]
    bar_az = [radians(36 + 24 * m) for m in range(15) if m % 3 != 0]
    # hub
    # its back end is a 45-degree point, not TL v2's flat end: printed nose up that end faces down, 12 mm across over the
    # bubble's open air (print check, 2026-12-19); the ribs' tips (r 2 at Y_APEX + 8) still meet it
    hub = sweep_mesh('hub', [[(q * cos(2 * pi * i / 24), y, Z4 + q * sin(2 * pi * i / 24)) for i in range(24)]
                             for y, q in ((Y_APEX - 6, 6.0), (Y_APEX + 4, 6.0), (Y_APEX + 9.7, 0.3))])
    FIT_PIECES.append(('hub', 'hub', mesh_bm(hub)))
    boolean(head, hub, 'UNION')
    # five main ribs (owner 2026-12-23: anchored along their whole outer edge, nothing hanging free): between the cone generator and
    # the bulb wall, 2 mm into the wall's plastic back to the socket's front face and RIB_RING_IN into the ring behind it. The rear
    # edge lies RIB_REAR_CLEAR ahead of the spigot's end, from the 45-degree edge that runs forward and in to the hub's tip out to
    # r_step, where a 45-degree step goes down onto the ring, RIB_STEP_CLEAR from the spigot's front outer corner. The rear edge
    # faces the bed in print and stands on the snap-off support (build_rib_support)
    y_rear = SOCKET_Y0 - RIB_REAR_CLEAR
    r_rear = 2.0 + (y_rear - (Y_APEX + 8.0))          # 25.625: where the 45-degree line from the hub's tip reaches the rear edge
    r_foot = SPIGOT_R_OUT + RIB_STEP_CLEAR * sqrt(2.0)    # the step meets the ring's face here (71.76): square to the step, the spigot's
                                                          # front outer corner (SOCKET_Y0, SPIGOT_R_OUT) lies RIB_STEP_CLEAR from it
    r_step = r_foot - RIB_REAR_CLEAR
    if r_foot < SOCKET_R + 0.5:
        raise RuntimeError('ribs: the step lands at r %.2f, not on the ring (its face starts at %.2f)' % (r_foot, SOCKET_R))
    rib_plates = []
    for k, th in enumerate(rib_az):
        V, W = radial(th)
        poly = [(Y_APEX - 3.0, 2.0), (Y_CAGE_BASE, wall(Y_CAGE_BASE, th) + 2.0)]
        y = Y_CAGE_BASE + 10.0
        while y < SOCKET_Y0 - 1.5:
            poly.append((y, wall(y, th) + 2.0)); y += 10.0
        w_end = wall(SOCKET_Y0 - 0.5, th) + 2.0           # the wall's plastic just ahead of the ring, on into the ring
        poly += [(SOCKET_Y0 - 0.5, w_end), (SOCKET_Y0 + RIB_RING_IN, w_end), (SOCKET_Y0 + RIB_RING_IN, r_foot + RIB_RING_IN),
                 (y_rear, r_step), (y_rear, r_rear), (Y_APEX + 8.0, 2.0)]
        rib_plates.append(('rib%d' % k, poly, V, W, th, y_rear))
        boolean(head, holed_plate('rib%d' % k, poly, org, U, V, W, RIB_T, keep=lambda u, v: u <= y_rear, part='head',
                                  where=dict(azimuth_deg=round(math.degrees(th), 1))), 'UNION')
    # ten thin bars on the cone. The hoops below sit on the cone out to the bulb (r_base); TL v2's round bulb took every bar
    # there. The closed head's flat inner floor is closer at the two bottom bars (+-12 deg from straight down), and scaled to
    # it they stopped 14 mm inside hoops 0 and 1, whose bottom corners then floated (print check, 2026-12-19: 38 and 73 mm
    # unsupported in print). So every bar runs on the same cone, and only where the floor comes closer is it clipped to it
    # (2 mm into the floor's plastic, as the ribs are); the other eight bars come out as before.
    r_cone = bubble.inner_r(Y_CAGE_BASE) + 2.0
    for k, th in enumerate(bar_az):
        V, W = radial(th)
        rw = wall(Y_CAGE_BASE, th) + 2.0
        poly = [(Y_APEX - 3.0, 2.0), (Y_CAGE_BASE, rw), (Y_CAGE_BASE + 5.5, rw), (Y_APEX + 2.5, 2.0)]
        if rw < r_cone - 0.01:
            # the bar's two edges on the hoops' cone, each followed until it meets the floor (+2 mm), and joined along the floor
            e1 = lambda y: 2.0 + (Y_APEX - 3.0 - y) / (Y_APEX - 3.0 - Y_CAGE_BASE) * (r_cone - 2.0)
            e2 = lambda y: 2.0 + (Y_APEX + 2.5 - y) / (Y_APEX + 2.5 - Y_CAGE_BASE - 5.5) * (r_cone - 2.0)

            def meet(e, y_top, y_bot):                # highest y below y_top where the edge reaches the floor: scan, then bisect
                f = lambda y: e(y) - wall(y, th) - 2.0
                y = y_top
                while f(max(y - 1.0, y_bot)) < 0.0:   # the last step lands on y_bot: with the 0.75 bubble (2026-12-22) the floor
                    if y - 1.0 <= y_bot:              # comes within 0.2 mm of the rim at the bottom bars, so they meet it there
                        raise RuntimeError('bar at %.0f deg: its edge never meets the floor' % math.degrees(th))
                    y -= 1.0
                lo_, hi_ = max(y - 1.0, y_bot), y
                for _ in range(40):
                    mid = (lo_ + hi_) / 2
                    lo_, hi_ = (mid, hi_) if f(mid) >= 0.0 else (lo_, mid)
                return hi_ if f(hi_) <= 0.0 else lo_
            y1, y2 = meet(e1, Y_APEX - 3.0, Y_CAGE_BASE), meet(e2, Y_APEX + 2.5, Y_CAGE_BASE + 5.5)
            n1 = max(2, int((Y_APEX - 3.0 - y1) / 5.0) + 1)
            down = [(float(y), float(e1(y))) for y in np.linspace(Y_APEX - 3.0, y1, n1)]
            along = [(float(y), float(wall(y, th) + 2.0)) for y in np.linspace(y1, y2, max(2, int((y2 - y1) / 1.0) + 1))[1:-1]]
            n2 = max(2, int((Y_APEX + 2.5 - y2) / 5.0) + 1)
            up_ = [(float(y), float(e2(y))) for y in np.linspace(y2, Y_APEX + 2.5, n2)]
            poly = down + along + up_
            BAR_REPORT.append(dict(azimuth_deg=round(math.degrees(th) % 360.0, 1), floor_r=round(rw, 1), cone_r=round(r_cone, 1),
                                   meets_floor_y=[round(y1, 1), round(y2, 1)]))
        bar = plate_mesh('bar%d' % k, poly, org, U, V, W, BAR_T)
        FIT_PIECES.append(('bar', bar.name, mesh_bm(bar)))
        boolean(head, bar, 'UNION')
    # hoops: straight from strut to strut (slicer check, 2026-12-10: in print they start in the air between the
    # struts, and a round strip laid in the air is pulled to the chord; a straight one is a plain 16 to 40 mm string).
    # Corners at the 15 struts, where they are scaled inwards if the wall is closer than the hoop.
    r_base = bubble.inner_r(Y_CAGE_BASE)
    strut_az = sorted(rib_az + bar_az)
    hoops = []
    for k, fr_ in enumerate(HOOP_FR):
        yh = Y_APEX - 3.0 - fr_ * (Y_APEX - 3.0 - Y_CAGE_BASE); rh = 2.0 + fr_ * (r_base - 2.0)
        hoops.append((yh, rh))
        prof_h = [(yh, rh - 1.25, 'h'), (yh + 3.0, rh - 1.25, 'h'), (yh + 3.0, rh + 1.25, 'h'), (yh, rh + 1.25, 'h')]
        fn = lambda y, r, kind, th, yh=yh, rh=rh: r * min(1.0, (head_inner_rho(yh, th) + 1.5) / (rh + 1.25))
        for i, th in enumerate(strut_az):         # the straight span must not come through the wall
            th2 = strut_az[(i + 1) % len(strut_az)] + (2 * pi if i + 1 == len(strut_az) else 0.0)
            ra_, rb2 = fn(yh, rh + 1.25, 'h', th), fn(yh, rh + 1.25, 'h', th2)
            for j in range(1, 8):
                f = j / 8.0
                px = ra_ * sin(th) * (1 - f) + rb2 * sin(th2) * f; pz = -ra_ * cos(th) * (1 - f) - rb2 * cos(th2) * f
                if hypot(px, pz) > head_inner_rho(yh, math.atan2(px, -pz)) + 1.5:
                    raise RuntimeError('hoop %d: its straight span after %.0f deg comes through the wall' % (k, math.degrees(th)))
        hoop = revolve_mesh('hoop%d' % k, prof_h, Z4, -1.0, fn, strut_az)
        FIT_PIECES.append(('hoop', hoop.name, mesh_bm(hoop)))
        boolean(head, hoop, 'UNION')
    # the hooks on the widest hoop (barbed until 2026-12-23, hanging 16 mm in front of the hoop): owner 2026-12-23, nothing may hang
    # free, so each is a gusset in the corner between the hoop's front face and the bar it stands at, joined to both (1 mm into the
    # hoop, 1 mm into the bar along HOOK_H), with its diamond eye where the plastic round it is greatest. Its free edges: the inner one
    # straight along Y (no overhang in the nose-up print) and the front one square to Y (faces up). The eye's roof leans 42 deg.
    yh, rh = hoops[-1]
    ey, er_ = HOOK_EYE
    e1 = lambda y: 2.0 + (Y_APEX - 3.0 - y) / (Y_APEX - 3.0 - Y_CAGE_BASE) * (r_cone - 2.0)    # the bars' front edge (the cone)
    yt = yh - HOOK_H
    eyes, gap_wall = [], 99.0
    hb0, fused, probes = part_bvh(head), 0, 0             # the hoops and bars, before any gusset (review 2026-12-23, M3)
    for k, th in enumerate(bar_az):
        sc_ = rh * min(1.0, (head_inner_rho(yh, th) + 1.5) / (rh + 1.25))   # the hoop's corner here, as the hoop builds it
        v_in = sc_ - 1.25 * sc_ / rh + 0.35                                  # 0.35 inside the hoop's inner face
        if e1(yt) + 2.0 > wall(yt, th):
            raise RuntimeError('gusset at %.0f deg: its bar has left the cone for the floor ahead of Y %.1f' % (math.degrees(th), yt))
        poly = [(yh + 1.0, v_in), (yh + 1.0, e1(yh + 1.0) + 1.0), (yt, e1(yt) + 1.0), (yt, v_in)]
        clear = np.array([(yh, v_in), (yh, e1(yh)), (yt, e1(yt)), (yt, v_in)], float)    # the gusset's open part: eye goes in here
        C1 = np.roll(clear, -1, axis=0)
        best = None
        for uu in np.arange(yt + ey, yh - ey + 1e-9, 0.1):
            for vv in np.arange(v_in + er_, e1(uu) - er_ + 1e-9, 0.1):
                D = np.array([(uu - ey, vv), (uu, vv - er_), (uu + ey, vv), (uu, vv + er_)])
                if not _inside_np(D, clear).all():
                    continue
                web = min(_pt_seg_d(D, clear, C1).min(), _pt_seg_d(clear, D, np.roll(D, -1, axis=0)).min())
                if best is None or web > best[0] + 1e-9:
                    best = (web, float(uu), float(vv))
        if best is None or best[0] < HOOK_MIN_WEB:
            raise RuntimeError('gusset %d: only %s mm of plastic round its eye' % (k, best and round(best[0], 2)))
        web, eu_, ev_ = best
        eye = [(eu_ + ey, ev_), (eu_, ev_ + er_), (eu_ - ey, ev_), (eu_, ev_ - er_)]
        for (y, r) in ((yt, v_in), (yt, e1(yt)), (yh, v_in)):                 # the free corners to the wall
            gap_wall = min(gap_wall, head_inner_rho(y, th) - r)
        V, W = radial(th)
        # fused: the gusset's 1 mm overlaps hold the hoop's and the bar's own plastic, at the hoop and along the bar
        pts_ = [(yh + 0.5, 0.5 * (v_in + e1(yh)))] + [(u_, e1(u_) + 0.5) for u_ in np.linspace(yh - 1.0, yt + 1.0, 4)]
        for u_, v_ in pts_:
            probes += 1
            fused += is_inside(hb0, Vector(org) + Vector(U) * u_ + Vector(V) * v_)
        hook = plate_mesh('hook%d' % k, poly, org, U, V, W, HOOK_T)
        boolean(hook, plate_mesh('hookeye%d' % k, eye, org, U, V, W, HOOK_T + 2.0), 'DIFFERENCE')
        FIT_PIECES.append(('hook', 'hook%d' % k, mesh_bm(hook)))      # for the ribs' clearance (check_ribs)
        boolean(head, hook, 'UNION')
        eyes.append((Vector(org) + Vector(U) * eu_ + Vector(V) * ev_, Vector(W), web, poly))
    if gap_wall < 2.5:
        raise RuntimeError('cage gussets: their free corners come %.1f mm from the wall (2.5 wanted)' % gap_wall)
    if fused != probes:
        raise RuntimeError('cage gussets: %d of %d probes in their overlaps find no hoop or bar' % (probes - fused, probes))
    hb = part_bvh(head)
    for k, (e, w, web, poly) in enumerate(eyes):                # every eye is open: a thread passes
        if is_inside(hb, e) or hb.ray_cast(e, w, 8.0)[0] is not None or hb.ray_cast(e, -w, 8.0)[0] is not None:
            raise RuntimeError('gusset %d: its eye is not open' % k)
    p0 = eyes[0][3]
    HOOK_REPORT.update(count=len(eyes), kind='gusset', h_mm=HOOK_H, t_mm=HOOK_T, eye_mm=[2 * ey, 2 * er_],
                       eye_web_mm=round(min(e[2] for e in eyes), 2), to_wall_mm=round(gap_wall, 1), fused_probes=[fused, probes],
                       on_bar_mm=round(hypot(p0[2][0] - p0[1][0], p0[2][1] - p0[1][1]), 1),
                       width_mm=[round(p0[1][1] - p0[0][1], 2), round(p0[2][1] - p0[3][1], 2)],
                       eyes_at_y=sorted({round(float(e[0].y), 1) for e in eyes}), hoop_y=round(yh, 2), hoop_r=round(rh, 1),
                       cage_rim_y=Y_CAGE_BASE, cage_tip_y=Y_APEX - 3.0)
    add_wool_gates(head, 'head')                 # the neck's ring
    check_ribs(rib_plates, org, U, head)
    RIB_PLATES.extend(rib_plates)
    # blind holes for threaded inserts in the seat ledge
    for k, az in enumerate(HOLE_AZ):
        ph = radians(az)
        cx, cz = HOLE_PCR * sin(ph), Z4 - HOLE_PCR * cos(ph)
        prof_h = [(Y_SEAT - 1.0, HOLE_R + HOLE_CHAMFER + 1.0), (Y_SEAT + HOLE_CHAMFER, HOLE_R), (Y_SEAT + HOLE_DEPTH, HOLE_R)]
        rings = [[(cx + rr * cos(2 * pi * i / 32), y, cz + rr * sin(2 * pi * i / 32)) for i in range(32)] for (y, rr) in prof_h]
        boolean(head, sweep_mesh('hole%d' % k, rings), 'DIFFERENCE')     # 45-degree lead-in chamfer, then the bore
    vw, cw = back_fill_props()
    nose = dict(back_deg=qp.BACK_DEG, outline_r=[qp.NOSE_LO, qp.NOSE_HI], arc_end_deg=qp.ARC_END_DEG, infill_cm3=round(vw / 1000.0, 1),
                infill_centre_xyz=[round(float(c), 1) for c in cw], counted_as_plastic=BACK_FILL)
    seat = dict(hole_az_deg=list(HOLE_AZ), hole_pcr=HOLE_PCR, hole_depth=HOLE_DEPTH, recess_r=RECESS_R, recess_depth=FLANGE_DEPTH, open_r=OPEN_R,
                round_r=SEAT_ROUND_R, bulb_from_y=round(bulb_y0(), 2), wedge_cm3=round(seat_wedge_props()[0] / 1000.0, 1))
    return head, dict(seat=seat, hole_wall_mm=hole_wall, seat_groove=dict(SEAT_GROOVE_REPORT), es=dict(seam_r=es.R_SEAM, ring_z=round(qp.z_ring(), 4), ring_y=round(qp.ring_y(), 4)), q_nose=nose, ribs=len(rib_az), bars=len(bar_az), hooks=len(bar_az), hoops=len(HOOP_FR),
                      hoop_spans_mm=[round(2 * r * sin(pi / len(strut_az)), 1) for (_, r) in hoops])


def wool_fin_outline(wall, u_b, h, ramp, top):
    """one solid wool fin in its own plane (owner 2026-12-23: joined along its whole root, no hook): u along the print direction
    (up), v inwards; wall(u) is the wall's v. Outline: B the ramp's foot on the wall, C the tip h above the wall, D the top's end,
    which follows the wall at the same height for `top` mm, K the back edge's foot (straight out to the wall, facing up in print),
    then the root 2 mm inside the wall. The ramp keeps its angle in world terms (1/ramp inwards per mm up), so on a wall that leans
    in as the print rises (the tail's cone) it climbs off the wall more slowly. Returns the outline, the eye (a diamond, where the
    plastic round it is greatest) and the number of exposed edges at the start of the outline."""
    wb = wall(u_b)
    if 1.0 / ramp <= (wall(u_b + 1.0) - wb) + 0.05:
        raise RuntimeError('wool fin: the wall leans in as steeply as the ramp at u %.1f; the fin would never leave it' % u_b)
    uc = u_b + ramp * h
    for _ in range(40):                 # the tip lands h above the wall
        uc = u_b + ramp * (wall(uc) + h - wb)
    vc = wb + (uc - u_b) / ramp
    ud = uc + top
    B, C, D, K = (u_b, wb), (uc, vc), (ud, wall(ud) + h), (ud, wall(ud))
    n = max(3, int((ud - u_b) / 2.0) + 1)
    root = [(ud + (u_b - ud) * i / n, wall(ud + (u_b - ud) * i / n) - 2.0) for i in range(n + 1)]
    outline = [B, C, D, K] + root
    eye = place_wool_eye(outline, 3, wall)
    return outline, eye, 3


def wool_eye_clearance(Cs, outline, n_exp, wall_u, wall_v):
    """for eye centres Cs (m, 2): the least plastic between the eye and the fin's exposed edges or the wall, and
    whether the whole eye lies inside the fin's outline. The wall is the polyline (wall_u, wall_v): the plastic to it is the
    shortest distance between the eye and that line, square to the wall (review 2026-12-23, I3: measured along v it read 2.73 mm
    on the tail's 28.4-degree cone where 2.43 was true); an eye with a corner below the wall gets -1"""
    eu, ev = WOOL_EYE
    off = np.array([(-eu, 0.0), (0.0, -ev), (eu, 0.0), (0.0, ev)])
    E = Cs[:, None, :] + off[None]                                   # (m, 4, 2)
    P = np.array(outline[:n_exp + 1], float)
    m = len(Cs)
    d1 = _pt_seg_d(E.reshape(-1, 2), P[:-1], P[1:]).reshape(m, -1).min(1)          # eye corners to the fin's edges
    d2 = np.full(m, np.inf)                                           # the fin's corners to the eye's edges
    for k in range(4):
        A_, B_ = E[:, k], E[:, (k + 1) % 4]
        AB = B_ - A_
        for q in P:
            t = np.clip(((q - A_) * AB).sum(1) / (AB ** 2).sum(1), 0.0, 1.0)
            d2 = np.minimum(d2, np.hypot(*(A_ + t[:, None] * AB - q).T))
    Wp = np.stack([np.asarray(wall_u, float), np.asarray(wall_v, float)], 1)
    d3 = _pt_seg_d(E.reshape(-1, 2), Wp[:-1], Wp[1:]).reshape(m, -1).min(1)       # eye corners to the wall
    for k in range(4):                                                # the wall's points to the eye's edges
        d3 = np.minimum(d3, _pt_seg_d(Wp, E[:, k], E[:, (k + 1) % 4]).min(0))
    above = (E[:, :, 1] - np.interp(E[:, :, 0], wall_u, wall_v)).min(1) > 0.0
    d3 = np.where(above, d3, -1.0)
    ins = _inside_np(E.reshape(-1, 2), np.array(outline, float)).reshape(m, 4).all(1)
    return np.minimum(np.minimum(d1, d2), d3), ins


def place_wool_eye(outline, n_exp, wall):
    """the eye's centre where the least plastic round it is largest (a 0.25 mm search over the fin)"""
    eu, ev = WOOL_EYE
    P = np.array(outline[:n_exp + 1], float)
    wall_u = np.arange(P[:, 0].min() - eu - 1.0, P[:, 0].max() + eu + 1.0, 0.25)
    wall_v = np.array([wall(u) for u in wall_u])
    us = np.arange(P[0, 0] + eu, P[:, 0].max() - eu, 0.25)
    vs = np.arange(P[:, 1].min() + ev, P[:, 1].max() - ev, 0.25)
    Cs = np.array([(u, v) for u in us for v in vs])
    d, ins = wool_eye_clearance(Cs, outline, n_exp, wall_u, wall_v)
    d[~ins] = -1.0
    c = [float(x) for x in Cs[int(np.argmax(d))]]
    return [(c[0] - eu, c[1]), (c[0], c[1] - ev), (c[0] + eu, c[1]), (c[0], c[1] + ev)]


def wool_fin_checks(name, outline, eye, n_exp, wall):
    """print and strength checks in the fin's own plane (it holds the print direction, so these are exact):
    every exposed downward face within 45 deg of vertical, and at least WOOL_MIN_WEB of plastic round the eye"""
    P = outline
    area2 = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    sg = 1.0 if area2 > 0 else -1.0
    worst = 0.0
    for i in range(n_exp):
        (u0, v0), (u1, v1) = P[i], P[i + 1]
        L = hypot(u1 - u0, v1 - v0)
        nu = sg * (v1 - v0) / L                         # outward normal's component along +Y (up in print)
        if nu < 0:
            worst = max(worst, math.degrees(math.asin(min(1.0, -nu))))
    eu, ev = WOOL_EYE
    worst = max(worst, math.degrees(math.asin(ev / hypot(eu, ev))))      # the eye's two upper edges
    if worst > 45.0 + 1e-6:
        raise RuntimeError('%s: a downward face %.1f deg from vertical (print limit 45)' % (name, worst))
    c = np.array([[(eye[0][0] + eye[2][0]) / 2, (eye[1][1] + eye[3][1]) / 2]])
    wall_u = np.arange(c[0, 0] - eu - 6.0, c[0, 0] + eu + 6.0, 0.25)   # wide enough for the nearest point of a sloping wall
    d, ins = wool_eye_clearance(c, outline, n_exp, wall_u, np.array([wall(u) for u in wall_u]))
    web = float(d[0]) if ins[0] else -1.0
    if web < WOOL_MIN_WEB - 1e-6:
        raise RuntimeError('%s: only %.2f mm of plastic round the eye' % (name, web))
    return dict(overhang_deg=round(worst, 1), eye_web_mm=round(web, 2))


def add_wool_gates(part, which):
    """the rings of solid wool fins (TL v2 had rings in its neck, cap and body), each fin draped on the wall a ray finds.
    head, 'neck': each eye goes to WOOL_NECK_S; where that would leave the fin's foot behind the socket's front face (the head's
    bubble wall ends there, 2026-12-22), the foot stays WOOL_FOOT_MARGIN ahead of it: the last place the fin fits.
    tail, 'cone' (owner 2026-12-23): each foot TAIL_FIN_FOOT behind the place where the inner cone meets the spigot's bore."""
    bvh = part_bvh(part)
    for gate in WOOL_GATES:
        pt, leg, azs, sg = gate['part'], gate['leg'], gate['azs'], gate['sg']
        if pt != which:
            continue
        U, h_fin, zc = (0.0, sg, 0.0), gate['h'], Z4
        fins = []
        boss_bms = []
        if pt == 'tail':
            for f_ in [seam_screw(az_) for az_ in layout.SEAM_SCREW_AZ]:   # the bosses go on later (seam_joint): their outlines now
                ob_ = plate_mesh('seam_boss_wool', f_['boss'], (0.0, 0.0, Z4), (0.0, 1.0, 0.0), f_['V'], f_['W'], f_['boss_t'])
                boss_bms.append(mesh_bm(ob_)); me_ = ob_.data; bpy.data.objects.remove(ob_); bpy.data.meshes.remove(me_)
        for k, al in enumerate(azs):
            ar = radians(al)
            V = (-cos(ar), 0.0, -sin(ar))               # inwards
            W = (sg * V[2], 0.0, -sg * V[0])            # U x V
            Vv = Vector(V)

            def wall(u, Vv=Vv):
                o = Vector((0.0, sg * u, zc))
                h = bvh.ray_cast(o - Vv * WOOL_RAY_R0, -Vv, 200.0)
                if h[0] is None:
                    raise RuntimeError('wool %s %s: no wall at y %.1f' % (leg, al, u))
                return (h[0] - o).dot(Vv)
            fin_of = lambda u: wool_fin_outline(wall, u, h_fin, gate['ramp'], gate['top'])
            if leg == 'neck':
                u_min = sg * (SOCKET_Y0 - WOOL_FOOT_MARGIN)  # the foot (the fin's rearmost point) no further back than this
                u_b = max(-(Y_SEAT + WOOL_NECK_S) - 20.0, u_min)     # move the foot until the eye lies at WOOL_NECK_S
                for _ in range(25):
                    outline, eye, n_exp = fin_of(u_b)
                    u_b = max(u_b + 0.7 * (-(Y_SEAT + WOOL_NECK_S) - (eye[0][0] + eye[2][0]) / 2), u_min)
            elif leg == 'cone':
                u_min = sg * (tail_bore_end_y() + TAIL_FIN_FOOT)
                u_b = u_min
            else:
                raise RuntimeError('wool %s: no rule for where its fins go' % leg)
            outline, eye, n_exp = fin_of(u_b)
            if min(p_[0] for p_ in outline) < u_min - 1e-6:
                raise RuntimeError('wool %s %s: the fin reaches below its lowest place in print (u %.2f)' % (leg, al, u_min))
            name = 'wool_%s%d' % (leg, k)
            chk = wool_fin_checks(name, outline, eye, n_exp, wall)
            fin = plate_mesh(name, outline, (0.0, 0.0, zc), U, V, W, WOOL_T)
            if pt == 'tail':                          # 3 mm from every seam boss (review 2026-12-23, M4: the fin at 60 deg lies on
                fb = mesh_bm(fin)                     # the meridian of the screw at +150 deg from straight down)
                chk['to_seam_bosses_mm'] = round(min(mesh_gap(fb, b) for b in boss_bms), 2)
                fb.free()
                if chk['to_seam_bosses_mm'] < 3.0:
                    raise RuntimeError('%s: %.2f mm from a seam boss (3 wanted)' % (name, chk['to_seam_bosses_mm']))
            boolean(fin, plate_mesh(name + '_eye', eye, (0.0, 0.0, zc), U, V, W, WOOL_T + 2.0), 'DIFFERENCE')
            v0 = volume(part)
            if pt == 'head':
                FIT_PIECES.append(('fin', name, mesh_bm(fin)))            # for the ribs' clearance (check_ribs)
            boolean(part, fin, 'UNION')
            ec = ((eye[0][0] + eye[2][0]) / 2, (eye[1][1] + eye[3][1]) / 2)
            fins.append(dict(azimuth_deg=al, added_cm3=round((volume(part) - v0) / 1000.0, 3), **chk,
                             y_range=[round(sg * outline[0][0], 1), round(sg * outline[3][0], 1)], eye_y=round(sg * ec[0], 2),
                             tip_h_mm=round(outline[1][1] - wall(outline[1][0]), 2), root_mm=round(abs(outline[3][0] - outline[0][0]), 2),
                             eye_world=[round(c_, 2) for c_ in (Vector((0.0, sg * ec[0], zc)) + ec[1] * Vv)],
                             eye_dir=[round(c_, 4) for c_ in W],
                             root_world=[round(c_, 2) for c_ in (Vector((0.0, sg * (outline[0][0] + outline[3][0]) / 2, zc))
                                                                 + (wall((outline[0][0] + outline[3][0]) / 2) + 1.5) * Vv)]))
        g = dict(part=pt, leg=leg, zc=round(zc, 2), h_mm=h_fin, ramp=gate['ramp'], top_mm=gate['top'], fins=fins)
        if leg == 'neck':
            g.update(eye_y_mapped=round(Y_SEAT + WOOL_NECK_S, 2), foot_y_max=SOCKET_Y0 - WOOL_FOOT_MARGIN)
        else:
            g.update(foot_y=round(sg * u_min, 2), cone_from_y=round(tail_bore_end_y(), 2))
        WOOL_REPORT.append(g)


def check_wool(parts):
    """after the build: every fin's eye is open (a ray through it along the fin's normal meets nothing within 8 mm)
    and every fin is joined to its wall (a point 1.5 mm above the wall in the fin's root is inside the part)"""
    bvhs = {pt: part_bvh(ob) for pt, ob in parts.items()}
    n = 0
    for g in WOOL_REPORT:
        t = bvhs[g['part']]
        for f in g['fins']:
            e, w = Vector(f['eye_world']), Vector(f['eye_dir'])
            for sgn in (1.0, -1.0):
                h = t.ray_cast(e, sgn * w, 8.0)
                if h[0] is not None:
                    raise RuntimeError('wool %s %s: eye blocked %.2f mm from its centre' % (g['leg'], f['azimuth_deg'], h[3]))
            if not is_inside(t, Vector(f['root_world'])):
                raise RuntimeError('wool %s %s: fin not joined to the wall' % (g['leg'], f['azimuth_deg']))
            n += 1
    return dict(fins=n, gates=len(WOOL_REPORT), added_cm3=round(sum(f['added_cm3'] for g in WOOL_REPORT for f in g['fins']), 2))


def mass_props(ob):
    """volume (mm3) and centroid of a closed mesh, uniform density"""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    vt = 0.0; cx = cy = cz = 0.0
    for f in bm.faces:
        a, b, c_ = (v.co for v in f.verts)
        v = a.dot(b.cross(c_)) / 6.0
        vt += v; cx += v * (a.x + b.x + c_.x) / 4.0; cy += v * (a.y + b.y + c_.y) / 4.0; cz += v * (a.z + b.z + c_.z) / 4.0
    bm.free()
    return vt, (cx / vt, cy / vt, cz / vt)


def self_crossings(bm):
    """pairs of triangles of the same mesh that cross without sharing a corner (the shape audit's test,
    analysis/audit_shape.py; corners within 0.01 mm count as shared, where surfaces only touch): for each pair, the
    six corners. Not the triangles' centres: a sliver 4 mm long has its centre more than 1 mm from every corner, and
    the clean-up below then found no edge near it (2026-12-10, X 93.5, Y 48, where run 2's outer solid ends)."""
    tb = bm.copy()
    bmesh.ops.triangulate(tb, faces=tb.faces[:]); tb.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(tb, epsilon=0.0)
    out = []
    for i, j in tree.overlap(tree):
        if i < j and min((p.co - q.co).length for p in tb.faces[i].verts for q in tb.faces[j].verts) >= 0.01:
            out.append([v.co.copy() for f in (tb.faces[i], tb.faces[j]) for v in f.verts])
    tb.free()
    return out


# ============================== driver protector and its magnets (decision 45, 2026-12-10) ==============================
# A removable guard in front of the driver, four arms (three before the petal rim, 2026-12-13) with a round foot each (after SB Acoustics' Satori tweeter
# guard); it keeps a hand off, not a finger. It is held by four magnets 20 x 6 in the head. Until the Q head they were glued into
# pockets bored from behind the flare; on Q such a pocket runs into the bubble at every azimuth, so they are printed in (spec
# 2026-12-24, section 5, amended 2026-12-25; plan Task 5; layout.magnet_seat): each in a closed pocket along Y, its roof 2.0 to 4.3 mm
# under the front, and the print pauses once to drop them in (printed_magnet_pockets). Each foot carries a magnet 20 x 3 (a steel
# disc 20 x 2 from 2026-12-18 until the owner's call of 2026-12-25), and no glue (it holds poorly on PETG): a lip
# round the pocket's mouth takes the pull, the magnet goes in from behind through the foot, and a printed plug closes the foot again.
# The protector will be pulled off by its middle, all four feet at once, so the hold must stay well under what the arms take: a
# beam estimate gives about 12.5 kg at the hub for printed PETG at 40 MPa along its lines. The lip's thickness and the roof set the
# gap and so the hold: the head magnet's face against its roof lies about 6.9 mm behind the foot magnet's face (magnet_gap_mm), where
# two N42 magnets, 20 x 6 and 20 x 3, pull with about 1.2 kg (charge model, Furlani's surface poles, integrated numerically): about
# 4.7 kg for the four feet, as the steel discs held at 4.8 mm (3.3 to 4.9 kg).
# Prior art checked: the Satori guard (shape only); magnet pockets in printed parts (maker guides: pocket = magnet
# + 0.2 to 0.4 mm, test print first); magnets embedded at a mid-print pause, the slicers' own feature (PrusaSlicer's pause at a
# layer, Cura's "Pause at height", firmware M600/M601): the build only gives its height; magnetic speaker grilles with magnets on
# one side and steel on the other (US 7,856,114). Nothing to reuse as code.
GUARD_AZ, GUARD_R = layout.GUARD_AZ, layout.GUARD_R   # the seats (layout.py: the positions everything reads)
MAG_POCKET_D, MAG_POCKET_DEPTH, MAG_ROOF = layout.MAG_POCKET_D, layout.MAG_POCKET_DEPTH, layout.MAG_ROOF
MAG_D, MAG_T = 20.0, 6.0         # the head's magnets, 20 x 6
NDFEB = 7.5e-6                   # kg per mm3: sintered NdFeB (makers' sheets give 7.4 to 7.6 g/cm3), for the head magnets' mass
GUARD_FACE_GAP = 0.25            # the foot's face stands this far off Q's front's highest point under it (in the model; the magnet closes it)
GUARD_LIP_T, GUARD_LIP_D = 2.5, 19.0   # the foot magnet's face behind the foot's face (sets the hold, see above), and the lip's opening (0.5 mm over its edge)
GUARD_LIP_MIN_OVER = 0.4         # the lip overlaps the magnet's edge by at least this much all round (checked)
GUARD_SEAT_SLOPE = 65.0          # the lip's underside, where the magnet's edge rests, is a cone this steep against the pocket's cross-section: in
                                 # print the pocket leans 18 degrees, so it stays 47 degrees from level and needs no support (a flat one did)
GUARD_PLUG_D, GUARD_PLUG_PLAY = MAG_POCKET_D - 0.2, 0.1   # plug that closes a foot behind its magnet: diameter, and axial play to the magnet
GUARD_FOOT_D, GUARD_FOOT_T = 25.0, 9.0     # foot: a round pocket with 2.25 mm of wall; from its face to its back (8 with the 2 mm discs)
GUARD_ARM_W, GUARD_ARM_H = 4.0, 12.0   # arm: thin across the sound, deep along it (pressed at the hub with 5 kg it gives about 4 mm)
GUARD_CLEAR = 22.0               # the arms pass this far in front of the driver's flange face (cone travel 5.7 mm, surround)
GUARD_HUB_R = 6.0
GUARD_PAD = (10.0, 16.0)         # each arm ends in a pad this wide and long on the bed; the foot rises from it at 45 degrees or steeper
GUARD_MAG_T = 3.0                # the magnets in the feet, 20 x 3 (steel discs 20 x 2 until the printed-in magnets)
GUARD_REPORT = {}
MAGNET_REPORT = {}


Q_EXACT_R = 120.0                # Q's front is its flat and its arc exactly out to here: q_profile rounds nothing within 70 mm of the
                                 # profile's start (r 126.8 at the tips, 123.6 in the gaps)


def q_front_near(r, a):
    """Y of Q's front at radius r (no more than Q_EXACT_R) and azimuth a (radians, from any tip: Q repeats every 90 degrees): flat at
    q_profile.ring_y out to R_CREST, then the arc that rolls back (centre R_CREST, radius nose - R_CREST). Exact there, and quick
    where many azimuths are asked, as on the guard's seats (q_profile.front_y builds a curve for each new azimuth)"""
    if r > Q_EXACT_R:
        raise RuntimeError('q_front_near: r %.1f is past %.0f, where q_profile rounds the front' % (r, Q_EXACT_R))
    if r <= qp.R_CREST:
        return qp.ring_y()
    rho = qp.nose(a) - qp.R_CREST
    return qp.ring_y() + rho - sqrt(rho * rho - (r - qp.R_CREST) ** 2)


def guard_frame(az):
    """seat on the front at radius GUARD_R: point P, unit normal n into the air, meridian tangent t (outwards),
    tangent round the axis ec, radial unit er. From Q's front itself (q_front_near), not the mesh."""
    a = radians(az)
    er, ec, ey = Vector((sin(a), 0.0, cos(a))), Vector((cos(a), 0.0, -sin(a))), Vector((0.0, 1.0, 0.0))
    h = 1e-3
    y = q_front_near(GUARD_R, a)
    if abs(y - float(qp.front_y(GUARD_R, a))) > 1e-3:
        raise RuntimeError('guard seat at %g degrees: q_front_near %.4f and q_profile %.4f disagree' % (az, y, float(qp.front_y(GUARD_R, a))))
    dz = (q_front_near(GUARD_R + h, a) - q_front_near(GUARD_R - h, a)) / (2 * h)
    k = sqrt(1 + dz * dz)
    return Vector((0.0, y, Z4)) + er * GUARD_R, (er * dz - ey) / k, (er + ey * dz) / k, ec, er


def seat_height(fr, u, v):
    """how far the front stands above the seat's tangent plane, towards the air, at the offsets u (along the
    meridian) and v (round the axis) in that plane"""
    P, n, t, ec, er = fr
    q, hgt = P + t * u + ec * v, 0.0
    for _ in range(12):
        c = q + n * hgt
        hgt += (c.y - q_front_near(hypot(c.x, c.z - Z4), math.atan2(c.x, c.z - Z4))) * -n.y
    return hgt


def seat_extremes(fr, rad):
    hs = [seat_height(fr, q * rad * cos(k * pi / 18), q * rad * sin(k * pi / 18)) for q in (0.0, 0.25, 0.5, 0.75, 1.0) for k in range(36)]
    return min(hs), max(hs)


def tilted_cylinder(name, C, axis, e1, e2, r, s0, s1, n=48):
    return sweep_mesh(name, [[tuple(C + axis * sa + e1 * (r * cos(2 * pi * k / n)) + e2 * (r * sin(2 * pi * k / n))) for k in range(n)]
                             for sa in (s0, s1)])


MAG_POCKET_N = 96                # the pockets' sides: corners on MAG_POCKET_D, the flats 0.006 mm inside it


def magnet_seats():
    """the four printed-in pockets (layout.magnet_seat), one per GUARD_AZ"""
    return [layout.magnet_seat(az) for az in GUARD_AZ]


def printed_magnet_pockets(head):
    """the head magnets' pockets, printed in (spec section 5, amended 2026-12-25; plan Task 5): each a closed cylinder MAG_POCKET_D across,
    its axis along Y, GUARD_R off the axis on each of GUARD_AZ, from its roof (layout.magnet_seat: MAG_ROOF behind the front's most
    rearward point over it) MAG_POCKET_DEPTH back, cut from the solid plastic between the front and the seat. Printed nose up, every
    pocket is done at the layer where its roof begins: the print pauses there (pause_y; above the bed, which is the seam face at
    Y_SEAM, at Y_SEAM - pause_y), the magnets drop in, and the roofs bridge over them. Raises unless the four roofs lie within 0.05 mm
    of one height in print (spec check 11). Returns the report's magnets block as built; magnet_pockets_on_mesh measures it"""
    seats = magnet_seats()
    roofs = [s['roof_y'] for s in seats]
    if max(roofs) - min(roofs) > 0.05:
        raise RuntimeError('magnets: the roofs lie %.3f mm apart in print, more than 0.05: no one pause for all four' % (max(roofs) - min(roofs)))
    for i, s in enumerate(seats):
        boolean(head, tilted_cylinder('magpocket%d' % i, Vector((s['x'], 0.0, s['z'])), Vector((0.0, 1.0, 0.0)), Vector((1.0, 0.0, 0.0)),
                                      Vector((0.0, 0.0, 1.0)), MAG_POCKET_D / 2, s['roof_y'], s['back_y'], MAG_POCKET_N), 'DIFFERENCE')
    return dict(pocket_mm=[MAG_POCKET_D, MAG_POCKET_DEPTH], roof_mm=MAG_ROOF, magnet_mm=[MAG_D, MAG_T], r=GUARD_R,
                pause_y=round(max(roofs), 4), pause_above_bed_mm=round(layout.Y_SEAM - max(roofs), 3),
                pockets=[dict(azimuth_deg=s['az'], centre_xz=[round(s['x'], 4), round(s['z'], 4)], roof_y=round(s['roof_y'], 4),
                              back_y=round(s['back_y'], 4), front_y_over_it=[round(s['front_y_min'], 4), round(s['front_y_max'], 4)])
                         for s in seats])


def magnet_pockets_on_mesh(ob, seats):
    """each pocket of seats (layout.magnet_seat) as it is in ob's mesh. closed: its faces are a shell of their own (no edge or corner
    shared with any other face of the part), closed, facing into the pocket, enclosing the pocket's volume (the MAG_POCKET_N-gon's, to
    0.5 %), and lying inside the rest of the part (ray parity): a sealed hollow with no way to the outside or the bubble's air.
    wall_min_mm: how near the rest of the part comes to it (its corners and points every 0.5 mm along its edges), and where. Along Y
    (the print's axis), rays from 0.5 mm under the roof out through it, on a 1 mm grid over the disc and every 2 degrees 0.02 mm inside
    its rim: each meets the roof where it belongs (to 0.01 mm), then the front, then nothing: skin_mm, the plastic over the magnet.
    Returns one dict per seat"""
    bm = mesh_bm(ob)
    bm.faces.index_update(); bm.faces.ensure_lookup_table()
    pieces = shells.face_shells(bm)
    rp = MAG_POCKET_D / 2
    want = MAG_POCKET_N / 2 * rp * rp * sin(2 * pi / MAG_POCKET_N) * MAG_POCKET_DEPTH
    found = []
    for s in seats:
        def inside_pocket(co, s=s):
            return hypot(co.x - s['x'], co.z - s['z']) <= rp + 0.01 and s['roof_y'] - 0.01 <= co.y <= s['back_y'] + 0.01
        found.append([k for k, sh in enumerate(pieces) if all(inside_pocket(v.co) for f in sh for v in f.verts)])
    rest = bm.copy()                                # the same faces in the same order: index_update numbers them alike
    rest.faces.index_update(); rest.faces.ensure_lookup_table()
    gone = {f.index for ks in found for k in ks for f in pieces[k]}
    bmesh.ops.delete(rest, geom=[f for f in rest.faces if f.index in gone], context='FACES')
    rest_bvh, all_bvh = BVHTree.FromBMesh(rest, epsilon=0.0), BVHTree.FromBMesh(bm, epsilon=0.0)
    rest.free()
    out, up = [], Vector((0.0, -1.0, 0.0))
    for s, ks in zip(seats, found):
        r = dict(azimuth_deg=s['az'], shells=len(ks))
        if len(ks) == 1:
            sh = pieces[ks[0]]
            mine = set(sh)
            vol = shells.shell_volume(sh)
            sole = all(g in mine for f in sh for v in f.verts for g in v.link_faces)
            centre = Vector((s['x'], (s['roof_y'] + s['back_y']) / 2, s['z']))
            enclosed = is_inside(rest_bvh, centre)
            pts = [v.co.copy() for v in {v for f in sh for v in f.verts}]
            for f in sh:
                for e in f.edges:
                    a_, b_ = e.verts[0].co, e.verts[1].co
                    nn = int((b_ - a_).length / 0.5)
                    pts += [a_.lerp(b_, i / (nn + 1)) for i in range(1, nn + 1)]
            near = min(((rest_bvh.find_nearest(p)[3], p) for p in pts), key=lambda t: t[0])
            r.update(closed=bool(shells.is_closed(sh) and vol < 0.0 and abs(-vol - want) < 0.005 * want and sole and enclosed),
                     shell_closed=shells.is_closed(sh), faces_inward=vol < 0.0, hollow_cm3=round(-vol / 1000.0, 4), pocket_cm3=round(want / 1000.0, 4),
                     shares_nothing=sole, inside_the_part=enclosed, wall_min_mm=round(near[0], 3),
                     wall_min_at=[round(near[1].x, 2), round(near[1].y, 2), round(near[1].z, 2)],
                     seam_web_mm=round(min(hypot(v.co.x, v.co.z - Z4) for f in sh for v in f.verts) - es.R_SEAM, 3),
                     floor_clear_mm=round(min(v.co.z for f in sh for v in f.verts) - layout.FLOOR_Z, 3))
        else:
            r.update(closed=False)
        skins, bad = [], []
        grid = [(u, v) for u in np.arange(-rp + 0.5, rp, 1.0) for v in np.arange(-rp + 0.5, rp, 1.0) if hypot(u, v) < rp - 0.3]
        grid += [((rp - 0.02) * cos(radians(k)), (rp - 0.02) * sin(radians(k))) for k in range(0, 360, 2)]
        for u, v in grid:
            o = Vector((s['x'] + u, s['roof_y'] + 0.5, s['z'] + v))
            h1 = all_bvh.ray_cast(o, up, 5.0)
            if h1[0] is None or abs(h1[0].y - s['roof_y']) > 0.01 or h1[1].y < 0.99:
                bad.append(('roof', round(u, 2), round(v, 2))); continue
            h2 = all_bvh.ray_cast(h1[0] + up * 1e-3, up, 20.0)
            if h2[0] is None or h2[1].dot(up) <= 0.0:
                bad.append(('front', round(u, 2), round(v, 2))); continue
            if all_bvh.ray_cast(h2[0] + up * 1e-3, up, 2000.0)[0] is not None:
                bad.append(('beyond', round(u, 2), round(v, 2))); continue
            skins.append(h1[0].y - h2[0].y)
        if bad:
            raise RuntimeError('magnets: at %g degrees %d rays out through the roof went wrong, first %s' % (s['az'], len(bad), bad[0]))
        r.update(skin_mm=[round(min(skins), 3), round(max(skins), 3)], skin_rays=len(skins))
        out.append(r)
    bm.free()
    return out


def check_magnets(head):
    """the magnets block measured on the finished head (spec check 11): every pocket closed, the skin over the magnets along Y, the
    roofs' spread in print, the web to the ring's seam wall and the room above the floor. Raises where check 11 fails"""
    on = magnet_pockets_on_mesh(head, magnet_seats())
    roofs = [p['roof_y'] for p in MAGNET_REPORT['pockets']]
    rep = dict(closed=all(p['closed'] for p in on), skin_min_mm=min(p['skin_mm'][0] for p in on),
               skin_max_mm=max(p['skin_mm'][1] for p in on), roofs_spread_mm=round(max(roofs) - min(roofs), 4),
               seam_web_mm=min(p.get('seam_web_mm', 0.0) for p in on), floor_clear_mm=min(p.get('floor_clear_mm', 0.0) for p in on),
               wall_min_mm=min(p.get('wall_min_mm', 0.0) for p in on))
    for p, q_ in zip(MAGNET_REPORT['pockets'], on):
        p.update(q_)
    # the skin is measured on the mesh (2.003 at least as built); no grace under 2.0 (Task 5 review: the test is strict too)
    problems = [k for k, bad in (('a pocket is not closed', not rep['closed']), ('skin under 2.0', rep['skin_min_mm'] < MAG_ROOF),
                                 ('skin over 4.5', rep['skin_max_mm'] > 4.5), ('seam web under 2.0', rep['seam_web_mm'] < 2.0),
                                 ('under 3.0 above the floor', rep['floor_clear_mm'] < 3.0)) if bad]
    if problems:
        raise RuntimeError('magnets: %s (%s)' % ('; '.join(problems), json.dumps(on)))
    return rep


# ============================== the cut to the box (2026-12-18, design §5; Q head 2026-12-24, spec §3) ==============================
# The head is built whole and round, its bulb clipped flat inside (head_rho). Then it is cut flush with the box grown by the gaps: the
# block of layout.block() (1.5 mm over the box top, 3 mm past its sides, from 1.5 mm ahead of the baffle face backwards) less the two
# corner cuts (layout.corner_cut), each grown 1.5 mm. Under the box top's plane nothing of the head stays but over the corner cuts,
# where it keeps what lies 1.5 mm or more off them. Q's front is 1 mm ahead of the baffle face at its lowest, so no face of the head
# lies on the block's front plane (the flower's front contact face and the 45-degree notch along the box's top front edge went with
# it). Prior art checked: halfspace_solid (the scoops' convex cutters) builds the tool.


def cut_planes():
    """the tool of the cut, as planes (n, d) with n . p <= d inside it (layout.cut_tool)"""
    return layout.cut_tool(layout.BOX_W)


def in_cut_tool(P, e=0.0):
    """which of the points P (n, 3) lie in the cut's tool, e mm or more inside each of its planes (layout.in_cut_tool)"""
    return layout.in_cut_tool(P, e, layout.BOX_W)


def corner_faces(head):
    """the head's faces on the two corner cuts moved out by FACE_GAP (their normals within 1 degree of the cut's, pointing at the box,
    their corners within 0.5 mm of the plane): for each side, the faces' area and the largest distance of a corner from the plane"""
    me, out = head.data, []
    for side in (-1, 1):
        n, d = layout.corner_cut(side, layout.BOX_W)
        n, d = Vector(tuple(float(c) for c in n)), d + layout.FACE_GAP
        area, dev = 0.0, 0.0
        for p in me.polygons:
            if p.normal.dot(-n) < cos(radians(1.0)):
                continue
            off = [abs(me.vertices[i].co.dot(n) - d) for i in p.vertices]
            if max(off) < 0.5:
                area += p.area; dev = max(dev, max(off))
        out.append((area, dev))
    return out


def cut_to_box(head):
    """cut the round head flush with the box (spec §3) and measure the floor under the bubble's air; check_cut measures the cut once
    the plate and the feet are on"""
    boolean(head, halfspace_solid('cutblock', cut_planes()), 'DIFFERENCE')
    bvh = part_bvh(head)
    h = bvh.ray_cast(Vector((0.0, 30.0, Z4 - 80.0)), Vector((0.0, 0.0, -1.0)), 100.0)
    h2 = bvh.ray_cast(h[0] + Vector((0.0, 0.0, -0.01)), Vector((0.0, 0.0, -1.0)), 100.0)
    floor = dict(inner_z=layout.FLOOR_IN_Z, inner_z_measured=round(h[0].z, 3), thickness_mm=round(h2[3] + 0.01, 3))
    return dict(cut=dict(block=layout.block(), corner_cut_mm=layout.CORNER_CUT, grown_mm=layout.FACE_GAP), floor=floor)


def inside_volume(ob, tool):
    """the volume (mm3, to 0.001) of ob that lies inside the closed tool: Blender's MANIFOLD boolean (INTERSECT) on a copy, which
    may leave nothing (boolean() would count that as a failure); the copy and the tool are removed"""
    piece = bpy.data.objects.new('inside_probe', ob.data.copy()); bpy.context.scene.collection.objects.link(piece)
    m = piece.modifiers.new('b', 'BOOLEAN')
    m.operation, m.object, m.solver = 'INTERSECT', tool, 'MANIFOLD'
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        o.select_set(False)
    piece.select_set(True)
    bpy.context.view_layer.objects.active = piece
    bpy.ops.object.modifier_apply(modifier=m.name)
    v = round(abs(volume(piece)), 3) if len(piece.data.polygons) else 0.0
    for o in (piece, tool):
        me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return v


def check_cut(head):
    """the cut head, with the plate and the feet, before the pads' lands (they stand proud into the gap on purpose), against the
    tool (spec check 3): what is left in it, by volume (the head and the tool intersected, a copy) and by vertices 0.01 mm or more
    inside it; each corner cut's faces on its plane moved out 1.5 mm; the seat's insert holes 8 mm or more above the floor face.
    Raises where a rule breaks"""
    inside_mm3 = inside_volume(head, halfspace_solid('cutblock_measure', cut_planes()))
    V = np.array([v.co[:] for v in head.data.vertices])
    verts_in = int(in_cut_tool(V, 0.01).sum())
    corners = corner_faces(head)
    low = max(HOLE_PCR * cos(radians(az)) + HOLE_R + HOLE_CHAMFER for az in HOLE_AZ)
    hole_to_floor = (Z4 - layout.block()['z1']) - low
    rep = dict(inside_box_mm3=inside_mm3, verts_inside_box=verts_in, corner_cut_dev_mm=round(max(c[1] for c in corners), 4),
               corner_face_mm2=[round(c[0], 1) for c in corners], insert_hole_to_floor_mm=round(hole_to_floor, 2))
    problems = []
    if inside_mm3 > 0.0 or verts_in:
        problems.append('%.3f mm3 and %d vertices of the head left inside the box grown by the gaps' % (inside_mm3, verts_in))
    if min(c[0] for c in corners) < 10.0 or max(c[1] for c in corners) > 0.05:
        problems.append('the faces over the corner cuts: %s' % corners)
    if hole_to_floor < 8.0:
        problems.append('the seat insert holes reach %.1f mm from the floor face (8 wanted)' % hole_to_floor)
    if problems:
        raise RuntimeError('cut: ' + '; '.join(problems))
    return rep


# ============================== gel-pad lands (2026-12-18, design §5 and §6; Q head, spec 2026-12-24 section 4) ==============================
# The gel pads (layout.PADS, plan Task 6): a bean across the front, an oval on each corner block, an oval ahead of each stud; no glue: the
# studs' tension presses them. Each sits in a pocket (its outline, layout.pad_outline, plus PAD_CLEAR, PAD_POCKET deep) in a land (the
# pocket's outline plus LAND_MARGIN) standing LAND_PROUD out of the floor, so its face is 0.5 mm off the MDF where the rest of the head
# keeps FACE_GAP. The pad is 2 mm thick in a 1 mm pocket: it is squeezed by PAD_SQUEEZE. Their layout is checked in layout.pad_problems
# (spec check 10, shapely; tests/test_pads.py), here on the mesh: every land on the floor, every pocket 1 deep and its outline's size.
def outline_prism(name, xy, z0, z1):
    """a prism on an outline [(x, y)] from z0 to z1"""
    return sweep_mesh(name, [[(float(x), float(y), z) for x, y in xy] for z in (z0, z1)])


def pad_lands(head, pads):
    """unite the given pads' lands with the head and cut their pockets; then check them (check_pad_lands)"""
    lp = layout.land_plane('top')
    for pad in pads:
        land = layout.pad_outline(pad, layout.PAD_CLEAR + layout.LAND_MARGIN)
        boolean(head, outline_prism('land_' + pad.name, land, lp, lp + layout.LAND_PROUD + 1.0), 'UNION')
        pocket = layout.pad_outline(pad, layout.PAD_CLEAR)
        boolean(head, outline_prism('padpocket_' + pad.name, pocket, lp - 1.0, lp + layout.PAD_POCKET), 'DIFFERENCE')
    return check_pad_lands(head, pads)


def pocket_measure(bvh, pad):
    """a pad's pocket measured on a mesh (its BVH) by rays: its depth, up from 0.5 mm below the land plane at the pad's area centre,
    and its chords at mid-depth: an oval's length and width through its centre; the bean's length along the line through its end
    caps' centres, its width at each cap's centre and at its waist. Returns (depth, chords)"""
    lp = layout.land_plane('top')
    _, cx, cy = layout.outline_area_centre(layout.pad_outline(pad))
    h = bvh.ray_cast(Vector((cx, cy, lp - 0.5)), Vector((0.0, 0.0, 1.0)), 20.0)
    depth = None if h[0] is None else h[3] - 0.5
    ca, sa = round(cos(radians(pad.angle_deg)), 12), round(sin(radians(pad.angle_deg)), 12)   # cos(90) is 6e-17, not 0: BVHTree.ray_cast
    u, v = Vector((ca, sa, 0.0)), Vector((-sa, ca, 0.0))         # misses along a direction with a tiny negative part (first Task 6 build)
    zm = lp + layout.PAD_POCKET / 2

    def chord(c, d):
        hits = [bvh.ray_cast(c, s * d, 200.0) for s in (-1.0, 1.0)]
        return None if any(q[0] is None for q in hits) else round(hits[0][3] + hits[1][3], 3)
    if pad.kind == 'oval':
        c = Vector((pad.x, pad.y, zm))
        return depth, dict(length=chord(c, u), width=chord(c, v))
    r, e = layout.BEAN_W / 2, layout.BEAN_L / 2 - layout.BEAN_W / 2
    o = Vector((pad.x, pad.y, zm))
    return depth, dict(length=chord(o + v * r, u), end_left=chord(o - u * e + v * r, v), end_right=chord(o + u * e + v * r, v),
                       waist=chord(o + v * (layout.BEAN_WAIST / 2), v))


def check_pad_lands(head, pads):
    """raise if a land overhangs the floor (a ray up from 0.5 mm under the land plane, 0.3 mm outside its outline, meets no face
    FACE_GAP behind the MDF), if a pocket is not PAD_POCKET deep or its outline not the pad's plus PAD_CLEAR; then count vertices left
    inside the cut's tool outside the lands' footprints"""
    bvh = part_bvh(head)
    lp = layout.land_plane('top')
    out, e = [], 0.05
    for pad in pads:
        for q in layout.pad_outline(pad, layout.PAD_CLEAR + layout.LAND_MARGIN + 0.3)[::2]:
            h = bvh.ray_cast(Vector((q[0], q[1], lp - 0.5)), Vector((0.0, 0.0, 1.0)), 20.0)
            if h[0] is None or h[3] > layout.FACE_GAP + e:
                raise RuntimeError('pad %s: its land overhangs the floor at (%.1f, %.1f) (face %s mm behind the MDF)'
                                   % (pad.name, q[0], q[1], None if h[0] is None else round(h[3], 2)))
        depth, chords = pocket_measure(bvh, pad)
        if depth is None or abs(depth - layout.PAD_POCKET) > e:
            raise RuntimeError('pad %s: pocket %s mm deep, %.1f wanted' % (pad.name, depth, layout.PAD_POCKET))
        c2 = 2 * layout.PAD_CLEAR
        want = (dict(length=layout.PAD_L + c2, width=layout.PAD_W + c2) if pad.kind == 'oval' else
                dict(length=layout.BEAN_L + c2, end_left=layout.BEAN_W + c2, end_right=layout.BEAN_W + c2, waist=layout.BEAN_WAIST + c2))
        if any(chords[k] is None or abs(chords[k] - w) > 0.02 for k, w in want.items()):
            raise RuntimeError('pad %s: pocket %s, %s wanted' % (pad.name, chords, want))
        area, cx, cy = layout.outline_area_centre(layout.pad_outline(pad))
        land = layout.pad_outline(pad, layout.PAD_CLEAR + layout.LAND_MARGIN)
        out.append(dict(name=pad.name, kind=pad.kind, x=round(pad.x, 4), y=round(pad.y, 4), angle_deg=pad.angle_deg,
                        centre=[round(cx, 3), round(cy, 3), lp], area_mm2=round(area, 1), land_plane=lp,
                        pocket_depth_mm=round(depth, 3), pocket_mm=chords, land_on_face=True,
                        land_x_mm=[round(float(land[:, 0].min()), 2), round(float(land[:, 0].max()), 2)]))
    e2 = 0.01
    lands = [layout.pad_outline(pad, layout.PAD_CLEAR + layout.LAND_MARGIN + 0.1) for pad in pads]
    V = np.array([v.co[:] for v in head.data.vertices])
    sel = np.flatnonzero(in_cut_tool(V, e2))
    on = (V[sel, 2] >= lp - e2) & (V[sel, 2] <= lp + layout.LAND_PROUD + e2)
    in_land = np.zeros(len(sel), bool)
    for land in lands:
        in_land |= _inside_np(V[sel, :2], land)
    left = sel[~(on & in_land)]
    if len(left):
        raise RuntimeError('pads: %d head vertices inside the cut\'s tool outside the lands, e.g. %s' % (len(left), tuple(round(c, 2) for c in V[left[0]])))
    return out, len(left)


def surface_points(ob, step=0.5, keep=None):
    """points on every face of ob (or on the faces whose indices are in keep), about step apart"""
    me = ob.data; me.calc_loop_triangles()
    pts = []
    for t in me.loop_triangles:
        if keep is not None and t.polygon_index not in keep:
            continue
        a, b, c = (me.vertices[i].co for i in t.vertices)
        nb, nc = max(1, math.ceil((b - a).length / step)), max(1, math.ceil((c - a).length / step))
        for i in range(nb + 1):
            for j in range(nc + 1):
                if i / nb + j / nc <= 1.0 + 1e-9:
                    pts.append(a + (b - a) * (i / nb) + (c - a) * (j / nc))
    return pts


def feature_gaps(cutters):
    """least distance from every pad pocket (layout.PADS) to every cutter (the studs' holes, head revision Task 4); raise under 3 mm.
    Returns the least, and each (pad, cutter) pair's distance"""
    lp = layout.land_plane('top')
    others = [(c.name, part_bvh(c)) for c in cutters]
    worst, pairs = (99.0, None, None), {}
    for pad in layout.PADS:
        pp = outline_prism('gp_' + pad.name, layout.pad_outline(pad, layout.PAD_CLEAR), lp - 1.0, lp + layout.PAD_POCKET)
        pts = surface_points(pp)
        for (name, ob) in others:
            d = min(ob.find_nearest(q)[3] for q in pts)
            pairs[(pad.name, name)] = d
            if d < worst[0]:
                worst = (d, pad.name, name)
        me = pp.data; bpy.data.objects.remove(pp); bpy.data.meshes.remove(me)
    if worst[0] < 3.0:
        raise RuntimeError('pad %s: only %.2f mm to %s (3 wanted)' % (worst[1], worst[0], worst[2]))
    print('FEATURE GAPS', worst)
    return round(worst[0], 2), pairs


# ============================== the base plate, the feet and the scoops (head revision 2026-12-22, Task 4; design §2) ==============
# The head stands on an 8 mm base plate on the box top (layout.plate), bolted by four studs outside the bubble (layout.STUDS) through
# their holes (layout.STUD_HOLES: a round hole, a slot across, two slots along Y), each with a rubber washer, a steel washer and a nut
# (layout.NUT_STACK) turned with a 10 mm open-end spanner from the box's side (layout.SPANNER). The plate stops INSIDE_OUTER inside the bubble's outside, so the bubble's air stays air and its floor
# 6 mm; behind the floor's end, where the bubble's underside rises above the plate, the space between them is filled (FILL_X either
# side of the axis), and the seam face lies flat on the bed. At the front feet the bubble's flanks come within the spanner's reach:
# a scoop dents each (layout.scoop_face_x, SCOOP_HALF, scoop_top_z), with a wall WALL thick, square to each of its faces, behind it.
# Prior art checked: the build's own parts, reused - the prisms (sweep_mesh, box_mesh), revolve_mesh for the bubble's offsets,
# hull_object for the scoops' convex pieces, pad_lands and feature_gaps for the pads and the 3 mm rule, the BVH helpers (part_bvh,
# _faces_bvh, surface_points), FIT_PIECES for the cage, _inside_np's crossing count for the spanner's sections; the scoop's formula
# (now layout.scoop_x, which the audits share) and the spanner's swept region from analysis/revision_2026_12_22.py (scooped,
# spanner), the study that sized them.
FILL_X, FILL_Y0 = 60.0, 50.0     # the fill: X +-60 (ruling T4-q6), from Y 50 (the underside rises above the plate behind about 62 at x 60)
INSIDE_OUTER = 3.0               # the plate, its fill and the scoops' walls stop this far inside the bubble's outside
PLATE_FRONT_IN = 1.5             # the plate starts this far behind the cut's front plane: at the baffle face (ruling T4-q7)
PLATE_BELOW = 2.0                # the plate is made this far down into the block, which the cut then takes: the floor is one face
SCOOP_BOUND_OVER_BUBBLE = 2.0    # ruling T4-q4b: the scoops cut this far past the bubble's outside and no further, so the petals'
                                 # support cones stay whole (T4-q4); 2, not 1: clears the foot of their blend round, 6.23 mm from the spanner.
                                 # Since the Q head the cut also stops short of Q's nose (scoop_trim)
# the scoops stop short of Q's nose (ruling on the scoop clash, 2026-12-25, option B). Q's nose sits on the bubble where the scoops'
# 45-degree roofs run up it; cut 2 mm past the bubble there, the scoops took the first 2 mm of the nose (1.52 cm3 a side) and left the
# rest hanging over an air slot (14 of the audit's rays met a second layer of plastic). So each cut ends where, round the axis, Q's
# back comes near the bubble: everything ahead of Y(d) stays, d being the angle from the nearest petal tip (scoop_trim). That covers
# the nose's whole shadow towards the axis (no lip, no slot) and keeps SCOOP_Q_CLEAR from Q's back; the trim face is radial, so it
# never undercuts what stays. Printed nose up (-Y up) that face looks down: it must climb towards the tip by SCOOP_TRIM_SLOPE or more
# round the axis to stand 45 degrees or steeper. Grown by 2 mm alone, Q's solid would have left the dent running on under a 2 mm
# skin and the nose: the same second layer
SCOOP_Q_CLEAR = 2.2              # mm: Q_BACK_CLEAR (2.0) plus 0.2 for the facets of the cutter and the head
SCOOP_TRIM_SLOPE = 2.3           # mm a degree: 45 degrees in print out to r 131.8 (the scoops reach r 127.4, the belly plus the bound)
SCOOP_TRIM_R = [60.0, 75.0] + [90.0 + 2.0 * i for i in range(26)] + [160.0]    # the trim face's points along each radius: 2 mm apart
                                 # where the cut reaches (a facet's slope round the axis is measured at its outer radius)
SCOOP_TRIM = {}                  # scoop_trim()'s table, made once
SCOOP_X_OUT = 150.0              # the scoops' convex pieces reach this far out in X (the belly's outside is at 125.4)
SPANNER_GRID = 0.5               # the spanner's swept region is sampled on this grid
SPANNER_REAR_MESH_MIN = 20.0     # ruling D: the rear feet's room to the head's mesh alone, at least (the spec's 5 mm is with the cables)
SEAT_STEP = 0.25                 # the flat seat round each stud's hole is walked out in these steps


def bubble_offset(name, d):
    """the bubble's outside moved in by d (out for d < 0), revolved from its start to 1 mm behind the seam: a closed solid"""
    y0, y1 = bubble.Y_ANCHOR - 1.0, layout.Y_SEAM + 1.0
    ys = list(np.arange(y0, y1, 1.0)) + [y1]
    ob = revolve_mesh(name, [(y0, 0.0, 'ax')] + [(y, bubble.outer_r(y) - d, 'o') for y in ys] + [(y1, 0.0, 'ax')], Z4)
    drop_loose(ob)
    return ob


def plate_outline(y0):
    """the base plate's outline in the X-Y plane, counter-clockwise: square at the front (y0), its rear corners round (layout.plate)"""
    p, n = layout.plate(), 12
    x, y1, r = p['x'], p['y1'], p['r']
    arc = lambda cx, cy, a0: [(cx + r * cos(radians(a0 + 90.0 * i / n)), cy + r * sin(radians(a0 + 90.0 * i / n))) for i in range(n + 1)]
    return [(-x, y0), (x, y0)] + arc(x - r, y1 - r, 0.0) + arc(-x + r, y1 - r, 90.0)


def q_ahead(name, back_off=layout.PLATE_TRIM_IN):
    """the space in front of Q's front moved back_off into the nose (square to the front), as a closed solid: one outline a degree,
    from the axis out to r 300 and forward to Y -400; beyond the widest point it is bounded by the plane back_off behind it"""
    ths = [radians(k) for k in range(360)]
    cols = []
    for th in ths:
        f = qp.profile(th, 200, BACK_N)[0]                                # (r, y), the seam -> the widest point
        t = np.gradient(f, axis=0)
        t /= np.hypot(t[:, 0], t[:, 1])[:, None]
        g = f + back_off * np.c_[-t[:, 1], t[:, 0]]                       # into the nose: +Y on the flat, -r at the widest point
        yw, rw = float(f[-1, 1]), float(f[-1, 0])
        cols.append([(-400.0, 0.0, 'a'), (-400.0, 300.0, 'a'), (yw + back_off, 300.0, 'a'), (yw + back_off, rw - back_off, 'a')] +
                    [(float(y), float(r), 'a') for r, y in g[::-1]] + [(float(g[0, 1]), 0.0, 'a')])
    ob = column_mesh(name, cols, ths, Z4, -1.0)
    drop_loose(ob)
    return ob


def base_plate(head):
    """unite the base plate and the fill behind the floor's end with the round head, before the cut (both outside the bubble's air):
    the plate from PLATE_BELOW under the floor's plane, which the cut takes, to its top, trimmed to Q's front (layout.PLATE_TRIM_IN
    inside it) and to the corner cuts (spec §3 and §4; layout.PLATE_CORNER_IN). check_plate measures them after the cut"""
    p = layout.plate()
    z0, z1 = layout.FLOOR_Z, layout.FLOOR_Z + p['t']
    ring = plate_outline(p['y0'] + PLATE_FRONT_IN)
    plate = sweep_mesh('base_plate', [[(x, y, z) for (x, y) in ring] for z in (z0 - PLATE_BELOW, z1)])
    boolean(plate, box_mesh('plate_fill', (-FILL_X, FILL_Y0, z1 - 1.0), (FILL_X, layout.Y_SEAM, Z4)), 'UNION')
    boolean(plate, bubble_offset('plate_air', INSIDE_OUTER), 'DIFFERENCE')
    boolean(plate, q_ahead('plate_q_trim'), 'DIFFERENCE')
    for side in (-1, 1):
        n, d = layout.corner_cut(side, layout.BOX_W)
        planes = [(tuple(-float(c) for c in n), -(d + layout.FACE_GAP - layout.PLATE_CORNER_IN)), ((1.0, 0.0, 0.0), 300.0),
                  ((-1.0, 0.0, 0.0), 300.0), ((0.0, 1.0, 0.0), 300.0), ((0.0, -1.0, 0.0), 300.0), ((0.0, 0.0, 1.0), z1 + 5.0),
                  ((0.0, 0.0, -1.0), -(z0 - PLATE_BELOW - 5.0))]
        boolean(plate, halfspace_solid('plate_corner%d' % (side + 1), planes), 'DIFFERENCE')
    boolean(head, plate, 'UNION')


def check_plate(head):
    """the plate measured on the head: its thickness beside the feet, the floor under the bubble's air, and the largest vertical gap
    between the plate's top and the bubble's underside over X +-60 from Y 60 to the seam (0: the fill leaves none). Where a vertical
    line from the box top first leaves the plastic more than 4.5 mm inside the bubble's outside, it has reached the bubble's inside
    (its wall, its floor, the socket's bore or its lead-in) through plastic all the way: no gap there. Raises where a value is off"""
    bvh = part_bvh(head)
    up, down = Vector((0.0, 0.0, 1.0)), Vector((0.0, 0.0, -1.0))
    z0 = layout.FLOOR_Z
    t = []
    for x in (-110.0, 110.0):                     # beside the feet, clear of the holes, the pads and the scoops
        h1 = bvh.ray_cast(Vector((x, 30.0, z0 - 1.0)), up, 50.0)
        h2 = bvh.ray_cast(h1[0] + up * 1e-3, up, 50.0)
        t.append(h2[3] + 1e-3)
    h = bvh.ray_cast(Vector((0.0, 30.0, Z4 - 80.0)), down, 100.0)
    under = bvh.ray_cast(h[0] + down * 1e-3, down, 100.0)[3] + 1e-3
    gap, at = 0.0, None
    for x in np.linspace(-FILL_X + 0.5, FILL_X - 0.5, 49):
        for y in np.arange(60.0, layout.Y_SEAM - 0.4, 0.5):
            h1 = bvh.ray_cast(Vector((x, y, z0 - 0.5)), up, 5.0)
            h2 = bvh.ray_cast(h1[0] + up * 1e-3, up, 300.0) if h1[0] is not None else (None,) * 4
            if h2[0] is None:
                raise RuntimeError('plate: no plate under (%.1f, %.1f), or no way out of it' % (x, y))
            if hypot(h2[0].x, h2[0].z - Z4) < bubble.outer_r(y) - 4.5:
                continue
            h3 = bvh.ray_cast(h2[0] + up * 1e-3, up, 300.0)
            g = 999.0 if h3[0] is None else h3[3] + 1e-3
            if g > gap:
                gap, at = g, [round(x, 1), round(y, 1), round(h2[0].z - Z4, 2)]
    p = layout.plate()
    rep = dict(t_mm=round(min(t), 3), under_air_t_mm=round(under, 3), gap_to_bubble_mm=round(gap, 3), gap_at=at,
               x_mm=p['x'], y=[round(p['y0'] + PLATE_FRONT_IN, 3), p['y1']], corner_r_mm=p['r'],
               fill=dict(x_mm=FILL_X, from_y=FILL_Y0), inside_bubble_outer_mm=INSIDE_OUTER)
    if abs(min(t) - p['t']) > 0.05 or abs(max(t) - p['t']) > 0.05 or abs(under - (layout.FLOOR_IN_Z - layout.FLOOR_Z)) > 0.05 or gap > 0.0:
        raise RuntimeError('plate: %s' % rep)
    return rep


def halfspace_solid(name, planes):
    """the convex solid where n . p <= d for every (n, d) in planes, from its corners (where three planes meet inside all the
    others), with hull_object"""
    pts, m = {}, len(planes)
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                A = np.array([planes[q][0] for q in (i, j, k)], float)
                if abs(np.linalg.det(A)) < 1e-9:
                    continue
                q = np.linalg.solve(A, np.array([planes[q][1] for q in (i, j, k)], float))
                if all(np.dot(n, q) <= d + 1e-6 for n, d in planes):
                    pts[tuple(np.round(q, 6))] = tuple(q)
    return hull_object(name, list(pts.values()))


def scoop_piece(name, sx, xf, yf, off, z_lo):
    """the region beyond one scoop's face (off 0) or inner wall (off WALL), on the side sx (+1 or -1), from z_lo up to the axis and
    out to SCOOP_X_OUT, as a convex solid"""
    planes = [((-sx, ay, b), -c) for (ay, b, c) in layout.scoop_facets(xf, yf, off)]          # sx * x >= c + ay * y + b * z
    planes += [((sx, 0.0, 0.0), SCOOP_X_OUT), ((0.0, 1.0, 0.0), yf + 150.0), ((0.0, -1.0, 0.0), -(yf - 150.0)),
               ((0.0, 0.0, 1.0), Z4), ((0.0, 0.0, -1.0), -z_lo)]
    return halfspace_solid(name, planes)


def tip_angle(x, z):
    """degrees from the nearest petal tip (0 to 45) at the point (x, z) round the axis: Q repeats every 90 degrees, tips at 0"""
    a = math.degrees(math.atan2(x, -(z - Z4)))
    return abs((a + 45.0) % 90.0 - 45.0)


def scoop_reach_y(theta, xf, yf):
    """the forward-most Y a scoop's cut reaches at theta degrees from straight down on its side (its region beyond face, ends and
    roof, above the plate's top, out to SCOOP_BOUND_OVER_BUBBLE past the bubble's outside; along each radius the outermost point
    passes the planes first), or None"""
    th, top = radians(theta), layout.FLOOR_Z + layout.PLATE_T
    ys = np.arange(yf - 150.0, yf + 150.0, 0.05)
    ro = np.interp(ys, SCOOP_TRIM['ys'], SCOOP_TRIM['ro']) + SCOOP_BOUND_OVER_BUBBLE
    r = np.minimum(ro, (Z4 - top) / cos(th)) if cos(th) > 1e-9 else ro
    x, z = r * sin(th), Z4 - r * cos(th)
    ok = x >= np.max([c + ay * ys + b * z for (ay, b, c) in layout.scoop_facets(SCOOP_TRIM['xf'], yf, 0.0)], axis=0)
    return float(ys[ok].min()) if ok.any() else None


def scoop_trim(step=0.1):
    """Y(d), d the angle from the nearest tip (0 to 45 degrees, every step): the scoops' cuts keep behind it (made once, in SCOOP_TRIM).
    First, where Q's back last stands more than 0.05 mm off the bubble (as q_back_points counts it), y_sep(d); then the envelope of
    circles SCOOP_Q_CLEAR round those points, on the bubble's outside unrolled; then, from where a scoop first reaches ahead of
    that envelope (the anchor, half a degree before) towards the tip, raised to climb at least SCOOP_TRIM_SLOPE a degree"""
    if SCOOP_TRIM:
        return SCOOP_TRIM
    ys = np.arange(-130.0, layout.Y_SEAM + 2.0, 0.02)
    ro = np.array([head_outer_r(float(y)) for y in ys])
    d = np.arange(0.0, 45.0 + 1e-9, step)
    sep, rsep = [], []
    for a in d:
        back = qp.profile(radians(a), FRONT_N, 200)[1]               # n_back as q_back_points
        off = back[:, 0] - np.interp(back[:, 1], ys, ro)
        i = int(np.flatnonzero(off > 0.05).max())
        sep.append(float(back[i, 1])); rsep.append(float(back[i, 0]))
    sep, rsep = np.array(sep), np.array(rsep)
    dm = np.r_[-d[:0:-1], d, 90.0 - d[-2::-1]]                         # mirrored about the tip and the gap
    sm, rm = np.r_[sep[:0:-1], sep, sep[-2::-1]], np.r_[rsep[:0:-1], rsep, rsep[-2::-1]]
    env = np.empty_like(d)
    for i, a in enumerate(d):
        w = rm * np.radians(np.abs(dm - a))
        k = w < SCOOP_Q_CLEAR
        env[i] = np.max(sm[k] + np.sqrt(SCOOP_Q_CLEAR ** 2 - w[k] ** 2))
    SCOOP_TRIM.update(ys=ys, ro=ro, d=d, sep=sep, env=env, xf=layout.scoop_face_x())
    yf = min(y for _, y in layout.STUDS)
    reach = [(t, scoop_reach_y(t, SCOOP_TRIM['xf'], yf)) for t in np.arange(30.0, 90.0 + 1e-9, 0.25)]
    first = [t for t, y in reach if y is not None and y <= float(np.interp(tip_angle(sin(radians(t)), Z4 - cos(radians(t))), d, env))]
    if not first:
        raise RuntimeError('scoop trim: the scoops reach nowhere near Q\'s nose (expected them to, on Q)')
    d_a = min(45.0, 90.0 - min(first) + 0.5)                          # the anchor, as an angle from the tip
    g = np.where(d <= d_a, env + SCOOP_TRIM_SLOPE * d, -np.inf)
    run = np.maximum.accumulate(g[::-1])[::-1]                         # the largest of env(d') + slope d' over d <= d' <= d_a
    Y = np.where(d <= d_a, run - SCOOP_TRIM_SLOPE * d, env)
    Y = np.maximum.accumulate(Y[::-1])[::-1]                           # falling from the tip to the gap, raised where not (scoop_trim_x)
    SCOOP_TRIM.update(Y=Y, anchor_deg=round(90.0 - d_a, 2), raised_max_mm=round(float((Y - env).max()), 2))
    return SCOOP_TRIM


def scoop_trim_y(x, z):
    """Y(d) at the point (x, z) round the axis: ahead of it the scoops do not cut"""
    t = scoop_trim()
    return float(np.interp(tip_angle(x, z), t['d'], t['Y']))


def scoop_trim_x(y, z):
    """the |x| range (lo, hi) along the level line at (y, z) where a scoop may cut (behind Y(d)); empty when lo >= hi. Y falls from
    the tip to the gap, so the line is open between the angles d* and 90 - d* from straight down"""
    t = scoop_trim()
    if y <= t['Y'][-1]:
        return 0.0, 0.0
    ds = float(np.interp(y, t['Y'][::-1], t['d'][::-1]))
    return (Z4 - z) * tan(radians(ds)), ((Z4 - z) * tan(radians(90.0 - ds)) if ds > 1e-9 else float('inf'))


def scoop_trim_solid(name):
    """everything ahead of Y(d), from r 60 to 160, a quarter of a degree a column: subtracted from each scoop's cut"""
    t = scoop_trim()
    ths = [radians(0.25 * k) for k in range(1440)]
    cols = []
    for th in ths:
        yq = float(np.interp(tip_angle(sin(th), Z4 - cos(th)), t['d'], t['Y']))
        cols.append([(-300.0, SCOOP_TRIM_R[0], 'a')] + [(yq, r, 'a') for r in SCOOP_TRIM_R] + [(-300.0, SCOOP_TRIM_R[-1], 'a')])
    return column_mesh(name, cols, ths, Z4, -1.0)


def scoop_cut(name, sx, xf, yf):
    """one scoop's cut: the region beyond its face, ends and roof, above the plate's top, out to SCOOP_BOUND_OVER_BUBBLE past the
    bubble's outside, less what lies ahead of Y(d) (scoop_trim). Used by scoops() and by q_back_clearance()"""
    cut = scoop_piece(name, sx, xf, yf, 0.0, layout.FLOOR_Z + layout.PLATE_T)
    boolean(cut, bubble_offset(name + '_bound', -SCOOP_BOUND_OVER_BUBBLE), 'INTERSECT')
    boolean(cut, scoop_trim_solid(name + '_q'), 'DIFFERENCE')
    return cut


def scoops(head):
    """dent the bubble at each front foot (design §2): first unite, inside the bubble, the band WALL deep behind the scoop's faces
    (from just above the box top, and INSIDE_OUTER inside the bubble's outside), then cut the region beyond the faces away, above
    the plate's top and out to SCOOP_BOUND_OVER_BUBBLE past the bubble's outside, behind Q's nose (scoop_cut). Measured afterwards
    (check_scoops)"""
    xf = layout.scoop_face_x()
    y_front = min(y for _, y in layout.STUDS)
    fronts = [(x, y) for (x, y) in layout.STUDS if y == y_front]
    v0 = volume(head)
    for k, (x, y) in enumerate(fronts):
        band = scoop_piece('scoop_wall%d' % k, copysign(1.0, x), xf, y, WALL, layout.FLOOR_Z + 1.0)
        boolean(band, bubble_offset('scoop_wall_in%d' % k, INSIDE_OUTER), 'INTERSECT')
        boolean(head, band, 'UNION')
    air_l = (volume(head) - v0) / 1e6
    before, taken = part_bvh(head), []
    for k, (x, y) in enumerate(fronts):
        cut = scoop_cut('scoop%d' % k, copysign(1.0, x), xf, y)
        v1 = volume(head)
        boolean(head, cut, 'DIFFERENCE')
        taken.append((v1 - volume(head)) / 1000.0)
    return check_scoops(head, before, fronts, air_l, taken)


def solid_in_x(bvh, sx, y, z, a, b):
    """how much of the level line at (y, z), on the side sx, between |x| a and b (a < b) lies inside the closed mesh of bvh: walked in
    along X from |x| 200, outside the head, counting crossings"""
    o, d = Vector((sx * 200.0, y, z)), Vector((-sx, 0.0, 0.0))
    lo, hi = 200.0 - b, 200.0 - a
    s, inside, acc = 0.0, False, 0.0
    while s < hi:
        h = bvh.ray_cast(o + d * s, d, hi - s)
        nxt = hi if h[0] is None else s + h[3]
        if inside:
            acc += max(0.0, nxt - max(s, lo))
        if h[0] is None:
            break
        inside, s = not inside, nxt + 1e-4
    return acc


def check_scoops(head, before, fronts, air_l, taken):
    """the scoops measured on the head: their faces (the head's faces on the scoop's planes) and inner walls (on the planes WALL
    behind them); how deep the faces lie under the head's outside as it was before the cut, along X (deepest_mm), the air the walls
    take from the bubble, the wall between face and inner wall, the inner wall's steepest overhang in print (-Y up: an outward normal
    towards +Y faces the bed; Task 4, no more than 45 degrees inside the bubble), and the inner wall's least distance to the cage (its
    hub, ribs, bars, hoops, hooks and wool fins; Task 4 ruling 2: 3 mm); with the plastic each cut took (taken, cm3), and how much of
    it lay outside the bubble (T4-q4b): along level lines in X through the head before the cut, every 0.5 mm in Y and Z, from the
    bubble's outside out to the bound, within 60 mm of the stud along Y (further away the scoop's 45-degree ends lie beyond the
    bound), behind Q's nose (scoop_trim_x); and the trim face where each cut stops behind Q's nose: its faces (on Y(d)) and their
    steepest overhang in print. Raises where a limit is missed"""
    xf, top = layout.scoop_face_x(), layout.FLOOR_Z + layout.PLATE_T
    me = head.data
    vs = [v.co.copy() for v in me.vertices]
    face, wall, trim = set(), set(), set()
    face_k, wall_k, trim_k = [0] * len(fronts), [0] * len(fronts), [0] * len(fronts)    # the same, counted per front foot
    for p in me.polygons:
        cs = [vs[i] for i in p.vertices]
        for k, (x, y) in enumerate(fronts):
            sx = copysign(1.0, x)
            if not all(sx * c.x > 0.0 for c in cs):
                continue
            if all(c.z > top - 0.01 and abs(sx * c.x - layout.scoop_x(xf, y, c.y, c.z)) < 0.01 for c in cs):
                face.add(p.index); face_k[k] += 1
            elif all(c.z > layout.FLOOR_Z + 0.99 and abs(sx * c.x - layout.scoop_x(xf, y, c.y, c.z, WALL)) < 0.01 for c in cs):
                wall.add(p.index); wall_k[k] += 1
            elif all(c.z > top - 0.01 and abs(y - c.y) < 150.0 and sx * c.x >= layout.scoop_x(xf, y, c.y, c.z) - 0.01 and
                     abs(c.y - scoop_trim_y(c.x, c.z)) < 0.02 for c in cs):
                trim.add(p.index); trim_k[k] += 1
    trim_over = max((math.degrees(math.asin(max(0.0, min(1.0, me.polygons[i].normal.y)))) for i in trim), default=None)
    # each scoop is there as far as its cut reached (ruling T7-q2: the guard was 10 faces of each, a count tuned at box width 260 that
    # refused W 300's small scoop): a cut that took plastic left faces on its scoop's planes ...
    gone = ['foot (%g, %g): its cut took %.2f cm3 and left no face on its planes' % (f[0], f[1], t)
            for f, t, n in zip(fronts, taken, face_k) if t > 0.0 and n == 0]
    if gone:
        raise RuntimeError('scoops: ' + '; '.join(gone))
    # how deep: along X from each face point to the head's outside before the cut, no further than the cut's bound
    deep, deep_at, deep_k = 0.0, None, [0.0] * len(fronts)
    for q in surface_points(head, 0.5, face):
        sx = copysign(1.0, q.x)
        h = before.ray_cast(q + Vector((sx * 1e-3, 0.0, 0.0)), Vector((sx, 0.0, 0.0)), 100.0)
        rb = bubble.outer_r(q.y) + SCOOP_BOUND_OVER_BUBBLE
        bound = sqrt(max(0.0, rb * rb - (q.z - Z4) ** 2)) - abs(q.x)
        d = min(bound, 100.0 if h[0] is None else h[3] + 1e-3)
        k = next(i for i, f in enumerate(fronts) if f[0] * q.x > 0.0)
        deep_k[k] = max(deep_k[k], d)
        if d > deep:
            deep, deep_at = d, [round(q.x, 1), round(q.y, 1), round(q.z - Z4, 1)]
    # ... and one cut WALL deep or more (along X: at least as deep as square to the face) has its band's inner face in the bubble's air
    shut = ['foot (%g, %g): cut %.2f deep (WALL %.1f) with no inner wall' % (f[0], f[1], d, WALL)
            for f, d, n in zip(fronts, deep_k, wall_k) if d >= WALL and n == 0]
    if shut:
        raise RuntimeError('scoops: ' + '; '.join(shut))
    # the inner wall's limits below hold where it is in the air; a scoop cut too shallow to reach the air has none to measure (its
    # band, WALL thick behind the face, is all inside the bubble's own wall)
    wall_pts = surface_points(head, 0.5, wall)
    face_bvh, _ = _faces_bvh(head, lambda p, cs: p.index in face)
    t_min = min((face_bvh.find_nearest(q)[3] for q in wall_pts), default=None)
    over = max((math.degrees(math.asin(max(0.0, min(1.0, me.polygons[i].normal.y)))) for i in wall), default=None)
    # the cage: the pieces kept before they joined the head, and the ribs' plates (without their lightening holes: closer if anything)
    pieces = [(kind, name, BVHTree.FromBMesh(bm, epsilon=0.0)) for kind, name, bm in FIT_PIECES]
    for nm, poly, V, W, th, ym in RIB_PLATES:
        ob = plate_mesh(nm + '_scoopfit', poly, (0.0, 0.0, Z4), (0.0, 1.0, 0.0), V, W, RIB_T)
        bm = mesh_bm(ob); me_ = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me_)
        pieces.append(('rib', nm, BVHTree.FromBMesh(bm, epsilon=0.0))); bm.free()
    kinds = sorted({k for k, _, _ in pieces})
    if kinds != ['bar', 'fin', 'hook', 'hoop', 'hub', 'rib']:
        raise RuntimeError('scoops: the cage pieces to keep clear of are %s' % kinds)
    cage, cage_at = (99.0 if wall_pts else None), None
    for kind, name, tree in pieces:
        for q in wall_pts:
            d = tree.find_nearest(q)[3]
            if d < cage:
                cage, cage_at = d, dict(piece=name, at=[round(q.x, 1), round(q.y, 1), round(q.z - Z4, 1)])
    for _, _, bm in FIT_PIECES:
        bm.free()
    FIT_PIECES.clear()
    outside = []
    for (x, y) in fronts:
        sx, v = copysign(1.0, x), 0.0
        for yy in np.arange(y - 60.0 + 0.25, y + 60.0, 0.5):
            ro = bubble.outer_r(yy)
            for zz in np.arange(top + 0.25, Z4, 0.5):
                dz = zz - Z4
                if abs(dz) >= ro:
                    continue
                lo, hi = scoop_trim_x(yy, zz)
                x0 = max(sqrt(ro * ro - dz * dz), layout.scoop_x(xf, y, yy, zz), lo)
                x1 = min(sqrt((ro + SCOOP_BOUND_OVER_BUBBLE) ** 2 - dz * dz), hi)
                if x1 > x0:
                    v += solid_in_x(before, sx, yy, zz, x0, x1) * 0.25
        outside.append(v / 1000.0)
    rep = dict(face_x=xf, half_y_mm=layout.SCOOP_HALF, top_z=round(layout.scoop_top_z() - Z4, 3), roof_deg=45.0,
               feet=[list(f) for f in fronts], wall_mm=WALL, bound_mm=SCOOP_BOUND_OVER_BUBBLE, faces=len(face), wall_faces=len(wall),
               faces_each=face_k, wall_faces_each=wall_k, deepest_each_mm=[round(d, 2) for d in deep_k],
               deepest_mm=round(deep, 2), deepest_at=deep_at, air_l=round(air_l, 4),
               wall_min_mm=None if t_min is None else round(t_min, 3), inner_overhang_max_deg=None if over is None else round(over, 3),
               to_cage_mm=None if cage is None else round(cage, 2), to_cage_at=cage_at, cage_pieces=len(pieces),
               taken_cm3=[round(t, 2) for t in taken], outside_bubble_cm3=[round(v, 3) for v in outside],
               q_trim=dict(clear_mm=SCOOP_Q_CLEAR, slope_mm_per_deg=SCOOP_TRIM_SLOPE, anchor_deg=SCOOP_TRIM['anchor_deg'],
                           raised_max_mm=SCOOP_TRIM['raised_max_mm'], faces_each=trim_k,
                           overhang_max_deg=None if trim_over is None else round(trim_over, 3)))
    problems = []
    if cage is not None and cage < 3.0:
        problems.append('the inner wall comes %.2f mm from the cage (%s; 3 wanted)' % (cage, cage_at))
    if over is not None and over > 45.5:
        problems.append('the inner wall overhangs %.2f degrees in print (45 at most)' % over)
    if trim_over is not None and trim_over > 45.5:
        problems.append('the face behind Q\'s nose overhangs %.2f degrees in print (45 at most)' % trim_over)
    if t_min is not None and t_min < WALL - 0.25:
        problems.append('the wall behind the face is %.2f mm (%.2f wanted)' % (t_min, WALL - 0.25))
    if problems:
        raise RuntimeError('scoops: ' + '; '.join(problems) + ' | %s' % rep)
    return rep


def hole_mesh(name, sx, sy, z0, z1, n=16):
    """the hole of the stud at (sx, sy) (layout.STUD_HOLES), from z0 to z1: a round hole, or a slot (two half circles joined by straight
    sides, its long side along X or Y); a vertex at each end of both axes, where feet() measures it"""
    a, b = layout.hole_size(layout.stud_key(sx, sy))
    r, h = min(a, b) / 2, abs(a - b) / 2
    if not h:
        return cylinder(name, sx, sy, r, z0, z1, 2 * n)
    ux, uy = (1.0, 0.0) if a > b else (0.0, 1.0)
    ring = []
    for sg in (1.0, -1.0):                                                 # one half circle round each end, turning counter-clockwise
        t0 = atan2(sg * uy, sg * ux) - pi / 2
        ring += [(sx + sg * h * ux + r * cos(t0 + pi * i / n), sy + sg * h * uy + r * sin(t0 + pi * i / n)) for i in range(n + 1)]
    return sweep_mesh(name, [[(x, y, z) for (x, y) in ring] for z in (z0, z1)])


def feet(head):
    """cut each stud's hole (layout.STUD_HOLES: a round hole front left, a slot across front right, slots along Y at the rear) through
    the plate, and measure each foot on the head: the hole (its size along X and along Y), the flat seat round it (out to where a ray down from 0.5 mm above the plate's top no longer meets the plate's top at once,
    or the nut stack's height above it is not clear), whether a level ray from the nut's top outward, towards the box's side, meets no
    plastic (in_the_open, ruling T4-q1), and whether a ray straight up from it meets none (seen_from_above: the rear nuts). Returns
    the feet and the holes' cutters (for feature_gaps; the caller removes them). Raises where a foot misses a limit"""
    z0, z1 = layout.FLOOR_Z, layout.FLOOR_Z + layout.PLATE_T
    y_front = min(y for _, y in layout.STUDS)
    names = ['%s_%s' % ('front' if y == y_front else 'rear', 'left' if x < 0 else 'right') for (x, y) in layout.STUDS]
    cutters = []
    for (x, y), nm in zip(layout.STUDS, names):
        c = hole_mesh('hole_' + layout.stud_key(x, y), x, y, z0 - 1.0, z1 + 1.0)
        boolean(head, c, 'DIFFERENCE', keep_tool=True)
        cutters.append(c)
    bvh = part_bvh(head)
    up, down = Vector((0.0, 0.0, 1.0)), Vector((0.0, 0.0, -1.0))
    stack = sum(layout.NUT_STACK.values())
    nut_top = layout.nut_seat_z() + layout.NUT_STACK['nut']
    out, problems = [], []
    for (x, y), nm in zip(layout.STUDS, names):
        zm = Vector((x, y, z0 + layout.PLATE_T / 2))
        kind = layout.STUD_HOLES[layout.stud_key(x, y)][0]
        hole = dict(kind=kind, w=round(sum(bvh.ray_cast(zm, Vector((s, 0.0, 0.0)), 50.0)[3] for s in (-1.0, 1.0)), 2),
                    l=round(sum(bvh.ray_cast(zm, Vector((0.0, s, 0.0)), 50.0)[3] for s in (-1.0, 1.0)), 2))
        flat = 99.0
        for k in range(72):
            a = 2 * pi * k / 72
            rho = SEAT_STEP
            while rho < 40.0:
                q = Vector((x + rho * cos(a), y + rho * sin(a), z1 + 0.5))
                if not layout.in_stud_hole(q.x, q.y, x, y, 0.3):
                    h, hu = bvh.ray_cast(q, down, 1.0), bvh.ray_cast(q, up, stack)
                    if h[0] is None or abs(h[3] - 0.5) > 0.02 or h[1].z < 0.99 or hu[0] is not None:
                        break
                rho += SEAT_STEP
            flat = min(flat, rho - SEAT_STEP)
        top = Vector((x, y, nut_top))
        f = dict(name=nm, x=x, y=y, hole=hole, seat_flat_d_mm=round(2 * flat, 2), nut_top_z=round(nut_top - Z4, 3),
                 in_the_open=bvh.ray_cast(top, Vector((copysign(1.0, x), 0.0, 0.0)), 1000.0)[0] is None,
                 seen_from_above=bvh.ray_cast(top, up, 1000.0)[0] is None)
        out.append(f)
        hw, hl = layout.hole_size(layout.stud_key(x, y))
        if abs(hole['w'] - hw) > 0.02 or abs(hole['l'] - hl) > 0.02 or f['seat_flat_d_mm'] < 22.0 or not f['in_the_open']:
            problems.append(str(f))
    if problems:
        raise RuntimeError('feet: ' + '; '.join(problems))
    return out, cutters


def spanner_samples(xn, yn):
    """the spanner's swept region round a nut at (xn, yn), on a SPANNER_GRID grid: its head's disc, and its handle at every 2 degrees
    of its swing, pointing outward (to the box's side); analysis/revision_2026_12_22.py's spanner(), as points (n, 2)"""
    S, g = layout.SPANNER, SPANNER_GRID
    ny = math.ceil((S['length'] * sin(radians(S['swing_deg'])) + S['half_w'] + 1.0) / g)      # on the grid through the nut: its
    X, Y = np.meshgrid(np.arange(-math.ceil(S['head_r'] / g), math.ceil((S['length'] + S['half_w']) / g) + 1) * g,  # disc's edge is
                       np.arange(-ny, ny + 1) * g)                                                                   # sampled
    m = np.hypot(X, Y) <= S['head_r']
    for p in np.radians(np.arange(-S['swing_deg'], S['swing_deg'] + 0.1, 2.0)):
        t, n = X * cos(p) + Y * sin(p), -X * sin(p) + Y * cos(p)
        m |= (t >= 0.0) & (t <= S['length']) & (np.abs(n) <= S['half_w'])
    return np.c_[xn + copysign(1.0, xn) * X[m], yn + Y[m]]


def head_section(head, z):
    """the head's section at height z, as its edges' ends (A, B: (m, 2)), and a BVH of them stood up 1 mm either side of z (the
    distance from a point in the plane to it is the distance to the section)"""
    bm = bmesh.new(); bm.from_mesh(head.data)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0.0, 0.0, z), plane_no=(0.0, 0.0, 1.0))
    cut = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    A = np.array([(e.verts[0].co.x, e.verts[0].co.y) for e in cut]); B = np.array([(e.verts[1].co.x, e.verts[1].co.y) for e in cut])
    bm.free()
    verts, polys = [], []
    for a, b in zip(A, B):
        i = len(verts)
        verts += [(a[0], a[1], z - 1.0), (b[0], b[1], z - 1.0), (b[0], b[1], z + 1.0), (a[0], a[1], z + 1.0)]
        polys.append((i, i + 1, i + 2, i + 3))
    return A, B, BVHTree.FromPolygons(verts, polys, all_triangles=False)


def inside_section(P, A, B, side):
    """which points P (n, 2) lie inside a section with edges A-B: _inside_np's crossing count, along a level ray towards side
    (+1: +x), over the edges that ray can meet"""
    m = (np.maximum(A[:, 1], B[:, 1]) >= P[:, 1].min()) & (np.minimum(A[:, 1], B[:, 1]) <= P[:, 1].max())
    m &= (np.maximum(A[:, 0], B[:, 0]) >= P[:, 0].min()) if side > 0 else (np.minimum(A[:, 0], B[:, 0]) <= P[:, 0].max())
    a, b = A[m], B[m]
    x1, y1, x2, y2 = a[None, :, 0], a[None, :, 1], b[None, :, 0], b[None, :, 1]
    out = np.zeros(len(P), bool)
    for i in range(0, len(P), 500):
        x, y = P[i:i + 500, 0:1], P[i:i + 500, 1:2]
        with np.errstate(divide='ignore', invalid='ignore'):
            xi = (x2 - x1) * (y - y1) / (y2 - y1) + x1
        out[i:i + 500] = (((y1 > y) != (y2 > y)) & (side * (xi - x) > 0.0)).sum(1) % 2 == 1
    return out


def check_spanner(head, obstacles):
    """the spanner's room round each nut (review focus 4; ruling D, T4-q5), measured in each of the three band planes
    (layout.spanner_band) on the head's section there: the least distance from the spanner's swept region to the head's mesh (a
    sample inside the plastic counts 0) and to the obstacles ((a, b, r): segments with a radius, Task 5's cable routes), and how far
    the plate's top lies under the lowest plane, beside the hole. One entry per stud, in layout.STUDS order. Raises under the
    spanner's margin (spec §2: 5 mm), with the plate's top less than 2 mm under the band, or where a rear foot's room to the mesh
    alone is under SPANNER_REAR_MESH_MIN (ruling D)"""
    band = layout.spanner_band()
    secs = [(z,) + head_section(head, z) for z in band]
    bvh = part_bvh(head)
    S, out, problems = layout.SPANNER, [], []
    for (xn, yn) in layout.STUDS:
        P = spanner_samples(xn, yn)
        g_mesh, at = 99.0, None
        for z, A, B, tree in secs:
            inside = inside_section(P, A, B, copysign(1.0, xn))
            if inside.any():
                g, q = 0.0, P[int(np.argmax(inside))]
            else:
                ds = np.array([tree.find_nearest(Vector((p[0], p[1], z)))[3] for p in P])
                g, q = float(ds.min()), P[int(ds.argmin())]
            if g < g_mesh:
                g_mesh, at = g, [round(float(q[0]), 1), round(float(q[1]), 1), round(z - Z4, 1)]
        g_obs, at_obs = 99.0, None
        for (a, b, r) in obstacles:
            a, b = np.array(a, float), np.array(b, float)
            for z in band:
                Q = np.c_[P, np.full(len(P), z)]
                t = np.clip(((Q - a) @ (b - a)) / max(float((b - a) @ (b - a)), 1e-12), 0.0, 1.0)
                d = np.linalg.norm(Q - (a + t[:, None] * (b - a)), axis=1) - r
                i = int(d.argmin())
                if d[i] < g_obs:                  # and where: the spanner's point nearest the obstacle (final review 2026-12-22, M3)
                    g_obs, at_obs = float(d[i]), [round(float(Q[i, 0]), 1), round(float(Q[i, 1]), 1), round(z - Z4, 1)]
        below = min(bvh.ray_cast(Vector((p[0], p[1], band[0])), Vector((0.0, 0.0, -1.0)), 50.0)[3]
                    for p in P[np.hypot(P[:, 0] - xn, P[:, 1] - yn) <= S['head_r']][::7] if not layout.in_stud_hole(p[0], p[1], xn, yn, 0.5))
        gap, rear = min(g_mesh, g_obs), yn > min(y for _, y in layout.STUDS)
        e = dict(spanner_gap_mesh_mm=round(g_mesh, 2), spanner_gap_mm=round(gap, 2), spanner_gap_at=at,
                 spanner_gap_cable_mm=round(g_obs, 2), spanner_gap_cable_at=at_obs,
                 plate_below_band_mm=round(below, 3), band_z=[round(z - Z4, 2) for z in band], samples=len(P), obstacles=len(obstacles))
        out.append(e)
        # the limits on the values as measured, not as rounded for the report (Task 4 review, M3)
        if gap < S['margin'] or below < 2.0 or (rear and g_mesh < SPANNER_REAR_MESH_MIN):
            problems.append('stud (%.0f, %.0f): %s' % (xn, yn, e))
    if problems:
        raise RuntimeError('spanner: ' + '; '.join(problems))
    return out


# ============================== the cable pipes (head revision 2026-12-22, Task 5; design §5) ==============================
# TL v2's oval cable pipes (its cable_pipe, oval, cable_boss, cable_bores and check_cable, 7afe734), one on each of the bubble's lower
# rear flanks, layout.CABLE_AZ either side of straight down, ahead of the seam (owner's sketch, 2026-12-22). Each axis leans
# layout.CABLE_TILT_DEG in the plane through the bubble's axis, pointing out and back, so the bore and the boss's sides lean 45 degrees
# to the print direction (the head prints nose up, -Y up) and need no support; the bore's long side lies in that plane. The boss is
# TL v2's bar with its corners rounded on the wall (all four here: it stands on no flange), CABLE_PIPE_WALL round the bore. It runs
# from CABLE_BOSS_IN inside the outer surface to layout.CABLE_BOSS_OUT outside it, and the bubble's air trims it to the wall, as TL
# v2's air cut trimmed its boss. The bore runs from the mouth to CABLE_BORE_PAST past the inner wall. Each foot starts at
# layout.CABLE_BOSS_Y_START and steps forward until the bore's checks hold (cable_try); the cage and the seam screws must then lie
# CABLE_FEATURE_GAP clear, or the build stops (Task 5 ruling 2). Each cable runs in the open from its pipe's mouth to its own
# channel in the guide over the box top's one cable hole (layout.CABLE_HOLE, since 2026-12-23; until then a sealed hole per cable):
# cable_routes, which the feet's spanner keeps clear of (check_spanner).
# Prior art checked: TL v2 build_tl_v2.py cable_pipe/cable_boss/check_cable (7afe734), copied and adapted; cable glands rejected (TL v2).
CABLE_BOSS_IN = 8.0              # the boss starts this far inside the outer surface, along the axis (the wall is 4.4 to 8 deep there)
CABLE_BORE_PAST = 2.0            # the bore runs on this far past the inner wall, on its deepest line, into the bubble's air
CABLE_STEP = 0.5                 # the foot steps forward this far at a time
CABLE_TRIM = 0.5                 # the air that trims the bosses reaches this far into the wall (no surface shared with the head's)
CABLE_SOCKET_GAP = 2.5           # the bore's least distance to the socket's bore (the O-ring seals there) and to its front face
CABLE_FEATURE_GAP = 3.0          # the boss's and the bore's least distance to the seam screws and to every piece of the cage
CABLE_END_Y = SOCKET_Y0 - 0.5    # the bore's inner end lies wholly ahead of this (the brief's 87.5: 0.5 ahead of the face, then at 88)
CABLE_BOSS_Y_MAX = 109.0         # the boss ends here or earlier (the seam face is at layout.Y_SEAM)
# each cable's route: a segment of radius CABLE_ROUTE_R, at least CABLE_ROUTE_CLEAR from the parts. The radius is the flat cord's
# half-width, (CABLE_PITCH + CABLE_LOBE_D) / 2 (4.0 for the 8 x 4 cord), its widest way round, so CH_CABLE_LOBE_D moves the bore and
# the route together (final review 2026-12-22, I3; until then 2.5, a 5 mm round cable)
CABLE_ROUTE_R, CABLE_ROUTE_CLEAR = (CABLE_PITCH + CABLE_LOBE_D) / 2, 1.0
CABLE_PIPES = []                 # each pipe's frame and sizes, from cable_bosses, for check_cable and cable_routes


def oval(length, width, n=16):
    """outline (u across, v along) of an oval: two half-rounds joined by flats"""
    r, a = width / 2, (length - width) / 2
    half = [(r * cos(pi * i / n), a + r * sin(pi * i / n)) for i in range(n + 1)]
    return half + [(-u, -v) for (u, v) in half]


def cable_boss_outline(n=8):
    """the boss's outline round the bore (u across, v along): TL v2's bar, CABLE_PIPE_WALL round the bore, its corners rounded on
    CABLE_PIPE_WALL; all four here (TL v2 rounded its rear two: its front stood on the flange)"""
    hw, hl, r = CABLE_BORE_W / 2 + layout.CABLE_PIPE_WALL, CABLE_BORE_L / 2 + layout.CABLE_PIPE_WALL, layout.CABLE_PIPE_WALL
    out = []
    for cu, cv, a0 in ((hw - r, hl - r, 0.0), (r - hw, hl - r, 0.5 * pi), (r - hw, r - hl, pi), (hw - r, r - hl, 1.5 * pi)):
        out += [(cu + r * cos(a0 + 0.5 * pi * i / n), cv + r * sin(a0 + 0.5 * pi * i / n)) for i in range(n + 1)]
    return out


def cable_frame(az, y_foot):
    """the pipe at azimuth az (degrees from straight down, positive towards +x, as layout.CABLE_AZ) with its foot at y_foot on the
    bubble's outside: the plane's radial unit V and its normal W (as seam_frame), the foot P, the axis d (out and back,
    layout.CABLE_TILT_DEG off the radial line) and e, square to it in the plane (the bore's long side), and pt(t, u, v): t along d
    from P, u along W, v along e"""
    th, tl = radians(az), radians(layout.CABLE_TILT_DEG)
    V, W, Y = Vector((sin(th), 0.0, -cos(th))), Vector((cos(th), 0.0, sin(th))), Vector((0.0, 1.0, 0.0))
    d, e = V * cos(tl) + Y * sin(tl), V * sin(tl) - Y * cos(tl)
    P = Vector((0.0, y_foot, Z4)) + V * bubble.outer_r(y_foot)
    return dict(az=az, y=y_foot, V=V, W=W, d=d, e=e, P=P, pt=lambda t, u, v: P + d * t + W * u + e * v)


def cable_prism(name, f, poly, t0, t1):
    """the prism of outline poly (u, v) in pipe f's frame, from t0 to t1 along its axis"""
    return plate_mesh(name, poly, tuple(f['pt']((t0 + t1) / 2, 0.0, 0.0)), f['W'], f['e'], f['d'], t1 - t0)


def cable_local(f, X):
    """points X (n, 3) in pipe f's frame: t along its axis from the foot, u across, v along the bore's long side"""
    Q = X - np.array(f['P'][:])
    return Q @ np.array(f['d'][:]), Q @ np.array(f['W'][:]), Q @ np.array(f['e'][:])


def in_cable_boss(f, X, grow):
    """which points X (n, 3) lie in pipe f's boss: inside its outline grown by grow, from CABLE_BOSS_IN + grow inside the surface
    to grow past the mouth"""
    t, u, v = cable_local(f, X)
    bo = np.array(cable_boss_outline())
    hw, hl = bo[:, 0].max() + grow, bo[:, 1].max() + grow
    idx = np.nonzero((t >= -CABLE_BOSS_IN - grow) & (t <= f['t_out'] + grow) & (np.abs(u) <= hw) & (np.abs(v) <= hl))[0]
    P = np.c_[u[idx], v[idx]]
    out = np.zeros(len(X), bool)
    if len(idx):
        out[idx] = _inside_np(P, bo) | (_pt_seg_d(P, bo, np.roll(bo, -1, 0)).min(1) <= grow)
    return out


def mesh_arrays(ob):
    """the object's vertices (n, 3), and its faces' centres and normals (m, 3), as arrays"""
    me = ob.data
    vs, cs, ns = np.empty(3 * len(me.vertices)), np.empty(3 * len(me.polygons)), np.empty(3 * len(me.polygons))
    me.vertices.foreach_get('co', vs); me.polygons.foreach_get('center', cs); me.polygons.foreach_get('normal', ns)
    return vs.reshape(-1, 3), cs.reshape(-1, 3), ns.reshape(-1, 3)


def cable_air():
    """the bubble's air round the pipes' inner ends, CABLE_TRIM into the wall: inside bubble.inner_r ahead of the socket's front face,
    inside SOCKET_R behind it"""
    ys = [float(y) for y in np.arange(20.0, SOCKET_Y0, 0.5)] + [SOCKET_Y0]
    prof = ([(ys[0], 0.0, 'ax')] + [(y, bubble.inner_r(y) + CABLE_TRIM, 'i') for y in ys] +
            [(SOCKET_Y0 + CABLE_TRIM, bubble.inner_r(SOCKET_Y0) + CABLE_TRIM, 'i'), (SOCKET_Y0 + CABLE_TRIM, SOCKET_R + CABLE_TRIM, 'i'),
             (layout.Y_SEAM, SOCKET_R + CABLE_TRIM, 'i'), (layout.Y_SEAM, 0.0, 'ax')])
    ob = revolve_mesh('cable_air', prof, Z4)
    drop_loose(ob)
    return ob


def _outline_samples(poly, step=0.5):
    """points along a closed outline (u, v), about step apart, with the outline's outward normal at each: in the middle of each
    piece of each side, never on a corner (along a corner's line the booleans leave slivers 1e-4 mm out of true, and a ray cast
    exactly along it reads them: 0.01 mm of plastic round a 4.4 mm cord's bore, 2026-12-22)"""
    out = []
    for i in range(len(poly)):
        (u0, v0), (u1, v1) = poly[i], poly[(i + 1) % len(poly)]
        L = hypot(u1 - u0, v1 - v0)
        if L < 1e-9:
            continue
        nu, nv = (v1 - v0) / L, -(u1 - u0) / L                      # oval() runs counter-clockwise: (dv, -du) points out
        k = max(1, math.ceil(L / step))
        out += [(u0 + (u1 - u0) * (j + 0.5) / k, v0 + (v1 - v0) * (j + 0.5) / k, nu, nv) for j in range(k)]
    return out


def socket_faces(head):
    """a BVH of the socket's faces on the head: its front face and its bore, with the lead-in chamfer (every face behind the front
    face, inside the bubble's inner radius there, but not the seam face)"""
    r_in = bubble.inner_r(SOCKET_Y0) + 0.01
    return _faces_bvh(head, lambda p, cs: all(c.y > SOCKET_Y0 - 0.01 and hypot(c.x, c.z - Z4) < r_in for c in cs)
                      and not all(c.y > layout.Y_SEAM - 0.01 for c in cs))


def seam_screw_segments():
    """each seam screw as a segment and a radius: from 3 mm outside the surface to its insert hole's end, as thick as its boss"""
    rb = INSERT_OD / 2 + SEAM_WALL
    return [('seam_screw_%g' % az, f['P'] - f['a'] * 3.0, f['P'] + f['a'] * f['t_end'], rb)
            for az, f in ((az, seam_screw(az)) for az in layout.SEAM_SCREW_AZ)]


def _seg_gap(pts, a, b, r):
    """least distance from points to the segment a-b, less r"""
    ab = b - a
    best = 99.0
    for p in pts:
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.dot(ab)))
        best = min(best, (p - (a + ab * t)).length - r)
    return best


def cable_try(az, y_foot, bvh, sock):
    """one place for the pipe: its frame, the bore's inner end, and the checks that need no boss (TL v2's check_cable runs clear):
    where each line of the bore's outline leaves the plastic, from outside the mouth; the inner end CABLE_BORE_PAST past the deepest
    of them, wholly in the air ahead of CABLE_END_Y; the boss's rearmost point; the bore's least distance to the socket.
    Returns (frame, problem or None)"""
    f = cable_frame(az, y_foot)
    ov, pt, d = oval(CABLE_BORE_L, CABLE_BORE_W), f['pt'], f['d']
    tof = lambda p: (p - f['P']).dot(d)
    exits = []
    for (u, v) in ov + [(0.0, 0.0)]:
        h1 = bvh.ray_cast(pt(layout.CABLE_BOSS_OUT + 10.0, u, v), -d, 100.0)              # in through the outer surface
        h2 = bvh.ray_cast(h1[0] - d * 1e-3, -d, 100.0) if h1[0] is not None else (None,)   # out into the air
        if h2[0] is None:
            return f, 'a bore line meets no wall at (%.2f, %.2f)' % (u, v)
        exits.append((tof(h2[0]), h2[0]))
    f['t_in'] = min(t for t, _ in exits) - CABLE_BORE_PAST
    f['t_out'] = layout.CABLE_BOSS_OUT
    for t, q in exits:                                              # nothing more on the way to the inner end
        h3 = bvh.ray_cast(q - d * 1e-3, -d, 100.0)
        if h3[0] is not None and tof(h3[0]) > f['t_in'] - 0.5:
            return f, 'plastic again %.2f along the axis, past the wall' % tof(h3[0])
    end = [pt(f['t_in'], u, v) for (u, v) in ov] + [pt(f['t_in'], 0.0, 0.0)]
    f['inner_end_y_max'] = max(p.y for p in end)
    f['inner_end_in_air'] = not any(is_inside(bvh, p) for p in end)
    if not f['inner_end_in_air'] or f['inner_end_y_max'] > CABLE_END_Y:
        return f, 'the inner end is not wholly in the air ahead of Y %.1f (y up to %.2f)' % (CABLE_END_Y, f['inner_end_y_max'])
    f['boss_y_max'] = max(pt(t, u, v).y for t in (-CABLE_BOSS_IN, f['t_out']) for (u, v) in cable_boss_outline())
    if f['boss_y_max'] > CABLE_BOSS_Y_MAX:
        return f, 'the boss reaches Y %.2f' % f['boss_y_max']
    ring = _outline_samples(ov)
    f['to_socket'] = min(sock.find_nearest(pt(t, u, v))[3] for t in np.arange(f['t_in'], f['t_out'] + 0.25, 0.5) for (u, v, _, _) in ring)
    if f['to_socket'] < CABLE_SOCKET_GAP:
        return f, 'the bore comes %.2f from the socket' % f['to_socket']
    return f, None


def cable_bosses(head):
    """add the two pipes to the head (TL v2's cable_boss and cable_bores, tilted; see above) and measure them (check_cable). Each
    foot steps forward from layout.CABLE_BOSS_Y_START by CABLE_STEP until cable_try's checks hold (raises if none does before Y 40);
    then the boss, trimmed, and the bore must keep CABLE_FEATURE_GAP from the seam screws and from every piece of the cage
    (FIT_PIECES and the ribs' plates), or it raises"""
    bvh = part_bvh(head)
    sock, n_sock = socket_faces(head)
    if n_sock < 100:
        raise RuntimeError('cable pipes: %d faces on the socket' % n_sock)
    pieces = [(name, bm) for _, name, bm in FIT_PIECES]
    for nm, poly, V, W, th, ym in RIB_PLATES:
        ob = plate_mesh(nm + '_cablefit', poly, (0.0, 0.0, Z4), (0.0, 1.0, 0.0), V, W, RIB_T)
        pieces.append((nm, mesh_bm(ob))); me_ = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me_)
    kinds = sorted({k for k, _, _ in FIT_PIECES} | {'rib'})
    if kinds != ['bar', 'fin', 'hook', 'hoop', 'hub', 'rib'] or len(pieces) != 34:
        raise RuntimeError('cable pipes: the cage pieces to keep clear of are %s (%d)' % (kinds, len(pieces)))
    screws = seam_screw_segments()
    air = cable_air()
    tried, made = [], []
    for k, az in enumerate((-layout.CABLE_AZ, layout.CABLE_AZ)):
        y = layout.CABLE_BOSS_Y_START
        while True:
            if y < 40.0:
                raise RuntimeError('cable pipe at %g: no place from Y %g forward: %s' % (az, layout.CABLE_BOSS_Y_START, tried[-3:]))
            f, why = cable_try(az, y, bvh, sock)
            if why is None:
                break
            tried.append((az, y, why))
            y -= CABLE_STEP
        f['not_further_back'] = next(([t[1], t[2]] for t in reversed(tried) if t[0] == az), None)   # the last step's reason
        boss = cable_prism('cable_boss%d' % k, f, cable_boss_outline(), -CABLE_BOSS_IN, f['t_out'])
        boolean(boss, air, 'DIFFERENCE', keep_tool=True)
        bore = cable_prism('cable_bore%d' % k, f, oval(CABLE_BORE_L, CABLE_BORE_W), f['t_in'], f['t_out'] + 1.0)
        # the cage and the seam screws, from the boss as trimmed and the bore as cut. Not a reason to step on, and nothing moves for
        # it: a wool fin, a rib or a seam screw closer than CABLE_FEATURE_GAP stops the build below (moving one is the owner's call,
        # Task 5 ruling 2)
        bms = (mesh_bm(boss), mesh_bm(bore))
        gaps = [(min(mesh_gap(m, bm) for m in bms), name) for name, bm in pieces]
        pts = [p for m in bms for p in _edge_samples(m)]
        gaps += [(_seg_gap(pts, a, b, r), name) for name, a, b, r in screws]
        f['feature_gap'], f['nearest_feature'] = min(gaps)
        for m in bms:
            m.free()
        if f['feature_gap'] < CABLE_FEATURE_GAP:
            raise RuntimeError('cable pipe at %g (foot Y %g): %.2f mm from %s (%g wanted)'
                               % (az, y, f['feature_gap'], f['nearest_feature'], CABLE_FEATURE_GAP))
        made.append((boss, bore))
        CABLE_PIPES.append(f)
    for _, bm in pieces[len(FIT_PIECES):]:
        bm.free()
    me_ = air.data; bpy.data.objects.remove(air); bpy.data.meshes.remove(me_)
    for boss, _ in made:                                             # both placed on the head as it was; now add them
        boolean(head, boss, 'UNION')
    for _, bore in made:
        boolean(head, bore, 'DIFFERENCE')
    return check_cable(head)


def check_cable(head):
    """each pipe measured on the head (TL v2's check_cable, tilted): it runs clear from outside its mouth to past its inner end (its
    middle and four lines 0.6 inside its edge); plastic all round it over its whole length, 1.2 and CABLE_PIPE_WALL - 0.4 outside the
    bore's outline (TL v2's walk), and the least plastic round it, square to the bore from its faces, from its mouth to 0.8 mm (along
    the axis) short of where the inner wall opens it; its length at 1.2 outside the outline (TL v2's lengths); its lean from the mouth
    face; the bore's faces' least distance to the socket's faces; its inner end in the air ahead of CABLE_END_Y; the boss's rearmost
    point; the steepest overhang (print: -Y up) of the head's faces in the boss. Raises where a limit is missed"""
    bvh = part_bvh(head)
    sock, _ = socket_faces(head)
    me = head.data
    X, C, N = mesh_arrays(head)
    r, a, wall = CABLE_BORE_W / 2, (CABLE_BORE_L - CABLE_BORE_W) / 2, layout.CABLE_PIPE_WALL
    ov = oval(CABLE_BORE_L, CABLE_BORE_W)
    out, problems = [], []
    for f in CABLE_PIPES:
        pt, d, t_in, t_out = f['pt'], f['d'], f['t_in'], f['t_out']
        tof = lambda p: (p - f['P']).dot(d)
        # runs clear (TL v2: its middle and 0.6 inside the edge both ways)
        free = 999.0
        for (u, v) in ((0.0, 0.0), (r - 0.6, 0.0), (0.6 - r, 0.0), (0.0, a + r - 0.6), (0.0, 0.6 - a - r)):
            h = bvh.ray_cast(pt(t_out + 10.0, u, v), -d, 500.0)
            if h[0] is not None:
                if tof(h[0]) > t_in:
                    problems.append('pipe %g: blocked %.1f along its axis (u %.1f v %.1f)' % (f['az'], tof(h[0]), u, v))
                free = min(free, t_in - tof(h[0]))
        # TL v2's walk: plastic at 1.2 and wall - 0.4 outside the outline, from 1 mm inside the mouth to 0.8 short of the inner wall
        lengths = []
        def top(u, v):                                              # where the line (u, v) meets the inner wall, from the air
            h = bvh.ray_cast(pt(t_in - 1.0, u, v), d, 50.0)
            if h[0] is None:
                raise RuntimeError('cable pipe %g: no inner wall on the line (%.2f, %.2f)' % (f['az'], u, v))
            return tof(h[0])
        for off in (1.2, wall - 0.4):
            for q in np.linspace(0.0, 2 * pi, 16, endpoint=False):
                u = (r + off) * cos(q)
                v = (a if sin(q) > 1e-9 else -a if sin(q) < -1e-9 else 0.0) + (r + off) * sin(q)
                t_top = top(u, v)
                for t in np.arange(t_top + 0.8, t_out - 1.0 + 1e-9, 1.0):
                    if not is_inside(bvh, pt(t, u, v)):
                        problems.append('pipe %g: no plastic %.1f outside the bore at t %.1f (u %.1f v %.1f)' % (f['az'], off, t, u, v))
                        break
                if off == 1.2:
                    h = bvh.ray_cast(pt(t_out + 10.0, u, v), -d, 50.0)                          # the mouth's face, from outside
                    lengths.append(tof(h[0]) - t_top)
        # the least plastic round the bore, square to it, from each point of its outline outwards
        thin, thin_at = 99.0, None
        for (u, v, nu, nv) in _outline_samples(ov, 1.0):
            t_top = max(top(u + nu * s, v + nv * s) for s in (0.3, 1.2, wall))
            for t in np.arange(t_top + 0.8, t_out - 0.25 + 1e-9, 0.5):
                n = f['W'] * nu + f['e'] * nv
                h = bvh.ray_cast(pt(t, u, v) + n * 0.01, n, 30.0)
                g = 30.0 if h[0] is None else h[3] + 0.01
                if g < thin:
                    thin, thin_at = g, [round(t, 2), round(u, 2), round(v, 2)]
        # the faces in the boss (its outline grown 0.5): among them the bore's (every corner on its outline, between its ends) and
        # the mouth's (every corner on its plane); the boss's rearmost point from the vertices inside its outline
        tv, uv, vv = cable_local(f, X)
        on_bore = (tv >= t_in - 0.01) & (tv <= t_out + 0.01) & (np.abs(np.hypot(uv, np.maximum(np.abs(vv) - a, 0.0)) - r) < 0.02)
        at_mouth = np.abs(tv - t_out) < 0.01
        region = np.nonzero(in_cable_boss(f, C, 0.5))[0]
        bore_faces = {int(i) for i in region if all(on_bore[j] for j in me.polygons[i].vertices)}
        mouth = [me.polygons[int(i)] for i in region if all(at_mouth[j] for j in me.polygons[i].vertices)]
        if len(bore_faces) < 30:
            problems.append('pipe %g: %d faces on the bore' % (f['az'], len(bore_faces)))
        to_sock = min(sock.find_nearest(q)[3] for q in surface_points(head, 0.5, bore_faces))
        boss_y = float(X[in_cable_boss(f, X, 0.02), 1].max())
        ny = N[region, 1]
        over = float(np.degrees(np.arcsin(np.clip(ny[ny > 0.0], 0.0, 1.0))).max()) if (ny > 0.0).any() else 0.0
        nrm = sum((p.normal * p.area for p in mouth), Vector()).normalized() if mouth else Vector()
        tilt = math.degrees(math.atan2(nrm.dot(Vector((0.0, 1.0, 0.0))), nrm.dot(f['V'])))
        end = [pt(t_in, u, v) for (u, v) in ov] + [pt(t_in, 0.0, 0.0)]
        in_air = not any(is_inside(bvh, p) for p in end)
        e = dict(az_deg=f['az'], foot_y=f['y'], foot_xyz=[round(c, 3) for c in f['P']], axis=[round(c, 6) for c in d],
                 long_side=[round(c, 6) for c in f['e']], across=[round(c, 6) for c in f['W']], bore_t=[round(t_in, 3), round(t_out, 3)],
                 bore_l_mm=round(CABLE_BORE_L, 3), bore_w_mm=round(CABLE_BORE_W, 3),
                 mouth_xyz=[round(c, 2) for c in pt(t_out, 0.0, 0.0)], inner_end_xyz=[round(c, 2) for c in pt(t_in, 0.0, 0.0)],
                 tilt_deg=round(tilt, 3), mouth_faces=len(mouth), pipe_len_mm=round(min(lengths), 2), pipe_len_max_mm=round(max(lengths), 2),
                 plastic_round_min_mm=round(thin, 3), plastic_round_at_tuv=thin_at, to_socket_mm=round(to_sock, 3),
                 feature_gap_mm=round(f['feature_gap'], 2), nearest_feature=f['nearest_feature'], inner_end_in_air=in_air,
                 inner_end_y_max=round(f['inner_end_y_max'], 3), boss_y_max=round(boss_y, 3), overhang_max_deg=round(over, 3),
                 free_past_inner_end_mm=round(free, 1), bore_faces=len(bore_faces), not_further_back=f['not_further_back'])
        out.append(e)
        if abs(tilt - layout.CABLE_TILT_DEG) > 0.5 or not mouth:
            problems.append('pipe %g: leans %.2f degrees (%d mouth faces)' % (f['az'], tilt, len(mouth)))
        if min(lengths) < 18.0:
            problems.append('pipe %g: %.1f mm long' % (f['az'], min(lengths)))
        if thin < wall - 0.05:
            problems.append('pipe %g: %.2f mm of plastic round the bore at %s' % (f['az'], thin, thin_at))
        if to_sock < CABLE_SOCKET_GAP:
            problems.append('pipe %g: %.2f mm from the socket' % (f['az'], to_sock))
        if f['feature_gap'] < CABLE_FEATURE_GAP:
            problems.append('pipe %g: %.2f mm from %s' % (f['az'], f['feature_gap'], f['nearest_feature']))
        if not in_air or f['inner_end_y_max'] > CABLE_END_Y:
            problems.append('pipe %g: inner end in the air %s, up to Y %.2f' % (f['az'], in_air, f['inner_end_y_max']))
        if boss_y > CABLE_BOSS_Y_MAX:
            problems.append('pipe %g: the boss reaches Y %.2f' % (f['az'], boss_y))
        if over > 45.5:
            problems.append('pipe %g: overhangs %.2f degrees in print' % (f['az'], over))
    if problems:
        raise RuntimeError('cable pipes: ' + '; '.join(problems))
    worst = lambda k, fn: fn(e[k] for e in out)
    near = min(out, key=lambda e: e['feature_gap_mm'])
    return dict(pipes=len(out), az_deg=[e['az_deg'] for e in out], part=head.name,
                tilt_deg=max(out, key=lambda e: abs(e['tilt_deg'] - layout.CABLE_TILT_DEG))['tilt_deg'],
                foot_y=[e['foot_y'] for e in out], pipe_len_mm=worst('pipe_len_mm', min),
                plastic_round_min_mm=worst('plastic_round_min_mm', min), to_socket_mm=worst('to_socket_mm', min),
                feature_gap_mm=near['feature_gap_mm'], nearest_feature=near['nearest_feature'],
                inner_end_in_air=all(e['inner_end_in_air'] for e in out), inner_end_y_max=worst('inner_end_y_max', max),
                boss_y_max=worst('boss_y_max', max), overhang_max_deg=worst('overhang_max_deg', max),
                bore_l_mm=round(CABLE_BORE_L, 3), bore_w_mm=round(CABLE_BORE_W, 3), lobe_d_mm=CABLE_LOBE_D, pitch_mm=CABLE_PITCH,
                route_r_mm=CABLE_ROUTE_R,
                clearance_mm=CABLE_CLEAR, wall_mm=layout.CABLE_PIPE_WALL, boss_in_mm=CABLE_BOSS_IN, boss_out_mm=layout.CABLE_BOSS_OUT,
                pipe_list=out)


# Each cord's way from its pipe to the guide, in two straight legs (2026-12-23): back along the flank from the pipe's mouth to
# CABLE_ROUTE_VIA, behind the seam and the solid under the bubble's rear end, then across under the tail to its channel. A straight
# line from the mouth to the guide passed 2.7 mm from that solid's rear corner (and turned 83 degrees at the mouth). Through the via
# point the route clears the parts by 9.8 mm, turns 61.5 degrees at the mouth (41.8 on the way to the old holes beside the rear
# studs; a flat cord bends across its 4 mm side) and 45 at the via point, and leaves the rear feet's spanner 10.7 mm (6.2 before).
# A via point low beside the stud would turn the cord only 37 degrees at the mouth but bring it back to the spanner. The via point:
# CABLE_ROUTE_VIA[0] off the middle line on the pipe's side, at Y [1], [2] above the box top (Claude's call). From there the cord
# runs over the guide to CABLE_ROUTE_DROP above its channel and drops straight in (final review 2026-12-23, M1: run straight to
# the channel's top it came in at 85 degrees and through the guide's rim); that turn down, about 95 degrees, is the route's
# sharpest, in the room CABLE_GUIDE_ROOM keeps under the tail, and is reported as route_entry_bend_deg
CABLE_ROUTE_VIA = (60.0, 140.0, 15.0)
CABLE_ROUTE_DROP = 10.0


def cable_paths():
    """each cable's way as points, one list per pipe in CABLE_PIPES order: its pipe's mouth, the via point, CABLE_ROUTE_DROP above
    its own channel in the cable guide over the box top's hole (cable_channel_xy: W on the left, as its pipe), and the channel's
    top on the guide's end face"""
    out = []
    for f in CABLE_PIPES:
        s = copysign(1.0, f['V'].x)
        hx, hy = cable_channel_xy(s)
        cx, _ = layout.CABLE_HOLE
        top = layout.BOX_TOP_Z + layout.CABLE_GUIDE['proud']
        out.append([np.array(f['pt'](f['t_out'], 0.0, 0.0)[:]),
                    np.array((cx + s * CABLE_ROUTE_VIA[0], CABLE_ROUTE_VIA[1], layout.BOX_TOP_Z + CABLE_ROUTE_VIA[2])),
                    np.array((hx, hy, top + CABLE_ROUTE_DROP)), np.array((hx, hy, top))])
    return out


def cable_routes():
    """the cables' ways as segments with a radius (a, b, r), every leg of both: the obstacles for check_spanner and the seam's key"""
    return [(P[i], P[i + 1], CABLE_ROUTE_R) for P in cable_paths() for i in range(len(P) - 1)]


def check_cable_routes(parts, guide):
    """each route in the open (Task 5 ruling 3), every leg of it (cable_paths): beyond its mouth, CABLE_ROUTE_CLEAR from the parts
    (the head: plate, scoops, feet and bubble, with the tail), its own pipe's faces aside (it leaves through the mouth's face: it
    must point away from the boss), and clear of every stud's hole through the plate; every leg but the last (the drop into its
    channel) as far from the cable guide. Fills route_clear_mm (the parts) and route_clear_guide_mm, the route's points and its
    bends (at the mouth, against the pipe's axis; at each point after it, the last the turn down into the channel) into the
    report's pipe_list; raises where a limit is missed"""
    problems = []
    rr = CABLE_ROUTE_R
    gtree = part_bvh(guide)
    for f, P, e in zip(CABLE_PIPES, cable_paths(), CABLE_REPORT['pipe_list']):
        trees = []
        for ob in parts:
            mine = set(np.nonzero(in_cable_boss(f, mesh_arrays(ob)[1], 0.5))[0].tolist()) if ob.name == 'CH_Head' else set()
            trees.append(_faces_bvh(ob, lambda p, cs: p.index not in mine)[0])
        V = [Vector(p.tolist()) for p in P]
        legs = [(V[i], V[i + 1]) for i in range(len(V) - 1)]
        dirs = [(b - a).normalized() for a, b in legs]
        cos_axis = dirs[0].dot(f['d'])
        clear, at, gclear = 99.0, None, 99.0
        for k, (a, b) in enumerate(legs):
            L = (b - a).length; u = (b - a) / L
            for s in np.arange(0.0, L + 1e-9, 0.25):
                p = a + u * s
                g = min(t_.find_nearest(p)[3] for t_ in trees) - rr
                if g < clear:
                    clear, at = g, [round(c, 1) for c in p]
                if k < len(legs) - 1:
                    gclear = min(gclear, gtree.find_nearest(p)[3] - rr)
                if layout.FLOOR_Z - rr <= p.z <= layout.FLOOR_Z + layout.PLATE_T + rr:
                    for sx, sy in layout.STUDS:
                        if layout.in_stud_hole(p.x, p.y, sx, sy, rr):
                            problems.append('route %g: crosses the stud hole at (%g, %g)' % (f['az'], sx, sy))
        bends = [round(math.degrees(math.acos(max(-1.0, min(1.0, dirs[i].dot(dirs[i + 1]))))), 1) for i in range(len(dirs) - 1)]
        e.update(route_clear_mm=round(clear, 2), route_clear_at=at, route_clear_guide_mm=round(gclear, 2), route_entry_bend_deg=bends[-1],
                 route_to_xy=[float(P[-1][0]), float(P[-1][1])],
                 route_from_xyz=[round(float(c), 3) for c in P[0]], route_via_xyz=[[round(float(c), 3) for c in p] for p in P[1:-1]],
                 route_to_xyz=[round(float(c), 3) for c in P[-1]],
                 route_len_mm=round(sum((b - a).length for a, b in legs), 1),
                 route_bend_deg=round(math.degrees(math.acos(max(-1.0, min(1.0, cos_axis)))), 1), route_via_bend_deg=bends)
        if cos_axis <= 0.0:
            problems.append('route %g: runs back into its boss' % f['az'])
        if clear < CABLE_ROUTE_CLEAR:
            problems.append('route %g: %.2f mm from the parts at %s' % (f['az'], clear, at))
        if gclear < CABLE_ROUTE_CLEAR:
            problems.append('route %g: %.2f mm from the cable guide before it drops into its channel' % (f['az'], gclear))
    if problems:
        raise RuntimeError('cable routes: ' + '; '.join(problems))
    return [dict(az_deg=e['az_deg'], route_clear_mm=e['route_clear_mm']) for e in CABLE_REPORT['pipe_list']]


CABLE_REPORT = {}


# ============================== the tail (revision 2026-12-22, design §4) ==============================
# The tail carries the teardrop from the seam (layout.Y_SEAM) to tip A: bubble.outer_r outside, ending on the tip's ball, and
# bubble.inner_r inside, ending in a 45-degree point; ahead of the seam the spigot that goes into the head's socket (SPIGOT_R_IN to
# SPIGOT_R_OUT, from SOCKET_Y0 to the seam). The seam face runs from the spigot out to bubble.outer_r(Y_SEAM). One plain revolve,
# round all the way: nothing of it comes near the box. It prints tip up, standing on its spigot.
# Prior art checked: this build's tail cap (2026-12-18, from TL v2's build_cap) - its revolve, drop_loose and its inner-overhang
# measure are kept; its flange, bolt holes and gasket groove went with the old joint.
TAIL_STEP = 1.0                  # profile step along Y, mm
TIP_BALL_N = 12                  # points on the tip's ball, from the axis to where it meets the taper


def tail_bore_end_y():
    """where the bubble's taper comes down to the spigot's bore behind the seam. The bubble's opening at the seam
    (bubble.inner_r(Y_SEAM) = SOCKET_R) is SEAM_CLEAR wider than the spigot's outside, so the tail's inside cannot step out to it at
    the seam: the spigot would hang on the rest of the tail along a line. The bore runs on until the taper meets it."""
    lo, hi = layout.Y_SEAM, bubble.tip()['inner_end_y']
    if bubble.inner_r(lo) <= SPIGOT_R_IN:
        return lo
    for _ in range(60):
        mid = 0.5 * (lo + hi); lo, hi = (mid, hi) if bubble.inner_r(mid) > SPIGOT_R_IN else (lo, mid)
    return 0.5 * (lo + hi)


def tail_inner_r(y):
    """the tail's inner radius from the spigot's front end (SOCKET_Y0) to its inner point"""
    return min(SPIGOT_R_IN, bubble.inner_r(y))


def tail_profile():
    """closed outline [(y, r, kind)]: the spigot's bore and then the bubble's inside from the spigot's front end to the inner point,
    the tip's ball and the bubble's outside forward to the seam, the seam face, the spigot's outside; the spigot's end face closes it"""
    t = bubble.tip()
    y_in, y_out, yc, y_tan = t['inner_end_y'], t['outer_tip_y'], t['ball_centre_y'], t['tangent_y']
    yk = tail_bore_end_y()
    ys = sorted(set([float(v) for v in np.arange(SOCKET_Y0, y_in - 0.5 * TAIL_STEP, TAIL_STEP)] + [layout.Y_SEAM, yk]))
    P = [(SOCKET_Y0, SPIGOT_R_IN, 'x')] + [(y, tail_inner_r(y), 'in') for y in ys if y > SOCKET_Y0]
    P += [(y_in, 0.0, 'in'), (y_out, 0.0, 'out')]
    a_t = math.acos((y_tan - yc) / bubble.R_TIP)                         # the ball, from its pole to the tangent
    P += [(yc + bubble.R_TIP * cos(a_t * k / TIP_BALL_N), bubble.R_TIP * sin(a_t * k / TIP_BALL_N), 'out') for k in range(1, TIP_BALL_N + 1)]
    P += [(float(y), bubble.outer_r(float(y)), 'out') for y in np.arange(math.floor(y_tan - 0.5), layout.Y_SEAM + 0.5 * TAIL_STEP, -TAIL_STEP)]
    P += [(layout.Y_SEAM, bubble.outer_r(layout.Y_SEAM), 'x'), (layout.Y_SEAM, SPIGOT_R_OUT, 'x'), (SOCKET_Y0, SPIGOT_R_OUT, 'x')]
    return P


def drop_loose(ob):
    """remove edges and vertices left without faces (the revolve's piece along the axis, between the two tips)"""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    loose = [e for e in bm.edges if not e.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='EDGES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data); bm.free()
    return len(loose)


def build_tail():
    tail = revolve_mesh('CH_Tail', tail_profile(), Z4, -1.0, None, ridge=('in', 'out'))
    drop_loose(tail)
    if nonmanifold(tail):
        raise RuntimeError('CH_Tail: the revolve is not closed (%d edges)' % nonmanifold(tail))
    return tail


def tail_air_l():
    """air inside the tail, litres: its inner cross-section (round: the tail's inside stays above the inner floor) from the
    spigot's front end to the inner point"""
    dy, tot = 0.1, 0.0
    y = SOCKET_Y0 + dy / 2
    while y < bubble.tip()['inner_end_y']:
        tot += pi * tail_inner_r(y) ** 2 * dy; y += dy
    return tot / 1e6


def check_tail(tail):
    """measured on the mesh: the tip, the spigot, the lowest point, and the steepest face inside (print +Y up); raises if the tip
    passes the box's back, a face inside leans more than 45 degrees, or the tail comes within 2 mm of the box"""
    me = tail.data
    vs = [v.co for v in me.vertices]
    rad = lambda c: hypot(c.x, c.z - Z4)
    tip = max(c.y for c in vs)
    low = min(c.z for c in vs)
    ahead = [c for c in vs if c.y < layout.Y_SEAM - 0.01]                # the spigot
    seam_y = min(c.y for c in vs if rad(c) > SPIGOT_R_OUT + 1.0)          # where the outside steps out: the seam face
    spigot = dict(r_out=round(max(rad(c) for c in ahead), 3), r_in=round(min(rad(c) for c in ahead), 3),
                  y0=round(min(c.y for c in vs), 3), y1=round(seam_y, 3))
    steep, n_in = 0.0, 0
    for f in me.polygons:
        c = f.center
        if c.y < SOCKET_Y0 + 0.3:                                         # the spigot's end face: it stands on the bed
            continue
        if abs(rad(c) - tail_inner_r(c.y)) < 0.6:
            n_in += 1
            steep = max(steep, math.degrees(math.asin(max(0.0, min(1.0, -f.normal.y)))))
    tips = layout.tip_problems()
    if tips:
        raise RuntimeError('tail: ' + '; '.join(tips))
    if abs(tip - bubble.tip()['outer_tip_y']) > 0.05:
        raise RuntimeError('tail: its tip at Y %.2f, bubble.tip() puts it at %.2f' % (tip, bubble.tip()['outer_tip_y']))
    if low - layout.BOX_TOP_Z < 2.0 - 0.01:
        raise RuntimeError('tail: its underside comes %.2f mm above the box (2 wanted)' % (low - layout.BOX_TOP_Z))
    if steep > 45.5:
        raise RuntimeError('tail: a face inside leans %.1f degrees (45 at most, printed tip up)' % steep)
    return dict(tip_y=round(tip, 2), inner_overhang_max_deg=round(steep, 2), inner_faces=n_in, spigot=spigot,
                bore_runs_to_y=round(tail_bore_end_y(), 2), underside_above_box_mm=round(low - layout.BOX_TOP_Z, 3),
                air_l=round(tail_air_l(), 3), wall_mm=bubble.WALL, tip_ball_r_mm=bubble.R_TIP, height_mm=round(tip - spigot['y0'], 2))


def bubble_shape(head):
    """the bubble's main numbers (design 2026-12-22, §1 and §4), from bubble.py, and the socket measured on the head: the vertices
    of its bore (within 0.5 mm of SOCKET_R from its front face to where the lead-in chamfer starts; the ribs end RIB_REAR_CLEAR
    ahead of the front face and step onto the ring beyond SOCKET_R + 1) give its radius and its front end, the chamfer's outer edge
    on the seam plane its back end"""
    t = bubble.tip()
    vs = [v.co for v in head.data.vertices]
    rad = lambda c: hypot(c.x, c.z - Z4)
    ring = [c for c in vs if SOCKET_Y0 - 0.01 <= c.y <= SOCKET_LEAD_Y + 0.01 and abs(rad(c) - SOCKET_R) < 0.5]
    bore = [rad(c) for c in ring]
    if not bore or max(bore) - min(bore) > 0.01:
        raise RuntimeError('socket: its bore is %s, not round at r %.2f' % (bore and [round(min(bore), 3), round(max(bore), 3)], SOCKET_R))
    mouth = [c for c in vs if abs(c.y - layout.Y_SEAM) < 0.01 and abs(rad(c) - SOCKET_R - layout.SOCKET_LEAD['depth']) < 0.05]
    if len(mouth) < 90:
        raise RuntimeError('socket: %d vertices on the lead-in chamfer\'s edge at the seam' % len(mouth))
    ends = [c.y for c in ring] + [c.y for c in mouth]
    belly = bubble.belly()[1]
    return dict(outer_tip_y=round(t['outer_tip_y'], 2), inner_end_y=round(t['inner_end_y'], 2), belly_outer_d=round(2 * belly, 2),
                seam_opening_d=round(2 * bubble.inner_r(layout.Y_SEAM), 2), seam_outer_d=round(2 * bubble.outer_r(layout.Y_SEAM), 2),
                socket=dict(y0=round(min(ends), 3), y1=round(max(ends), 3), r=round(sum(bore) / len(bore), 3)),
                scale=bubble.S, keep_r=bubble.KEEP_R, cage=dict(base_y=round(Y_CAGE_BASE, 3), apex_y=round(Y_APEX, 3),
                                                                 rib_rear_y=round(SOCKET_Y0 - RIB_REAR_CLEAR, 3),
                                                                 support_r_out=SUP_R_OUT, bed_y=Y_BED))


# ============================== the seam joint (head revision 2026-12-22, Task 3; design §4) ==============================
# The tail's spigot carries an O-ring (layout.ORING) in a groove 2 mm behind its front end; the socket's mouth has a lead-in chamfer
# (HEAD_INSIDE). Six M4 countersunk screws (ISO 10642; four until 2026-12-23), their heads in round pockets, lean back on their way in
# (layout.SEAM_LEAN_DEG, SEAM_BORE_Y; since 2026-12-27, so that they draw the tail into the socket) through the head's wall into threaded inserts on the spigot's inside: the seat's M4/M6 self-tapping inserts in the same Ø5.0 x 14 blind holes
# (INSERT_OD, HOLE_R, HOLE_DEPTH). Each insert sits in a boss, a prism in its screw's meridian plane standing on the tail's print bed
# (the spigot's front end, SOCKET_Y0): its inner face runs along the axis, its top face along the insert, its sides square to the
# plane, so none of its faces overhangs (the tail prints tip up). It keeps SEAM_WALL of plastic round the insert and past the hole.
# Prior art checked: ERIKS Table 3.C-2 and Trelleborg's O-ring catalog for the gland (layout.ORING); ISO 10642 for the screw's head
# (dk 8.96, 90 degrees) and ISO 273's medium clearance hole (4.5); the seat's inserts and their holes reused.
SEAM_HOLE_R = 2.25               # Ø4.5: ISO 273 medium clearance for M4
SEAM_CSK_R = 4.48                # ISO 10642 M4: head diameter dk 8.96 (theoretical), 90-degree countersink
SEAM_POCKET_R = 4.75             # the round pocket over the countersink, out to the surface: 0.27 of room round the head
SEAM_SEAT_WALL = 6.0             # at least this much plastic, along the screw, from the countersink's narrow end to the bore
SEAM_FLUSH_MARGIN = 0.05         # the head's top stays this far under the surface where the surface comes nearest to it
SEAM_WALL = HOLE_WALL_MIN + 0.25  # plastic round the insert and past the hole's end: 2 wanted, 0.25 to spare
SEAM_SWEEP = 30.0                # each boss slid back along +Y this far (the tail slides on): from behind the ribs' feet to its seat
SEAM_N = 48                      # sides of the holes and the countersink
SEAM_RELIEF = 0.5                # each clearance hole's edge in the socket's bore broken 45 degrees, this deep at its shallowest (T3-c10)
# A hex key reaches each screw (2026-12-23, with the two low screws): a straight tool SEAM_KEY_W wide along the screw's axis, from
# its head out to SEAM_KEY_REACH, clear of the head, the tail and the box, and SEAM_KEY_CABLE from the cables' routes. 100 mm takes
# a straight 2.5 mm hex driver; an ISO 2936 key's long arm is 56 (Claude's call). The driver's handle, SEAM_KEY_HANDLE_R round the
# axis from SEAM_KEY_HANDLE_FROM out to twice the reach, must clear them too (final review 2026-12-23: the shaft alone did not show
# that the driver fits)
SEAM_KEY_W, SEAM_KEY_REACH, SEAM_KEY_CABLE = 4.0, 100.0, 1.0
SEAM_KEY_HANDLE_FROM, SEAM_KEY_HANDLE_R = 75.0, 15.0
SEAM_SCREWS = []                 # each screw's frame and sizes, from seam_joint for check_seam
SEAM_REPORT = {}


def seam_frame(az):
    """the screw at azimuth az (degrees from straight down, positive towards +x, as layout.SEAM_SCREW_AZ). In its meridian plane
    (y, r): the point on bubble.outer_r where its axis comes out, the unit axis a2 into the plastic (leaning SEAM_LEAN_DEG back from
    the radial line, through the bore at SEAM_BORE_Y) and p2 square to it towards +Y. In the world: the same as P, a and p, the plane's radial unit V and its normal W"""
    th = radians(az)
    V, W = Vector((sin(th), 0.0, -cos(th))), Vector((cos(th), 0.0, sin(th)))
    l = radians(layout.SEAM_LEAN_DEG)
    a2, p2 = (sin(l), -cos(l)), (cos(l), sin(l))
    lo, hi = 0.0, 40.0                                                   # out from the bore along the axis to the surface
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if SOCKET_R - a2[1] * mid < bubble.outer_r(layout.SEAM_BORE_Y - a2[0] * mid) else (lo, mid)
    y0, r0 = layout.SEAM_BORE_Y - a2[0] * lo, SOCKET_R - a2[1] * lo
    vec = lambda q: Vector((0.0, q[0], 0.0)) + V * q[1]
    return dict(az=az, th=th, V=V, W=W, y=y0, r=r0, a2=a2, p2=p2, P=Vector((0.0, y0, Z4)) + V * r0, a=vec(a2), p=vec(p2))


def seam_t(f, R, off=0.0):
    """distance along the screw's axis from P to where the line 'off' from the axis along p reaches the radius R"""
    return (R - f['r'] - off * f['p2'][1]) / f['a2'][1]


def seam_pt(f, t, off=0.0):
    """(y, r) of the point t along the axis and off along p"""
    return (f['y'] + f['a2'][0] * t + off * f['p2'][0], f['r'] + f['a2'][1] * t + off * f['p2'][1])


def seam_ring(f, t, R, n=SEAM_N):
    return [tuple(f['P'] + f['a'] * t + (f['W'] * cos(2 * pi * k / n) + f['p'] * sin(2 * pi * k / n)) * R) for k in range(n)]


def seam_csk_depth(f, rho):
    """how far along the axis from P the bubble's outside lies at rho from it, the deepest round the axis (behind the axis, where the
    taper falls away): the countersink's top goes that deep, and SEAM_FLUSH_MARGIN more, so the head stands proud nowhere. In double
    precision in the screw's own frame (mathutils' vectors are float32: at Z4 they move the surface by about 3e-5 mm)"""
    (ay, ar), (py, pr) = f['a2'], f['p2']
    worst = 0.0
    for k in range(72):
        cw, cp = rho * cos(2 * pi * k / 72), rho * sin(2 * pi * k / 72)      # across the meridian plane (W), and along p in it
        g = lambda t: hypot(f['r'] + cp * pr + t * ar, cw) - bubble.outer_r(f['y'] + cp * py + t * ay)
        lo, hi = -15.0, 15.0
        if g(lo) < -1e-9 or g(hi) > 0.0:
            raise RuntimeError('seam screw %s: no surface within 15 mm of its point' % f['az'])
        for _ in range(50):
            mid = 0.5 * (lo + hi); lo, hi = (mid, hi) if g(mid) > 0.0 else (lo, mid)
        worst = max(worst, 0.5 * (lo + hi))
    return worst


def seam_screw(az):
    """one screw's frame and sizes: where its axis meets the socket's bore and the spigot's outside, the insert hole's end, the
    screw head's top (along the axis from P), and its boss's outline in the meridian plane (y, r) and thickness"""
    f = seam_frame(az)
    rb = INSERT_OD / 2 + SEAM_WALL                                       # the boss's half-width: SEAM_WALL beside the insert
    f['t_bore'], f['t_spigot'] = seam_t(f, SOCKET_R), seam_t(f, SPIGOT_R_OUT)
    f['t_end'] = f['t_spigot'] + HOLE_DEPTH
    f['csk_top'] = seam_csk_depth(f, SEAM_POCKET_R) + SEAM_FLUSH_MARGIN    # under the pocket's rim all round
    t1 = f['t_end'] + SEAM_WALL
    C0, C = seam_pt(f, t1, -rb), seam_pt(f, t1, rb)                      # the boss's inner end, SEAM_WALL past the hole's end
    D = seam_pt(f, seam_t(f, SPIGOT_R_IN + 1.0, rb), rb)                  # its top face, 1 mm into the spigot's wall
    f['boss'] = [(SOCKET_Y0, SPIGOT_R_IN + 1.0), (SOCKET_Y0, C0[1]), C0, C, D]
    f['boss_t'] = 2 * rb
    # the relief where the clearance hole breaks into the socket's bore (ruling T3-c10: the O-ring slides over the opening on
    # assembly): a 45-degree countersink from the bore side, on the bore's normal (V) through the hole's centre there, so that it
    # meets the bore at 45 degrees all round (a cone on the hole's own axis, which leans, would not). Its radius on the bore takes it
    # SEAM_RELIEF deep (along V) at its shallowest, the edge of the opening where hole and bore meet at the sharper angle
    k = f['a2'][0] / f['a2'][1]                                          # the hole's walls move this far along Y per mm along V
    f['relief_y'] = seam_pt(f, f['t_bore'])[0]                           # the hole's centre in the bore
    f['relief_r'] = SEAM_HOLE_R / abs(f['a2'][1]) + SEAM_RELIEF * (1.0 + abs(k))   # the opening's half-length along Y, and the rest
    if seam_pt(f, t1, -rb)[0] < SOCKET_Y0:
        raise RuntimeError('seam screw %s: the boss would have to reach behind the spigot\'s end (%.2f)' % (az, seam_pt(f, t1, -rb)[0]))
    return f


def seam_joint(head, tail):
    """cut the O-ring's groove into the spigot, add the bosses inside it (one a screw), bore the inserts' blind holes into them and the
    clearance holes with their countersinks and pockets into the head (design §4, Task 3; the lean 2026-12-27)"""
    g = layout.ORING
    gy0, gy1, gb = layout.ORING_Y - g['groove_w'] / 2, layout.ORING_Y + g['groove_w'] / 2, g['groove_d'] / 2
    rb = INSERT_OD / 2 + SEAM_WALL
    for k, az in enumerate(layout.SEAM_SCREW_AZ):
        f = seam_screw(az)
        boolean(tail, plate_mesh('seam_boss%d' % k, f['boss'], (0.0, 0.0, Z4), (0.0, 1.0, 0.0), f['V'], f['W'], f['boss_t']), 'UNION')
        SEAM_SCREWS.append(f)
    boolean(tail, revolve_mesh('oring_groove', [(gy0, gb, 'g'), (gy1, gb, 'g'), (gy1, SPIGOT_R_OUT + 1.0, 'g'),
                                                (gy0, SPIGOT_R_OUT + 1.0, 'g')], Z4), 'DIFFERENCE')
    for k, f in enumerate(SEAM_SCREWS):
        boolean(tail, tilted_cylinder('seam_insert%d' % k, f['P'], f['a'], f['W'], f['p'], HOLE_R, f['t_spigot'] - 3.0, f['t_end'], n=SEAM_N),
                'DIFFERENCE')
        tc = f['csk_top'] + SEAM_CSK_R - SEAM_HOLE_R                     # where the 90-degree cone narrows to the clearance hole
        boolean(head, sweep_mesh('seam_screw%d' % k, [seam_ring(f, -10.0, SEAM_POCKET_R),
                                                       seam_ring(f, f['csk_top'] - (SEAM_POCKET_R - SEAM_CSK_R), SEAM_POCKET_R), seam_ring(f, tc, SEAM_HOLE_R),
                                                       seam_ring(f, f['t_bore'] + 1.5, SEAM_HOLE_R)]), 'DIFFERENCE')
        # the relief: from 1 mm inside the bore (in the air) to a cap of radius 0.5, which must lie in the hole's air
        O, rr = Vector((0.0, f['relief_y'], Z4)), f['relief_r']
        ring = lambda h, rho: [tuple(O + f['V'] * (SOCKET_R + h) + (f['W'] * cos(2 * pi * j / SEAM_N) + Vector((0.0, 1.0, 0.0)) * sin(2 * pi * j / SEAM_N)) * rho)
                               for j in range(SEAM_N)]
        cap = ring(rr - 0.5, 0.5)
        off = max((Vector(q) - f['P'] - f['a'] * (Vector(q) - f['P']).dot(f['a'])).length for q in cap)
        if off > SEAM_HOLE_R - 0.2:
            raise RuntimeError('seam screw %s: the bore relief\'s end lies %.2f from the hole\'s axis, not in its air' % (f['az'], off))
        boolean(head, sweep_mesh('seam_relief%d' % k, [ring(-1.0, rr + 1.0), cap]), 'DIFFERENCE')
    return dict(groove_y=[gy0, gy1], groove_r=round(gb, 3), boss_half_width_mm=rb,
                screws=[dict(az_deg=f['az'], p_xyz=[round(c, 4) for c in f['P']], axis=[round(c, 6) for c in f['a']],   # for the audit
                             csk_top_mm=round(f['csk_top'], 4), boss_yr=[[round(c, 3) for c in q] for q in f['boss']],
                             t_spigot=round(f['t_spigot'], 3), t_end=round(f['t_end'], 3), relief_y=round(f['relief_y'], 3),
                             relief_r=round(f['relief_r'], 3)) for f in SEAM_SCREWS])


def _faces_bvh(ob, keep):
    """a BVH of the object's faces for which keep(polygon, vertex coordinates) holds, and how many there were"""
    me = ob.data
    vs = [v.co.copy() for v in me.vertices]
    polys = [list(p.vertices) for p in me.polygons if keep(p, [vs[i] for i in p.vertices])]
    return (BVHTree.FromPolygons(vs, polys, all_triangles=False) if polys else None), len(polys)


def seam_key_room(f, hb, tb):
    """the room for a hex key along the screw's axis, out from its head's top (SEAM_KEY_W wide): how far it runs clear of the head
    and the tail (rays along the axis and SEAM_KEY_W / 2 from it), and of the box (its outside, as a block, grown by SEAM_KEY_W / 2),
    up to 2 x SEAM_KEY_REACH (key_open: nothing met so far); its least distance, in its first SEAM_KEY_REACH, to the cables' routes
    (each less its radius and SEAM_KEY_W / 2); and the handle's room: the least distance from the axis, from SEAM_KEY_HANDLE_FROM
    out to 2 x SEAM_KEY_REACH, to the head, the tail, the box and the cables' routes (less their radius)"""
    a, rk, far = f['a'], SEAM_KEY_W / 2, 2.0 * SEAM_KEY_REACH
    o = f['P'] + a * (f['csk_top'] - 0.05)                              # just above the screw head's top, in the countersink's air
    clear = far
    for j in range(9):
        q = o + ((f['W'] * cos(2 * pi * j / 8) + f['p'] * sin(2 * pi * j / 8)) * rk if j < 8 else Vector((0.0, 0.0, 0.0)))
        for bvh in (hb, tb):
            h = bvh.ray_cast(q, -a, far)
            if h[0] is not None:
                clear = min(clear, h[3])
    lo = (-layout.BOX_W / 2 - rk, layout.BAFFLE_Y - rk, -1e9)
    hi = (layout.BOX_W / 2 + rk, layout.BAFFLE_Y + layout.BOX_D + rk, layout.BOX_TOP_Z + rk)
    t0, t1 = 0.0, far                                                     # the block's slabs along the key's line
    for i in range(3):
        d = -a[i]
        if abs(d) < 1e-12:
            if not lo[i] <= o[i] <= hi[i]:
                t0, t1 = 1.0, 0.0
        else:
            ta, tb_ = (lo[i] - o[i]) / d, (hi[i] - o[i]) / d
            t0, t1 = max(t0, min(ta, tb_)), min(t1, max(ta, tb_))
    if t0 <= t1:
        clear = min(clear, t0)
    routes = [(Vector(A.tolist()), Vector(B.tolist()), rr) for A, B, rr in cable_routes()]

    def to_cable(p):
        return min((p - (A + (B - A) * max(0.0, min(1.0, (p - A).dot(B - A) / (B - A).dot(B - A))))).length - rr for A, B, rr in routes)

    def to_box(p):                                                        # the box's outside as a block, unbounded below
        lo_, hi_ = (-layout.BOX_W / 2, layout.BAFFLE_Y), (layout.BOX_W / 2, layout.BAFFLE_Y + layout.BOX_D)
        dx = max(lo_[0] - p.x, 0.0, p.x - hi_[0]); dy = max(lo_[1] - p.y, 0.0, p.y - hi_[1]); dz = max(p.z - layout.BOX_TOP_Z, 0.0)
        return (dx * dx + dy * dy + dz * dz) ** 0.5

    cable = min(to_cable(o - a * (0.5 * i)) for i in range(int(SEAM_KEY_REACH / 0.5) + 1)) - rk
    handle = min(min(hb.find_nearest(p)[3], tb.find_nearest(p)[3], to_box(p), to_cable(p))
                 for p in (o - a * (SEAM_KEY_HANDLE_FROM + 1.0 * i) for i in range(int(far - SEAM_KEY_HANDLE_FROM) + 1)))
    return dict(key_clear_mm=round(clear, 2), key_open=bool(clear >= far), key_to_cable_mm=round(cable, 2),
                key_handle_room_mm=round(handle, 2))


def check_seam(head, tail):
    """the seam joint measured on the finished meshes (Task 3; rulings T3-c1 to T3-c10): the outer step across the seam (all round
    but the stripe and, since the head revision's Task 4, the plate's fill under the seam: ruling T4-q3), the plastic under the
    groove (radially all round, and from the groove to each insert's outside), the groove, the socket's lead-in (its length, the
    seam face it leaves, its distance from the screws' clearance holes), and per screw: its axis passes through both holes, it
    pulls the tail into the socket, its head stands proud nowhere, the insert's hole is blind with plastic past its end and round the insert, how far an insert set flush with
    the hole's mouth would stand proud, the boss leans nowhere and passes the ribs' legs as the tail slides on, the bore relief
    (T3-c10), and the distances to the groove, the seam face and the stripe. Raises where a limit is missed"""
    rad = lambda c: hypot(c.x, c.z - Z4)
    ys, ro = layout.Y_SEAM, bubble.outer_r(layout.Y_SEAM)
    g = layout.ORING
    gy0, gy1, gb = layout.ORING_Y - g['groove_w'] / 2, layout.ORING_Y + g['groove_w'] / 2, g['groove_d'] / 2
    hb, tb = part_bvh(head), part_bvh(tail)
    hv, tv = [v.co.copy() for v in head.data.vertices], [v.co.copy() for v in tail.data.vertices]
    problems = []
    ODD = 0.0137                  # degrees: rays off the revolves' vertex columns (a ray along one slips between its triangles)
    # ---- the outer step: each part's outside just either side of the seam, against bubble.outer_r there, all round (the stripe aside)
    st = ORNAMENT_REPORT.get('stripe_head')
    skip = math.degrees(math.asin((st['width_mm'] / 2 + 1.0) / ro)) if st else -1.0
    skip_under = math.degrees(math.asin(min(1.0, (FILL_X + 1.0) / ro)))     # round straight down the fill is the head's outside
    step, n_step = 0.0, 0
    for k in range(720):
        ph = radians(0.5 * k + ODD)
        if (abs((math.degrees(ph) - 180.0 + 180.0) % 360.0 - 180.0) <= skip
                or abs((math.degrees(ph) + 180.0) % 360.0 - 180.0) <= skip_under):
            continue
        Vd = Vector((sin(ph), 0.0, -cos(ph)))
        dev = []
        for bvh, y in ((hb, ys - 0.05), (tb, ys + 0.05)):
            h = bvh.ray_cast(Vector((0.0, y, Z4)) + Vd * (ro + 10.0), -Vd, 20.0)
            if h[0] is None or abs(rad(h[0]) - bubble.outer_r(y)) > 0.5:
                raise RuntimeError('seam: no outside at %.1f deg, Y %.2f (%s)' % (math.degrees(ph), y, h[0] and round(rad(h[0]), 3)))
            dev.append(rad(h[0]) - bubble.outer_r(y))
        step = max(step, abs(dev[0] - dev[1])); n_step += 1
    # ---- the groove, measured on the tail: its bottom's radius and Y range, the land ahead of it
    bot = [c for c in tv if abs(rad(c) - gb) < 0.02 and SOCKET_Y0 < c.y < ys]
    if len(bot) < 2 * N_TH:
        raise RuntimeError('seam: %d vertices on the groove\'s bottom' % len(bot))
    g_y = [min(c.y for c in bot), max(c.y for c in bot)]
    groove = dict(y=[round(v, 3) for v in g_y], bottom_r=round(sum(rad(c) for c in bot) / len(bot), 3), width_mm=round(g_y[1] - g_y[0], 3),
                  depth_mm=round(SOCKET_R - sum(rad(c) for c in bot) / len(bot), 3), front_lip_mm=round(g_y[0] - min(c.y for c in tv), 3))
    # ---- plastic under the groove, radially: from the groove's air in, through its bottom, to the next surface (all round, closer
    # round each screw)
    phis = [q + ODD for q in range(360)] + [az + 0.25 * j + ODD for az in layout.SEAM_SCREW_AZ for j in range(-12, 13)]
    under = 99.0
    for phd in phis:
        Vd = Vector((sin(radians(phd)), 0.0, -cos(radians(phd))))
        for j in range(int(round((gy1 - gy0) / 0.5))):
            o = Vector((0.0, gy0 + 0.25 + 0.5 * j, Z4)) + Vd * (gb + 0.5)
            h = tb.ray_cast(o, -Vd, 5.0)
            if h[0] is None or h[3] > 0.6:
                raise RuntimeError('seam: no groove bottom under (%.1f deg, Y %.2f)' % (phd, o.y))
            h2 = tb.ray_cast(h[0] - Vd * 1e-3, -Vd, 100.0)
            under = min(under, (h2[3] if h2[0] is not None else 99.0) + 1e-3)
    groove_bvh, n_gf = _faces_bvh(tail, lambda p, cs: all(gy0 - 0.01 <= c.y <= gy1 + 0.01 and gb - 0.05 <= rad(c) <= SPIGOT_R_OUT + 0.01 for c in cs))
    # ---- faces of the tail open to the bubble's air near the bosses: the spigot's bore and front end and the bosses' faces
    def on_hole(c, f):            # on the insert hole's wall or its bottom
        v = c - f['P']; t = v.dot(f['a']); rho = (v - f['a'] * t).length
        return ((abs(rho - HOLE_R) < 0.05 and f['t_spigot'] - 4.0 < t < f['t_end'] + 0.02)
                or (abs(t - f['t_end']) < 0.02 and rho < HOLE_R + 0.05))

    def is_hole(cs, f):           # a face of the insert hole: all its corners on it
        return all(on_hole(c, f) for c in cs)
    seam_face_bvh, _ = _faces_bvh(head, lambda p, cs: all(abs(c.y - ys) < 1e-3 for c in cs) and p.normal.y > 0.99)
    slots = [m.name if m else '' for m in head.data.materials]
    gi = slots.index('groove') if 'groove' in slots else -1
    stripe_bvh, n_sf = _faces_bvh(head, lambda p, cs: p.material_index == gi)
    ribs = []
    for nm, poly, V, W, th, ym in RIB_PLATES:
        ob = plate_mesh(nm + '_seamfit', poly, (0.0, 0.0, Z4), (0.0, 1.0, 0.0), V, W, RIB_T)
        ribs.append(mesh_bm(ob)); me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    screws = []
    for k, f in enumerate(SEAM_SCREWS):
        P, a = f['P'], f['a']
        open_bvh, n_open = _faces_bvh(tail, lambda p, cs, f=f: p.center.y < ys and not is_hole(cs, f)
                                      and (rad(p.center) < SPIGOT_R_IN + 0.05 or p.center.y < SOCKET_Y0 + 0.01))
        hole_faces = [cs for cs in ([tv[i] for i in p_.vertices] for p_ in tail.data.polygons) if is_hole(cs, f)]
        hole_verts = {tuple(c) for cs in hole_faces for c in cs}
        # the insert's outside (Ø INSERT_OD over the hole's length): the plastic between it and the groove (Task 3 review, M5)
        ins_pts = [P + a * (f['t_spigot'] + (f['t_end'] - f['t_spigot']) * i / 28) + (f['W'] * cos(2 * pi * j / 36) + f['p'] * sin(2 * pi * j / 36)) * (INSERT_OD / 2)
                   for i in range(29) for j in range(36)]
        # an insert set flush with the hole's mouth at its centre (where the axis meets the spigot's outside): its top, square to
        # the hole, stands proud of the spigot on the front side, where the hole leans to the surface (Task 3 review,
        # M2). How far, along the hole, from each point of its rim outside the plastic to the spigot's outside
        M, proud = P + a * f['t_spigot'], 0.0
        for j in range(72):
            q = M + (f['W'] * cos(2 * pi * j / 72) + f['p'] * sin(2 * pi * j / 72)) * (INSERT_OD / 2)
            h = tb.ray_cast(q, a, 10.0)
            if h[0] is not None and h[1].dot(a) < 0.0:                   # the ray enters the plastic: the rim stood outside it
                proud = max(proud, h[3])
        # the pocket's rim on the head's outside, and how far the screw head's top lies under it
        rim = []
        for c in hv:
            v = c - P; t = v.dot(a); rho = (v - a * t).length
            if abs(rho - SEAM_POCKET_R) < 0.02 and abs(rad(c) - bubble.outer_r(c.y)) < 0.05:
                rim.append((c, f['csk_top'] - t))
        if len(rim) < 12:
            raise RuntimeError('seam screw %s: %d vertices on its pocket\'s rim' % (f['az'], len(rim)))
        # the bore relief (T3-c10), by its edge on the hole's wall (the vertices on both the Ø4.5 cylinder and the relief's cone): how
        # deep it reaches from the bore along V at its shallowest and deepest, and how far it stays from the countersink along the hole
        O = Vector((0.0, f['relief_y'], Z4))
        rel = []
        for c in hv:
            v = c - P; t = v.dot(a)
            if abs((v - a * t).length - SEAM_HOLE_R) > 0.02:
                continue
            q = c - O; h = q.dot(f['V']) - SOCKET_R
            if -0.05 < h < f['relief_r'] and abs((q - f['V'] * q.dot(f['V'])).length - (f['relief_r'] - h)) < 0.03:
                rel.append((h, t))
        if len(rel) < 24:
            raise RuntimeError('seam screw %s: %d vertices on its bore relief\'s edge in the hole' % (f['az'], len(rel)))
        relief = dict(bore_relief_mm=round(min(h for h, _ in rel), 3), bore_relief_max_mm=round(max(h for h, _ in rel), 3),
                      relief_to_csk_mm=round(min(t for _, t in rel) - (f['csk_top'] + SEAM_CSK_R - SEAM_HOLE_R), 3))
        key = seam_key_room(f, hb, tb)
        rc = sum((c for c, _ in rim), Vector((0.0, 0.0, 0.0))) / len(rim)  # where the countersink is on the mesh, round the axis
        key['az_on_mesh_deg'] = round(math.degrees(math.atan2(rc.x, -(rc.z - Z4))), 2)
        # the axis and eight lines 1.95 from it (an M4's major radius is 2) pass the head's wall and end at the insert hole's bottom
        eps = f['W'] * 0.0137 + f['p'] * 0.0071                            # off the holes' caps' diagonals
        offs = [eps] + [(f['W'] * cos(2 * pi * j / 8) + f['p'] * sin(2 * pi * j / 8)) * 1.95 + eps for j in range(8)]
        through = True
        for o in offs:
            h = hb.ray_cast(P - a * 5.0 + o, a, 200.0)
            through &= h[0] is None or h[3] > f['t_bore'] + 5.0 - 0.05
            h = tb.ray_cast(P - a * 5.0 + o, a, 200.0)
            through &= h[0] is not None and abs(h[3] - 5.0 - f['t_end']) < 0.05
        depth = tb.ray_cast(P - a * 5.0 + eps, a, 200.0)[3] - 5.0 - f['t_spigot']
        # plastic past the hole's end, along the axis, from its middle and 2.2 out
        past = 99.0
        for o in offs:
            q = o * (2.2 / 1.95)
            h = tb.ray_cast(P + a * (f['t_end'] - 0.5) + q, a, 5.0)
            h2 = tb.ray_cast(h[0] + a * 1e-3, a, 100.0) if h[0] is not None and h[3] < 0.6 else (None, None, None, 0.0)
            past = min(past, h2[3] + 1e-3 if h2[0] is not None else 0.0)
        # plastic round the insert (Ø INSERT_OD over the hole's length, and its end) to any face open to the bubble's air
        wall = 99.0
        for i in range(29):
            t = f['t_spigot'] + (f['t_end'] - f['t_spigot']) * i / 28
            for rr in ((INSERT_OD / 2,) if i < 28 else (0.0, 1.0, 2.0, INSERT_OD / 2)):
                for j in range(36):
                    q = P + a * t + (f['W'] * cos(2 * pi * j / 36) + f['p'] * sin(2 * pi * j / 36)) * rr
                    wall = min(wall, open_bvh.find_nearest(q)[3])
        # the boss: its faces facing the bed (outward normal towards -Y: the tail prints tip up), its own on the bed and the hole aside
        rb = f['boss_t'] / 2
        tilt = 0.0
        for p_ in tail.data.polygons:
            c = p_.center
            if (p_.normal.y < -1e-6 and abs((c - Vector((0.0, 0.0, Z4))).dot(f['W'])) <= rb + 0.1 and SOCKET_Y0 + 0.01 < c.y < max(q[0] for q in f['boss']) + 0.5
                    and rad(c) < SPIGOT_R_IN + 1.1 and not is_hole([tail.data.vertices[i].co for i in p_.vertices], f)):
                tilt = max(tilt, math.degrees(math.asin(min(1.0, -p_.normal.y))))
        # the boss slid on from behind the seam (the tail goes on along -Y): its hull against every rib of the head (ruling 2; the
        # ribs' legs, which stood in the boss's way until 2026-12-23, are gone, and their rear edges end ahead of the spigot)
        ob = plate_mesh('seam_boss_fit', f['boss'], (0.0, 0.0, Z4), (0.0, 1.0, 0.0), f['V'], f['W'], f['boss_t'])
        pts = [v.co.copy() for v in ob.data.vertices]; me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        hull = hull_object('seam_sweep', pts + [c + Vector((0.0, SEAM_SWEEP, 0.0)) for c in pts])
        hbm = mesh_bm(hull); me = hull.data; bpy.data.objects.remove(hull); bpy.data.meshes.remove(me)
        to_rib = min(mesh_gap(hbm, b) for b in ribs)
        hbm.free()
        mouth = [Vector(c) for c in hole_verts if abs(rad(Vector(c)) - SPIGOT_R_OUT) < 0.02]
        gr = [c for c in tv if abs(rad(c) - SPIGOT_R_OUT) < 0.02 and abs(c.y - gy1) < 0.05]
        # the pull (2026-12-27): the screw pulls its insert towards its head. The insert's mouth must lie behind the pocket, both as
        # found on the meshes, for that pull to run into the socket
        mc = sum(mouth, Vector((0.0, 0.0, 0.0))) / len(mouth)
        sc = dict(az_deg=f['az'], pocket_depth_mm=round(max(d for _, d in rim), 3), flush_min_mm=round(min(d for _, d in rim), 3),
                  insert_behind_head_mm=round(mc.y - rc.y, 3), pull_home=round((mc - rc).normalized().y, 3),
                  head_to_spigot_mm=round(f['t_spigot'] - f['csk_top'], 3),
                  seat_wall_mm=round(f['t_bore'] - (f['csk_top'] + SEAM_CSK_R - SEAM_HOLE_R), 3),
                  csk_rim_vertices=len(rim), through_both=bool(through), hole_depth_mm=round(depth, 3),
                  insert_hole_blind=bool(past >= HOLE_WALL_MIN), past_end_mm=round(past, 3), insert_wall_mm=round(wall, 3),
                  boss_overhang_deg=round(tilt, 3), boss_bed_y=round(min(q[0] for q in f['boss']), 3), to_rib_mm=round(to_rib, 3),
                  to_groove_mm=round(min(c.y for c in mouth) - max(c.y for c in gr), 3) if mouth and gr else None,
                  groove_to_insert_mm=round(min(groove_bvh.find_nearest(c)[3] for c in ins_pts), 3),
                  insert_proud_if_flush_mm=round(proud, 3),
                  to_seam_face_mm=round(min(seam_face_bvh.find_nearest(c)[3] for c, _ in rim), 3),
                  to_stripe_mm=round(min(stripe_bvh.find_nearest(c)[3] for c, _ in rim), 2) if stripe_bvh else None, **relief, **key)
        screws.append(sc)
        for k_, lo in (('insert_wall_mm', HOLE_WALL_MIN), ('to_rib_mm', 2.0), ('to_groove_mm', 1.5), ('to_seam_face_mm', 1.5),
                       ('to_stripe_mm', 3.0), ('past_end_mm', HOLE_WALL_MIN), ('bore_relief_mm', 0.4), ('relief_to_csk_mm', 2.0),
                       ('pull_home', 0.2), ('seat_wall_mm', SEAM_SEAT_WALL), ('key_clear_mm', SEAM_KEY_REACH), ('key_to_cable_mm', SEAM_KEY_CABLE),
                       ('key_handle_room_mm', SEAM_KEY_HANDLE_R)):
            if sc[k_] is None or sc[k_] < lo:
                problems.append('screw %s: %s %s (%s wanted)' % (f['az'], k_, sc[k_], lo))
        if not 0.0 <= sc['flush_min_mm'] <= 0.6 or sc['pocket_depth_mm'] > 10.0 or not through or sc['boss_overhang_deg'] > 45.0 or abs(depth - HOLE_DEPTH) > 0.05:
            problems.append('screw %s: %s' % (f['az'], sc))
    for b in ribs:
        b.free()
    under_all = min([under] + [s['groove_to_insert_mm'] for s in screws])
    # ---- the socket's lead-in chamfer, on the head: where the bore ends, the chamfer's edge on the seam plane
    bore_end = max(c.y for c in hv if abs(rad(c) - SOCKET_R) < 0.01 and c.y > SOCKET_Y0 + 1.0)
    edge = [rad(c) for c in hv if abs(c.y - ys) < 1e-3 and abs(rad(c) - SOCKET_R - layout.SOCKET_LEAD['depth']) < 0.05]
    # the seam face that is left between the chamfer's edge and the outside, and the chamfer's start from the screws' openings in the
    # bore (their rearmost point there: the bore relief's rim, T3-c10)
    outer = [rad(c) for c in hv if abs(c.y - ys) < 1e-3 and abs(rad(c) - ro) < 0.05]
    hole_rear = []
    for f in SEAM_SCREWS:
        O = Vector((0.0, f['relief_y'], Z4))
        on = [c.y for c in hv if abs(rad(c) - SOCKET_R) < 0.02 and ((c - O) - f['V'] * (c - O).dot(f['V'])).length < f['relief_r'] + 0.3]
        if len(on) < 12:
            raise RuntimeError('seam screw %s: %d vertices where its bore relief meets the bore' % (f['az'], len(on)))
        hole_rear.append(max(on))
    lead = dict(axial_mm=round(ys - bore_end, 3), depth_mm=round(sum(edge) / len(edge) - SOCKET_R, 3),
                angle_deg=round(math.degrees(math.atan2(sum(edge) / len(edge) - SOCKET_R, ys - bore_end)), 2),
                seam_face_mm=round(min(outer) - max(edge), 3), to_screw_holes_mm=round(bore_end - max(hole_rear), 3))
    # ---- the tail's seam ring: the face that faces the bed (-Y) on the seam plane, printed on supports
    ring = [rad(tail.data.vertices[i].co) for p_ in tail.data.polygons if p_.normal.y < -0.99
            and all(abs(tail.data.vertices[i].co.y - ys) < 1e-3 for i in p_.vertices) for i in p_.vertices]
    # ---- the seam held all round (owner 2026-12-23; lessons 2026-12-23): the largest angle between neighbouring screws as built
    gap = layout.seam_largest_gap([sc['az_on_mesh_deg'] for sc in screws])  # the countersinks as found on the mesh
    if gap > layout.SEAM_GAP_MAX:
        problems.append('%.1f degrees of seam between neighbouring screws (%g at most)' % (gap, layout.SEAM_GAP_MAX))
    rep = dict(outer_step_mm=round(step, 3), outer_step_rays=n_step, outer_step_skipped_deg=[round(180.0 - skip, 1), round(180.0 + skip, 1)],
               outer_step_skipped_under_deg=[round(-skip_under, 1), round(skip_under, 1)],
               under_groove_mm=round(under_all, 3), under_groove_radial_mm=round(under, 3), groove=groove, socket_lead=lead,
               oring=dict(g, stretch=round((g['groove_d'] - g['id']) / g['id'], 4),
                          gland={str(e): {k_: round(v_, 4) for k_, v_ in layout.oring_gland(2 * SOCKET_R, g['cs'], g['groove_d'], g['groove_w'], e).items()}
                                 for e in (-0.2, 0.0, 0.2)}),
               screws=len(screws), screw_list=screws, tail_seam_ring_overhang_mm=round(max(ring) - min(ring), 3) if ring else None,
               largest_gap_deg=round(gap, 2), largest_gap_max_deg=layout.SEAM_GAP_MAX,
               key=dict(width_mm=SEAM_KEY_W, reach_mm=SEAM_KEY_REACH, to_cable_min_mm=SEAM_KEY_CABLE, ray_cap_mm=2 * SEAM_KEY_REACH,
                        handle_from_mm=SEAM_KEY_HANDLE_FROM, handle_r_mm=SEAM_KEY_HANDLE_R),
               csk=dict(head_d_mm=2 * SEAM_CSK_R, angle_deg=90.0, clearance_d_mm=2 * SEAM_HOLE_R, pocket_d_mm=2 * SEAM_POCKET_R, lean_deg=layout.SEAM_LEAN_DEG,
                        standard='ISO 10642 M4'),
               insert=dict(hole_d_mm=2 * HOLE_R, depth_mm=HOLE_DEPTH, od_mm=INSERT_OD), sweep_mm=SEAM_SWEEP)
    if step > 0.2:
        problems.append('outer step %.3f mm' % step)
    if under_all < 3.0:
        problems.append('%.2f mm of plastic under the groove (3 wanted)' % under_all)
    if groove['front_lip_mm'] < 1.5:
        problems.append('the spigot\'s land ahead of the groove is %.2f mm (1.5 wanted)' % groove['front_lip_mm'])
    if lead['axial_mm'] < 4.5:
        problems.append('the lead-in chamfer is %.2f mm long (4.5 wanted at 15 degrees)' % lead['axial_mm'])
    if lead['seam_face_mm'] < 5.0 or lead['to_screw_holes_mm'] < 1.5:
        problems.append('the lead-in leaves %.2f mm of seam face (5 wanted) and starts %.2f mm behind the screws\' holes (1.5 wanted)'
                        % (lead['seam_face_mm'], lead['to_screw_holes_mm']))
    if problems:
        raise RuntimeError('seam: ' + '; '.join(problems))
    return rep


# ============================== the bubble's air and the head's balance (plan Task 8, design §14) ==============================
# The hardware: the gel pads, and the four studs with their inserts, washers and nuts. Plan Task 8 counted them as one lump, 0.15 kg with
# 6 pads, at Y 0; the studs stand at Y 0 and 90 (layout.STUDS) and the pads where layout.PADS has them, so each kind sits at its parts'
# own centre (Task 6, coordinator's fix). A pad is silicone gel 2 mm thick (PAD_T) at about 1.1 g/cm3, its mass its outline's area
# times that: a 32 x 26 oval 1.44 g, the bean 4.20 g (Q head, plan Task 6: seven pads, 12.8 g). The stud sets keep the plan's lump less
# its six TL v2 pads (32 x 25 ovals, 1.38 g each): 35.4 g each; the design gives their sizes, not their masses.
GEL_KG_MM3 = 1.1e-6
STUD_SET_KG = (0.15 - 6 * pi / 4 * 32.0 * 25.0 * layout.PAD_T * GEL_KG_MM3) / 4


def pads_kg():
    """the seven pads' mass: their outlines' area times PAD_T of gel"""
    return layout.pads_area_centre()[0] * layout.PAD_T * GEL_KG_MM3


HARDWARE_KG = len(layout.STUDS) * STUD_SET_KG + pads_kg()     # follows layout.PADS (0.1545 kg with the seven)


def hardware_items():
    """the pads and the stud sets as two mass items, each at its parts' centre (x, y, z): the pads at their outlines' area centre on
    the floor face (layout.FLOOR_Z); a stud set on the floor face, between the box top and the plate's top, where its nut stack sits
    over the insert and the stud in the box"""
    _, cx, cy = layout.pads_area_centre()
    studs = [(x, y, layout.FLOOR_Z) for (x, y) in layout.STUDS]
    centre = lambda pts: [sum(q[i] for q in pts) / len(pts) for i in range(3)]
    return [('%d gel pads' % len(layout.PADS), pads_kg(), cx, cy, layout.FLOOR_Z),
            ('%d studs with their inserts, washers and nuts' % len(studs), len(studs) * STUD_SET_KG, *centre(studs))]


def head_inner_outline():
    """(y, r) of the bubble's wall inside the head, from the seat face to the socket's front face (the tail's air runs on from
    there, inside its spigot): the seat's round, then the bubble"""
    pts = list(seat_round())
    y = bulb_y0()
    while y < SOCKET_Y0 - 0.5:
        pts.append((y, bubble.inner_r(y))); y += 1.0
    pts.append((SOCKET_Y0, bubble.inner_r(SOCKET_Y0)))
    return pts


def clipped_disc(r, h):
    """area of a disc of radius r cut flat h below its centre"""
    a = pi * r * r
    if r > h:
        a -= r * r * math.acos(h / r) - h * sqrt(r * r - h * h)
    return a


def head_area(y, pts):
    """the bubble's cross-section inside the head at y: the inner outline pts' disc, cut flat at the inner floor"""
    return clipped_disc(float(np.interp(y, [p[0] for p in pts], [p[1] for p in pts])), layout.FLOOR_IN_DROP)


def air_shells(air, cutters, parts):
    """the air solid less the cutters (used up) and less the parts' plastic (kept): the volume of each shell left, largest first. The
    solid is removed"""
    for c in cutters:
        boolean(air, c, 'DIFFERENCE')
    for p in parts:
        boolean(air, p, 'DIFFERENCE', keep_tool=True)
    bm = bmesh.new(); bm.from_mesh(air.data)
    shells, seen = [], set()
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, sh = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop(); sh.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        shells.append(_shell_volume(sh))
    bm.free()
    me = air.data; bpy.data.objects.remove(air); bpy.data.meshes.remove(me)
    return sorted(shells, reverse=True)


def bubble_volume(head, tail):
    """the bubble's air: the head's part twice, as the integral of head_area (gross) and as the air solid less the head's plastic,
    largest shell only (the cage, the wool holders and the scoops' walls are not air; the cable bosses stop 0.5 mm into the wall, and
    their bores, sealed in use, add the 0.5 mm the solid reaches into them, about 0.03 cm3 each); the tail's the same way, from
    the socket's front face on inside the spigot, its gross from check_tail (tail_air_l) and its air solid less the tail's and the
    head's plastic (the seam's six insert bosses, and the ribs' legs, which stand in the spigot's bore); less the driver; and the
    SICA's Qtc and Fc in it. Each air solid reaches 0.5 mm into the wall (no surface shared with the plastic: booleans on coincident
    faces are fragile); where something cuts through the wall from outside, that 0.5 mm would leave a sliver of outside air in the
    solid, so it is cut back first: at each scoop to the middle of the scoop's wall, round each insert's hole to 0.5 mm into the
    plastic round it (Task 6 ruling 1: one shell each)"""
    pts = head_inner_outline()
    dy, gross, y = 0.1, 0.0, Y_SEAT + 0.05
    while y < SOCKET_Y0:
        gross += head_area(y, pts) * dy; y += dy
    # the head's air solid's two end faces stand END in from the seat face and the socket's front face, the tail's from the socket's
    # front face (a face of both parts); those thin slabs are added back by their area (the ribs' 3 mm plates crossing them, under
    # 0.2 cm3, are not taken off)
    y0, y1, END = Y_SEAT + 0.3, SOCKET_Y0 - 0.3, 0.3
    rr_ = lambda yy: float(np.interp(yy, [q[0] for q in pts], [q[1] for q in pts]))
    prof = ([(y0, 0.0, 'ax'), (y0, rr_(y0), 'in')] + [(yy, rr, 'in') for (yy, rr) in pts if y0 < yy < y1] +
            [(y1, rr_(y1), 'in'), (y1, 0.0, 'ax')])
    rho = lambda yy, rr, kind, th: rr if kind == 'ax' else min(rr + 0.5, hit_plane(th, layout.FLOOR_IN_DROP + 0.5))
    air = revolve_mesh('bubble_air', prof, Z4, -1.0, rho)
    drop_loose(air)
    v_solid = volume(air)
    xf, y_front = layout.scoop_face_x(), min(y_ for _, y_ in layout.STUDS)
    scoop_backs = [scoop_piece('air_scoop%d' % k, copysign(1.0, x), xf, y_, WALL / 2, layout.FLOOR_Z)
                   for k, (x, y_) in enumerate(layout.STUDS) if y_ == y_front]
    shells = air_shells(air, scoop_backs, (head,))
    head_l = (shells[0] + END * (head_area(Y_SEAT, pts) + head_area(SOCKET_Y0, pts))) / 1e6
    # the tail: its inside (tail_inner_r) from END behind the socket's front face to past its 45-degree inner point
    ty0, y_in = SOCKET_Y0 + END, bubble.tip()['inner_end_y']
    ys = sorted(set([float(v) for v in np.arange(math.ceil(ty0), y_in, TAIL_STEP)] + [layout.Y_SEAM, tail_bore_end_y()]))
    tprof = ([(ty0, 0.0, 'ax'), (ty0, tail_inner_r(ty0), 'in')] + [(yy, tail_inner_r(yy), 'in') for yy in ys if ty0 < yy < y_in] +
             [(y_in + 0.5 * sqrt(2.0), 0.0, 'ax')])
    tair = revolve_mesh('tail_air', tprof, Z4, -1.0, lambda yy, rr, kind, th: rr if kind == 'ax' else rr + 0.5)
    drop_loose(tair)
    holes = [tilted_cylinder('air_insert%d' % k, f['P'], f['a'], f['W'], f['p'], HOLE_R + 0.5, f['t_spigot'] - 3.0, f['t_end'] + 0.5,
                             n=SEAM_N) for k, f in enumerate(SEAM_SCREWS)]
    tshells = air_shells(tair, holes, (tail, head))
    tail_gross = tail_air_l()
    tail_l = (tshells[0] + END * pi * SPIGOT_R_IN ** 2) / 1e6
    driver_l = layout.SICA['displacement_l']
    net = head_l + tail_l - driver_l
    return dict(head_gross_l=round(gross / 1e6, 3), head_solid_l=round(v_solid / 1e6, 3), head_l=round(head_l, 3),
                inside_head_not_air_l=round(gross / 1e6 - head_l, 3), shells=len(shells),
                tail_gross_l=round(tail_gross, 3), tail_l=round(tail_l, 3), inside_tail_not_air_l=round(tail_gross - tail_l, 4),
                tail_shells=len(tshells), driver_l=driver_l, net_l=round(net, 3), qtc=round(layout.qtc(net), 4),
                fc_hz=round(layout.fc(net), 2), sica=dict(layout.SICA),
                inner_yr=[[round(yy, 3), round(rr, 3)] for (yy, rr) in pts])   # for the audit's rays


def _shell_volume(faces):
    """signed volume of a closed shell of bmesh faces (fan triangles from each face's first corner)"""
    v = 0.0
    for f in faces:
        c = [l.vert.co for l in f.loops]
        for i in range(1, len(c) - 1):
            v += c[0].dot(c[i].cross(c[i + 1])) / 6.0
    return v


# ============================== ring (2026-12-17) ==============================
# A separate ring carries the ES curve from the top edge of the driver's frame (es.R_S) to the seam (es.R_SEAM) and hides the
# driver's 6 screws. It rests on the flange and on the head's ledge. Three keys on the head's seam wall, unevenly spaced, let it in
# one way only; a thin bed of neutral silicone on the ledge and on the flange between the screws keeps it and stops it buzzing
# (head/README, step 7). It prints on its back, every edge of the back chamfered (check_ring_back).
KEY_AZ = (0.0, 100.0, 230.0)     # deg from "towards body", as HOLE_AZ
KEY_W, KEY_DEPTH = 6.0, 3.0      # across, and in from the seam wall
# Q head: the ring is flat and only qp.z_ring() (3.065) thick, too thin for a blind slot with a roof over a key that still stands 1 mm
# taller than the screw heads (1.5): the slots run through the ring and the keys rise to KEY_BELOW_FACE under its face
KEY_BELOW_FACE = 0.1             # so the key's top and the head's flat face (it runs on from the seam) do not meet in one plane
KEY_LEAD = 0.5                   # 45-degree lead-in on each key's top corners
RING_PLAY = 0.2                  # on the seam radius and round each key
RING_MARK_AZ, RING_MARK_W, RING_MARK_D = 15.0, 1.0, 0.5    # a groove on the ring's rim and one in the seam wall, beside key 0
RING_N = 360                     # straight pieces round the ring
RING_REPORT = {}


def ring_slot_dims():
    """slot over each key, through the ring from its back to its face: inner radius, half width; and the key's top above the driver's
    front plane, KEY_BELOW_FACE under the flat ring's face"""
    return dict(r_in=es.R_SEAM - KEY_DEPTH - RING_PLAY, half=KEY_W / 2 + RING_PLAY, key_top=qp.z_ring() - KEY_BELOW_FACE)


def az_frame(az, r=0.0):
    """azimuth az (deg from towards the body, as HOLE_AZ): point at radius r on the driver's front plane, radial unit, unit round the axis"""
    a = radians(az)
    er, ec = Vector((sin(a), 0.0, -cos(a))), Vector((cos(a), 0.0, sin(a)))
    return Vector((0.0, RECESS_FRONT, Z4)) + er * r, er, ec


def ring_screws():
    """the driver's 6 screw heads on its flange (es.SCREW), for the fit checks only"""
    out = []
    for k, az in enumerate(HOLE_AZ):
        c, er, ec = az_frame(az, HOLE_PCR)
        d = es.SCREW['d'] / 2
        out.append(sweep_mesh('screwhead%d' % k, [[tuple(c + Vector((0.0, -h, 0.0)) + er * (d * cos(2 * pi * i / 32)) + ec * (d * sin(2 * pi * i / 32)))
                                                   for i in range(32)] for h in (0.0, es.SCREW['h'])]))
    return out


def ring_bvh(ring, rot=0.0, lift=0.0):
    """the ring's BVH turned by rot degrees about the axis and moved lift mm forward"""
    a = radians(rot)
    bm = bmesh.new(); bm.from_mesh(ring.data)
    for v in bm.verts:
        x, z = v.co.x, v.co.z - Z4
        v.co.x, v.co.z, v.co.y = x * cos(a) - z * sin(a), Z4 + z * cos(a) + x * sin(a), v.co.y - lift
    t = BVHTree.FromBMesh(bm); bm.free()
    return t


def build_ring(head):
    """CH_Ring, revolved: lip at es.R_S from the flange up to the flat face (Q head: at qp.ring_y), the face out to the seam less the
    play, the outer wall down to the driver's front plane, the back face on the flange and the ledge. Then 6 pockets over the screw
    heads, 3 slots over the head's keys, the keys on the head's seam wall, and a mark on both. Returns the ring."""
    ro, cb = es.R_SEAM - RING_PLAY, es.BACK_CHAMFER
    if qp.z_ring() < cb + 0.5:
        raise RuntimeError('ring: the lip is only %.2f mm tall, too little for its %.1f mm chamfer' % (qp.z_ring(), cb))
    prof = [(RECESS_FRONT - cb, es.R_S, 'x'), (RECESS_FRONT, es.R_S + cb, 'x'), (RECESS_FRONT, ro - cb, 'x'), (RECESS_FRONT - cb, ro, 'x'),
            (qp.ring_y(), ro, 'f'), (qp.ring_y(), es.R_S, 'f')]              # back edges chamfered: the first layers spread
    ring = revolve_mesh('CH_Ring', prof, Z4, -1.0, thetas=[2 * pi * k / RING_N for k in range(RING_N)])
    if volume(ring) <= 0.0:
        raise RuntimeError('ring: the revolved outline is inside out')
    up = Vector((0.0, -1.0, 0.0))                 # "height": forward, out of the driver's front plane
    rad = es.POCKET['d'] / 2 / cos(pi / 48)       # 48 sides drawn round the circle, so the pocket is never smaller than its diameter
    for k, az in enumerate(HOLE_AZ):
        c, er, ec = az_frame(az, HOLE_PCR)
        rings = [[(c.x + q * cos(2 * pi * i / 48), y, c.z + q * sin(2 * pi * i / 48)) for i in range(48)]
                 for y, q in ((RECESS_FRONT - es.POCKET['depth'], rad), (RECESS_FRONT - cb, rad), (RECESS_FRONT + 1.0, rad + cb + 1.0))]
        boolean(ring, sweep_mesh('ringpocket%d' % k, rings), 'DIFFERENCE')        # 45-degree mouth
    d = ring_slot_dims()
    r_out = es.R_SEAM + 1.0
    for k, az in enumerate(KEY_AZ):
        c, er, ec = az_frame(az, (d['r_in'] + r_out) / 2)
        h = d['half']
        slot = [(-h - cb - 1.0, -1.0), (h + cb + 1.0, -1.0), (h, cb), (h, d['key_top'] + 1.0), (-h, d['key_top'] + 1.0), (-h, cb)]
        boolean(ring, plate_mesh('ringslot%d' % k, slot, c, ec, up, er, r_out - d['r_in']), 'DIFFERENCE')
        c0, er, ec = az_frame(az, d['r_in'])     # the slot's inner end gets the same 45-degree mouth
        boolean(ring, plate_mesh('ringslotend%d' % k, [(-cb - 1.0, -1.0), (1.0, -1.0), (1.0, cb), (0.0, cb)], c0, er, up, ec, 2 * (h + cb)), 'DIFFERENCE')
        c, er, ec = az_frame(az, es.R_SEAM - KEY_DEPTH / 2 + 0.25)
        h, t = KEY_W / 2, d['key_top']
        key = [(-h, -1.0), (h, -1.0), (h, t - KEY_LEAD), (h - KEY_LEAD, t), (-h + KEY_LEAD, t), (-h, t - KEY_LEAD)]
        boolean(head, plate_mesh('ringkey%d' % k, key, c, ec, up, er, KEY_DEPTH + 0.5), 'UNION')    # 0.5 into the seam wall
    RING_REPORT['marks'] = []                     # grooves on purpose: the audit leaves them out of its surface check
    for ob, r0, r1 in ((ring, ro - 2.3, ro - 0.5), (head, es.R_SEAM + 0.5, es.R_SEAM + 2.5)):
        RING_REPORT['marks'].append(dict(part=ob.name, az=RING_MARK_AZ, w=RING_MARK_W, depth=RING_MARK_D, r=[round(r0, 2), round(r1, 2)]))
        c, er, ec = az_frame(RING_MARK_AZ)
        zr = qp.z_ring()
        mark = [(r0, zr - RING_MARK_D), (r1, zr - RING_MARK_D), (r1, zr + 3.0), (r0, zr + 3.0)]
        boolean(ob, plate_mesh('ringmark', mark, c, er, up, -ec, RING_MARK_W), 'DIFFERENCE')
    ring.color = (0.75, 0.75, 0.8, 1.0)
    return ring


def check_ring_back(ring):
    """the ring prints on its back, and the first layers spread on the bed: every edge of the back (inner lip, outer rim, the
    pockets' and the slots' mouths) is chamfered es.BACK_CHAMFER at 45 degrees. Rays 0.05 mm in front of the back find each
    edge cut back by the chamfer, and the plastic between a pocket and the lip there is at least es.LIP_WALL_MIN."""
    t, c, y0 = part_bvh(ring), es.BACK_CHAMFER, RECESS_FRONT - 0.05
    want, tol = c - 0.05, 0.1                     # the chamfer's width 0.05 mm in front of the back, and the facets' error
    ro, d = es.R_SEAM - RING_PLAY, ring_slot_dims()
    rad = es.POCKET['d'] / 2

    def hit(o, v):
        # 1 um to the side: a ray exactly along a vertex line of the revolve (az 90 with the 5.5's pockets) slips between
        # its triangles (seen 2026-12-19: no hit at 90, 61.85 mm with the offset, as at the other five)
        o = Vector((o.x, y0, o.z)) + Vector((v.z, 0.0, -v.x)) * 1e-3
        h = t.ray_cast(o, v, 300.0)
        if h[0] is None:
            raise RuntimeError('ring back: a ray from %s along %s found no plastic' % (tuple(round(q, 1) for q in o), tuple(round(q, 3) for q in v)))
        return h[3]
    lip, mouth, walls, outer, sides, ends = [], [], [], [], [], []
    for az in HOLE_AZ:
        o, er, ec = az_frame(az)
        r_lip = hit(o, er); lip.append(r_lip - es.R_S)
        o, er, ec = az_frame(az, HOLE_PCR)
        ds = [hit(o, er * cos(2 * pi * i / 8) + ec * sin(2 * pi * i / 8)) for i in range(8)]
        mouth.append(min(ds) - rad)
        walls.append(HOLE_PCR - ds[4] - r_lip)    # direction 4 points to the axis
    for az in (45.0, 135.0, 195.0, 315.0):        # clear of the slots (0, 100, 230) and the mark (15)
        o, er, ec = az_frame(az, ro + 5.0)
        outer.append(ro - (ro + 5.0 - hit(o, -er)))
    for az in KEY_AZ:
        o, er, ec = az_frame(az, (d['r_in'] + ro) / 2)
        sides += [hit(o, ec) - d['half'], hit(o, -ec) - d['half']]
        ends.append(d['r_in'] - ((d['r_in'] + ro) / 2 - hit(o, -er)))
    got = dict(inner_lip=min(lip), pocket_mouths=min(mouth), outer_rim=min(outer), slot_sides=min(sides), slot_ends=min(ends))
    short = {k: round(v, 3) for k, v in got.items() if v < want - tol}
    if short:
        raise RuntimeError('ring back: edges not chamfered %.2f mm: %s' % (c, short))
    wall = min(walls)
    if wall < es.LIP_WALL_MIN:
        raise RuntimeError('ring back: only %.2f mm between a screw pocket and the inner lip (%.1f needed)' % (wall, es.LIP_WALL_MIN))
    return dict(chamfer_mm=c, chamfer_found_mm=dict((k, round(v, 3)) for k, v in got.items()), pocket_to_lip_wall_mm=round(wall, 3))


def check_ring(head, ring):
    """the ring against the head and the driver: seam step, plastic over the screw pockets, one way in, keys engaged before the
    pockets reach the screws, the seam with the ring 0.2 mm over or under size, the surround, its mass"""
    if ring is None:
        raise RuntimeError('ring missing')
    d = ring_slot_dims()
    rb, hb = part_bvh(ring), part_bvh(head)

    def in_slot(k, r):                            # the slots run through the ring (Q head): no ring there, the head's key shows
        return any(abs((k - az + 180.0) % 360.0 - 180.0) * pi / 180.0 * r < d['half'] + 0.3 for az in KEY_AZ)
    # seam step, every degree but in the slots: the ring's surface at its edge against the head's just outside the gap
    step, skipped = 0.0, []
    for k in range(360):
        if in_slot(k, es.R_SEAM - RING_PLAY - 0.05):
            skipped.append(k)
            continue
        p_r, er, _ = az_frame(k, es.R_SEAM - RING_PLAY - 0.05)
        p_h = Vector((p_r.x, p_r.y, p_r.z)) + er * (RING_PLAY + 0.1)
        a, b = rb.ray_cast(p_r - Vector((0.0, 60.0, 0.0)), Vector((0.0, 1.0, 0.0)), 80.0), hb.ray_cast(p_h - Vector((0.0, 60.0, 0.0)), Vector((0.0, 1.0, 0.0)), 80.0)
        if a[0] is None or b[0] is None:
            raise RuntimeError('ring: no surface at the seam at %d deg' % k)
        step = max(step, abs(a[0].y - b[0].y))
    if step > 0.3:
        raise RuntimeError('ring: the seam steps %.2f mm (0.3 allowed)' % step)
    # plastic over the screw pockets, square to the surface: from the pockets' ceilings to the ring's front faces
    bm = bmesh.new(); bm.from_mesh(ring.data)
    front = [f for f in bm.faces if f.normal.y < -0.3 and es.R_S + 0.3 < hypot(f.calc_center_median().x, f.calc_center_median().z - Z4) < es.R_SEAM - RING_PLAY - 0.3]
    ceil = {v.index: v.co.copy() for f in bm.faces if f.normal.y > 0.99 and f.calc_center_median().y < RECESS_FRONT - 0.5 for v in f.verts}
    fb = bmesh.new()
    vm = {}
    for f in front:
        fb.faces.new([vm.setdefault(v.index, fb.verts.new(v.co)) for v in f.verts])
    ft = BVHTree.FromBMesh(fb); fb.free(); bm.free()
    if len(ceil) < len(HOLE_AZ) * 48:
        raise RuntimeError('ring: found %d pocket ceiling corners, %d x 48 expected' % (len(ceil), len(HOLE_AZ)))
    cover = min(ft.find_nearest(p)[3] for p in ceil.values())          # flat ceiling under a gentle slope: thinnest at a corner
    if cover < es.COVER_MIN:
        raise RuntimeError('ring: only %.2f mm of plastic over a screw (%.1f needed)' % (cover, es.COVER_MIN))
    # one way in: turned to each angle, lifted 0.05 mm off the ledge, does it run into a key or a screw head?
    screws = ring_screws()
    sb = [part_bvh(o) for o in screws]
    for o in screws:
        bpy.data.objects.remove(o, do_unlink=True)
    fits = []
    tried = (0.0, 1.0, -1.0, 60.0, 90.0, 120.0, 180.0, 240.0, 270.0, 300.0)    # every turn that brings the 6 pockets over the screws
    for rot in tried:
        t = ring_bvh(ring, rot, 0.05)
        if not t.overlap(hb) and not any(t.overlap(o) for o in sb):
            fits.append(rot)
    if fits != [0.0]:
        raise RuntimeError('ring: it fits at %s degrees, only 0 wanted' % fits)
    # the keys engage before the ring's pockets reach the screw heads
    tops = []
    for az in KEY_AZ:
        c, er, ec = az_frame(az, es.R_SEAM - KEY_DEPTH / 2)
        h = hb.ray_cast(c - Vector((0.0, 40.0, 0.0)), Vector((0.0, 1.0, 0.0)), 60.0)
        if h[0] is None or not (RECESS_FRONT - 20.0 < h[0].y < RECESS_FRONT - 0.5):
            raise RuntimeError('ring: no key at %.0f degrees' % az)
        tops.append(RECESS_FRONT - h[0].y)
    engage = min(tops) - es.SCREW['h']
    if engage < 1.0:
        raise RuntimeError('ring: the keys engage only %.2f mm before the screws (1.0 wanted)' % engage)
    # printed 0.2 mm too big across (0.1 on the radius): still goes in at 0 degrees; 0.2 too small: the seam steps at most 0.3 mm
    def scaled(dr):
        f = (es.R_SEAM - RING_PLAY + dr) / (es.R_SEAM - RING_PLAY)
        bm = bmesh.new(); bm.from_mesh(ring.data)
        for v in bm.verts:
            v.co.x, v.co.z, v.co.y = v.co.x * f, Z4 + (v.co.z - Z4) * f, v.co.y - 0.05
        t = BVHTree.FromBMesh(bm); bm.free()
        return t
    big_in = not scaled(0.1).overlap(hb) and not any(scaled(0.1).overlap(o) for o in sb)
    small = scaled(-0.1)
    tight = 0.0
    for k in range(360):
        if in_slot(k, es.R_SEAM - RING_PLAY - 0.15):
            continue
        p_r, er, _ = az_frame(k, es.R_SEAM - RING_PLAY - 0.15)
        a, b = small.ray_cast(p_r - Vector((0.0, 60.0, 0.0)), Vector((0.0, 1.0, 0.0)), 80.0), hb.ray_cast(p_r + er * (RING_PLAY + 0.25) - Vector((0.0, 60.0, 0.0)), Vector((0.0, 1.0, 0.0)), 80.0)
        tight = max(tight, abs(a[0].y + 0.05 - b[0].y))
    plus_minus = big_in and tight <= 0.3
    if not plus_minus:
        raise RuntimeError('ring: 0.2 mm too big it goes in: %s; 0.2 mm too small the seam steps %.2f mm' % (big_in, tight))
    guard = bpy.data.objects.get('CH_Guard')
    if guard is None:
        raise RuntimeError('ring: build the guard first, it stands in front of the ring')
    gclear = min(rb.find_nearest(v.co)[3] for v in guard.data.vertices)
    if gclear < 0.15:                             # as for the head (build_guard)
        raise RuntimeError('ring: the guard comes within %.2f mm of it' % gclear)
    # the surround: nothing of the ring inside the frame's edge
    inner = min(hypot(v.co.x, v.co.z - Z4) for v in ring.data.vertices)
    if inner < es.R_S - 0.01:
        raise RuntimeError('ring: reaches r %.2f, inside the frame edge %.1f' % (inner, es.R_S))
    back = check_ring_back(ring)
    return dict(seam_step_mm=round(step, 3), seam_step_skipped_in_slots_deg=skipped, pocket_cover_mm=round(cover, 3), fits_at_deg=fits, tried_at_deg=list(tried),
                key_engage_before_pockets_mm=round(engage, 2), key_top_mm=round(min(tops), 2), slot=dict((k, round(v, 2)) for k, v in d.items()),
                fit_at_plus_minus_0_2=plus_minus, seam_step_at_minus_0_2_mm=round(tight, 3), inner_r=round(inner, 2), guard_clear_mm=round(gclear, 2),
                back=back, mass_g=round(volume(ring) * PETG * 1000.0, 1))


def hull_object(name, pts):
    bm = bmesh.new()
    for c in pts:
        bm.verts.new(c)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    junk = list({e for e in r['geom_interior'] + r['geom_unused'] if isinstance(e, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(bm, geom=junk, context='VERTS')
    return new_object(name, bm)


def build_guard(head):
    """the driver protector, in place on Q's front. Printed with its front face on the bed (print-up = +y), so
    every face that looks towards the front must rise at 45 degrees or steeper and nothing may start in the air; checked.
    Raises if it touches the head, comes nearer the driver than GUARD_CLEAR, or a foot has no lip in front of its magnet, no room for
    the magnet behind the lip or no way in from behind.
    Returns the guard, its report and its seats (frame, foot face, magnet face, arm end); makes the plugs that close the feet
    (guard_plugs)."""
    H, W = GUARD_ARM_H, GUARD_ARM_W
    yf = RECESS_FRONT - GUARD_CLEAR - H           # front face: the bed
    sec = [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, H - 2.5), (W / 2 - 1.2, H), (-W / 2 + 1.2, H), (-W / 2, H - 2.5)]   # (round the axis, depth)
    ax = Vector((0.0, 0.0, Z4))
    guard = sweep_mesh('CH_Guard', [[(GUARD_HUB_R * q * cos(2 * pi * k / 24), yf + dy, Z4 + GUARD_HUB_R * q * sin(2 * pi * k / 24))
                                      for k in range(24)] for dy, q in ((0.0, 1.0), (H - 2.5, 1.0), (H, 0.8))])
    rf, rp, feet, steep, seats = GUARD_FOOT_D / 2, MAG_POCKET_D / 2, [], 90.0, []
    for i, az in enumerate(GUARD_AZ):
        fr = guard_frame(az); P, n, t, ec, er = fr
        rim = seat_extremes(fr, rf)[1] + GUARD_FACE_GAP   # the foot's face, resting on the highest points of Q's front under it
        face, back = rim + GUARD_LIP_T, rim + GUARD_FOOT_T   # the magnet's face, behind the lip; the foot's back
        puck = [P + n * o + t * (rf * cos(2 * pi * k / 40)) + ec * (rf * sin(2 * pi * k / 40)) for o in (rim, back) for k in range(40)]
        low = min(puck, key=lambda c: c.y)        # the foot's corner nearest the bed
        r_end = hypot(low.x, low.z - Z4) - 0.8 * (low.y - yf)
        pad = [ax + er * r + ec * c + Vector((0.0, yf + d, 0.0)) for r in (r_end - GUARD_PAD[1], r_end)
               for c in (-GUARD_PAD[0] / 2, GUARD_PAD[0] / 2) for d in (0.0, 1.0)]
        ring = [t * cos(2 * pi * k / 40) + ec * sin(2 * pi * k / 40) for k in range(40)]   # the foot's tube, along its pocket down to the bed,
        bed = [P + u * rf + n * ((yf - (P + u * rf).y) / n.y) for u in ring]   # so the pocket comes out on the bed and no sliver of it starts in the air
        foot = hull_object('guardfoot%d' % i, puck + pad + bed)
        for f in foot.data.polygons:              # printed front face down: no face may hang flatter than 45 degrees
            if f.normal.y < -1e-4 and max(foot.data.vertices[v].co.y for v in f.vertices) > yf + 1e-3:
                steep = min(steep, math.degrees(math.acos(min(1.0, -f.normal.y))))
        a = math.radians(GUARD_SEAT_SLOPE)        # the lip's underside: its face looks into the pocket, n cos a - (radial) sin a
        under = min(math.degrees(math.acos(min(1.0, -g.y))) for g in
                    (n * cos(a) - (t * cos(2 * pi * k / 360) + ec * sin(2 * pi * k / 360)) * sin(a) for k in range(360)) if g.y < -1e-4)
        if under < 44.5:
            raise RuntimeError('guard foot %d: the lip under its magnet hangs at %.1f degrees from level in print' % (i, under))
        steep = min(steep, under)
        boolean(guard, foot, 'UNION')
        arm = sweep_mesh('guardarm%d' % i, [[tuple(ax + er * r + ec * c + Vector((0.0, yf + d, 0.0))) for (c, d) in sec] for r in (1.0, r_end)])
        boolean(guard, arm, 'UNION')
        seats.append((fr, rim, face, r_end))
        feet.append(dict(azimuth_deg=az, seat_r=round(hypot(P.x, P.z - Z4), 4), foot_face_above_tangent_plane_mm=round(rim, 2),
                         arm_end_r=round(r_end, 1)))
    if steep < 44.5:
        raise RuntimeError('guard: a foot hangs at %.1f degrees from level in print' % steep)
    whole = bpy.data.objects.new('guard_whole', guard.data.copy()); bpy.context.scene.collection.objects.link(whole)
    plugs = guard_plugs(whole, seats[0])          # the four seats are alike (on Q's four gaps, 90 degrees apart; Q repeats every 90)
    bpy.data.objects.remove(whole)
    ts = math.tan(math.radians(GUARD_SEAT_SLOPE))
    for i, (fr, rim, face, _) in enumerate(seats):   # the lip's opening, the cone under it, then the pocket right through the foot
        P, n, t, ec, er = fr
        top = face - (MAG_D - GUARD_LIP_D) / 2 * ts   # the cone meets the magnet's edge exactly at its face
        prof = [(rim - 3.0, GUARD_LIP_D / 2), (top, GUARD_LIP_D / 2), (top + (rp - GUARD_LIP_D / 2) * ts, rp), (face + 60.0, rp)]
        boolean(guard, sweep_mesh('guardpocket%d' % i, [[tuple(P + n * so + t * (r * cos(2 * pi * k / 96)) + ec * (r * sin(2 * pi * k / 96)))
                                                        for k in range(96)] for so, r in prof]), 'DIFFERENCE')
    bm = bmesh.new(); bm.from_mesh(guard.data); bm.normal_update()   # printed front face down: no face above the bed hangs flatter
    flat = [(math.degrees(math.acos(min(1.0, -f.normal.y))), f.calc_center_median()) for f in bm.faces   # than 45 degrees, and nothing
            if f.normal.y < -math.cos(math.radians(44.5)) and min(v.co.y for v in f.verts) > yf + 0.05]     # starts in the air
    lows = [v.co.copy() for v in bm.verts if v.co.y > yf + 0.05 and v.link_edges and all(e.other_vert(v).co.y > v.co.y + 1e-4 for e in v.link_edges)]
    bm.free()
    if flat:
        a, c = min(flat, key=lambda x: x[0])
        raise RuntimeError('guard: %d faces hang flatter than 45 degrees in print, the flattest %.1f at (%.1f, %.1f, %.1f)' % (len(flat), a, c.x, c.y, c.z))
    if lows:
        raise RuntimeError('guard: %d points start in the air in print, the first %.1f mm above the bed' % (len(lows), min(c.y for c in lows) - yf))
    gt = part_bvh(guard)
    for i, (fr, rim, face, _) in enumerate(seats):
        P, n, t, ec, er = fr
        if gt.ray_cast(P + n * (face + 1.0), n, 100.0)[0] is not None:
            raise RuntimeError('guard foot %d: its pocket does not open behind' % i)
        for k in range(8):                        # the lip must stand in front of the magnet's edge all round, where its face is
            edge = P + n * (face + 1.0) + (t * cos(k * pi / 4) + ec * sin(k * pi / 4)) * (MAG_D / 2 - 0.02)
            h = gt.ray_cast(edge, -n, 3.0)
            if h[0] is None or abs(h[3] - 1.0 - 0.02 * ts) > 0.05:
                raise RuntimeError('guard foot %d: no lip in front of the magnet\'s edge at %d degrees' % (i, k * 45))
            inner = P + n * (face + 1.0) + (t * cos(k * pi / 4) + ec * sin(k * pi / 4)) * (MAG_D / 2 - GUARD_LIP_MIN_OVER)
            if gt.ray_cast(inner, -n, 3.0)[0] is None:
                raise RuntimeError('guard foot %d: the lip overlaps the magnet by less than %.1f mm at %d degrees' % (i, GUARD_LIP_MIN_OVER, k * 45))
            for so in (0.05, GUARD_MAG_T / 2, GUARD_MAG_T - 0.05):   # and behind the lip the magnet's whole body is air: room for it
                p_ = P + n * (face + so) + (t * cos(k * pi / 4) + ec * sin(k * pi / 4)) * (MAG_D / 2 - 0.05)
                if is_inside(gt, p_):
                    raise RuntimeError('guard foot %d: no room for the %g mm magnet behind the lip (%.2f behind its face, %d degrees)'
                                       % (i, GUARD_MAG_T, so, k * 45))
    hb, gb = part_bvh(head), part_bvh(guard)
    if hb.overlap(gb):
        raise RuntimeError('guard: it cuts into the head')
    near, worst_y = 99.0, -1e9
    for v in guard.data.vertices:
        near = min(near, hb.find_nearest(v.co)[3])
        if hypot(v.co.x, v.co.z - Z4) < RECESS_R:
            worst_y = max(worst_y, v.co.y)
    if near < 0.15:
        raise RuntimeError('guard: only %.2f mm from the head' % near)
    if worst_y > RECESS_FRONT - GUARD_CLEAR + 0.01:
        raise RuntimeError('guard: %.1f mm in front of the flange, less than %.1f' % (RECESS_FRONT - worst_y, GUARD_CLEAR))
    bb = bbox(guard)
    vol = volume(guard) / 1000.0
    guard.color = (0.95, 0.5, 0.1, 1.0); guard.hide_render = True
    P0, n0 = seats[0][0][0], seats[0][0][1]       # the head magnet's face against its roof, to the foot magnet's face, at their middles
    gap = layout.magnet_seat(GUARD_AZ[0])['roof_y'] - (P0 + n0 * seats[0][2]).y
    return guard, dict(feet=feet, front_face_y=round(yf, 2), front_face_behind_head_front_mm=round(yf - bbox(head)[2], 1),
                       arms_in_front_of_flange_mm=round(RECESS_FRONT - (yf + H), 1), nearest_to_head_mm=round(near, 2),
                       flattest_face_in_print_deg=round(steep, 1), plastic_cm3=round(vol, 1), grams=round(vol * PETG * 1e6),
                       size_xz_mm=[round(bb[1] - bb[0], 1), round(bb[5] - bb[4], 1)], height_in_print_mm=round(bb[3] - bb[2], 1),
                       foot_t_mm=GUARD_FOOT_T, magnet_mm=[MAG_D, GUARD_MAG_T],
                       lip=dict(magnet_face_behind_foot_face_mm=GUARD_LIP_T, opening_d_mm=GUARD_LIP_D,
                                over_magnet_edge_mm=round((MAG_D - GUARD_LIP_D) / 2, 2), underside_cone_deg=GUARD_SEAT_SLOPE),
                       pocket=dict(d_mm=MAG_POCKET_D, through=True), plugs=plugs, magnet_gap_mm=round(gap, 2)), seats


def guard_plugs(whole, seat):
    """what the pocket takes out of a foot behind its magnet, as plugs that close the foot again, flush with its
    outside: four in a row, turned to stand on their flat end in print (print-up = +y, like the guard); hidden;
    exported by analysis/export_stl.py. A plug carries only the magnet's weight (the lip takes its pull): a snug fit or a dab of
    silicone holds it."""
    fr, rim, face, _ = seat; P, n, t, ec, er = fr
    R = n.rotation_difference(Vector((0.0, 1.0, 0.0))).to_matrix()
    s0 = face + GUARD_MAG_T + GUARD_PLUG_PLAY
    src = bpy.data.objects.new('plugsrc', whole.data.copy()); bpy.context.scene.collection.objects.link(src)
    boolean(src, tilted_cylinder('plugcyl', P, n, t, ec, GUARD_PLUG_D / 2, s0, face + 60.0), 'INTERSECT')
    if nonmanifold(src) or volume(src) < 100.0:
        raise RuntimeError('guard plug: not a closed solid (%s open edges)' % nonmanifold(src))
    one = [R @ (v.co - (P + n * s0)) for v in src.data.vertices]
    bm = bmesh.new()                              # the boolean's faces are copied as they are, not triangulated again
    for k in range(len(GUARD_AZ)):
        off = Vector((30.0 * (k - (len(GUARD_AZ) - 1) / 2), 0.0, Z4 - 150.0))
        part = bmesh.new(); part.from_mesh(src.data)
        for v, c in zip(part.verts, one):
            v.co = c + off
        me = bpy.data.meshes.new('plugpart'); part.to_mesh(me); part.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('CH_GuardPlugs'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('CH_GuardPlugs', me); bpy.context.scene.collection.objects.link(ob)
    if nonmanifold(ob):
        raise RuntimeError('guard plugs: %d open edges' % nonmanifold(ob))
    ob.hide_render = True; ob.hide_viewport = True
    out = dict(count=len(GUARD_AZ), d_mm=GUARD_PLUG_D, length_mm=round(max(c.y for c in one), 1), cm3_each=round(volume(src) / 1000.0, 2),
               behind_magnet_mm=[MAG_D, GUARD_MAG_T])
    bpy.data.objects.remove(src)
    return out


MAG_TEST_GAP = 8.0               # the magnet test piece's three parts lie this far apart along X on the bed


def guard_extras(head, guard, seats):
    """CH_MagnetTest (spec section 5): a piece of the head round the first seat with its printed-in pocket, cut from the head (so the
    same roof and skin), beside it one of the protector's feet with its pad and the end of its arm, cut from the protector, and one
    of the plugs (CH_GuardPlugs), laid apart along X on one bed. The head's piece prints as the head does, nose up (-Y up) on its
    back face; the foot and the plug are turned over (180 degrees about X) so that they stand on the same plane as they print in their
    own files (the foot on the protector's front face, the plug on its flat end). Printed with the pause, the magnets in, it tries the
    pause, the magnets' fit and their pull before the head. Hidden; exported by analysis/export_stl.py. Returns the guard report's test
    piece entries; its pocket and its pause go to the magnets block (MAGNET_REPORT['test_piece'])"""
    fr, rim, face, r_end = seats[0]
    P, n, t, ec, er = fr

    def cut(src, name, rad, half, ys):              # src's mesh within a box round the seat: rad along er, half across, ys along Y
        ob = bpy.data.objects.new(name, src.data.copy()); bpy.context.scene.collection.objects.link(ob)
        box = sweep_mesh(name + '_box', [[tuple(Vector((0.0, y, Z4)) + ec * c + er * r)
                                          for (c, r) in ((-half, rad[0]), (half, rad[0]), (half, rad[1]), (-half, rad[1]))] for y in ys])
        boolean(ob, box, 'INTERSECT')
        return ob
    # the head's piece: the seat's foot (r 81.5 to 106.5) and beyond, 0.5 mm clear of the ring's seam wall, from 26 mm in front of
    # the seat to 33 mm behind it (its bed)
    hp = cut(head, 'magtest_head', (GUARD_R - 12.0, GUARD_R + 36.0), 20.0, (P.y - 26.0, P.y + 33.0))
    yf = bbox(guard)[2]                             # the protector's front face, on its bed
    fp = cut(guard, 'magtest_foot', (r_end - GUARD_PAD[1] - 2.0, GUARD_R + GUARD_FOOT_D / 2 + 5.0), GUARD_FOOT_D / 2 + 2.0, (yf - 1.0, P.y + 5.0))
    pl = bpy.data.objects.new('magtest_plug', bpy.data.objects['CH_GuardPlugs'].data.copy()); bpy.context.scene.collection.objects.link(pl)
    bm = bmesh.new(); bm.from_mesh(pl.data)         # the first of the four plugs in a row (guard_plugs: 30 mm apart, centred on x 0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x > -30.0], context='VERTS')
    bm.to_mesh(pl.data); bm.free()
    for ob, least in ((hp, 20000.0), (fp, 1000.0), (pl, 100.0)):    # mm3: well below each part's volume
        if nonmanifold(ob) or volume(ob) < least:
            raise RuntimeError('magnet test piece: %s is not a closed solid (%s open edges, %.1f cm3)' % (ob.name, nonmanifold(ob), volume(ob) / 1000.0))
    bed = bbox(hp)[3]                               # the head's piece stands on Y bed, -Y up
    zc = 0.5 * (bbox(hp)[4] + bbox(hp)[5])
    x_next = bbox(hp)[1] + MAG_TEST_GAP
    parts = dict(head_piece=dict(cm3=round(volume(hp) / 1000.0, 1)))
    for ob, low_y in ((fp, yf), (pl, 0.0)):         # each turned about X: its bed (the guard's front face; the plug's flat end) to Y bed
        b = bbox(ob)
        dx, zm = x_next - b[0], 0.5 * (b[4] + b[5])
        for v in ob.data.vertices:
            v.co = Vector((v.co.x + dx, bed + low_y - v.co.y, 2.0 * zm - v.co.z + (zc - zm)))
        x_next = bbox(ob)[1] + MAG_TEST_GAP
        parts[ob.name[len('magtest_'):]] = dict(cm3=round(volume(ob) / 1000.0, 2), x=[round(bbox(ob)[0], 1), round(bbox(ob)[1], 1)])
    bm = bmesh.new()
    for ob in (hp, fp, pl):
        bm.from_mesh(ob.data)
        me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    test = new_object('CH_MagnetTest', bm)
    if nonmanifold(test):
        raise RuntimeError('magnet test piece: %d open edges' % nonmanifold(test))
    tops = [max(v.co.y for v in test.data.vertices if lo <= v.co.x <= hi) for lo, hi in
            ((bbox(test)[0], parts['foot']['x'][0] - 1.0), (parts['foot']['x'][0] - 0.1, parts['foot']['x'][1] + 0.1),
             (parts['plug']['x'][0] - 0.1, parts['plug']['x'][1] + 0.1))]
    if max(abs(y - bed) for y in tops) > 1e-3:
        raise RuntimeError('magnet test piece: its parts do not stand on one bed (Y %s, the head piece %.3f)' % ([round(y, 3) for y in tops], bed))
    seat = magnet_seats()[0]
    pocket = magnet_pockets_on_mesh(test, [seat])[0]
    if not pocket['closed']:
        raise RuntimeError('magnet test piece: its pocket is not closed (%s)' % json.dumps(pocket))
    MAGNET_REPORT['test_piece'] = dict(pocket, pause_y=round(seat['roof_y'], 4), pause_above_bed_mm=round(bed - seat['roof_y'], 3),
                                       bed_y=round(bed, 3))
    test.hide_render = True; test.hide_viewport = True
    return dict(test_piece_cm3=round(volume(test) / 1000.0, 1), test_piece_bbox=[round(c, 1) for c in bbox(test)], test_piece_parts=parts)


# ============================== test pieces (plan Task 10) ==============================
# A piece of the finished head, printed as the head prints (nose up), to try before the 4 kg head: the foot piece holds a front foot
# (head revision, Task 4): its hole, its pad's land under the plate and the scoop. A box from the plan, in model coordinates. The
# pad piece (Q head, spec section 4; in place of the corner piece, which went with the front contact face): the floor round the bean's
# pocket and round the right corner oval's, to try the real pads in their pockets (pad_test_piece).
# The seam's test piece (head revision, Task 3; ruling T3-c5): the head's ring from the socket's front face to the seam and the tail's
# from the spigot's front end to 3 mm behind the seam, where the stripe begins, both cut from the finished parts. It tries the O-ring,
# the lead-in, the countersinks, the inserts and the bosses before the big prints.
TEST_PIECES = (('CH_FootTest', (60.0, -50.0, layout.FLOOR_Z - 2.0), (135.0, 20.0, Z4 - 40.0)),
               ('CH_PadTest', dict(kind='pads', pads=('bean', 'corner_r'), margin=4.0, z=(layout.FLOOR_Z - 2.0, layout.FLOOR_Z + 5.0), gap=10.0)),
               ('CH_SeamTest', dict(kind='seam', head_y=(SOCKET_Y0, layout.Y_SEAM), tail_y=(SOCKET_Y0, layout.Y_SEAM + 3.0), gap=10.0)))


def pad_test_piece(name, head, spec):
    """the floor round each named pad's pocket, cut from the finished head: a box round its land (spec['margin'] beyond it in X and Y,
    spec['z'] in Z: the land, the pocket and 5 mm of the plate or the nose over it). Each chunk's pocket is measured on it as on the head
    (pocket_measure); then the chunks after the first are set beside it along X (spec['gap'] apart) and moved along Y so that all end on
    one plane, the first chunk's rear face: they print as the head prints, -Y up, on that plane"""
    chunks, rep = [], []
    for pname in spec['pads']:
        pad = [p for p in layout.PADS if p.name == pname][0]
        land = layout.pad_outline(pad, layout.PAD_CLEAR + layout.LAND_MARGIN)
        lo = (float(land[:, 0].min()) - spec['margin'], float(land[:, 1].min()) - spec['margin'], spec['z'][0])
        hi = (float(land[:, 0].max()) + spec['margin'], float(land[:, 1].max()) + spec['margin'], spec['z'][1])
        ch = bpy.data.objects.new(name + '_' + pname, head.data.copy()); bpy.context.scene.collection.objects.link(ch)
        boolean(ch, box_mesh('tp_box', lo, hi), 'INTERSECT')
        clean(ch)
        if nonmanifold(ch) or volume(ch) < 5000.0:
            raise RuntimeError('%s: the %s chunk is not a closed solid (%s open edges, %.1f cm3)' % (name, pname, nonmanifold(ch), volume(ch) / 1000.0))
        depth, chords = pocket_measure(part_bvh(ch), pad)
        chunks.append(ch)
        rep.append(dict(pad=pname, box=[[round(c, 2) for c in lo], [round(c, 2) for c in hi]], cm3=round(volume(ch) / 1000.0, 1),
                        pocket_depth_mm=None if depth is None else round(depth, 3), pocket_mm=chords))
    bed = bbox(chunks[0])[3]
    x_end = bbox(chunks[0])[1]
    for ch, r in zip(chunks[1:], rep[1:]):
        bb = bbox(ch)
        dx, dy = x_end + spec['gap'] - bb[0], bed - bb[3]
        for v in ch.data.vertices:
            v.co = Vector((v.co.x + dx, v.co.y + dy, v.co.z))
        x_end = bb[1] + dx
        r['moved'] = [round(dx, 3), round(dy, 3)]
    bm = bmesh.new()
    for ch in chunks:
        bm.from_mesh(ch.data)
        me = ch.data; bpy.data.objects.remove(ch); bpy.data.meshes.remove(me)
    piece = new_object(name, bm)
    bb = bbox(piece)
    if nonmanifold(piece) or abs(bb[3] - bed) > 1e-3:
        raise RuntimeError('%s: %d open edges; it ends at Y %.3f, not on its bed at %.3f' % (name, nonmanifold(piece), bb[3], bed))
    for r in rep:
        if r['pocket_depth_mm'] is None or abs(r['pocket_depth_mm'] - layout.PAD_POCKET) > 0.05:
            raise RuntimeError('%s: the %s pocket is %s mm deep' % (name, r['pad'], r['pocket_depth_mm']))
    return piece, dict(chunks=rep, bed_y=round(bed, 3), nonmanifold=nonmanifold(piece))


def seam_test_piece(name, head, tail, spec):
    """the two rings, laid apart on one bed: the head's (a tube from SOCKET_R - 3 outwards: behind the socket's front face nothing of
    the head lies further in since the ribs' legs went, 2026-12-23) prints as the head does, on the seam plane with -Y up; the tail's
    is turned over (180 degrees about X) so that its
    spigot's end stands on the same plane, and set beside it along X. The head's tube reaches 2 mm past Q's backs too, which run on
    behind the socket's front face at the tips (to Y 103): a tube 2 mm past the bubble alone met them at Y 82.06, beside its front
    face. Each ring is cleaned as the parts are (clean): on Q a vertex of the back lies 0.009 mm off the plane Y 82, so the cut left
    three points within 0.005 mm in a line on both the cap and the back, and triangulating both cut the same corner off twice
    (three open edges; first Q builds, 2026-12-25)"""
    rings, span = [], []
    for part, (y0, y1) in ((head, spec['head_y']), (tail, spec['tail_y'])):
        ring = bpy.data.objects.new(name + '_' + part.name, part.data.copy()); bpy.context.scene.collection.objects.link(ring)
        r_out = max(bubble.outer_r(y0), bubble.outer_r(y1)) + 2.0
        if part is head:
            backs = [qp.profile(radians(a), FRONT_N, BACK_N)[1] for a in range(0, 46)]   # Q repeats every 90 degrees, mirrored at 45
            r_out = max([r_out] + [float(b[b[:, 1] >= y0 - 1.0, 0].max()) + 2.0 for b in backs if (b[:, 1] >= y0 - 1.0).any()])
        if part is head:                          # a tube; the head ends on the seam plane, so the tube may run on past it
            tool = revolve_mesh(name + '_cut', [(y0, SOCKET_R - 3.0, 'a'), (y1 + 1.0, SOCKET_R - 3.0, 'a'), (y1 + 1.0, r_out, 'a'),
                                                (y0, r_out, 'a')], Z4)
        else:                                     # a box; nothing of the tail lies ahead of the spigot's end
            tool = box_mesh(name + '_cut', (-r_out, y0 - 1.0, Z4 - r_out), (r_out, y1, Z4 + r_out))
        boolean(ring, tool, 'INTERSECT')
        clean(ring)
        if nonmanifold(ring) or volume(ring) < 5000.0:
            raise RuntimeError('%s: the %s ring is not a closed solid (%s open edges, %.1f cm3)' % (name, part.name, nonmanifold(ring), volume(ring) / 1000.0))
        rings.append(ring)
        span.append(dict(y=[round(min(v.co.y for v in ring.data.vertices), 3), round(max(v.co.y for v in ring.data.vertices), 3)],
                         cm3=round(volume(ring) / 1000.0, 1)))
    hr, tr = rings
    c = 0.5 * (spec['tail_y'][0] + layout.Y_SEAM)                     # the turn puts the spigot's end (tail_y[0]) on the seam plane
    dx = bbox(hr)[1] + spec['gap'] + max(abs(bbox(tr)[0]), abs(bbox(tr)[1]))
    for v in tr.data.vertices:
        v.co = Vector((v.co.x + dx, 2 * c - v.co.y, 2 * Z4 - v.co.z))
    bm = bmesh.new(); bm.from_mesh(hr.data); bm.from_mesh(tr.data)
    rep = dict(head_ring=span[0], tail_ring=dict(span[1], turned_about_x_at_y=c, moved_x=round(dx, 2)))
    for ob in rings:
        me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    piece = new_object(name, bm)
    if nonmanifold(piece):
        raise RuntimeError('%s: %d open edges' % (name, nonmanifold(piece)))
    bb = bbox(piece)
    if abs(bb[3] - layout.Y_SEAM) > 1e-3:
        raise RuntimeError('%s: it does not stand on the seam plane (Y %.3f)' % (name, bb[3]))
    return piece, rep


def build_rib_support(head, tail):
    """the snap-off support under the ribs' rear edges (owner 2026-12-23): in each rib's plane a plate RIB_T thick from SUP_GAP behind
    the rear edge down to the bed (the seam plane, Y_BED), from the rear edge's inner end out to SUP_R_OUT; a ring at the bed ties the
    five, so the support comes out in one piece; SUP_TABS tabs per rib, SUP_TAB wide and thick, cross the gap and run SUP_TAB_IN into
    the rib and into the plate. Measured: the support meets the head only through its tabs (SUP_GAP elsewhere), every tab is joined
    to both (the tab's own plastic in the gap, in the rib and in the plate), every tab stands inside the tail's spigot bore so that a
    nub left after snipping (as long as the gap at most) keeps 1 mm from the tail, it lifts out through the socket, and the rear
    edge's spans between the tabs (bridges in print). Returns the support
    and the head joined to it (the head's print file), both hidden: the finished head never contains it."""
    org, U = (0.0, 0.0, Z4), (0.0, 1.0, 0.0)
    y_rear = RIB_PLATES[0][5]
    y_top = y_rear + SUP_GAP
    tw, tt = SUP_TAB
    r_in = min(p_[1][-2][1] for p_ in RIB_PLATES)                 # the rear edges' inner end, where the 45-degree edge meets them
    ring = revolve_mesh('CH_HeadSupport', [(Y_BED - SUP_RING[1], r_in - 1.0, 'a'), (Y_BED, r_in - 1.0, 'a'),
                                           (Y_BED, r_in - 1.0 + SUP_RING[0], 'a'), (Y_BED - SUP_RING[1], r_in - 1.0 + SUP_RING[0], 'a')], Z4)
    tabs, spans, tab_pts = [], [], []
    for name, poly, V, W, th, yr in RIB_PLATES:
        r0, r1 = poly[-2][1], poly[-3][1]                          # this rib's rear edge: from its inner end to the step
        boolean(ring, plate_mesh('sup_' + name, [(y_top, r0), (Y_BED, r0), (Y_BED, SUP_R_OUT), (y_top, SUP_R_OUT)], org, U, V, W, RIB_T), 'UNION')
        cs = [r0 + tw / 2 + (SUP_R_OUT - tw - r0) * i / (SUP_TABS - 1) for i in range(SUP_TABS)]
        spans += [cs[i + 1] - cs[i] - tw for i in range(SUP_TABS - 1)] + [r1 - (cs[-1] + tw / 2)]
        for i, c in enumerate(cs):
            tabs.append(plate_mesh('suptab_%s_%d' % (name, i), [(y_rear - SUP_TAB_IN, c - tw / 2), (y_top + SUP_TAB_IN, c - tw / 2),
                                                             (y_top + SUP_TAB_IN, c + tw / 2), (y_rear - SUP_TAB_IN, c + tw / 2)], org, U, V, W, tt))
            P = lambda u, Vv=Vector(V), c=c: Vector(org) + Vector(U) * u + Vv * c
            tab_pts.append((P(y_rear - SUP_TAB_IN / 2), P(y_rear + SUP_GAP / 2), P(y_top + SUP_TAB_IN / 2)))
    tab_r_max = max(hypot(mid.x, mid.z - Z4) for _, mid, _ in tab_pts) + tw / 2      # each tab's centre lies at its radius
    if tab_r_max > SPIGOT_R_IN - SUP_BORE_CLEAR + 1e-6:
        raise RuntimeError('rib support: a tab reaches r %.2f, within %.1f of the spigot bore (r %.2f): a nub would stop the tail'
                           % (tab_r_max, SUP_BORE_CLEAR, SPIGOT_R_IN))
    # the longest nub a snip can leave: the tab's whole length across the gap, on the rib; its distance to the tail as assembled
    tbvh = part_bvh(tail)
    nub_d = 99.0
    for name, poly, V, W, th, yr in RIB_PLATES:
        r0 = poly[-2][1]
        for c in [r0 + tw / 2 + (SUP_R_OUT - tw - r0) * i / (SUP_TABS - 1) for i in range(SUP_TABS)]:
            nub = plate_mesh('supnub', [(y_rear, c - tw / 2), (y_top, c - tw / 2), (y_top, c + tw / 2), (y_rear, c + tw / 2)], org, U, V, W, tt)
            nb = mesh_bm(nub); me_ = nub.data; bpy.data.objects.remove(nub); bpy.data.meshes.remove(me_)
            if tbvh.overlap(BVHTree.FromBMesh(nb, epsilon=0.0)):
                nub_d = 0.0
            else:
                nub_d = min([nub_d] + [tbvh.find_nearest(p)[3] for p in _edge_samples(nb, 0.25)])
            nb.free()
    support = ring
    if nonmanifold(support):
        raise RuntimeError('rib support: its plates and ring are not one closed solid (%d edges)' % nonmanifold(support))
    # the gap: the plates and the ring (no tabs yet) against the head; the head's surface near the support only, for speed
    body = mesh_bm(support)
    lo, hi = Vector(bbox(support)[0::2]) - Vector((4.0, 4.0, 4.0)), Vector(bbox(support)[1::2]) + Vector((4.0, 4.0, 4.0))
    hbm = mesh_bm(head)
    near = [v.co.copy() for v in hbm.verts if all(lo[i] <= v.co[i] <= hi[i] for i in range(3))]
    for e in hbm.edges:
        a_, b_ = e.verts[0].co, e.verts[1].co
        if all(lo[i] <= a_[i] <= hi[i] for i in range(3)) or all(lo[i] <= b_[i] <= hi[i] for i in range(3)):
            n = int((b_ - a_).length / 0.5)
            near += [a_.lerp(b_, i / (n + 1)) for i in range(1, n + 1)]
    th_, tb_ = BVHTree.FromBMesh(hbm, epsilon=0.0), BVHTree.FromBMesh(body, epsilon=0.0)
    gap = 0.0 if th_.overlap(tb_) else min(min(th_.find_nearest(p)[3] for p in _edge_samples(body)), min(tb_.find_nearest(p)[3] for p in near))
    hbm.free()
    for t in tabs:
        boolean(support, t, 'UNION')
    sb, hb = part_bvh(support), part_bvh(head)
    # a tab is joined when its own plastic is there: in the gap (where the head is air), in the rib and in the plate (review
    # 2026-12-23, I2: the points alone lay in the rib, the gap and the plate whether a tab existed or not)
    joined = sum(1 for top, mid, bot in tab_pts
                 if is_inside(sb, mid) and not is_inside(hb, mid) and is_inside(sb, top) and is_inside(hb, top) and is_inside(sb, bot))
    r_max = max(hypot(v.co.x, v.co.z - Z4) for v in support.data.vertices)
    body.free()
    SUP_REPORT.update(plates=len(RIB_PLATES), tabs=len(tab_pts), tabs_joined=joined, tab_mm=[tw, tt], gap_mm=round(gap, 3),
                      plate_mm=[round(r_in, 3), SUP_R_OUT, round(y_top, 3), Y_BED], ring_mm=[round(r_in - 1.0, 3), round(r_in - 1.0 + SUP_RING[0], 3), SUP_RING[1]],
                      bridges_mm=[round(min(spans), 2), round(max(spans), 2)], tabs_below_seam_face_mm=round(Y_BED - (y_rear + SUP_GAP / 2), 2),
                      lifts_out_mm=round(SOCKET_R - r_max, 2), cm3=round(volume(support) / 1000.0, 2),
                      tab_r_max=round(tab_r_max, 3), tabs_inside_spigot_bore_mm=round(SPIGOT_R_IN - tab_r_max, 3),
                      nubs_to_tail_mm=round(nub_d, 3),
                      nonmanifold=nonmanifold(support))
    if abs(gap - SUP_GAP) > 0.05:
        raise RuntimeError('rib support: %.3f mm from the head outside its tabs (%.1f wanted)' % (gap, SUP_GAP))
    if joined != len(tab_pts) or len(tab_pts) != SUP_TABS * len(RIB_PLATES):
        raise RuntimeError('rib support: %d of %d tabs join both the rib and the plate across open air' % (joined, len(tab_pts)))
    if SOCKET_R - r_max < 4.0:
        raise RuntimeError('rib support: it reaches r %.2f, too close to the socket\'s bore to lift out (%.2f)' % (r_max, SOCKET_R))
    if max(spans) > 12.0:
        raise RuntimeError('rib support: the rear edge bridges %.1f mm between tabs (12 at most)' % max(spans))
    if nub_d < 1.0:
        raise RuntimeError('rib support: a nub left on a rib would come %.2f mm from the tail (1 wanted)' % nub_d)
    # the head's print file: the head and the support as one solid
    hp = bpy.data.objects.new('CH_HeadPrint', head.data.copy()); bpy.context.scene.collection.objects.link(hp)
    boolean(hp, support, 'UNION', keep_tool=True)
    SUP_REPORT['print_object'] = dict(name=hp.name, nonmanifold=nonmanifold(hp), plastic_cm3=round(volume(hp) / 1000.0, 2))
    if nonmanifold(hp) or nonmanifold(support):
        raise RuntimeError('rib support: the print object has %d open edges, the support %d' % (nonmanifold(hp), nonmanifold(support)))
    for o in (support, hp):
        o.hide_render = True; o.hide_viewport = True
    return support, hp


def test_pieces(head, tail):
    out = {}
    for name, lo, hi in [t for t in TEST_PIECES if len(t) == 3]:
        piece = bpy.data.objects.new(name, head.data.copy()); bpy.context.scene.collection.objects.link(piece)
        boolean(piece, box_mesh('tp_box', lo, hi), 'INTERSECT')
        if nonmanifold(piece) or volume(piece) < 5000.0:
            raise RuntimeError('%s: not a closed solid (%s open edges, %.1f cm3)' % (name, nonmanifold(piece), volume(piece) / 1000.0))
        piece.hide_render = True; piece.hide_viewport = True
        out[name] = dict(box=[list(lo), list(hi)], cm3=round(volume(piece) / 1000.0, 1), bbox=[round(c, 1) for c in bbox(piece)])
    for name, spec in [t for t in TEST_PIECES if len(t) == 2]:
        if spec['kind'] == 'pads':
            piece, rep = pad_test_piece(name, head, spec)
            how = 'the chunks side by side on their rear faces, -Y up, as the head prints'
        else:
            piece, rep = seam_test_piece(name, head, tail, spec)
            how = 'the head\'s ring on its seam face, the tail\'s (turned over) on its spigot\'s end, -Y up, as the head prints'
        piece.hide_render = True; piece.hide_viewport = True
        out[name] = dict(rep, cm3=round(volume(piece) / 1000.0, 1), bbox=[round(c, 3) for c in bbox(piece)], print=how)
    return out


# ============================== ornament (2026-12-14) ==============================
# A Greek key, engraved: a stripe along the spine (head and tail; TL v2: head, rear cap, back of the body, and a ring round the name
# on its base, which this head does not have: ornament.py keeps only the stripe).
# Engraved and not raised, because a ledge that stands out in print calls for supports, and the cap has 2 mm to spare on the bed.
# Only the outside is cut, 1 mm of the 6 mm wall. The drawing and the cutting tools are in ornament.py; leave out of this list
# what you do not want, or set CH_ORNAMENT (empty: none).
ORNAMENT = tuple(k for k in os.environ.get('CH_ORNAMENT', 'stripe').split(',') if k)
OUT = os.environ.get('CH_OUT', 'closed_head')     # output prefix: <OUT>.blend and <OUT>_report.json (other box widths: plan Task 9)
# from just behind the front's widest point above the driver, on Q's back, to the seam (pre-flight ruling C, 2026-12-22: the stripe
# continues across it on the tail). The start is the widest point at the top tip plus an offset along Y. The keys must stand no
# more than ornament.STEP apart (ornament.stripe_fit: wider, the grooves' lean on a 45-degree back folded a line's floor, 2026-12-17);
# on the flower 18.8 mm behind its edge gave 3.99. On Q the build searches from 18.8 up in 0.1 mm steps for the first offset whose
# keys pass (stripe_head_from; ruling R16, 2026-12-25) and reports it.
STRIPE_HEAD_FROM = float(qp.front_y(qp.widest_r(pi), pi))     # Y -27.45: Q's widest point at the top tip
STRIPE_HEAD_OFFSET = 18.8
STRIPE_TAIL_FROM = layout.Y_SEAM + 3.0            # as the old tail's began 3 mm behind its flange's back: from the seam itself the tool
                                                  # hung over the seam face's edge (1.5 mm of wall left, a floor 0.01 mm deep)
ORNAMENT_REPORT = {}


def material(name, colour):
    """the material of that name, made the first time"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = colour
    return m


def engrave_cut(part, label, made):
    """cut a groove's tool into part and check it (made: ornament.cutter's bmesh and floor, with an info dict holding the drawing's
    area_mm2 and the depth_mm): the share of the tool's volume that went, the floor's depth under the surface, the wall left behind
    it. The groove's faces take the 'groove' material, for pictures: as if filled with paint. Returns info, filled in; raises where a
    limit is missed. (engrave's own until 2026-12-23, when the cable letters came to use it too)"""
    plastic, groove = material('plastic', (0.80, 0.78, 0.74, 1.0)), material('groove', (0.03, 0.03, 0.035, 1.0))
    bm, info, floor = made
    tool = bpy.data.objects.new('ornament_' + label, bpy.data.meshes.new('ornament_' + label))
    bm.to_mesh(tool.data); bm.free()
    bpy.context.scene.collection.objects.link(tool)
    tool.data.materials.append(groove)
    if len(part.data.materials) == 0:
        part.data.materials.append(plastic)
    part.data.materials[0] = plastic               # the booleans before this one may have left an empty slot
    skin = part_bvh(part)
    # what is cut away, measured by itself. The part's volume before and after says nothing about so little: each boolean splits
    # the part's slightly twisted faces along other diagonals, which moves the total by more than the letters hold.
    piece = bpy.data.objects.new('ornament_piece', part.data.copy()); bpy.context.scene.collection.objects.link(piece)
    boolean(piece, tool, 'INTERSECT', keep_tool=True)
    removed = volume(piece)
    me = piece.data; bpy.data.objects.remove(piece); bpy.data.meshes.remove(me)
    boolean(part, tool, 'DIFFERENCE')
    now = part_bvh(part)
    left, deep = 99.0, []
    for p in floor:
        near = skin.find_nearest(p)
        deep.append(near[3])
        h = now.ray_cast(p - near[1] * 0.05, -near[1], 100.0)
        if h[0] is not None:
            left = min(left, h[3] + 0.05)
    info.update(removed_cm3=round(removed / 1000.0, 2), wall_left_mm=round(left, 2),
                floor_below_surface_mm=[round(min(deep), 2), round(max(deep), 2)])
    share = removed / (info['area_mm2'] * info['depth_mm'])                # below 1: the grooves' walls lean inwards
    info['area_mm2'] = round(info['area_mm2'], 1)
    info['volume_share'] = round(share, 3)
    if not 0.6 < share < 1.02 or left < 4.5 or min(deep) < 0.8 * info['depth_mm'] or max(deep) > 1.1 * info['depth_mm']:
        raise RuntimeError('ornament %s: cut %.2f of its volume, %s' % (label, share, info))
    return info


# ---- the letters W and T (owner, 2026-12-23: "One marked "W" for woofer embossed and the other "T" for tweeter also embossed";
# embossed: cut in, tasks/lessons.md 2026-12-23). Drawn here as even strokes and not taken from a font: two capitals do not need one,
# a font's outlines would carry its licence into the repository, and even strokes print better than a font's thin ones (TL v2 took
# its name from Times New Roman, made bolder: ornament_letters.py). Cut with ornament.cutter and checked as the stripe is
# (engrave_cut). On the bubble each letter stands beside its pipe, upright as the speaker stands, read from that side. Its walls do
# not lean (CABLE_LETTER_LEAN 0): the bubble's outside there overhangs 29 degrees in print (the head prints nose up), so a wall square
# to it is already a ceiling 29 degrees from flat, and leaning it inwards first turns it flatter: it would take a lean of 1.6 times
# the depth to do better, and 2.4 (about 1.9 mm) to reach ornament.STEEP, which a 1.6 mm stroke cannot hold. With 0.6 the W's floor
# folded over at its middle peak.
CABLE_LETTER_DRAFT, CABLE_LETTER_LEAN = 0.2, 0.0
GUIDE_LETTER_DRAFT = 0.1


def clip_y(ring, lo, hi):
    """the outline cut to lo <= y <= hi (Sutherland-Hodgman: the window is convex), repeated points dropped"""
    for keep, edge in ((lambda p: p[1] >= lo, lo), (lambda p: p[1] <= hi, hi)):
        out = []
        for i, p in enumerate(ring):
            q = ring[i - 1]
            if keep(p) != keep(q):
                t = (edge - q[1]) / (p[1] - q[1])
                out.append((q[0] + t * (p[0] - q[0]), edge))
            if keep(p):
                out.append(p)
        ring = out
    res = []
    for p in ring:
        if not res or hypot(p[0] - res[-1][0], p[1] - res[-1][1]) > 1e-6:
            res.append(p)
    if hypot(res[0][0] - res[-1][0], res[0][1] - res[-1][1]) <= 1e-6:
        res.pop()
    return res


def letter_outline(ch, h, w):
    """a capital W or T, h high, drawn with strokes w wide, centred on (0, 0): ornament.cutter's polys, [[ring]]. The W's legs
    run on past its top and below its feet and are cut flat there, so it stands exactly h high"""
    if ch == 'T':
        a = 0.42 * h
        ring = [(-a, h), (a, h), (a, h - w), (w / 2, h - w), (w / 2, 0.0), (-w / 2, 0.0), (-w / 2, h - w), (-a, h - w)]
    elif ch == 'W':
        b, m = 0.55 * h, 0.62 * h                  # half its width at the top, the middle peak's height
        e = 0.5 * b * w / h                        # each outer leg run on by w in height
        path = [(-b - e, h + w), (-0.5 * b, 0.0), (0.0, m), (0.5 * b, 0.0), (b + e, h + w)]
        ring = clip_y([tuple(p) for p in ornament.stroke(path, w)[0]], 0.0, h)
    else:
        raise ValueError('letter_outline: no drawing for %r' % ch)
    return [[[(x, y - h / 2) for (x, y) in ring]]]


LETTER_EDGES = {}                # each letter's outline on the bubble (points 0.5 mm apart), for q_front_report


def cable_letters(head):
    """W and T cut into the bubble beside its two pipes (layout.CABLE_LETTER_AZ, at CABLE_LETTER_Y), CABLE_LETTER_DEPTH deep all
    over (ornament.cutter follows the surface), checked as the stripe is (engrave_cut) and kept CABLE_FEATURE_GAP from the seam screws
    and from the boss of their pipe. Returns the report"""
    H, w, d = layout.CABLE_LETTER_H, layout.CABLE_LETTER_STROKE, layout.CABLE_LETTER_DEPTH
    hw, hl = CABLE_BORE_W / 2 + layout.CABLE_PIPE_WALL, CABLE_BORE_L / 2 + layout.CABLE_PIPE_WALL
    screws, out = seam_screw_segments(), {}
    for ch, az in sorted(layout.CABLE_LETTER_AZ.items()):
        y, a = layout.CABLE_LETTER_Y, radians(az)
        rad = Vector((sin(a), 0.0, -cos(a)))
        n = (rad - Vector((0.0, bubble.outer_r(y + 0.5) - bubble.outer_r(y - 0.5), 0.0))).normalized()   # the outside's normal
        bvh = part_bvh(head)
        hit = bvh.ray_cast(Vector((0.0, y, Z4)) + rad * 300.0, -rad, 400.0)
        if hit[0] is None or abs(hypot(hit[0].x, hit[0].z - Z4) - bubble.outer_r(y)) > 0.3:
            raise RuntimeError('letter %s: the bubble\'s outside is not where it should be at %g degrees, Y %g' % (ch, az, y))
        O = hit[0]
        up = (Vector((0.0, 0.0, 1.0)) - n * n.z).normalized()
        right = up.cross(n)                        # the reader's right, facing the letter from outside

        def place(p, h_, O=O, n=n, up=up, right=right, bvh=bvh, ch=ch):
            q = O + right * p[0] + up * p[1]
            s = bvh.ray_cast(q + n * 10.0, -n, 30.0)
            if s[0] is None:
                raise RuntimeError('letter %s: no surface under %s' % (ch, tuple(p)))
            return s[0] + n * h_

        pu = Vector((-right.y, -up.y))             # up in print (-Y), along the drawing
        lean = pu.normalized() * CABLE_LETTER_LEAN if pu.length > 0.1 else Vector((0.0, 0.0))
        polys = letter_outline(ch, H, w)
        # the outline's points ornament's usual 2 mm apart (on a radius of about 90 mm a 2 mm chord sags 0.006 mm)
        bm, area, floor = ornament.cutter(polys, place, d, CABLE_LETTER_DRAFT, lambda p, lean=lean: lean)
        edge = [place(p, 0.0) for p in ornament.divided([Vector(q) for q in polys[0][0]], 0.5)]
        LETTER_EDGES[ch] = [c.copy() for c in edge]
        info = engrave_cut(head, 'letter_' + ch, (bm, dict(area_mm2=area, depth_mm=d), floor))
        pipe = next(f for f in CABLE_PIPES if f['V'].x * az > 0.0)
        to_boss = _seg_gap(edge, Vector(pipe['pt'](-CABLE_BOSS_IN, 0.0, 0.0)[:]), Vector(pipe['pt'](pipe['t_out'], 0.0, 0.0)[:]),
                           hypot(hw, hl))
        to_screw = min(_seg_gap(edge, a_, b_, r_) for _, a_, b_, r_ in screws)
        info.update(az_deg=az, y=y, cap_h_mm=H, stroke_mm=w, centre_xyz=[round(c, 2) for c in O], normal=[round(c, 3) for c in n],
                    width_mm=round(max(p[0] for p in polys[0][0]) - min(p[0] for p in polys[0][0]), 2),
                    to_seam_screw_mm=round(to_screw, 2), to_cable_boss_mm=round(to_boss, 2))
        if min(to_screw, to_boss) < CABLE_FEATURE_GAP:
            raise RuntimeError('letter %s: %.2f mm from a seam screw, %.2f from its pipe\'s boss (%g wanted)'
                               % (ch, to_screw, to_boss, CABLE_FEATURE_GAP))
        out[ch] = info
    return out


# ---- the name on the base plate (owner, 2026-12-25: '"GRAF" sideways in times new roman at the bubble base, both sides of the
# bubble'): where and how in layout.NAME_*; the outlines from ornament_letters.json (TL v2's; ornament_letters.py remakes them).
# Cut with ornament.cutter and checked as the stripe and the cable letters are (engrave_cut). Before the cut, on the outline's
# points 0.5 mm apart: no plastic of the head within NAME_SKY above (so it shows); the cutter's own place() refuses a point where
# the plate's top is not flat. After it: NAME_GAP inside the plate's long edge and off every rubber washer's room.
NAME_REPORT = {}


def plate_names(head):
    """the name cut into the plate's top beside the bubble, left and right (layout.name_point). Returns the report"""
    d = json.load(open(os.path.join(HERE, 'ornament_letters.json')))
    if d['name'] != layout.NAME_TEXT:
        raise RuntimeError('name: ornament_letters.json holds %r, layout.NAME_TEXT is %r' % (d['name'], layout.NAME_TEXT))
    top, half = layout.FLOOR_Z + layout.PLATE_T, layout.plate()['x']
    out = {}
    for side, label in ((-1, 'left'), (1, 'right')):
        bvh = part_bvh(head)

        def place(q, h, side=side, bvh=bvh, label=label):
            x, y = layout.name_point(side, q[0], q[1])
            hit = bvh.ray_cast(Vector((x, y, top + 0.5)), Vector((0.0, 0.0, -1.0)), 1.0)
            if hit[0] is None or abs(hit[0].z - top) > 0.02 or hit[1].z < 0.999:
                raise RuntimeError('name %s: the plate\'s top is not flat under (%.2f, %.2f)' % (label, x, y))
            return Vector((x, y, top + h))

        edge = [layout.name_point(side, c.x, c.y) for poly in d['polygons'] for ring in poly
                for c in ornament.divided([Vector(q) for q in ring], 0.5)]
        sky = 1e9
        for x, y in edge:
            hit = bvh.ray_cast(Vector((x, y, top + 0.05)), Vector((0.0, 0.0, 1.0)), 200.0)
            if hit[0] is not None:
                sky = min(sky, hit[0].z - top)
        up = Vector(layout.name_up_in_print(side)) * layout.NAME_LEAN
        bm, area, floor = ornament.cutter(d['polygons'], place, layout.NAME_DEPTH, layout.NAME_DRAFT, lambda q, up=up: up, step=1.5)
        info = engrave_cut(head, 'name_' + label, (bm, dict(area_mm2=area, depth_mm=layout.NAME_DEPTH), floor))
        to_edge = min(half - abs(x) for x, _ in edge)
        to_washer = min(layout.washer_room_gap(x, y) for x, y in edge)
        ys = [y for _, y in edge]
        info.update(text=d['name'], font=d['font'], width_mm=d['width_mm'], height_mm=d['height_mm'],
                    centre_xy=list(layout.name_point(side, 0.0, 0.0)), y_range=[round(min(ys), 2), round(max(ys), 2)],
                    reads_towards='front' if layout.name_point(side, 1.0, 0.0)[1] < layout.NAME_Y else 'back',
                    up_in_print=list(layout.name_up_in_print(side)), lean_mm=layout.NAME_LEAN, draft_mm=layout.NAME_DRAFT,
                    to_plate_edge_mm=round(to_edge, 2), to_washer_room_mm=round(to_washer, 2),
                    plastic_above_mm=round(sky, 1) if sky < 1e8 else None)
        if min(to_edge, to_washer) < layout.NAME_GAP or sky < layout.NAME_SKY:
            raise RuntimeError('name %s: %.2f mm from the plate\'s edge, %.2f from a washer\'s room (%g wanted), plastic %.1f mm above (%g)'
                               % (label, to_edge, to_washer, layout.NAME_GAP, sky, layout.NAME_SKY))
        out[label] = info
    return out


def stripe_head_rays(y0):
    """rays straight down onto the head's top, every 0.5 mm from Y y0 to the seam"""
    return [((0.01, y, Z4 + 700.0), (0.0, 0.0, -1.0)) for y in np.arange(y0, layout.Y_SEAM, 0.5)]


def stripe_head_from(bvh):
    """the head's stripe: the first offset behind Q's widest point at the top (STRIPE_HEAD_OFFSET and up, 0.1 mm steps) at which
    its keys stand no more than ornament.STEP apart; (offset, keys, their step)"""
    for k in range(100):
        off = round(STRIPE_HEAD_OFFSET + 0.1 * k, 1)
        keys, u = ornament.stripe_fit(ornament.spine(bvh, stripe_head_rays(STRIPE_HEAD_FROM + off))[0][-1])
        if u <= ornament.STEP:
            return off, keys, u
    raise RuntimeError('ornament: no start within 10 mm of %.1f behind Q\'s widest point spaces the keys %.1f mm apart or less'
                       % (STRIPE_HEAD_OFFSET, ornament.STEP))


def engrave(head, tail):
    """cut the stripe into the head and the tail and check it: depth, wall left behind it, distance to the front's widest point
    above the driver (TL v2 also cut its body, and a ring and a name into the body's base); then the cable letters and the name on
    the plate, ornament or not"""
    def cut(part, label, made):
        ORNAMENT_REPORT[label] = engrave_cut(part, label, made)

    if 'stripe' in ORNAMENT:
        bvh = part_bvh(head)
        crest = Vector((0.0, STRIPE_HEAD_FROM, Z4 + qp.widest_r(pi)))                 # Q's widest point straight above the driver
        off, keys, u = stripe_head_from(bvh)
        cut(head, 'stripe_head', ornament.stripe(bvh, stripe_head_rays(STRIPE_HEAD_FROM + off), -1))      # the head prints with -Y up
        st = ORNAMENT_REPORT['stripe_head']
        if st['keys'] != keys or abs(st['step_mm'] - u) > 1e-3:
            raise RuntimeError('ornament: the stripe was fitted with %d keys %.3f apart and cut with %d %.3f apart' % (keys, u, st['keys'], st['step_mm']))
        st['offset_behind_widest_mm'] = off
        y, z = st['from_yz']
        gap = hypot(y - crest.y, z - crest.z)
        st['behind_front_edge_mm'] = round(gap, 1)
        if gap < 8.0 or y < crest.y:
            raise RuntimeError('ornament: the stripe comes within %.1f mm of the front\'s widest point' % gap)
        tb = part_bvh(tail)                       # the tail prints with +Y up; its stripe runs from the seam to 15 mm short of the tip
        tip = max(v.co.y for v in tail.data.vertices)
        cut(tail, 'stripe_tail', ornament.stripe(tb, [((0.01, y, Z4 + 700.0), (0.0, 0.0, -1.0))
                                                      for y in np.arange(STRIPE_TAIL_FROM, tip - 15.0, 0.5)], 1))
    CABLE_REPORT['letters'] = cable_letters(head)
    NAME_REPORT.update(plate_names(head))         # the name, both sides (owner, 2026-12-25)
    # The head prints without supports. Its outside overhangs by itself behind Q's petals (45 degrees) and on the lower bulb (30),
    # so the upper edges of the keys stay ledges there, 1 mm deep at most: reported, not refused.
    ORNAMENT_REPORT['ceilings_mm2'] = {}
    for part, down in ((head, 1.0), (tail, -1.0)):     # a ceiling faces the bed: +Y for the head (it prints -Y up), -Y for the tail
        slots = [m.name if m else '' for m in part.data.materials]
        flat = [p.area for p in part.data.polygons
                if 'groove' in slots and slots[p.material_index] == 'groove' and down * p.normal.y > cos(radians(32.0))]
        ORNAMENT_REPORT['ceilings_mm2'][part.name] = round(sum(flat), 1)
    print('ORNAMENT', json.dumps(ORNAMENT_REPORT))


def clean(ob):
    """merge near-duplicate vertices and drop sliver faces left by the booleans; keep the result only if still closed"""
    backup = ob.data.copy()
    n0, leave = len(ob.data.polygons), []
    bm = bmesh.new(); bm.from_mesh(ob.data); crossed = bool(self_crossings(bm)); bm.free()     # did the booleans leave any?
    for rad in (3.0, 3.0, 6.0, 12.0, 24.0):                            # dissolving a row of slivers can tear a long thin hole (version 3's body, along
        # the fill's roof, 2026-12-12) or fold neighbours through each other where there was no crossing before (same roof).
        # Leave the slivers round such a spot as they are (3 mm, more if that is not enough) and start again.
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if not any((v.co - c).length < rad for c in leave)], dist=0.003)
        bmesh.ops.dissolve_degenerate(bm, dist=0.003, edges=[e for e in bm.edges if not any((v.co - c).length < rad for v in e.verts for c in leave)])
        torn = [e for e in bm.edges if len(e.link_faces) == 1 and e.calc_length() > 0.15]
        bad = [v.co.copy() for e in torn for v in e.verts]
        if not bad and not crossed:
            bad = [c.copy() for pr in self_crossings(bm) for c in pr]
        if not bad:
            break
        leave += bad
        bm.free()
    else:
        raise RuntimeError('%s: the clean-up tears the surface at %s' % (ob.name, tuple(round(c, 1) for c in leave[-1])))
    if leave:
        print('clean', ob.name, 'left slivers alone near', sorted({tuple(round(c) for c in v) for v in leave}))
    # where coplanar walls of two outer solids were united, zero-area slivers can cross their neighbours (the
    # 2026-12-08 shape audit found two crossing triangle pairs at X 93.5, Y 104, where run 2's outer solid ends):
    # collapse the short edges within 0.5 mm of such a crossing's corners only. Collapsing round every zero-area face instead
    # folded one at the tray's rear corner into a sheet of no thickness.
    pairs = self_crossings(bm)
    if pairs:
        spots = [c for pr in pairs for c in pr]
        near = [e for e in bm.edges if any((e.verts[0].co - c).length < 0.5 or (e.verts[1].co - c).length < 0.5 for c in spots)]
        bmesh.ops.dissolve_degenerate(bm, edges=near, dist=0.25)
        left = self_crossings(bm)
        print('clean', ob.name, 'crossing triangle pairs', len(pairs), '->', len(left))
        if left:
            raise RuntimeError('%s: %d triangle pairs still cross after the clean-up, e.g. at %s' % (ob.name, len(left), tuple(round(c, 2) for c in left[0][0])))
    # dissolving a sliver can leave a hole a few hundredths of a millimetre across, with a loose edge beside it (the
    # body at X +-39.8 on the fill's roof, 2026-12-10; the whole clean-up was then thrown away and the crossing
    # triangles stayed in the part). Close such holes by merging their corners; anything larger is left to fail below.
    wire = [e for e in bm.edges if not e.link_faces]
    if wire:
        bmesh.ops.delete(bm, geom=wire, context='EDGES')
    open_v = {}
    for e in bm.edges:
        if len(e.link_faces) == 1:
            for v in e.verts:
                open_v.setdefault(v, []).append(e.other_vert(v))
    seen, holes = set(), 0
    for v0 in list(open_v):
        if v0 in seen:
            continue
        group, stack = [], [v0]
        while stack:
            v = stack.pop()
            if v in seen:
                continue
            seen.add(v); group.append(v)
            stack.extend(open_v[v])
        mid = sum((v.co for v in group), Vector()) / len(group)
        if max((v.co - mid).length for v in group) < 0.15:
            bmesh.ops.pointmerge(bm, verts=group, merge_co=mid); holes += 1
    if holes:
        print('clean', ob.name, 'micro-holes closed', holes)
    loose = [v for v in bm.verts if not v.link_edges]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    turned = shells.orient_shells(bm)                    # a buried hollow (a magnet's printed-in pocket) faces its air
    if turned:
        print('clean', ob.name, 'hollows turned to face inward', turned)
    ok = all(e.is_manifold for e in bm.edges) and len(bm.faces) > 0 and not self_crossings(bm)
    n1 = len(bm.faces)
    if ok:
        bm.to_mesh(ob.data); bm.free()
        bpy.data.meshes.remove(backup)
    else:
        opn = [e for e in bm.edges if not e.is_manifold]
        at = sorted({tuple(round(c) for c in (e.verts[0].co + e.verts[1].co) / 2) for e in opn})
        raise RuntimeError('%s: not closed after the clean-up: %d open edges near %s%s, %d self-crossings'
                           % (ob.name, len(opn), at[:12], ' ...' if len(at) > 12 else '', len(self_crossings(bm))))
    print('clean', ob.name, 'faces', n0, '->', n1)


# ============================== drilling guide (plan Task 9; design section 12) ==============================
# A printed frame that lies on the box top and puts the four stud holes where the head's holes expect them, and a 3 mm pilot hole
# at the box top's cable hole (layout.CABLE_HOLE, 12 mm, drilled from the pilot once the guide is off; one per cable from the head
# revision's Task 4 until 2026-12-23). It registers on
# the baffle face with a lip that hangs down in front (its back face on BAFFLE_Y, the box front) and on
# both side faces with two more lips, so it centres itself on any box width. Rings of 22 round 8.8 mm bores (an 8.5 mm pilot
# drill plus 0.3 for printing; the builder changes it to the insert's data sheet), 20 mm tall: a drill collar set on the
# ring's top stops each hole at 15 mm. 8 mm ribs join the rings to each other and to the lips. Prints upside down (-Z up),
# the frame's top on the bed, without supports. Q head (spec section 4, plan Task 6): the box's upper front corners are cut, 80 mm
# along each edge (layout.corner_cut), so the front lip stays between the cuts and the side lips behind them, GUIDE_CUT_CLEAR clear
# of each; the front lip hangs on two ribs straight ahead from the frame's front rib, inside its ends, over the box top.
GUIDE_T, GUIDE_BORE_D, GUIDE_RING_OD, GUIDE_RIB_W = 20.0, 8.8, 22.0, 8.0
GUIDE_LIP_T, GUIDE_LIP_DROP, GUIDE_SIDE_LEN, GUIDE_CUT_CLEAR = 4.0, 15.0, 120.0, 2.0
GUIDE_SIDE_CLEAR = 0.4      # each side lip off its box face: MDF width tolerance and PETG shrinkage (final review 2026-12-19)
GUIDE_PILOT_D, GUIDE_PILOT_RING_OD = 3.0, 10.0     # the cable hole's pilot bore and its ring, on a rib from the rear rib's middle


def rib_mesh(name, a, b, w, z0, z1):
    """a straight rib of width w from (x, y) a to b, between heights z0 and z1"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = hypot(dx, dy)
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    ring = lambda z: [(a[0] + nx, a[1] + ny, z), (b[0] + nx, b[1] + ny, z), (b[0] - nx, b[1] - ny, z), (a[0] - nx, a[1] - ny, z)]
    return sweep_mesh(name, [ring(z0), ring(z1)])


def build_guide():
    z0, z1 = layout.BOX_TOP_Z, layout.BOX_TOP_Z + GUIDE_T
    W2, yb = layout.BOX_W / 2, layout.BAFFLE_Y
    st = sorted(layout.STUDS, key=lambda s_: (s_[1], s_[0]))              # by Y, not by the list's order: front left, front right, rear left, rear right
    fl, fr, rl, rr = st
    xf = W2 - layout.CORNER_CUT - GUIDE_CUT_CLEAR                          # the front lip's half length: between the cuts
    ys = yb + layout.CORNER_CUT + GUIDE_CUT_CLEAR                          # the side lips' front ends: behind the cuts
    parts = [cylinder('g_ring', x, y, GUIDE_RING_OD / 2, z0, z1, n=64) for (x, y) in st]
    for a, b in ((fl, fr), (rl, rr), (fl, rl), (fr, rr)):                  # the frame
        parts.append(rib_mesh('g_rib', a, b, GUIDE_RIB_W, z0, z1))
    for sgn in (-1.0, 1.0):                                                 # to the front lip, from the front rib, inside its ends
        x = sgn * (xf - GUIDE_RIB_W / 2)
        parts.append(rib_mesh('g_rib', (x, fl[1]), (x, yb - GUIDE_LIP_T / 2), GUIDE_RIB_W, z0, z1))
    for (x, y) in (fl, fr):                                                 # to the side lips
        parts.append(rib_mesh('g_rib', (x, y), (copysign(W2 + GUIDE_SIDE_CLEAR + GUIDE_LIP_T / 2, x), y), GUIDE_RIB_W, z0, z1))
    parts.append(box_mesh('g_lip_front', (-xf, yb - GUIDE_LIP_T, z0 - GUIDE_LIP_DROP), (xf, yb, z1)))
    for sgn in (-1.0, 1.0):
        xa, xb = sorted((sgn * (W2 + GUIDE_SIDE_CLEAR), sgn * (W2 + GUIDE_SIDE_CLEAR + GUIDE_LIP_T)))
        parts.append(box_mesh('g_lip_side', (xa, ys, z0 - GUIDE_LIP_DROP), (xb, ys + GUIDE_SIDE_LEN, z1)))
    hx, hy = layout.CABLE_HOLE                                            # the cable hole's pilot ring, on a rib from the rear rib's middle
    parts.append(cylinder('g_pilot_ring', hx, hy, GUIDE_PILOT_RING_OD / 2, z0, z1, n=64))
    parts.append(rib_mesh('g_rib', ((rl[0] + rr[0]) / 2, (rl[1] + rr[1]) / 2), (hx, hy), GUIDE_RIB_W, z0, z1))
    guide = parts[0]
    guide.name = 'CH_DrillGuide'; guide.data.name = 'CH_DrillGuide'
    for t in parts[1:]:
        boolean(guide, t, 'UNION')
    for (x, y) in st:
        boolean(guide, cylinder('g_bore', x, y, GUIDE_BORE_D / 2, z0 - 1.0, z1 + 1.0, n=64), 'DIFFERENCE')
    boolean(guide, cylinder('g_pilot', hx, hy, GUIDE_PILOT_D / 2, z0 - 1.0, z1 + 1.0, n=64), 'DIFFERENCE')
    return guide


def check_guide(guide):
    """measured on the mesh: each bore's axis on its stud or cable hole, the bores' size and length, the lip faces on their planes, and
    their reach: the front lip's ends in X and the side lips' in Y (clear of the corner cuts, Q head)"""
    z0 = layout.BOX_TOP_Z
    vs = [v.co for v in guide.data.vertices]
    bores, err = [], 0.0
    for (x, y), bd in [(s_, GUIDE_BORE_D) for s_ in layout.STUDS] + [(layout.CABLE_HOLE, GUIDE_PILOT_D)]:
        ring = [v for v in vs if abs(hypot(v.x - x, v.y - y) - bd / 2) < 0.05]
        if len(ring) < 64:
            raise RuntimeError('guide: the bore at (%.1f, %.1f) has %d vertices on its circle' % (x, y, len(ring)))
        # least-squares circle (Kasa): the vertex average would lean towards the extra vertices the ribs leave on the rim
        A = np.array([[v.x, v.y, 1.0] for v in ring]); rhs = np.array([v.x * v.x + v.y * v.y for v in ring])
        sol = np.linalg.lstsq(A, rhs, rcond=None)[0]
        cx, cy = sol[0] / 2, sol[1] / 2
        err = max(err, hypot(cx - x, cy - y))
        bores.append(dict(xy=[round(cx, 3), round(cy, 3)], d=round(2 * max(hypot(v.x - x, v.y - y) for v in ring), 3),
                          length=round(max(v.z for v in ring) - min(v.z for v in ring), 3)))
    me = guide.data
    face = lambda n, tol=1e-4: [p for p in me.polygons if (p.normal - Vector(n)).length < tol]
    W2, yb = layout.BOX_W / 2, layout.BAFFLE_Y
    below = lambda p: min(me.vertices[i].co.z for i in p.vertices) < z0 - 1.0     # faces that reach down the box's faces
    front = [me.vertices[i].co.y for p in face((0, 1, 0)) if below(p) and p.center.y < yb + 1.0 for i in p.vertices]
    sides = {s: [me.vertices[i].co.x for p in face((-s, 0, 0)) if below(p) and s * p.center.x > W2 - 1.0 for i in p.vertices]
             for s in (-1, 1)}
    if not front or not sides[-1] or not sides[1]:
        raise RuntimeError('guide: a lip face is missing (front %d, sides %d / %d vertices)' % (len(front), len(sides[-1]), len(sides[1])))
    front_x = [me.vertices[i].co.x for p in face((0, 1, 0)) if below(p) and p.center.y < yb + 1.0 for i in p.vertices]
    side_y = [me.vertices[i].co.y for s in (-1, 1) for p in face((-s, 0, 0)) if below(p) and s * p.center.x > W2 - 1.0 for i in p.vertices]
    lip_y = sum(front) / len(front)
    side_x = [sum(sides[s]) / len(sides[s]) for s in (-1, 1)]
    plane_err = max([abs(v - yb) for v in front] + [abs(v - s * (W2 + GUIDE_SIDE_CLEAR)) for s in (-1, 1) for v in sides[s]])
    pilot = bores[len(layout.STUDS)]
    rep = dict(bores_xy=[b['xy'] for b in bores], bore_d_mm=bores[0]['d'], bore_length_mm=bores[0]['length'],
               pilot_d_mm=pilot['d'], pilot_length_mm=pilot['length'], pilot_ring_od_mm=GUIDE_PILOT_RING_OD,
               bore_axis_err_mm=round(err, 4), lip_face_y=round(lip_y, 4), side_faces_x=[round(x, 4) for x in side_x],
               lip_plane_err_mm=round(plane_err, 4), front_lip_x_mm=[round(min(front_x), 3), round(max(front_x), 3)],
               side_lip_y_mm=[round(min(side_y), 3), round(max(side_y), 3)], cut_clear_mm=GUIDE_CUT_CLEAR, side_clear_mm=GUIDE_SIDE_CLEAR, lip_drop_mm=GUIDE_LIP_DROP, ring_od_mm=GUIDE_RING_OD, rib_w_mm=GUIDE_RIB_W,
               depth_stop='a drill collar on the ring top: %.0f mm into the MDF at most' % (GUIDE_LIP_DROP),
               print='upside down: the frame top on the bed (-Z up), no supports')
    xf, ys = W2 - layout.CORNER_CUT - GUIDE_CUT_CLEAR, yb + layout.CORNER_CUT + GUIDE_CUT_CLEAR
    if err > 0.01 or plane_err > 0.01 or nonmanifold(guide) or max(map(abs, front_x)) > xf + 0.01 or min(side_y) < ys - 0.01:
        raise RuntimeError('guide: %s' % rep)
    return rep


# ============================== the cable guide (owner, 2026-12-23) ==============================
# Owner: "two custom pieces of 3d prints as guides for cables getting inside the mdf cabinet. One printed guide for the top guide
# and another one for the inside. Both connect with each other through a 12mm hole. The hole includes guides for two pairs of 14
# AWG cables. Each guide includes the embossed "W" and "T". The round top and inside guides must include a generous lip that serves
# the purpose of being glued or siliconed to the mdf so as to provide air sealing space. The cable guides to surpass the upper
# surface by 10mm as well as the interior surface by 10mm." One part, printed twice: on the box top over layout.CABLE_HOLE, and
# inside under the top panel, turned over about X (W stays on the left). Its lip (layout.CABLE_GUIDE) glued to the MDF; a body
# standing to `proud` off the MDF; two channels the pipes' oval (CABLE_BORE_L x CABLE_BORE_W, long side along Y), `divider` apart, W
# at -X; at the MDF face they run together into one opening of two touching ovals (a funnel `merge` deep), which fits the bare 12 mm
# hole with room for an off-centre guide; a putty pocket round both channels on the end face, the letters beside it. Prints on its
# lip as it lies on the box top, no supports.
# Prior art checked: compression glands (PG7, round cable 2 to 5 mm), multi-cord grips with flat-cord inserts (McMaster-Carr) and
# split grommets carry no marks and no glue lip; US 3580988 (1971) seals a speaker's cord with a resilient grommet, as the putty
# does here. The owner asked for printed guides; the oval is TL v2's pipe bore, the letters ornament.cutter's.
CABLE_CHANNEL_X = CABLE_BORE_W / 2 + layout.CABLE_GUIDE['divider'] / 2     # 2.95: each channel's axis off the hole's
CABLE_LOBE_Y = (CABLE_BORE_L - CABLE_BORE_W) / 2                          # 2.0: the oval's half-rounds' centres along Y
GUIDE_LETTER_X = 12.6            # each letter's centre off the hole's axis, along X (W at -X)
GUIDE_LETTER_WALL = 1.2          # plastic between a letter and the putty pocket or the body's edge, at least (3 lines of 0.4)
CABLE_GUIDE_ROOM = 25.0          # mm from the top guide's end face up to the tail, at least: the cords turn down into it there
CABLE_GUIDE_WALL_IN = 10.0       # the inside guide's lip this far from the box's inside faces, at least
CABLE_GUIDE_TO_PLATE = 5.0       # the top guide's lip this far behind the plate, at least


def cable_channel_xy(side):
    """(x, y) of the channel for the cable from that side (side < 0: the left pipe, W)"""
    cx, cy = layout.CABLE_HOLE
    return (cx + copysign(CABLE_CHANNEL_X, side), cy)


def rounded_rect(ax, ay, r, n=12):
    """outline, anticlockwise, at the distance r round the four points (+-ax, +-ay)"""
    out = []
    for cx, cy, a0 in ((ax, ay, 0.0), (-ax, ay, 0.5 * pi), (-ax, -ay, pi), (ax, -ay, 1.5 * pi)):
        out += [(cx + r * cos(a0 + 0.5 * pi * i / n), cy + r * sin(a0 + 0.5 * pi * i / n)) for i in range(n + 1)]
    return out


def rect_gap(p, ax, ay, r):
    """distance from p (x, y) outside it to the rounded rectangle rounded_rect(ax, ay, r)"""
    dx, dy = max(abs(p[0]) - ax, 0.0), max(abs(p[1]) - ay, 0.0)
    return hypot(dx, dy) - r


def guide_letter_place(ch, top):
    """place(p, h) for ornament.cutter: the letter ch on the guide's end face at Z top, read from behind the speaker (its up to -Y,
    its right to -X: a half turn of the drawing, not a mirror)"""
    cx, cy = layout.CABLE_HOLE
    C = (cx + (-GUIDE_LETTER_X if ch == 'W' else GUIDE_LETTER_X), cy)
    return lambda p, h: Vector((C[0] - p[0], C[1] - p[1], top + h)), C


def build_cable_guide():
    """CH_CableGuide as it lies on the box top over layout.CABLE_HOLE; its letters' report"""
    g = layout.CABLE_GUIDE
    (cx, cy), z0 = layout.CABLE_HOLE, layout.BOX_TOP_Z
    top = z0 + g['proud']
    prism = lambda name, outline, za, zb: sweep_mesh(name, [[(cx + u, cy + v, z) for (u, v) in outline] for z in (za, zb)])
    guide = cylinder('CH_CableGuide', cx, cy, g['lip_d'] / 2, z0, z0 + g['lip_t'], n=144)
    guide.data.name = 'CH_CableGuide'
    boolean(guide, cylinder('cg_body', cx, cy, g['body_d'] / 2, z0 + 1.0, top, n=144), 'UNION')    # 1 mm into the lip: no shared face
    r = CABLE_BORE_W / 2
    # the funnel: two touching ovals at the MDF face (and 0.2 into the part: no ring on the lip's face), out to the channels' outline
    # (0.05 inside it) at merge + 0.5
    funnel = sweep_mesh('cg_funnel', [[(cx + u, cy + v, z) for (u, v) in rounded_rect(ax, CABLE_LOBE_Y, r)]
                                      for ax, z in ((r, z0 - 1.0), (r, z0 + 0.2), (CABLE_CHANNEL_X - 0.05, z0 + g['merge'] + 0.5))])
    boolean(guide, funnel, 'DIFFERENCE')
    for s in (-1.0, 1.0):
        boolean(guide, prism('cg_channel', [(s * CABLE_CHANNEL_X + u, v) for (u, v) in oval(CABLE_BORE_L, CABLE_BORE_W)],
                             z0 + g['merge'], top + 1.0), 'DIFFERENCE')
    boolean(guide, prism('cg_pocket', rounded_rect(CABLE_CHANNEL_X, CABLE_LOBE_Y, r + g['pocket_grow']), top - g['pocket_depth'],
                         top + 1.0), 'DIFFERENCE')
    H, w, d = layout.GUIDE_LETTER_H, layout.GUIDE_LETTER_STROKE, layout.GUIDE_LETTER_DEPTH
    letters = {}
    for ch in ('W', 'T'):
        place, C = guide_letter_place(ch, top)
        polys = letter_outline(ch, H, w)
        pts = [(C[0] - p[0] - cx, C[1] - p[1] - cy) for p in polys[0][0]]
        bm, area, floor = ornament.cutter(polys, place, d, GUIDE_LETTER_DRAFT, lambda p: Vector((0.0, 0.0)))
        info = engrave_cut(guide, 'guide_letter_' + ch, (bm, dict(area_mm2=area, depth_mm=d), floor))
        info.update(centre_xy=[round(C[0], 2), round(C[1], 2)], cap_h_mm=H, stroke_mm=w,
                    to_pocket_mm=round(min(rect_gap(p, CABLE_CHANNEL_X, CABLE_LOBE_Y, r + g['pocket_grow']) for p in pts), 2),
                    to_edge_mm=round(g['body_d'] / 2 - max(hypot(*p) for p in pts), 2))
        letters[ch] = info
    return guide, letters


def check_cable_guide(guide, letters, tail):
    """measured on the mesh: the lip flat on the MDF, the end face `proud` off it, the opening at the MDF face inside the 12 mm
    hole, each channel through, the divider and the putty pocket, the letters clear of the pocket and the edge; the room to the tail
    over it, its lip behind the plate, and the inside one's lip clear of the box's inside faces"""
    g = layout.CABLE_GUIDE
    (cx, cy), z0 = layout.CABLE_HOLE, layout.BOX_TOP_Z
    top = z0 + g['proud']
    vs = [v.co for v in guide.data.vertices]
    bvh, tb = part_bvh(guide), part_bvh(tail)
    face = [hypot(v.x - cx, v.y - cy) for v in vs if abs(v.z - z0) < 1e-4 and hypot(v.x - cx, v.y - cy) < layout.CABLE_HOLE_D]
    open_r = max(face)
    down = Vector((0.0, 0.0, -1.0))
    through = []
    for s in (-1.0, 1.0):              # the channel's axis, its half-rounds' centres, 0.1 inside its inner side (the outer one narrows
        x = cx + s * CABLE_CHANNEL_X   # into the funnel)
        for dx, dy in ((0.0, 0.0), (0.0, CABLE_LOBE_Y), (0.0, -CABLE_LOBE_Y), (-s * (CABLE_BORE_W / 2 - 0.1), 0.0)):
            through.append(bvh.ray_cast(Vector((x + dx + 0.003, cy + dy + 0.002, top + 1.0)), down, g['proud'] + 3.0)[0] is None)
    mid = bvh.ray_cast(Vector((cx + 0.003, cy + 0.002, top + 1.0)), down, g['proud'] + 3.0)   # the divider, under the pocket's floor
    divider_top = top + 1.0 - mid[3] if mid[0] is not None else None
    ups = [tb.ray_cast(Vector((cx + s * CABLE_CHANNEL_X, cy, top)), Vector((0.0, 0.0, 1.0)), 500.0)[3] for s in (-1.0, 1.0)]
    if None in ups:                    # final review 2026-12-23, M8: the hole moved out from under the tail
        raise RuntimeError('cable guide: no tail above the hole at (%g, %g): the cords would not turn down under it' % (cx, cy))
    room = min(ups)
    # sizes measured on the mesh (final review 2026-12-23, I3): the lip on the bed face, the body on the end face, each channel by rays
    # from its axis half-way up its straight part (between the funnel's top and the putty pocket's floor)
    lip_d = 2 * max(hypot(v.x - cx, v.y - cy) for v in vs if abs(v.z - z0) < 1e-4)
    body_d = 2 * max(hypot(v.x - cx, v.y - cy) for v in vs if abs(v.z - top) < 1e-4)
    zc = (z0 + g['merge'] + 0.5 + top - g['pocket_depth']) / 2
    chan = []
    for s in (-1.0, 1.0):
        o = Vector((cx + s * CABLE_CHANNEL_X + 0.001, cy + 0.0013, zc))
        hit = lambda d: bvh.ray_cast(o, Vector(d), 20.0)[3]
        chan.append([round(hit((0.0, 1.0, 0.0)) + hit((0.0, -1.0, 0.0)), 3), round(hit((1.0, 0.0, 0.0)) + hit((-1.0, 0.0, 0.0)), 3)])
    # the thickest cord the hole takes (final review 2026-12-23, I2): the opening at the MDF face is the cord's two lobes with
    # CABLE_CLEAR round them, rounded_rect(rl, pitch / 2, rl) with rl = lobe / 2 + clear, so its far edge lies hypot(rl, pitch / 2) + rl
    # from the axis; kept 0.4 inside the hole's radius R that gives rl = (R^2 - (pitch / 2)^2) / (2 R), at today's pitch
    R_ = layout.CABLE_HOLE_D / 2 - 0.4
    max_lobe = 2 * ((R_ ** 2 - (CABLE_PITCH / 2) ** 2) / (2 * R_) - CABLE_CLEAR)
    lip_r = g['lip_d'] / 2
    W2, inner_top = layout.BOX_W / 2, layout.BOX_TOP_Z - layout.MDF_T
    walls = dict(back=(layout.box_back_y() - layout.MDF_T) - (cy + lip_r), front=(cy - lip_r) - (layout.BAFFLE_Y + layout.BAFFLE_T),
                 left=(cx - lip_r) - (-W2 + layout.MDF_T), right=(W2 - layout.MDF_T) - (cx + lip_r))
    cords_r = hypot(CABLE_LOBE_D / 2, CABLE_PITCH / 2) + CABLE_LOBE_D / 2   # two cords side by side, touching: four wires at (+-2, +-2)
    rep = dict(hole_xy=[cx, cy], hole_d_mm=layout.CABLE_HOLE_D, lip_d_mm=round(lip_d, 3), lip_t_mm=g['lip_t'], body_d_mm=round(body_d, 3),
               channels_measured_mm=chan, max_lobe_d_mm=math.floor(max_lobe * 100) / 100,
               glue_land_mm=round(lip_r - layout.CABLE_HOLE_D / 2, 1),
               proud_mm=round(max(v.z for v in vs) - z0, 3), bed_z=round(min(v.z for v in vs), 3),
               channel_mm=[round(CABLE_BORE_L, 2), round(CABLE_BORE_W, 2)], channel_x=[round(cx - CABLE_CHANNEL_X, 2), round(cx + CABLE_CHANNEL_X, 2)],
               divider_mm=g['divider'], channels_through=all(through), divider_from_z=round(divider_top - z0, 2) if divider_top else None,
               opening_r_mm=round(open_r, 3), opening_margin_mm=round(layout.CABLE_HOLE_D / 2 - open_r, 3),
               cords_r_mm=round(cords_r, 3), cords_margin_mm=round(layout.CABLE_HOLE_D / 2 - cords_r, 3),
               pocket_depth_mm=g['pocket_depth'], letters=letters,
               room_to_tail_mm=round(room, 1), lip_behind_plate_mm=round(cy - lip_r - layout.Y_SEAM, 1),
               inside_lip_to_walls_mm={k: round(v, 1) for k, v in walls.items()}, inside_top_z=inner_top,
               print='on its lip, end face up, no supports; print two (top, and inside turned over about X)')
    problems = []
    if nonmanifold(guide):
        problems.append('not closed')
    if abs(rep['proud_mm'] - g['proud']) > 1e-3 or abs(rep['bed_z'] - z0) > 1e-3:
        problems.append('end face %.3f off the MDF, lowest point at %.3f' % (rep['proud_mm'], rep['bed_z']))
    if not all(through):
        problems.append('a channel is not open from end to end')
    if rep['opening_margin_mm'] < 0.4:
        problems.append('the opening at the MDF face reaches %.2f mm of the hole\'s %.1f radius: a %g mm hole takes a cord of at most %.2f mm a '
                        'conductor (this one %.2f); a thicker cord needs a larger hole (layout.CABLE_HOLE_D), the owner\'s call'
                        % (open_r, layout.CABLE_HOLE_D / 2, layout.CABLE_HOLE_D, max_lobe, CABLE_LOBE_D))
    if abs(lip_d - g['lip_d']) > 0.05 or abs(body_d - g['body_d']) > 0.05:
        problems.append('lip %.2f and body %.2f across, %g and %g wanted' % (lip_d, body_d, g['lip_d'], g['body_d']))
    if any(abs(L_ - CABLE_BORE_L) > 0.05 or abs(W_ - CABLE_BORE_W) > 0.05 for L_, W_ in chan):
        problems.append('channels %s, %.2f x %.2f wanted' % (chan, CABLE_BORE_L, CABLE_BORE_W))
    if divider_top is None or abs(divider_top - (top - g['pocket_depth'])) > 0.02:
        problems.append('no divider under the putty pocket\'s floor (%s)' % divider_top)
    if room < CABLE_GUIDE_ROOM:
        problems.append('%.1f mm up to the tail (%g wanted)' % (room, CABLE_GUIDE_ROOM))
    if rep['lip_behind_plate_mm'] < CABLE_GUIDE_TO_PLATE:
        problems.append('the lip %.1f mm behind the plate' % rep['lip_behind_plate_mm'])
    if min(walls.values()) < CABLE_GUIDE_WALL_IN:
        problems.append('the inside lip %s from the box\'s inside faces' % rep['inside_lip_to_walls_mm'])
    for ch, l_ in letters.items():
        if min(l_['to_pocket_mm'], l_['to_edge_mm']) < GUIDE_LETTER_WALL:
            problems.append('letter %s: %.2f mm from the pocket, %.2f from the edge' % (ch, l_['to_pocket_mm'], l_['to_edge_mm']))
    if problems:
        raise RuntimeError('cable guide: ' + '; '.join(problems))
    return rep


# ============================== Q's front, its back and what lies near it (Q head 2026-12-24; spec checks 1 and 2) ==============================
Q_BACK_CLEAR = 2.0               # Q's back keeps at least this much from the features on the bubble (brief, test_q_back_meets_cleanly)


def q_back_points(step_deg=0.5, n_back=200):
    """Q's back as built, as points (n, 3): every step_deg round the axis, its profile (q_profile.profile, n_back points from the widest
    point to its end on the bubble) where it stands more than 0.05 mm off the bubble's outside, less what the cut to the box took"""
    pts = []
    for k in range(int(round(360.0 / step_deg))):
        th = radians(k * step_deg)
        back = qp.profile(th, FRONT_N, n_back)[1]
        off = np.array([r - head_outer_r(float(y)) for r, y in back])
        b = back[off > 0.05]
        pts.append(np.c_[b[:, 0] * sin(th), b[:, 1], Z4 - b[:, 0] * cos(th)])
    P = np.vstack(pts)
    return P[~in_cut_tool(P)]


def _seg_dist(P, a, b):
    """distances from the points P (n, 3) to the segment a-b"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0.0, 1.0)
    return np.linalg.norm(P - (a + t[:, None] * (b - a)), axis=1)


def q_back_clearance(head):
    """least distance (mm) from Q's back (q_back_points) to each feature on the bubble near it: the cable pipes' bosses (each a capsule
    round its axis, from CABLE_BOSS_IN inside to its outer end, as thick as the boss's corner), the W and T letters (their outlines),
    the scoops (each cut as made, scoop_cut: beyond its faces, above the plate, out to SCOOP_BOUND_OVER_BUBBLE past the bubble's
    outside, behind Q's nose; a point inside one counts as 0) and the two low seam screws (their capsules, seam_screw_segments). The stripe is left out: it is
    meant to lie on Q's back (ruling R16). Raises under Q_BACK_CLEAR"""
    P = q_back_points()
    hw, hl = CABLE_BORE_W / 2 + layout.CABLE_PIPE_WALL, CABLE_BORE_L / 2 + layout.CABLE_PIPE_WALL
    out = dict(cable_pipes=min(float(_seg_dist(P, f['pt'](-CABLE_BOSS_IN, 0.0, 0.0)[:], f['pt'](f['t_out'], 0.0, 0.0)[:]).min()) - hypot(hw, hl)
                               for f in CABLE_PIPES))
    for ch, edge in sorted(LETTER_EDGES.items()):
        E = np.array([c[:] for c in edge])
        out['letter_' + ch] = float(min(np.linalg.norm(P - e, axis=1).min() for e in E))
    low = min(abs(a) for a in layout.SEAM_SCREW_AZ)
    out['low_seam_screws'] = min(float(_seg_dist(P, a[:], b[:]).min()) - r for nm, a, b, r in seam_screw_segments()
                                 if abs(abs(float(nm.split('_')[-1])) - low) < 1e-6)
    xf, y_front = layout.scoop_face_x(), min(y for _, y in layout.STUDS)
    sc = 99.0
    for k, (x, y) in enumerate([(x, y) for (x, y) in layout.STUDS if y == y_front]):
        cut = scoop_cut('scoop_probe%d' % k, copysign(1.0, x), xf, y)
        bvh, (x0, x1, y0, y1, z0, z1) = part_bvh(cut), bbox(cut)
        for p in P:
            v = Vector(p)
            dist = bvh.find_nearest(v)[3]
            # inside by ray parity, within the cutter's box only (the nearest face's normal misjudged points far off an edge: the
            # first Q build counted a point above the axis, 60 mm from the cut, as inside)
            if x0 - 0.1 <= v.x <= x1 + 0.1 and y0 - 0.1 <= v.y <= y1 + 0.1 and z0 - 0.1 <= v.z <= z1 + 0.1 and is_inside(bvh, v):
                dist = 0.0
            sc = min(sc, dist)
        me = cut.data; bpy.data.objects.remove(cut); bpy.data.meshes.remove(me)
    out['scoops'] = sc
    out = {k: round(v, 2) for k, v in out.items()}
    bad = {k: v for k, v in out.items() if v < Q_BACK_CLEAR}
    if bad:
        raise RuntimeError('Q\'s back comes within %.1f mm of %s' % (Q_BACK_CLEAR, bad))
    return out, len(P)


def q_front_report(head):
    """the report's q_front block, as the build knows it (the audit adds the front against q_profile on the mesh, max_dev_mm, and the
    wall where the back meets the bubble, min_wall_at_meet_mm): the driver's front and the box front's Y, where Q's backs meet the
    bubble (q_profile.meet_y, its unrounded crease, every 0.5 degree), and Q's back against the features near it"""
    meets = [qp.meet_y(radians(0.5 * k)) for k in range(91)]           # a tip to a gap; Q repeats every 90 degrees, mirrored at 45
    clear, n = q_back_clearance(head)
    return dict(driver_front_y=round(es.DRIVER_FRONT_Y, 4), baffle_y=round(layout.BAFFLE_Y, 4), ring_y=round(qp.ring_y(), 4),
                meet_y_min=round(min(meets), 2), meet_y_max=round(max(meets), 2), features_clear_mm=clear, back_points=n,
                widest_r=[round(qp.widest_r(radians(45.0)), 2), round(qp.widest_r(0.0), 2)])


def main():
    width = layout.box_width_problems(layout.BOX_W)       # first, before any modelling (final review 2026-12-19)
    if width:
        raise RuntimeError('box width: ' + '; '.join(width))
    off = layout.pad_floor_problems(layout.BOX_W)         # and the pads' lands on the floor (Q head, plan Task 6): the corner ovals follow
    if off:                                               # the box's corners, the floor's front edge Q's nose
        raise RuntimeError('box width %.1f: the pads do not fit the floor: %s' % (layout.BOX_W, '; '.join(off)))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
    head, head_info = build_head()
    CABLE_REPORT.update(cable_bosses(head))       # Task 5: while the cage's pieces are kept (the scoops' check frees FIT_PIECES)
    print('CABLE', json.dumps(CABLE_REPORT))
    if '--cable-only' in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []):
        print('CABLE_OK', json.dumps(CABLE_REPORT))          # review focus 2: the pipes for another cord, without the rest
        return
    base_plate(head)                              # the head revision's Task 4: the plate (before the cut since the Q head), the scoops,
    cut = cut_to_box(head)                        # the feet and their pads
    plate = check_plate(head)
    scoop = scoops(head)
    foot_list, holes = feet(head)
    cut['cut'].update(check_cut(head))
    pads, cut['cut']['verts_inside_block_outside_lands'] = pad_lands(head, layout.PADS)
    gaps, pairs = feature_gaps(holes)
    for f in foot_list:
        k = layout.stud_key(f['x'], f['y'])
        f['pad_to_hole_mm'] = round(pairs[('stud_' + k, 'hole_' + k)], 2)
    for c in holes:
        me = c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(me)
    print('PLATE', json.dumps(plate)); print('SCOOPS', json.dumps(scoop)); print('FEET', json.dumps(foot_list))
    tail = build_tail()
    add_wool_gates(tail, 'tail')                  # its three fins (owner 2026-12-23)
    tail_rep = check_tail(tail)
    shape = bubble_shape(head)
    seam_built = seam_joint(head, tail)           # after check_tail: the insert holes' roofs lean 61.6 degrees, as the seat's do
    print('TAIL', json.dumps(tail_rep)); print('BUBBLE_SHAPE', json.dumps(shape)); print('RIBS', json.dumps(RIB_REPORT))
    print('CUT', json.dumps(cut)); print('PADS', json.dumps(pads))
    engrave(head, tail)
    MAGNET_REPORT.update(printed_magnet_pockets(head))   # the protector's magnets, printed in (plan Task 5)
    print('MAGNETS', json.dumps(MAGNET_REPORT))
    if os.environ.get('CH_PRECLEAN'):             # diagnosis only: the head as the booleans left it
        bpy.ops.wm.save_as_mainfile(filepath=os.environ['CH_PRECLEAN'], copy=True)
    clean(head); clean(tail)
    air = bubble_volume(head, tail)
    print('BUBBLE', json.dumps(air))
    guard, ginfo, gseats = build_guard(head)
    clean(guard)
    GUARD_REPORT.update(guard=ginfo, **guard_extras(head, guard, gseats))
    print('GUARD', json.dumps(GUARD_REPORT))
    ring = build_ring(head)
    clean(ring); clean(head)
    RING_REPORT.update(check_ring(head, ring))
    CABLE_REPORT.update(check_cable(head))        # the pipes again, on the finished head
    MAGNET_REPORT.update(check_magnets(head))     # the magnets' pockets on the finished head (spec check 11)
    print('MAGNETS', json.dumps(MAGNET_REPORT))
    cable_guide, guide_letters = build_cable_guide()   # before the routes: they pass over it and drop into its channels
    print('CABLE_ROUTES', json.dumps(check_cable_routes((head, tail), cable_guide)))
    for f, sp in zip(foot_list, check_spanner(head, cable_routes())):   # on the finished head, the cables' routes as obstacles
        f.update(sp)
    print('SPANNER', json.dumps(foot_list))
    SEAM_REPORT.update(check_seam(head, tail), built=seam_built)
    print('SEAM', json.dumps(SEAM_REPORT))
    TEST_PIECES_REPORT = test_pieces(head, tail)
    print('TESTPIECES', json.dumps(TEST_PIECES_REPORT))
    print('RING', json.dumps(RING_REPORT))
    wool = check_wool({'head': head, 'tail': tail})
    print('WOOL', json.dumps(wool))
    support, head_print = build_rib_support(head, tail)  # the head as finished stays as it is; its print file is head_print
    print('SUPPORT', json.dumps(SUP_REPORT))
    guide = build_guide()
    GUIDE = check_guide(guide)
    print('GUIDE', json.dumps(GUIDE))
    CABLE_GUIDE_REPORT = check_cable_guide(cable_guide, guide_letters, tail)
    print('CABLE_GUIDE', json.dumps(CABLE_GUIDE_REPORT))
    print('HEADINFO', json.dumps(head_info))
    q_front = q_front_report(head)
    print('Q_FRONT', json.dumps(q_front))
    print('RIBHOLES', json.dumps([(r['rib'], r['part'], r['where'], len(r['holes']), r['removed_cm3']) for r in RIB_HOLES]))
    report = dict(
        blender=bpy.app.version_string,
        source=dict(repo='printed-transmission-line-speaker', commit='7afe734'),
        params=dict(Z4=Z4, BOX_W=layout.BOX_W, Y_SEAT=Y_SEAT, Y_SEAM=layout.Y_SEAM, SOCKET_Y0=SOCKET_Y0, SOCKET_R=SOCKET_R, WALL=WALL,
                    Y_FIX=Y_FIX),
        head_info=head_info, q_front=q_front, cut=cut['cut'], floor=cut['floor'], plate=plate, feet=foot_list, scoops=scoop, pads=pads, cable=CABLE_REPORT,
        feature_gaps_min_mm=gaps,
        bubble_shape=shape, tail=tail_rep, bubble=air, seam=SEAM_REPORT,
        wool=dict(summary=wool, gates=WOOL_REPORT, t_mm=WOOL_T, eye_mm=[2 * WOOL_EYE[0], 2 * WOOL_EYE[1]]),
        rib_holes=dict(rim_mm=RIB_HOLE_RIM, web_mm=RIB_HOLE_WEB, aspect=RIB_HOLE_ASPECT, ribs=RIB_HOLES,
                       count=sum(len(r['holes']) for r in RIB_HOLES),
                       removed_cm3=round(sum(r['removed_cm3'] for r in RIB_HOLES), 1)),
        guard=GUARD_REPORT, magnets=MAGNET_REPORT, ring=RING_REPORT, cage_hooks=HOOK_REPORT, cage_ribs=RIB_REPORT, rib_support=SUP_REPORT, cage_bars_on_floor=BAR_REPORT, ornament=ORNAMENT_REPORT, name=NAME_REPORT, guide=GUIDE, cable_guide=CABLE_GUIDE_REPORT, test_pieces=TEST_PIECES_REPORT,
        booleans=dict(total=len(BOOL_LOG), fallbacks=[b for b in BOOL_LOG if b[3] != 'MANIFOLD' or b[4] != 'ok']),
        parts={})
    for ob in (head, guard, ring, tail, guide, cable_guide):
        report['parts'][ob.name] = dict(nonmanifold=nonmanifold(ob), plastic_cm3=volume(ob) / 1000.0, bbox=bbox(ob),
                                        verts=len(ob.data.vertices), faces=len(ob.data.polygons))
        print(ob.name, json.dumps(report['parts'][ob.name]))
    # ---- mass and centre of gravity
    items = []
    vw, cw = back_fill_props()
    for ob in (head, ring, tail):
        v, cg = mass_props(ob)
        v, cx_, cy_, cz_ = abs(v), cg[0], cg[1], cg[2]
        if ob is head:                            # Q's nose is infill, not solid plastic: take the share that is air off, at its centre
            less = (1.0 - BACK_FILL) * vw
            cx_, cy_, cz_, v = (v * cx_ - less * cw[0]) / (v - less), (v * cy_ - less * cw[1]) / (v - less), (v * cz_ - less * cw[2]) / (v - less), v - less
        items.append(dict(name=ob.name, kg=v * PETG, x=cx_, y=cy_, z=cz_))
    items.append(dict(name='driver', kg=DRIVER_KG, x=0.0, y=Y_SEAT + DRIVER_CG_BEHIND_SEAT, z=Z4))
    for nm, kg, yy in EXTRAS:
        items.append(dict(name=nm, kg=kg, x=0.0, y=yy, z=Z4))
    for nm, kg, xx, yy, zz in hardware_items():
        items.append(dict(name=nm, kg=kg, x=xx, y=yy, z=zz))
    ms = magnet_seats()                           # the head's four magnets, printed in, each in the middle of its pocket
    items.append(dict(name='%d magnets %g x %g in the head' % (len(ms), MAG_D, MAG_T), kg=len(ms) * pi / 4 * MAG_D ** 2 * MAG_T * NDFEB,
                      x=sum(s['x'] for s in ms) / len(ms), y=sum(s['roof_y'] + s['back_y'] for s in ms) / (2 * len(ms)),
                      z=sum(s['z'] for s in ms) / len(ms)))
    mt = sum(i['kg'] for i in items)
    cgx = sum(i['kg'] * i['x'] for i in items) / mt
    cgy = sum(i['kg'] * i['y'] for i in items) / mt; cgz = sum(i['kg'] * i['z'] for i in items) / mt
    pa, pcx, pcy = layout.pads_area_centre()          # spec check 10: the pads' area centre against the centre of gravity, and the
    pads_rep = dict(area_mm2=round(pa, 1), centre=[round(pcx, 3), round(pcy, 3)],     # centre of gravity inside their support
                    to_cg_mm=round(hypot(pcx - cgx, pcy - cgy), 2), support=layout.support((cgx, cgy)))
    report['mass'] = dict(items=items, total_kg=mt, cg_x=cgx, cg_y=cgy, cg_z=cgz, hardware_kg=HARDWARE_KG, pads=pads_rep,
                          assumptions='PETG 1.27 g/cm3 solid, except Q\'s nose, counted at %d %% (sparse infill); '
                                      'driver %.1f kg with its centre of gravity %g mm behind the seat face'
                                      % (round(100 * BACK_FILL), DRIVER_KG, DRIVER_CG_BEHIND_SEAT))
    print('MASS', json.dumps([dict(n=i['name'], kg=round(i['kg'], 2), y=round(i['y'], 1)) for i in items]))
    print('CG total %.2f kg  y=%.1f z=%.1f' % (mt, cgy, cgz))
    print('PADS CG', json.dumps(dict((k, v) for k, v in pads_rep.items() if k != 'support')), 'support min', pads_rep['support']['cg_min_mm'])
    if pads_rep['to_cg_mm'] > layout.CG_PAD_MAX or not pads_rep['support']['inside']:
        raise RuntimeError('pads: their area centre %.1f mm from the centre of gravity (%.0f at most), the centre of gravity %s their support'
                           % (pads_rep['to_cg_mm'], layout.CG_PAD_MAX, 'inside' if pads_rep['support']['inside'] else 'outside'))
    print('BOOLEANS', len(BOOL_LOG), 'fallbacks', report['booleans']['fallbacks'])
    json.dump(report, open(os.path.join(HERE, OUT + '_report.json'), 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, OUT + '.blend'))
    print('SAVED', os.path.join(HERE, OUT + '.blend'))


if __name__ == '__main__':
    main()
