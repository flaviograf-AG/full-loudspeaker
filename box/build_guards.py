"""The woofer's T guard, the side radiators' X guards, the sockets that hold them and their drilling templates.
Design: docs/superpowers/specs/2026-12-19-driver-guards-design.md (owner's request 2026-12-19; the details are my calls).

Run headless from box/:  blender -b ../head/closed_head.blend --python build_guards.py
(the head's model is needed only to check the woofer's guard against the head). Writes guards_report.json, guards.blend
and print/BX_*.stl; raises on any failed check.

Every part is built where it prints: z up in print. A guard lies on its front face (z = 0), its feet rise towards the MDF,
whose face is at z = MDF_Z; the bulbs stand on top. A socket stands on its flange; a template on its MDF side.
Prior art checked: B107 ball-stud clip (owner's picture; shape and size), speaker-grille peg-and-cup fasteners (press-fit
cups in MDF), the Bayer/Covestro snap-fit guide (prong strain 1.5 t y / L^2), the head's coax guard (arm section, print
orientation, overhang check). Helpers are the head's (head/build_closed_head.py)."""
import json
import math
import os
import sys
from math import cos, pi, radians, sin

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'head'))
import box_layout as B                                                # noqa: E402
import layout                                                         # noqa: E402
import build_closed_head as bh                                        # noqa: E402

# ---- the drivers (data sheets in datasheets/)
WOOFER_FRAME_R, WOOFER_PROUD = 117.0, B.WOOFER_SURROUND_H - B.WOOFER_INSET   # SB23MFCL45-4 flush in its recess: surround 7.1 mm proud
WOOFER_TRAVEL = 18.0                 # my bound, 1.5 x Xmax: SB gives only 24 mm linear p-p (coil 32 mm in an 8 mm gap)
RAD_FRAME_R, RAD_FLANGE_T, RAD_PROUD = 109.0, B.RAD_FLANGE_T, B.RAD_SURROUND_H - B.RAD_INSET   # SB20PFCR-00, flush: surround 8.8 mm proud
RAD_TRAVEL = 11.0                    # Xmech, data sheet; the added mass bolts on the back (M6 at the rear)

# ---- guards
ARM_W, ARM_H, HUB_R = 5.0, 14.0, 8.0   # arm across the sound and along it (the coax guard's 4 x 12, made twice as stiff)
CLEAR = 31.0                         # the arms' back face in front of the MDF face
MDF_Z = ARM_H + CLEAR                # the MDF face, in print
FOOT_R = 5.5
FLANGE_D, FLANGE_T = 14.0, 1.2       # socket flange, on the MDF face
WOOFER_ANCHOR_GAP = 1.5              # flange edge to the woofer's frame edge: the frame lies in a Ø235 recess 10 deep (owner, 2026-12-27: flush),
#                                      and this leaves 3 mm of MDF between the recess and a socket's Ø10 hole (WOOFER_WEB_MIN)
RAD_ANCHOR_GAP = 1.5                 # the radiators', flush since the same day: 3 mm to their Ø219 recesses as well
WOOFER_WEB_MIN = 3.0
# degrees from straight up, positive towards +x: a T whose arms rise 26 degrees. 64, not 55 (ruling R33, 2026-12-25): with the woofer
# 232 mm under the coax, at 55 the upper sockets came 2.6 mm off the upper front corner cuts and left 5.7 mm of MDF behind the cut face
WOOFER_AZ = (-64.0, 64.0, 180.0)
RAD_AZ = (45.0, 135.0, 225.0, 315.0)

# ---- bulb and socket, along w = distance from the MDF face towards the guard (the socket's inside has w < 0)
THROAT_R, FLARE_W0, FLARE_W1, CAVITY_R, CAVITY_W1 = 2.7, -0.4, -1.2, 3.5, -5.0   # flare at 45 degrees from the throat to the cavity
BULB_R, NECK_R, SLOT_W, PRELOAD = 3.3, 2.2, 1.6, 0.2
BULB_W0 = (THROAT_R + FLARE_W0) - NECK_R + PRELOAD      # the bulb's 45-degree underside sits PRELOAD into the flare
BULB_CYL_W = 1.0                     # the bulb's widest part, along w
BULB_TIP_R = 1.0
BORE_R, BORE_DEPTH = 3.75, 11.0      # the bore in the foot round the neck: the prongs bend from its floor
BODY_R, RIB_R, BODY_L, RIBS, RIB_W = 4.9, 5.3, 12.0, 6, 1.2
HOLE_D, HOLE_DEPTH = 10.0, 13.0
PETG = bh.PETG                       # kg per mm3

# ---- templates
# The drivers lie flush, so no frame stands out for a ring to hug (it did until 2026-12-27): a lip under the ring drops into the empty
# recess, before the driver goes in. Printed face down, the lip up.
TPL_RING_W, TPL_H, TPL_BUSH_R, TPL_BORE_R = 5.0, 12.0, 8.0, 5.1
TPL_LIP_W, TPL_LIP_H, TPL_LIP_CLEAR = 4.0, 5.0, 0.2       # the lip's wall and depth; its play in the recess, on the radius
TPL_POINTER, TPL_NOTCH = 6.0, 2.0      # index marks (final review 2026-12-19): a pointer out at straight up, notches in at 90/270
SIDE_HOLE_MIN, FLANGE_EDGE_MIN = 5.0, 10.0   # the T's upper holes off the side panels' inner faces; flanges off the box edge
# The T's flanges off the corner cuts' edges on the baffle face (ruling R33). Less than FLANGE_EDGE_MIN on purpose: that rule was
# written for the square side edge; the cut's edge is an obtuse MDF edge (about 125 degrees between the baffle and the cut face),
# backed by the glued backing block, so 10.39 mm of MDF stands behind the cut face there (set by the block, box_layout
# mdf_behind_cut). No arm angle keeps 10 from both edges: 64 degrees gives 10.2 from the side edge and 6.6 from the cut's edge
# (11.1 and 7.5, rule 7, until the sockets moved 1 mm out for the woofer's recess, 2026-12-27)
FLANGE_CUT_EDGE_MIN = 6.5
# The 5 mm rule guards a baffle that sits between the sides (design §3: the hole would meet the side's joint). The box
# (box/box_layout.py, 2026-12-23) has the baffle over the sides' front edges: the 13 mm hole in the 22 mm baffle never
# reaches a side, so there the clearance is reported and not enforced.
BAFFLE_BETWEEN_SIDES = False

# ---- the braces' router guide (spec 2026-12-26-crossover-on-the-floor-design.md, 8.3): one plate that sits on a brace's face and cuts the
# four windows with a top-bearing pattern bit. In use the lip hangs down round the brace's edge; in print it rises, the router's face
# is the bed face and is the flat first layer. Print frame: centred on the plate, X = -(u - u_mid) (the router's side is the bed face,
# seen from below u runs the other way), Y = v - v_mid. u across from the brace's left edge, v from its front edge
BRACE_PLATE_T = 10.0
BRACE_LIP = dict(depth=6.0, width=4.0, clear=0.5)
BRACE_MARK_D = 3.0
BRACE_TEXT, BRACE_TEXT_H, BRACE_TEXT_DEPTH = 'BACK', 8.0, 0.6   # cut into the bed face; reads right from the router's side
BRACE_TEXT_GAP = 10.0                # from the mark to the letters' left edge, along u (the mark's side that is clear of the bar's end)
BRACE_BIT = 'top-bearing pattern bit, 12.7 or 12 mm, cutting length >= 25'
TEXT_OUT = 3.0                       # how far the letters' cutter runs out past the bed face
REPORT = {}


def z_of_w(w):
    return MDF_Z - w


def cyl(name, c, r, z0, z1, n=48):
    return bh.sweep_mesh(name, [[(c[0] + r * cos(2 * pi * k / n), c[1] + r * sin(2 * pi * k / n), z) for k in range(n)] for z in (z0, z1)])


def rings(name, c, prof, n=48):
    """solid of revolution about the vertical line through c: prof = [(z, r)], z rising, r > 0"""
    return bh.sweep_mesh(name, [[(c[0] + r * cos(2 * pi * k / n), c[1] + r * sin(2 * pi * k / n), z) for k in range(n)] for z, r in prof])


def bar(name, a, b, half_w, z0, z1, sec=None):
    """a straight arm from a to b (plan points), across +-half_w; sec: [(across, z)] outline, default a box"""
    d = Vector((b[0] - a[0], b[1] - a[1], 0.0)).normalized(); s = Vector((-d.y, d.x, 0.0))
    sec = sec or [(-half_w, z0), (half_w, z0), (half_w, z1), (-half_w, z1)]
    return bh.sweep_mesh(name, [[tuple(Vector((p[0], p[1], 0.0)) + s * u + Vector((0, 0, z))) for (u, z) in sec] for p in (a, b)])


def anchors(az_list, r):
    """plan points of the anchors: x towards +x as seen from the front (in print the guard lies face down: x' = -x)"""
    return [(r * sin(radians(a)), r * cos(radians(a))) for a in az_list]


def print_checks(ob, engraved: float = 0.0):
    """no face above the bed hangs flatter than 45 degrees and no point starts in the air (the head guard's rule).
    engraved (ruling R1, crossover-on-the-floor plan; default off, which leaves the result as it was): the depth of letters cut into
    the bed face. Their roofs are flat faces that face down, that deep above the bed, and print as short bridges a stroke wide; when
    engraved > 0, the faces facing down that lie wholly at or below z0 + engraved + 0.05 are left out of flattest_face_deg and
    reported instead as engraved_roofs (how many) and engraved_roofs_z (the distinct heights of their corners above the bed, sorted,
    to 0.01), so a caller can check that nothing but the letters' roofs was left out"""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
    z0 = min(v.co.z for v in bm.verts)
    down = [f for f in bm.faces                                                    # faces under 0.01 mm2 (the socket roof's
            if f.normal.z < -1e-4 and min(v.co.z for v in f.verts) > z0 + 0.05 and f.calc_area() > 0.01]   # 0.05 mm tip) print as nothing
    roofs = {f for f in down if engraved > 0.0 and max(v.co.z for v in f.verts) <= z0 + engraved + 0.05}
    flat = [math.degrees(math.acos(min(1.0, -f.normal.z))) for f in down if f not in roofs]
    roofs_z = sorted({round(v.co.z - z0, 2) for f in roofs for v in f.verts})
    lows = [v for v in bm.verts if v.co.z > z0 + 0.05 and v.link_edges and all(e.other_vert(v).co.z > v.co.z + 1e-4 for e in v.link_edges)]
    air_at = [[round(v.co.x, 1), round(v.co.y, 1), round(v.co.z, 2)] for v in lows[:6]]
    bm.free()
    bb = bh.bbox(ob)
    out = dict(nonmanifold=bh.nonmanifold(ob), flattest_face_deg=round(min(flat) if flat else 90.0, 1), starts_in_air=len(lows),
               starts_in_air_at=air_at,
               size_mm=[round(bb[1] - bb[0], 1), round(bb[3] - bb[2], 1), round(bb[5] - bb[4], 1)],
               cm3=round(bh.volume(ob) / 1000.0, 1), grams=round(bh.volume(ob) * PETG * 1000.0, 1))
    if engraved > 0.0:
        out.update(engraved_roofs=len(roofs), engraved_roofs_z=roofs_z)
    return out


def bulb_profile():
    """the bulb and its neck as [(w, r)], from the foot's bore floor to the tip (w falls towards the tip)"""
    w_floor = FLANGE_T + BORE_DEPTH                                     # the bore floor, in front of the MDF face
    w_widest = BULB_W0 - (BULB_R - NECK_R)
    w_cyl = w_widest - BULB_CYL_W
    w_tip = w_cyl - (BULB_R - BULB_TIP_R)
    return [(w_floor + 0.5, NECK_R), (BULB_W0, NECK_R), (w_widest, BULB_R), (w_cyl, BULB_R), (w_tip, BULB_TIP_R)]


def bore_profile():
    """the socket's bore as [(w, r)], from the flange's face inwards"""
    roof = CAVITY_W1 - CAVITY_R
    return [(FLANGE_T, THROAT_R), (FLARE_W0, THROAT_R), (FLARE_W1, CAVITY_R), (CAVITY_W1, CAVITY_R), (roof, 0.0)]


def r_at(prof, w):
    for (wa, ra), (wb, rb) in zip(prof, prof[1:]):
        if min(wa, wb) - 1e-9 <= w <= max(wa, wb) + 1e-9 and abs(wb - wa) > 1e-9:
            return ra + (rb - ra) * (w - wa) / (wb - wa)
    return None


def snap_report():
    bp, sp = bulb_profile(), bore_profile()
    ws = [FLANGE_T - k * 0.01 for k in range(int((FLANGE_T - bp[-1][0]) / 0.01) + 1)]
    inter = []
    for w in ws:
        rb, rs = r_at(bp, w), r_at(sp, w)
        if rb is not None and rs is not None:
            inter.append((rb - rs, w))
    worst, at = max(inter)
    free = [-(d) for d, w in inter if w < FLARE_W1 - 0.3]                # in the cavity: clearance all round
    prong_t = (2 * NECK_R - SLOT_W) / 2
    length = (bp[0][0] - 0.5) - (BULB_W0 - (BULB_R - NECK_R))            # bore floor to the bulb's widest
    squeeze = BULB_R - THROAT_R
    return dict(bulb_d=2 * BULB_R, throat_d=2 * THROAT_R, cavity_d=2 * CAVITY_R, neck_d=2 * NECK_R, slot_w=SLOT_W,
                squeeze_to_pass_mm=round(squeeze, 3), prong_thickness_mm=round(prong_t, 2), prong_length_mm=round(length, 1),
                strain_pct=round(100 * 1.5 * prong_t * squeeze / length ** 2, 2), preload_mm=round(worst, 3), preload_at_w=round(at, 2),
                cavity_clear_mm=round(min(free), 3), foot_to_flange_gap_mm=0.0, slot_inside_foot_bore=SLOT_W / 2 < BORE_R and BULB_R + 0.1 < BORE_R)


def build_guard(name, az_list, r_anchor):
    pts = anchors(az_list, r_anchor)
    pts = [(-x, y) for (x, y) in pts]                                   # face down in print
    g = cyl(name, (0.0, 0.0), HUB_R, 0.0, ARM_H)
    sec = [(-ARM_W / 2, 0.0), (ARM_W / 2, 0.0), (ARM_W / 2, ARM_H - 2.5), (ARM_W / 2 - 1.2, ARM_H), (-ARM_W / 2 + 1.2, ARM_H), (-ARM_W / 2, ARM_H - 2.5)]
    z_foot = z_of_w(FLANGE_T)
    bp = bulb_profile()
    for i, p in enumerate(pts):
        bh.boolean(g, bar('%s_arm%d' % (name, i), (0.0, 0.0), p, ARM_W / 2, 0.0, ARM_H, sec), 'UNION')
        bh.boolean(g, cyl('%s_foot%d' % (name, i), p, FOOT_R, 0.0, z_foot), 'UNION')
        bh.boolean(g, cyl('%s_bore%d' % (name, i), p, BORE_R, z_foot - BORE_DEPTH, z_foot + 1.0), 'DIFFERENCE')
        bh.boolean(g, rings('%s_bulb%d' % (name, i), p, [(z_of_w(w), r) for (w, r) in bp]), 'UNION')
        d = Vector((p[0], p[1], 0.0)).normalized()                     # the slot lies along the arm: the prongs bend sideways
        s = Vector((-d.y, d.x, 0.0))
        lo, hi = z_foot - BORE_DEPTH - 0.3, z_of_w(bp[-1][0]) + 1.0   # 0.3 into the floor: no faces shared with it
        corners = [Vector((p[0], p[1], 0.0)) + d * a + s * b + Vector((0, 0, z)) for a in (-BULB_R - 0.1, BULB_R + 0.1)
                   for b in (-SLOT_W / 2, SLOT_W / 2) for z in (lo, hi)]
        bh.boolean(g, bh.hull_object('%s_slot%d' % (name, i), corners), 'DIFFERENCE')
    return g, pts


def measure_guard(g, frame_r):
    """nearest approach to the MDF face inside the frame's circle (where the cones move): from the mesh"""
    near = min(MDF_Z - v.co.z for v in g.data.vertices if math.hypot(v.co.x, v.co.y) < frame_r)
    return round(near, 3)


def to_head(g):
    """the woofer's guard in the head's frame: print x' = -x, the plan's y is height above the woofer's centre, the front
    face is CLEAR + ARM_H in front of the baffle. A proper rotation (no mirror): (x, y, z) -> (-x, z, y) has det +1."""
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, layout.BAFFLE_Y - MDF_Z), (0, 1, 0, layout.WOOFER_Z), (0, 0, 0, 1)))
    ob = bpy.data.objects.new(g.name + '_in_place', g.data.copy()); bpy.context.scene.collection.objects.link(ob)
    ob.data.transform(M)
    return ob


def build_socket():
    bp = bore_profile()
    zs = lambda w: FLANGE_T - w                                         # flange face on the bed
    s = rings('BX_Socket', (0.0, 0.0), [(0.0, FLANGE_D / 2), (FLANGE_T, FLANGE_D / 2)])
    bh.boolean(s, rings('sk_body', (0.0, 0.0), [(FLANGE_T - 0.5, BODY_R), (FLANGE_T + BODY_L - 0.5, BODY_R), (FLANGE_T + BODY_L, BODY_R - 0.5)]), 'UNION')
    for k in range(RIBS):
        a = 2 * pi * k / RIBS; d = Vector((cos(a), sin(a), 0.0)); t = Vector((-sin(a), cos(a), 0.0))
        pts = [d * r + t * u + Vector((0, 0, z)) for r in (BODY_R - 0.4, RIB_R) for u in (-RIB_W / 2, RIB_W / 2) for z in (FLANGE_T - 0.2, FLANGE_T + BODY_L - 1.0)]
        bh.boolean(s, bh.hull_object('sk_rib%d' % k, pts), 'UNION')
    cut = [(zs(w), r) for (w, r) in bp]
    cut = [(-1.0, THROAT_R)] + cut[1:-1] + [(cut[-1][0] - 0.0, 0.05)]  # through the bed; the roof cone ends in a point (0.05 to keep it closed)
    bh.boolean(s, rings('sk_bore', (0.0, 0.0), cut, n=64), 'DIFFERENCE')
    return s


def prism(name, pts, z0, z1):
    return bh.sweep_mesh(name, [[(x, y, z) for (x, y) in pts] for z in (z0, z1)])


def radial(az, r, t):
    """plan point at azimuth az (from +y towards +x), r out from the centre and t across"""
    a = radians(az)
    return (r * sin(a) + t * cos(a), r * cos(a) - t * sin(a))


def index_marks(t, r_out):
    """measured on the mesh: rays in the ring's mid-plane from outside towards the centre, at the marks and at a plain spot"""
    bm = bmesh.new(); bm.from_mesh(t.data); tree = BVHTree.FromBMesh(bm); bm.free()

    def edge(az):
        o = Vector(radial(az, r_out + 20.0, 0.0) + (TPL_H / 2,))
        hit = tree.ray_cast(o, -Vector((o.x, o.y, 0.0)).normalized())
        return r_out + 20.0 - hit[3]
    return dict(pointer_deg=0.0, pointer_out_mm=round(edge(0.0) - r_out, 3), notches_deg=[90.0, 270.0],
                notch_depth_mm=[round(r_out - edge(a), 3) for a in (90.0, 270.0)], plain_edge_mm=round(edge(20.0) - r_out, 3),
                use='draw a plumb line and a level line through the driver centre on the MDF, outside the recess; '
                    'pointer on the plumb line above, notches on the level line')


def build_template(name, recess_r, pts):
    """printed with its outer face on the bed (z 0), the face on the MDF at TPL_H and the lip above it. The anchors are symmetric left to
    right, so turning it over changes nothing"""
    r_lip = recess_r - TPL_LIP_CLEAR
    r_in, r_out = r_lip - TPL_LIP_W, recess_r + TPL_RING_W
    if {(round(-x, 3), round(y, 3)) for x, y in pts} != {(round(x, 3), round(y, 3)) for x, y in pts}:
        raise RuntimeError('%s: the bores are not symmetric left to right' % name)
    t = rings(name, (0.0, 0.0), [(0.0, r_out), (TPL_H, r_out), (TPL_H, r_lip), (TPL_H + TPL_LIP_H, r_lip)], n=256)
    bh.boolean(t, prism(name + '_pointer', [radial(0.0, r_out - 1.0, -4.0), radial(0.0, r_out - 1.0, 4.0),
                                            radial(0.0, r_out + TPL_POINTER, 0.0)], 0.0, TPL_H), 'UNION')
    for i, p in enumerate(pts):                                        # bushes first, then ONE cut for the inside
        bh.boolean(t, cyl('%s_bush%d' % (name, i), p, TPL_BUSH_R, 0.0, TPL_H, n=64), 'UNION')
    bh.boolean(t, rings(name + '_inside', (0.0, 0.0), [(-1.0, r_in), (TPL_H + TPL_LIP_H + 1.0, r_in)], n=256), 'DIFFERENCE')
    for i, p in enumerate(pts):
        bh.boolean(t, cyl('%s_hole%d' % (name, i), p, TPL_BORE_R, -1.0, TPL_H + 1.0, n=64), 'DIFFERENCE')
    for az in (90.0, 270.0):
        bh.boolean(t, prism('%s_notch%d' % (name, az), [radial(az, r_out - TPL_NOTCH, 0.0), radial(az, r_out + 1.0, 2.0),
                                                       radial(az, r_out + 1.0, -2.0)], -1.0, TPL_H + 1.0), 'DIFFERENCE')
    errs = []
    for p in pts:                                                       # Kasa least-squares circle through each bore's rim
        vs = [v.co for v in t.data.vertices if abs(math.hypot(v.co.x - p[0], v.co.y - p[1]) - TPL_BORE_R) < 0.05]
        A = [[v.x, v.y, 1.0] for v in vs]; b = [-(v.x ** 2 + v.y ** 2) for v in vs]
        import numpy as np
        sol = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]
        cx, cy = -sol[0] / 2, -sol[1] / 2
        errs.append(round(math.hypot(cx - p[0], cy - p[1]), 4))
    over = [math.hypot(v.co.x, v.co.y) for v in t.data.vertices if v.co.z > TPL_H + 1.0]
    return t, dict(recess_r=recess_r, lip_r=round(max(over), 3), lip_h=round(max(v.co.z for v in t.data.vertices) - TPL_H, 3), index_marks=index_marks(t, r_out), bores=[[round(p[0], 2), round(p[1], 2)] for p in pts], bore_d=2 * TPL_BORE_R,
                   bore_error_mm=errs)


def rounded_rect(x0, y0, x1, y1, r, n=16):
    """the outline of a rectangle with R r corners, counter-clockwise, n segments to a corner"""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            t = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * cos(t), cy + r * sin(t)))
    return pts


def text_solid(name, body, height, depth, out, x, y, from_start=False):
    """letters as a cutter, in a print frame where the bed face is the face they are read on: a text object in Blender's built-in font
    (no font file, so every machine gives the same mesh), converted to a mesh, scaled to height tall, from out below the bed to depth
    above it. Turned over about y, as render_boards.label(flip=True) turns its labels, so that they read right seen from below, the
    bed face's outside (from -z in print); the reading direction is then -x. Their middle is at (x, y), or, with from_start, the
    first letter's edge is at x. Shared by build_feet.letters and build_brace_template"""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.font = bpy.data.fonts.load('<builtin>', check_existing=True)
    cu.body = body
    cu.extrude = 1.0                                                   # a solid from z -1 to +1, scaled below
    tmp = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)        # the text's caps and sides come apart: one closed solid
    xs, ys = [v.co.x for v in bm.verts], [v.co.y for v in bm.verts]
    s = height / (max(ys) - min(ys))
    x_mid = x - s * (max(xs) - min(xs)) / 2 if from_start else x
    half = (depth + out) / 2
    M = (Matrix.Translation(Vector((x_mid, y, (depth - out) / 2)))
         @ Matrix.Diagonal(Vector((-1.0, 1.0, -1.0, 1.0)))                 # turned over about y (det +1)
         @ Matrix.Diagonal(Vector((s, s, half, 1.0)))
         @ Matrix.Translation(Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, 0.0))))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts[:])
    return bh.new_object(name, bm)


def boundary_loops(bm, faces):
    """the closed loops of vertex coordinates that bound the set of faces (a loop's edge has one of the faces on one side only)"""
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for e in bm.edges:
        if sum(1 for f in e.link_faces if f in faces) == 1:
            parent[find(e.verts[0].index)] = find(e.verts[1].index)
    loops = {}
    for i in list(parent):
        loops.setdefault(find(i), []).append(bm.verts[i].co.copy())
    return list(loops.values())


def measure_brace_template(ob, u_mid, v_mid, mark_uv):
    """everything measured on the mesh, in the brace's frame (u = u_mid - x, v = y + v_mid): the loops that bound the bed face (its
    outer edge, each opening, the mark, the letters), told apart by size; the up-facing faces' two levels (the plate's top, which is
    the pocket's floor, and the lip's top) and the pocket's outline on that floor; each opening's corner radius; the letters' roofs
    (the faces cut 0.6 above the bed). The corner radius: the arc's middle vertex lies r * (sqrt 2 - 1) from the bounding box's corner"""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update(); bm.verts.ensure_lookup_table()
    z0 = min(v.co.z for v in bm.verts)
    bed = {f for f in bm.faces if f.normal.z < -0.999 and all(abs(v.co.z - z0) < 1e-4 for v in f.verts)}

    def frame(vs):                                                      # [u0, u1, v0, v1]
        us, vv = [u_mid - c.x for c in vs], [c.y + v_mid for c in vs]
        return [min(us), max(us), min(vv), max(vv)]
    loops = [(vs, frame(vs)) for vs in boundary_loops(bm, bed)]
    openings = sorted([(vs, b) for vs, b in loops if 40.0 < b[1] - b[0] < 100.0 and 40.0 < b[3] - b[2] < 150.0], key=lambda o: (o[1][2], o[1][0]))
    marks = [b for vs, b in loops if abs(b[1] - b[0] - BRACE_MARK_D) < 0.5 and abs(b[3] - b[2] - BRACE_MARK_D) < 0.5
             and math.hypot((b[0] + b[1]) / 2 - mark_uv[0], (b[2] + b[3]) / 2 - mark_uv[1]) < 3.0]
    radii = []
    for vs, b in openings:
        for cu, cv in ((b[0], b[2]), (b[0], b[3]), (b[1], b[2]), (b[1], b[3])):
            radii.append(min(math.hypot(u_mid - c.x - cu, c.y + v_mid - cv) for c in vs) / (math.sqrt(2.0) - 1.0))
    up = [f for f in bm.faces if f.normal.z > 0.999]
    levels = sorted({round(f.verts[0].co.z - z0, 3) for f in up})
    pocket = [frame(vs) for vs in boundary_loops(bm, {f for f in up if abs(f.verts[0].co.z - z0 - levels[0]) < 1e-3})]
    pocket = max(pocket, key=lambda b: (b[1] - b[0]) * (b[3] - b[2])) if pocket else None
    whole = frame([v.co for v in bm.verts])
    roofs = [f for f in bm.faces if f.normal.z < -0.999 and f not in bed and abs(f.verts[0].co.z - z0 - BRACE_TEXT_DEPTH) < 0.05]
    rz = [v.co.z - z0 for f in roofs for v in f.verts]
    rv = [v.co for f in roofs for v in f.verts]
    bm.free()
    if len(marks) != 1 or not roofs or len(levels) != 2 or pocket is None or len(openings) != 4:
        raise RuntimeError('brace template: %d marks, %d openings, %d letter roofs, up-facing levels %s found on the mesh'
                           % (len(marks), len(openings), len(roofs), levels))
    mk = marks[0]
    inner = [pocket[1] - pocket[0], pocket[3] - pocket[2]]
    return dict(openings=[b for vs, b in openings], opening_corner_r=round(sum(radii) / len(radii), 3),
                mark=dict(d=round(((mk[1] - mk[0]) + (mk[3] - mk[2])) / 2, 3), uv=[round((mk[0] + mk[1]) / 2, 3), round((mk[2] + mk[3]) / 2, 3)]),
                plate_t=levels[0], lip=dict(depth=round(levels[1] - levels[0], 3), width=round(((whole[1] - whole[0]) - inner[0]) / 4 + ((whole[3] - whole[2]) - inner[1]) / 4, 3),
                                            clear=round((inner[0] - B.IW) / 4 + (inner[1] - B.ID) / 4, 3)),
                pocket_clear_uv=[round((inner[0] - B.IW) / 2, 3), round((inner[1] - B.ID) / 2, 3)],
                pocket_uv=[round(x, 3) for x in pocket],
                text=dict(depth=round(sum(rz) / len(rz), 3), box=[round(x, 2) for x in frame(rv)]))


def build_brace_template(name='BX_BraceTemplate'):
    """the braces' router guide, as printed: the plate on the bed (z 0 to BRACE_PLATE_T), the lip rising from its edge, the four
    windows and the mark through, BACK cut into the bed face beside the mark. Sizes from box_layout: the brace is IW x ID, the lip
    stands BRACE_LIP['clear'] off it all round; the windows are B.brace_windows() in the brace's frame (u = x + IW / 2, v = y - (Y0 + TB))"""
    lip = BRACE_LIP
    w, d = B.IW + 2 * (lip['clear'] + lip['width']), B.ID + 2 * (lip['clear'] + lip['width'])
    u_mid, v_mid = B.IW / 2, B.ID / 2                                   # the plate's centre, in the brace's frame
    h = BRACE_PLATE_T + lip['depth']
    t = prism(name, [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], 0.0, h)
    wi, di = B.IW + 2 * lip['clear'], B.ID + 2 * lip['clear']
    bh.boolean(t, prism(name + '_pocket', [(-wi / 2, -di / 2), (wi / 2, -di / 2), (wi / 2, di / 2), (-wi / 2, di / 2)],
                        BRACE_PLATE_T, h + 1.0), 'DIFFERENCE')
    for i, (x0, x1, y0, y1) in enumerate(B.brace_windows()):           # print frame: X = -(u - u_mid), Y = v - v_mid
        u0, u1, v0, v1 = x0 + u_mid, x1 + u_mid, y0 - (B.Y0 + B.TB), y1 - (B.Y0 + B.TB)
        bh.boolean(t, prism('%s_window%d' % (name, i), rounded_rect(-(u1 - u_mid), v0 - v_mid, -(u0 - u_mid), v1 - v_mid, B.BRACE_CORNER_R),
                            -1.0, h + 1.0), 'DIFFERENCE')
    hx, hy = B.wire_hole_xy()
    mark_uv = (hx + B.IW / 2, hy - (B.Y0 + B.TB))
    bh.boolean(t, cyl(name + '_mark', (-(mark_uv[0] - u_mid), mark_uv[1] - v_mid), BRACE_MARK_D / 2, -1.0, h + 1.0, n=64), 'DIFFERENCE')
    bh.boolean(t, text_solid(name + '_text', BRACE_TEXT, BRACE_TEXT_H, BRACE_TEXT_DEPTH, TEXT_OUT, -(mark_uv[0] + BRACE_TEXT_GAP - u_mid),
                             mark_uv[1] - v_mid, from_start=True), 'DIFFERENCE')
    m = measure_brace_template(t, u_mid, v_mid, mark_uv)
    p = print_checks(t, engraved=BRACE_TEXT_DEPTH)
    return t, dict(size_mm=p['size_mm'], plate_t=m['plate_t'], lip=m['lip'], pocket_uv=m['pocket_uv'], pocket_clear_uv=m['pocket_clear_uv'],
                   openings=[[round(x, 3) for x in o] for o in m['openings']], opening_corner_r=m['opening_corner_r'], mark=m['mark'],
                   text=BRACE_TEXT, text_depth_mm=m['text']['depth'], text_box_uv=m['text']['box'], bit=BRACE_BIT, parts=p)


HATCH_TPL = dict(plate_t=10.0, lip_depth=6.0, lip_w=4.0, clear=0.5, top_bar=25.0, ring_clear=0.25, ring_t=18.0)
HATCH_BIT = 'top-bearing pattern bit 12.7 mm, cutting length 12.7 at most; the opening\'s last 3 mm with one of 25 or more'


def build_hatch_template(name='BX_HatchTemplate'):
    """the router guide for the hatch in the right side, as printed: a plate on the bed whose window is the lid's recess, with a lip that
    hooks over the side's front, back and bottom edges, FRONT cut into the bed face; and the ring that then stands in the routed
    recess, whose window is the opening. Side coordinates u, v (box_layout HATCH); print frame X = -(u - u_mid), Y = v - v_mid"""
    k = HATCH_TPL
    e = k['clear'] + k['lip_w']
    r0, r1, s0, s1 = B.hatch_rect('recess')
    top = s1 + k['top_bar']
    u_mid, v_mid, h = B.ID / 2, (top - e) / 2, k['plate_t'] + k['lip_depth']
    rect = lambda u0, u1, v0, v1: [(-(u1 - u_mid), v0 - v_mid), (-(u0 - u_mid), v0 - v_mid), (-(u0 - u_mid), v1 - v_mid), (-(u1 - u_mid), v1 - v_mid)]
    t = prism(name, rect(-e, B.ID + e, -e, top), 0.0, h)
    bh.boolean(t, prism(name + '_pocket', rect(-k['clear'], B.ID + k['clear'], -k['clear'], top + 5.0), k['plate_t'], h + 1.0), 'DIFFERENCE')
    bh.boolean(t, prism(name + '_window', rounded_rect(-(r1 - u_mid), s0 - v_mid, -(r0 - u_mid), s1 - v_mid, B.hatch_corner_r('recess')),
                        -1.0, h + 1.0), 'DIFFERENCE')
    bh.boolean(t, text_solid(name + '_text', 'FRONT', BRACE_TEXT_H, BRACE_TEXT_DEPTH, TEXT_OUT, -(6.0 - u_mid), s1 + k['top_bar'] / 2 - v_mid,
                             from_start=True), 'DIFFERENCE')
    o0, o1, p0, p1 = B.hatch_rect('opening')
    um, vm, c = (r0 + r1) / 2, (s0 + s1) / 2, k['ring_clear']
    ring = prism('BX_HatchRing', rounded_rect(-(r1 - c - um), s0 + c - vm, -(r0 + c - um), s1 - c - vm, B.hatch_corner_r('recess') - c), 0.0, k['ring_t'])
    bh.boolean(ring, prism('ring_window', rounded_rect(-(o1 - um), p0 - vm, -(o0 - um), p1 - vm, B.hatch_corner_r('opening')), -1.0, k['ring_t'] + 1.0),
               'DIFFERENCE')
    # measured on the meshes: the loops that bound the template's bed face and the ring's, in side coordinates
    def loops(ob, cu, cv):
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update(); bm.verts.ensure_lookup_table()
        bed = {f for f in bm.faces if f.normal.z < -0.999 and all(abs(v.co.z) < 1e-4 for v in f.verts)}
        out = [[min(cu - q.x for q in vs), max(cu - q.x for q in vs), min(cv + q.y for q in vs), max(cv + q.y for q in vs)] for vs in boundary_loops(bm, bed)]
        bm.free()
        return sorted(([round(x, 3) for x in b] for b in out), key=lambda b: -(b[1] - b[0]) * (b[3] - b[2]))
    a, b = loops(t, u_mid, v_mid), loops(ring, um, vm)
    pt, pr = print_checks(t, engraved=BRACE_TEXT_DEPTH), print_checks(ring)
    return t, ring, dict(k, bit=HATCH_BIT, outer_uv=a[0], window_uv=a[1], ring_outer_uv=b[0], ring_window_uv=b[1], parts=dict(template=pt, ring=pr))


def export(ob, path):
    me = ob.data.copy(); tmp = bpy.data.objects.new('export_' + ob.name, me); bpy.context.scene.collection.objects.link(tmp)
    bb = bh.bbox(tmp)
    me.transform(Matrix.Translation(Vector((-(bb[0] + bb[1]) / 2, -(bb[2] + bb[3]) / 2, -bb[4]))))
    for o in bpy.context.scene.objects:
        o.select_set(False)
    tmp.select_set(True); bpy.context.view_layer.objects.active = tmp
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0, ascii_format=False,
                          forward_axis='Y', up_axis='Z', use_scene_unit=False, apply_modifiers=False)
    bpy.data.objects.remove(tmp); bpy.data.meshes.remove(me)


def place(ob, M, name, colour):
    c = bpy.data.objects.new(name, ob.data.copy()); bpy.context.scene.collection.objects.link(c)
    c.data.transform(M); c.color = colour
    return c


def render_pictures(head, wg, rg, sk, wpts_front, rpts, wg_pts_print):
    """the woofer's T in place under the head, the radiator's X on its panel, and a cut through a seated bulb"""
    out = os.path.join(HERE, 'renders'); os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    for _p in sc.render.bl_rna.properties:             # no metadata in the PNGs (as the head's renders): the .blend's path,
        if _p.identifier.startswith('use_stamp'):      # the date and the times changed from run to run and machine to machine
            setattr(sc.render, _p.identifier, False)
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'
    sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
    cam_d = bpy.data.cameras.new('g_cam'); cam = bpy.data.objects.new('g_cam', cam_d); sc.collection.objects.link(cam)
    cam_d.type = 'ORTHO'; cam_d.clip_start = 1.0; cam_d.clip_end = 20000.0; sc.camera = cam

    def shoot(name, direction, target, scale, res=(1000, 1000)):
        d = Vector(direction).normalized()
        cam.location = Vector(target) + d * 4000.0
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam_d.ortho_scale = scale
        sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
        sc.render.filepath = os.path.join(out, name + '.png')
        bpy.ops.render.render(write_still=True)

    def block(name, lo, hi, colour):
        vs = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.color = colour
        return o

    def frame(name, c, r_out, r_in, y0, y1, colour, n=96):
        bm = bmesh.new()
        rs = [[bm.verts.new((c[0] + r * cos(2 * pi * k / n), y, c[1] + r * sin(2 * pi * k / n))) for k in range(n)]
              for (r, y) in ((r_out, y0), (r_out, y1), (r_in, y1), (r_in, y0))]
        for a_ in range(4):
            for k in range(n):
                bm.faces.new((rs[a_][k], rs[a_][(k + 1) % n], rs[(a_ + 1) % 4][(k + 1) % n], rs[(a_ + 1) % 4][k]))
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.color = colour
        return o

    for o in sc.objects:
        o.hide_render = True
    made = []
    hw, B = layout.BOX_W / 2, layout.BAFFLE_Y
    head.hide_render = False; head.color = (0.80, 0.80, 0.84, 1)
    gbox = bh.box_mesh('g_box', (-hw, B, layout.BOX_TOP_Z - 450.0), (hw, B + 400.0, layout.BOX_TOP_Z))
    gbox.color = (0.86, 0.86, 0.86, 1)
    made.append(gbox)
    for s in (-1, 1):                    # the upper front corner cuts (head/layout.py corner_cut), as box/build_box.py makes them
        n, _ = layout.corner_cut(s, layout.BOX_W)
        corner = Vector((s * hw, B, layout.BOX_TOP_Z))
        tri = [corner + Vector(v) * layout.CORNER_CUT for v in ((-s, 0, 0), (0, 0, -1), (0, 1, 0))]
        mid = (tri[0] + tri[1] + tri[2]) / 3.0
        bh.boolean(gbox, bh.hull_object('g_cut', [p + (p - mid).normalized() * 5.0 for p in tri] +
                                       [corner + Vector(tuple(float(v) for v in n)) * 20.0]), 'DIFFERENCE')
    made.append(frame('g_wframe', (0.0, layout.WOOFER_Z), WOOFER_FRAME_R, 102.5, B - 0.3, B + 8.5, (0.25, 0.25, 0.28, 1)))   # flush; 0.3 proud here, so that it shows
    made.append(frame('g_wcone', (0.0, layout.WOOFER_Z), 102.5, 0.01, B - 4.0, B + 0.5, (0.45, 0.45, 0.5, 1)))
    Mg = Matrix(((-1, 0, 0, 0), (0, 0, 1, B - MDF_Z), (0, 1, 0, layout.WOOFER_Z), (0, 0, 0, 1)))
    made.append(place(wg, Mg, 'g_wguard', (0.95, 0.5, 0.1, 1)))
    for i, (x, y) in enumerate(wpts_front):
        Ms = Matrix(((-1, 0, 0, x), (0, 0, 1, B - FLANGE_T), (0, 1, 0, layout.WOOFER_Z + y), (0, 0, 0, 1)))
        made.append(place(sk, Ms, 'g_wsock%d' % i, (0.2, 0.45, 0.8, 1)))
    shoot('guard_woofer_front', (0, -1, 0), (0.0, B, layout.WOOFER_Z + 60.0), 520.0)
    shoot('guard_woofer_three_quarter', (-0.9, -1.0, 0.35), (0.0, B, layout.WOOFER_Z + 40.0), 560.0)
    for o in made:
        o.hide_render = True
    head.hide_render = True
    # the radiator's X on a side panel (x = 0 plane, looking from +x): a panel, the frame, the guard and its sockets
    Mr = Matrix(((0, 0, 1, -MDF_Z), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))    # the panel's face at x = 0, outside at x < 0; det +1
    made2 = [block('g_panel', (0.0, -180.0, -225.0), (layout.MDF_T, 180.0, 225.0), (0.86, 0.86, 0.86, 1))]
    bm = bmesh.new()
    n = 96
    rs = [[bm.verts.new((x, r * cos(2 * pi * k / n), r * sin(2 * pi * k / n))) for k in range(n)]
          for (r, x) in ((RAD_FRAME_R, RAD_FLANGE_T), (RAD_FRAME_R, -0.3), (93.5, -0.3), (93.5, RAD_FLANGE_T))]   # flush; 0.3 proud here, so that it shows
    for a_ in range(4):
        for k in range(n):
            bm.faces.new((rs[a_][k], rs[a_][(k + 1) % n], rs[(a_ + 1) % 4][(k + 1) % n], rs[(a_ + 1) % 4][k]))
    me = bpy.data.meshes.new('g_rframe'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('g_rframe', me); sc.collection.objects.link(o); o.color = (0.25, 0.25, 0.28, 1); made2.append(o)
    made2.append(place(rg, Mr, 'g_rguard', (0.95, 0.5, 0.1, 1)))
    for i, (x, y) in enumerate(rpts):
        Ms = Matrix(((0, 0, 1, -FLANGE_T), (1, 0, 0, -x), (0, 1, 0, y), (0, 0, 0, 1)))
        made2.append(place(sk, Ms, 'g_rsock%d' % i, (0.2, 0.45, 0.8, 1)))
    shoot('guard_radiator_three_quarter', (-1.0, -0.7, 0.45), (-20.0, 0.0, 0.0), 420.0)
    for o in made2:
        o.hide_render = True
    # a cut through one foot and its socket, the bulb seated, in the guard's print frame (the MDF above, z > MDF_Z)
    px, py = wg_pts_print[0]
    d = Vector((px, py, 0.0)).normalized()
    mdf = bh.box_mesh('g_mdf', (px - 20.0, py - 20.0, MDF_Z), (px + 20.0, py + 20.0, MDF_Z + 22.0))
    bh.boolean(mdf, cyl('g_hole', (px, py), HOLE_D / 2, MDF_Z - 1.0, MDF_Z + HOLE_DEPTH), 'DIFFERENCE')
    mdf.color = (0.86, 0.80, 0.68, 1)
    parts_ = [(wg, (0.95, 0.5, 0.1, 1)), (mdf, mdf.color)]
    sock = place(sk, Matrix.Translation(Vector((px, py, MDF_Z - FLANGE_T))), 'g_sock_cut', (0.2, 0.45, 0.8, 1))
    parts_.append((sock, sock.color))
    cuts = []
    for ob, col in parts_:
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(px, py, 0.0), plane_no=tuple(d), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)    # close the cut: solid faces, not shells
        me = bpy.data.meshes.new('cut_' + ob.name); bm.to_mesh(me); bm.free()
        c = bpy.data.objects.new('cut_' + ob.name, me); sc.collection.objects.link(c); c.color = col
        cuts.append(c)
    for o in sc.objects:
        o.hide_render = o not in cuts
    shoot('guard_bulb_in_socket_section', tuple(d), (px, py, MDF_Z - 2.0), 46.0)
    for c in cuts + [mdf, sock]:
        bpy.data.objects.remove(c)
    return out


def woofer_anchors_xz(r_w):
    """the T's socket centres on the baffle face, head (x, z)"""
    return [(r_w * sin(radians(a)), layout.WOOFER_Z + r_w * cos(radians(a))) for a in WOOFER_AZ]


def flange_to_cut_edge(xz):
    """the least distance on the baffle face from the T's socket flanges to the upper front corner cuts' edges: each edge is where
    the cut's plane (head/layout.py corner_cut) meets the baffle face, and the distance is taken to that whole line, never more than
    to the edge itself"""
    out = []
    for s in (-1, 1):
        n, d = layout.corner_cut(s, layout.BOX_W)
        for x, z in xz:
            out.append((d - float(n @ (x, layout.BAFFLE_Y, z))) / math.hypot(n[0], n[2]) - FLANGE_D / 2)
    return min(out)


def width_problems():
    """before anything is built: the box width rule, then the T's upper holes against the side panels (final review), its flanges
    against the box edge and the corner cuts (ruling R33)"""
    out = layout.box_width_problems(layout.BOX_W)
    r_w = WOOFER_FRAME_R + WOOFER_ANCHOR_GAP + FLANGE_D / 2
    web = r_w - HOLE_D / 2 - B.WOOFER_RECESS_D / 2
    x = max(abs(px) for px, _ in woofer_anchors_xz(r_w))
    side = layout.BOX_W / 2 - layout.MDF_T - x - HOLE_D / 2
    edge = layout.BOX_W / 2 - x - FLANGE_D / 2
    cut = flange_to_cut_edge(woofer_anchors_xz(r_w))
    if BAFFLE_BETWEEN_SIDES and side < SIDE_HOLE_MIN:
        out.append('at W %.0f the woofer T\'s upper holes come %.2f mm from the side panel inner face (%.0f wanted): '
                   'lower the side arms (WOOFER_AZ) for this width' % (layout.BOX_W, side, SIDE_HOLE_MIN))
    if web < WOOFER_WEB_MIN - 1e-9:
        out.append('%.2f mm of MDF between the woofer\'s recess and its sockets\' holes (%.0f wanted)' % (web, WOOFER_WEB_MIN))
    if edge < FLANGE_EDGE_MIN:
        out.append('at W %.0f the woofer T\'s socket flanges come %.2f mm from the box edge (%.0f wanted)' % (layout.BOX_W, edge, FLANGE_EDGE_MIN))
    if cut < FLANGE_CUT_EDGE_MIN:
        out.append('the woofer T\'s socket flanges come %.2f mm from the corner cuts\' edges (%.0f wanted)' % (cut, FLANGE_CUT_EDGE_MIN))
    return out


def main():
    problems = width_problems()
    if problems:
        raise RuntimeError('guards: ' + '; '.join(problems))
    head = bpy.data.objects.get('CH_Head')
    if head is None:
        raise RuntimeError('open ../head/closed_head.blend: the woofer guard is checked against the head')
    snap = snap_report()
    if abs(snap['preload_mm'] - PRELOAD) > 0.01 or snap['cavity_clear_mm'] < 0.15:
        raise RuntimeError('bulb and socket do not seat as designed: %s' % snap)
    parts = {}
    # woofer
    r_w = WOOFER_FRAME_R + WOOFER_ANCHOR_GAP + FLANGE_D / 2
    wg, wpts = build_guard('BX_WooferGuard', WOOFER_AZ, r_w)
    placed = to_head(wg)
    hb, pb = bh.part_bvh(head), bh.part_bvh(placed)
    overlaps = bool(hb.overlap(pb))
    near = min(hb.find_nearest(v.co)[3] for v in placed.data.vertices)
    bpy.data.objects.remove(placed)
    xz = [(round(x, 3), round(z, 3)) for x, z in woofer_anchors_xz(r_w)]
    side_inner = layout.BOX_W / 2 - layout.MDF_T
    REPORT['woofer'] = dict(shape='T', azimuths_deg=list(WOOFER_AZ), anchor_r=r_w, anchors_xz=xz,
                            moving_front_mm=round(WOOFER_PROUD + WOOFER_TRAVEL, 2), arm_back_from_mdf_mm=CLEAR,
                            measured_nearest_to_mdf_in_cone_area_mm=measure_guard(wg, WOOFER_FRAME_R),
                            foot_to_frame_mm=round(r_w - FOOT_R - WOOFER_FRAME_R, 2), flange_to_frame_mm=WOOFER_ANCHOR_GAP,
                            socket_hole_to_recess_mm=round(r_w - HOLE_D / 2 - B.WOOFER_RECESS_D / 2, 2),
                            to_head_mm=round(near, 2), overlaps_head=overlaps,
                            hole_edge_to_side_panel_inner_face_mm=round(side_inner - max(abs(x) for x, _ in xz) - HOLE_D / 2, 2),
                            flange_to_box_edge_mm=round(layout.BOX_W / 2 - max(abs(x) for x, _ in xz) - FLANGE_D / 2, 2),
                            flange_to_cut_edge_mm=round(flange_to_cut_edge(woofer_anchors_xz(r_w)), 2))
    parts['woofer_guard'] = print_checks(wg)
    # radiators
    r_r = RAD_FRAME_R + RAD_ANCHOR_GAP + FLANGE_D / 2
    rg, rpts = build_guard('BX_RadiatorGuard', RAD_AZ, r_r)
    REPORT['radiator'] = dict(shape='X', azimuths_deg=list(RAD_AZ), anchor_r=r_r, anchors_xy=[[round(x, 3), round(y, 3)] for x, y in anchors(RAD_AZ, r_r)],
                              moving_front_mm=round(RAD_PROUD + RAD_TRAVEL, 2), arm_back_from_mdf_mm=CLEAR,
                              measured_nearest_to_mdf_in_cone_area_mm=measure_guard(rg, RAD_FRAME_R),
                              foot_to_frame_mm=round(r_r - FOOT_R - RAD_FRAME_R, 2), flange_to_frame_mm=RAD_ANCHOR_GAP,
                              socket_hole_to_recess_mm=round(r_r - HOLE_D / 2 - B.RAD_RECESS_D / 2, 2))
    parts['radiator_guard'] = print_checks(rg)
    # sockets and templates
    sk = build_socket()
    parts['socket'] = print_checks(sk)
    REPORT['socket'] = dict(hole_d=HOLE_D, hole_depth=HOLE_DEPTH, body_d=2 * BODY_R, rib_d=2 * RIB_R, ribs=RIBS, body_length=BODY_L,
                            flange_d=FLANGE_D, flange_t=FLANGE_T, per_guard=dict(woofer=len(WOOFER_AZ), radiator=len(RAD_AZ)))
    wt, REPORT['woofer_template'] = build_template('BX_WooferTemplate', B.WOOFER_RECESS_D / 2, [(x, y) for (x, y) in anchors(WOOFER_AZ, r_w)])
    rt, REPORT['radiator_template'] = build_template('BX_RadiatorTemplate', B.RAD_RECESS_D / 2, anchors(RAD_AZ, r_r))
    parts['woofer_template'] = print_checks(wt)
    parts['radiator_template'] = print_checks(rt)
    bt, REPORT['brace_template'] = build_brace_template()
    ht, hr, REPORT['hatch_template'] = build_hatch_template()
    parts['hatch_template'], parts['hatch_ring'] = REPORT['hatch_template']['parts']['template'], REPORT['hatch_template']['parts']['ring']
    REPORT['bulb'] = snap
    REPORT['parts'] = parts
    for k, p in parts.items():
        if p['nonmanifold'] or p['flattest_face_deg'] < 44.5 or p['starts_in_air']:
            raise RuntimeError('%s does not print cleanly: %s' % (k, p))
    p = REPORT['brace_template']['parts']
    if p['nonmanifold'] or p['flattest_face_deg'] < 44.5 or p['starts_in_air']:
        raise RuntimeError('brace_template does not print cleanly: %s' % p)
    render_pictures(head, wg, rg, sk, anchors(WOOFER_AZ, r_w), anchors(RAD_AZ, r_r), wpts)
    os.makedirs(os.path.join(HERE, 'print'), exist_ok=True)
    for ob in (wg, rg, sk, wt, rt, bt, ht, hr):
        export(ob, os.path.join(HERE, 'print', ob.name + '.stl'))
    with open(os.path.join(HERE, 'guards_report.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(REPORT, fh, indent=1)
    for o in list(bpy.data.objects):
        if not o.name.startswith('BX_'):
            bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'guards.blend'))
    print('GUARDS', json.dumps({k: REPORT[k] for k in ('woofer', 'radiator', 'bulb')}))
    print('PARTS', json.dumps(parts))
    print('BRACE_TEMPLATE', json.dumps(REPORT['brace_template']))
    print('SAVED')


if __name__ == '__main__':
    main()
