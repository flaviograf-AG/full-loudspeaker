"""build_box.py - the whole speaker in 3D: the MDF box (box_layout.py), its two braces with their cross, its upper front corner cuts
and their backing blocks, the drivers (simplified), the four printed feet on their gel pads (build_feet.py), the guards, the printed
crossover board face up on the floor with its parts (as outline prisms), the hot resistor on its plate on the baffle, the binding
posts and the head as built.

Run headless from box/, on the head's own .blend (the head, tail, ring and protector come from it as they were built):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ../head/closed_head.blend --python build_box.py
Writes assembly.glb (the whole speaker, one colour per part, in metres), assembly.stl (its outside in one colour, millimetres,
small enough for GitHub's 3D viewer), assembly_report.json and renders/assembly_*.png; changes nothing in the head's .blend
(it is not saved). Raises on a clash between parts that must not touch.

Frame: the head's (layout.py) - x across (-x on the left seen from the front), y towards the back, z up, millimetres; the box's
front face at y = layout.BAFFLE_Y, its top face at z = layout.BOX_TOP_Z.
The drivers are envelopes from their data sheets and SB's 3D model (flange, cone, basket, motor): enough to check clearances
and to look at, not to measure the drivers by. The coax is only to look at: its fit in the head is checked by the head's build.
Prior art checked: Blender's glTF exporter (as head/analysis/export_model.py); the head's helpers (head/build_closed_head.py:
box_mesh, boolean with the MANIFOLD solver, part_bvh, volume) and the guards' builder (build_guards.py), reused as they are.
For GitHub: its file viewer renders .stl only, one colour, up to 10 MB (docs.github.com, "Working with non-code files", 3D File
Viewer; GLB is not rendered); Blender's STL exporter and its Decimate modifier (collapse) bring the model under that.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'head'))
import box_layout as B                                                # noqa: E402
import build_closed_head as bh                                        # noqa: E402
import build_feet as bf                                               # noqa: E402
import build_guards as bg                                             # noqa: E402
import es_profile as es                                               # noqa: E402
import render_boards as rb                                            # noqa: E402
import layout as L                                                    # noqa: E402

LAY = json.load(open(os.path.join(HERE, 'board_layout.json'), encoding='utf-8'))
REPORT = {}
COL = dict(mdf=(0.78, 0.66, 0.48, 1), brace=(0.70, 0.58, 0.40, 1), driver=(0.18, 0.18, 0.20, 1), cone=(0.40, 0.40, 0.44, 1),
           guard=(0.95, 0.50, 0.10, 1), board=(0.20, 0.45, 0.75, 1), coil=(0.72, 0.45, 0.20, 1), cap=(0.85, 0.85, 0.30, 1),
           res=(0.30, 0.65, 0.35, 1), alu=(0.75, 0.76, 0.78, 1), red=(0.80, 0.10, 0.10, 1), black=(0.08, 0.08, 0.08, 1))
HEAD_PARTS = {'CH_Head': (0.80, 0.80, 0.84, 1), 'CH_Tail': (0.72, 0.76, 0.84, 1), 'CH_Ring': (0.45, 0.47, 0.55, 1),
              'CH_Guard': (0.70, 0.55, 0.30, 1), 'CH_CableGuide': (0.35, 0.36, 0.40, 1)}


# ------------------------------------------------------------------ geometry helpers
def link(ob, colour, group):
    ob.color = colour
    ob['group'] = group
    return ob


def lathe(name, prof, axis, centre, n=96):
    """closed solid of revolution: prof = closed list of (r, a) with r >= 0, a along the axis ('x', 'y' or 'z') from centre;
    a point with r = 0 becomes one vertex on the axis"""
    bm = bmesh.new()
    i, j, k = {'x': (1, 2, 0), 'y': (2, 0, 1), 'z': (0, 1, 2)}[axis]

    def pt(r, a, t):
        p = [0.0, 0.0, 0.0]
        p[i], p[j], p[k] = r * math.cos(t), r * math.sin(t), a
        return Vector(p) + Vector(centre)

    rings = []
    for r, a in prof:
        if r < 1e-9:
            rings.append([bm.verts.new(pt(0.0, a, 0.0))] * n)
        else:
            rings.append([bm.verts.new(pt(r, a, 2 * math.pi * s / n)) for s in range(n)])
    m = len(prof)
    for q in range(m):
        ra, rb = rings[q], rings[(q + 1) % m]
        for s in range(n):
            vs = [ra[s], ra[(s + 1) % n], rb[(s + 1) % n], rb[s]]
            uniq = []
            for v in vs:
                if v not in uniq:
                    uniq.append(v)
            if len(uniq) >= 3:
                try:
                    bm.faces.new(uniq)
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bh.new_object(name, bm)


def cylinder(name, centre, axis, r, a0, a1, n=48):
    return lathe(name, [(0.0, a0), (r, a0), (r, a1), (0.0, a1)], axis, centre, n)


def tube(name, centre, axis, r_out, r_in, a0, a1, n=96):
    return lathe(name, [(r_in, a0), (r_out, a0), (r_out, a1), (r_in, a1)], axis, centre, n)


def block(name, lo, hi):
    return bh.box_mesh(name, tuple(lo), tuple(hi))


def prism_z(name, rings, z0, z1, M=None):
    """the outline [outer, hole...] (board u, v) extruded from z0 to z1 in the board's own frame, then M applied"""
    from mathutils.geometry import tessellate_polygon
    bm = bmesh.new()
    flat = [p for r in rings for p in r]
    tris = tessellate_polygon([[Vector((u, v, 0)) for u, v in r] for r in rings])
    lo = [bm.verts.new((u, v, z0)) for u, v in flat]
    hi = [bm.verts.new((u, v, z1)) for u, v in flat]
    for a, b_, c in tris:
        for f in ((lo[a], lo[c], lo[b_]), (hi[a], hi[b_], hi[c])):
            try:
                bm.faces.new(f)
            except ValueError:
                pass
    off = 0
    for r in rings:
        n = len(r)
        for s in range(n):
            t = (s + 1) % n
            bm.faces.new((lo[off + s], lo[off + t], hi[off + t], hi[off + s]))
        off += n
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = bh.new_object(name, bm)
    if M is not None:
        ob.data.transform(M)
    return ob


def join(objs, name):
    bm = bmesh.new()
    for o in objs:
        bm.from_mesh(o.data)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    return bh.new_object(name, bm)


# ------------------------------------------------------------------ the box
CUT_SIDES = dict(top=(-1, 1), baffle=(-1, 1), side_left=(-1,), side_right=(1,))   # the panels each upper front corner cut goes through
# Holes the model leaves out: the pilots (under Ø4.5) and the crossover's inserts, which sit under the board's feet and the plate's
# spacers (box_layout.holes(): Ø2 and Ø3 pilots until the owner's inserts of 2026-12-26, so the model is as it was)
NOT_CUT = ('board foot', 'heat sink')


def corner_cutter(side, name='cornercut'):
    """what an upper front corner cut takes (box_layout cut_triangle, head/layout.py corner_cut): a tetrahedron with its base on the
    cut's plane, the cut's triangle grown 5 mm from its centre (so none of its faces lies on a face of the box), and its apex 20 mm out
    past the box's corner along the cut's normal. Inside the box it is exactly the corner beyond the plane"""
    n, _ = B.L.corner_cut(side, B.W)
    tri = [Vector(p) for p in B.cut_triangle(side)]
    c = (tri[0] + tri[1] + tri[2]) / 3.0
    apex = Vector((side * B.W / 2, B.Y0, B.ZT)) + Vector(tuple(float(v) for v in n)) * 20.0
    return bh.hull_object(name, [p + (p - c).normalized() * 5.0 for p in tri] + [apex])


def least_cut(p):
    """what the panel's largest hole takes from it, mm3: its circle over its span inside the panel (panels() checks the cut against it)"""
    k = B.PANEL_AXIS[p.name]
    lo, hi = (p.x0, p.y0, p.z0)[k], (p.x0 + p.dx, p.y0 + p.dy, p.z0 + p.dz)[k]
    took = [0.0]
    for h in B.holes():
        if h.panel == p.name and h.d >= 4.5 and not h.what.startswith(NOT_CUT):
            a0, a1 = B.hole_span(h, 0.0)
            took.append(math.pi * h.d ** 2 / 4 * (min(a1, hi) - max(a0, lo)))
    return max(took)


def panels():
    out = {}
    for p in B.panels():
        ob = block('MDF_' + p.name, (p.x0, p.y0, p.z0), (p.x0 + p.dx, p.y0 + p.dy, p.z0 + p.dz))
        axis = 'xyz'[B.PANEL_AXIS[p.name]]
        cutters = []
        for h in B.holes():
            if h.panel != p.name or h.d < 4.5 or h.what.startswith(NOT_CUT):
                continue
            a0, a1 = B.hole_span(h, 1.0)
            centre = [h.x, h.y, h.z]
            centre['xyz'.index(axis)] = 0.0
            cutters.append(cylinder('cut', centre, axis, h.d / 2, a0, a1, 64 if h.d > 50 else 24))
        cutters += [corner_cutter(s) for s in CUT_SIDES.get(p.name, ())]
        if p.name == 'side_right':                                    # the hatch: the lid's recess, then the opening through its floor
            cutters += [hatch_prism('cut', 'recess', -B.HATCH['recess_depth'], 1.0), hatch_prism('cut', 'opening', -B.T - 1.0, 1.0)]
        for c in cutters:                                             # one at a time: joined, the woofer's recess and its cut-out
            bh.boolean(ob, c, 'DIFFERENCE')                           # overlap, and the solver added them to the baffle (2026-12-27)
        cut, least = p.dx * p.dy * p.dz - bh.volume(ob), least_cut(p)
        if cut < 0.99 * least:
            raise RuntimeError('MDF_%s: the holes took %.0f mm3, its largest alone takes %.0f' % (p.name, cut, least))
        out[p.name] = link(ob, COL['mdf'], 'box')
    return out


def on_right_side():
    """(u, v, w) on the right side (u from its front edge, v from its bottom edge, w out of its outer face) -> the head's frame"""
    x, y, z = B.hatch_xyz(0.0, 0.0)
    return Matrix(((0, 0, 1, x), (1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1)))


def hatch_prism(name, what, w0, w1):
    u0, u1, v0, v1 = B.hatch_rect(what)
    return prism_z(name, [rounded_rect(u0, v0, u1, v1, B.hatch_corner_r(what))], w0, w1, on_right_side())


def hatch():
    """the lid as screwed on: the stepped plate, its foam on the ledge, its ten screws, flush (box_layout HATCH)"""
    lid = hatch_prism('Hatch_lid', 'middle', -B.T, 0.0)
    bh.boolean(lid, hatch_prism('lip', 'lip', -B.hatch_lip_t(), 0.0), 'UNION')
    u0, u1, v0, v1 = B.hatch_rect('screws')
    f = B.HATCH['foam'][1] / 2
    ring = lambda k, r: rounded_rect(u0 - k, v0 - k, u1 + k, v1 + k, r)
    foam = prism_z('Hatch_foam', [ring(f, 6.0), list(reversed(ring(-f, 1.0)))], -B.HATCH['recess_depth'], -B.hatch_lip_t(), on_right_side())
    s, out = B.HATCH_SCREW, []
    for i, q in enumerate(B.hatch_screws()):
        x, y, z = B.hatch_xyz(*q)
        bh.boolean(lid, cylinder('cut', (0, y, z), 'x', s['clearance'] / 2, x - B.T, x + 1, 24), 'DIFFERENCE')
        bh.boolean(lid, cylinder('cut', (0, y, z), 'x', s['head_d'] / 2 + 0.1, x - s['head_h'], x + 1, 32), 'DIFFERENCE')
        o = cylinder('Hatch_screw_%d' % i, (0, y, z), 'x', s['head_d'] / 2, x - s['head_h'], x - 0.1, 32)
        bh.boolean(o, cylinder('shank', (0, y, z), 'x', 2.0, x - s['l'], x - 1.0, 24), 'UNION')
        out.append(link(o, COL['black'], 'hatch'))
    link(lid, COL['mdf'], 'box')
    return [lid, link(foam, (0.25, 0.25, 0.25, 1), 'hatch')] + out


def hatch_checks(objs):
    """the lid measured on its mesh: flush with the side's two faces, clear of the recess's and the opening's edges, and of the board"""
    by = {o.name: o for o in objs}
    bb = bh.bbox(by['Hatch_lid'])
    x = B.hatch_xyz(0, 0)[0]
    r = dict(proud_outside_mm=round(bb[1] - x, 3), proud_inside_mm=round((x - B.T) - bb[0], 3), gap_to_side_mm=gap(by['Hatch_lid'], by['MDF_side_right']),
             gap_to_brace_mm=gap(by['Hatch_lid'], by['Brace_lower']),
             gap_to_crossover_mm=min(gap(by['Hatch_lid'], o) for o in objs if o['group'] == 'crossover'),
             screws=sum(o.name.startswith('Hatch_screw_') for o in objs))
    REPORT['hatch'] = r
    bad = []
    if abs(r['proud_outside_mm']) > 0.01 or abs(r['proud_inside_mm']) > 0.01:
        bad.append('the hatch lid is not flush: %s' % r)
    if r['gap_to_side_mm'] < 0.9 * B.HATCH['lip_gap'] or r['gap_to_crossover_mm'] < 5.0 or r['gap_to_brace_mm'] < 5.0:
        bad.append('the hatch lid is too near something: %s' % r)
    return bad


def cut_blocks():
    """the backing blocks in the upper front inner corners (two 19 mm squares each, glued against the top, the baffle and the side),
    the corner cut taken off them as well"""
    out = []
    for i, b in enumerate(B.CUT_BLOCKS):
        ob = block('CutBlock_%d' % i, (b['x'][0], b['y'][0], b['z'][0]), (b['x'][1], b['y'][1], b['z'][1]))
        bh.boolean(ob, corner_cutter(b['side']), 'DIFFERENCE')
        out.append(link(ob, COL['brace'], 'box'))
    return out


def rounded_rect(x0, y0, x1, y1, r, n=8):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for s in range(n + 1):
            t = math.radians(a0 + 90 * s / n)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts


def braces():
    """each brace the inside's full size less its four windows (box_layout.brace_windows(), corners R BRACE_CORNER_R), so rails
    round the edge and the cross's two bars, and the wire hole through the back rail (wire_hole_xy())"""
    out = []
    xi0, yi0 = -B.IW / 2, B.Y0 + B.TB
    outer = [(xi0, yi0), (xi0 + B.IW, yi0), (xi0 + B.IW, yi0 + B.ID), (xi0, yi0 + B.ID)]
    wins = [list(reversed(rounded_rect(x0, y0, x1, y1, B.BRACE_CORNER_R))) for x0, x1, y0, y1 in B.brace_windows()]
    hx, hy = B.wire_hole_xy()
    for name, top, bottom in B.braces():
        ob = prism_z('Brace_' + name, [outer] + wins, bottom, top)
        hole = cylinder('wirehole', (hx, hy, 0.0), 'z', B.WIRE_HOLE_D / 2, bottom - 1, top + 1, 24)
        bh.boolean(ob, hole, 'DIFFERENCE')
        out.append(link(ob, COL['brace'], 'box'))
    return out


BOLT_D = 8.0        # M8: the bolt's shank, drawn


def placed(ob, x, y):
    """a part built in build_feet.py's print frame (top face on z = 0, the bolt along +z towards the floor, +y towards the box's
    back, x mirrored) moved to the foot whose bolt is at (x, y) under the box: a proper rotation (det +1)"""
    ob.data.transform(Matrix(((-1, 0, 0, x), (0, 1, 0, y), (0, 0, -1, B.ZB), (0, 0, 0, 1))))
    return ob


def hole_centre(body, near, d, z=B.ZB):
    """the centre in plan of a hole of diameter d through a placed part's flat face at height z (a foot's top face at ZB, the board's
    underside) near the point `near`, fitted with a circle (build_feet.circle_fit) through the vertices on its rim; raises if the rim
    is not there or is not d across: so the point is measured on the part, and a hole on the wrong side finds nothing near `near`"""
    rim = [v.co for v in body.data.vertices
           if abs(v.co.z - z) < 1e-3 and math.hypot(v.co.x - near[0], v.co.y - near[1]) < d / 2 + 0.5]
    if len(rim) < 8:
        raise RuntimeError('%s: no hole of d %.1f in its face at z %.1f near (%.1f, %.1f)' % (body.name, d, z, near[0], near[1]))
    cx, cy, r = bf.circle_fit(rim)
    if abs(2 * r - d) > 0.1:
        raise RuntimeError('%s: the hole near (%.1f, %.1f) is %.2f across, not %.1f' % (body.name, near[0], near[1], 2 * r, d))
    return cx, cy


def feet():
    """the corner blocks glued on the floor (two 19 mm squares each), and the four printed feet (build_feet.py) on their two gel pads
    each, bolted through the bottom panel into an E-nut and turned-stop by a pin; each foot the kind of its corner (a left foot is the
    mirror image of a right one), one object Foot_<i>, recorded in REPORT['feet'] as measured on the placed meshes: the bolt's axis
    and the pin's centre (plan), how far the foot body's lowest point lies below the box's bottom face, and outer_x, the body's
    farthest point across on its own side, signed (pads, bolt and pin left out)"""
    out, rec = [], []
    F = B.FEET
    c, stack = B.CORNER_BLOCK['size'] / 2, B.CORNER_BLOCK['layers'] * B.CORNER_BLOCK['t']
    for i, ((x, y), (bx, by)) in enumerate(zip(B.feet_xy(), B.corner_blocks_xy())):
        blk = block('CornerBlock_%d' % i, (bx - c, by - c, B.ZB + B.T), (bx + c, by + c, B.ZB + B.T + stack))
        bore = cylinder('bore', (x, y, 0.0), 'z', F['bore_d'] / 2, B.ZB - 1.0, B.ZB + F['bore_depth'], 24)
        bh.boolean(blk, bore, 'DIFFERENCE')
        out.append(link(blk, COL['brace'], 'box'))
        front = y < B.Y0 + B.D / 2
        kind = ('front' if front else 'back') + ('_left' if x < 0 else '_right')
        body = placed(bf.build_foot(kind), x, y)
        pads = placed(bf.build_pads(kind), x, y)
        drop = B.ZB - min(v.co.z for v in body.data.vertices)
        xs = [v.co.x for v in body.data.vertices]
        outer = min(xs) if x < 0 else max(xs)
        # the bolt: its head and washer in the counterbore (the washer on the seat, the head below it), the shank up through the
        # foot and the bottom panel to bolt_past_foot above the box's bottom face; the pin Ø6 x 16, half in the foot, half in the panel
        seat = B.ZB - (B.foot_h(front) - B.foot_cbore(front))
        head = cylinder('bolt_head', (x, y, 0.0), 'z', F['bolt_head_d'] / 2, seat - F['washer_t'] - B.foot_head_h(front), seat - F['washer_t'], 24)
        washer = cylinder('washer', (x, y, 0.0), 'z', F['washer_d'] / 2, seat - F['washer_t'], seat, 48)
        shank = cylinder('shank', (x, y, 0.0), 'z', BOLT_D / 2, seat - F['washer_t'], B.ZB + B.bolt_past_foot(front), 24)
        py = y + B.pin_offset_y(front)
        pin = cylinder('pin', (x, py, 0.0), 'z', F['pin_d'] / 2, B.ZB - F['pin_in_foot'], B.ZB + F['pin_l'] - F['pin_in_foot'], 24)
        ax, pn = hole_centre(body, (x, y), F['hole_d']), hole_centre(body, (x, py), F['pin_hole_foot_d'])
        rec.append(dict(kind=kind, front=front, drop_mm=round(drop, 3), axis_xy=[round(c, 3) for c in ax],
                        pin_xy=[round(c, 3) for c in pn], outer_x=round(outer, 3)))
        out.append(link(join([body, pads, head, washer, shank, pin], 'Foot_%d' % i), COL['black'], 'feet'))
    REPORT['feet'] = rec
    return out


# ------------------------------------------------------------------ drivers (envelopes)
def woofer():
    y0, c = B.Y0 + B.WOOFER_INSET, (B.WOOFER_X, 0.0, B.WOOFER_Z)      # the flange's back, in the baffle's recess
    parts = []
    parts.append(tube('W_flange', c, 'y', B.WOOFER_FRAME_D / 2, 102.5, y0 - B.WOOFER_FLANGE_T, y0))
    k = B.WOOFER_CONE
    slope = k['dustcap_behind_face'] / (k['r_at_face'] - k['r_dustcap'])
    prof = [(0.0, y0 + k['dustcap_behind_face'] - 12.0), (k['r_dustcap'], y0 + k['dustcap_behind_face']), (k['r_at_face'], y0),
            (90.0, y0 - (90.0 - k['r_at_face']) * slope), (96.0, y0 - B.WOOFER_SURROUND_H), (102.5, y0 - B.WOOFER_FLANGE_T),
            (102.5, y0 - B.WOOFER_FLANGE_T + 2.0), (96.0, y0 - B.WOOFER_SURROUND_H + 2.0), (90.0, y0 - (90.0 - k['r_at_face']) * slope + 2.0),
            (k['r_at_face'], y0 + 2.0), (k['r_dustcap'], y0 + k['dustcap_behind_face'] + 2.0), (0.0, y0 + k['dustcap_behind_face'] + 2.0)]
    parts.append(link(lathe('W_cone', prof, 'y', c), COL['cone'], 'woofer'))
    motor_len = sum(l for _, l in B.WOOFER_MOTOR)
    yb = y0 + B.WOOFER_BEHIND_FLANGE
    parts.append(lathe('W_basket', [(B.WOOFER_BASKET_R, y0), (B.WOOFER_BASKET_R + 2.5, y0), (B.WOOFER_MOTOR[-1][0], yb - motor_len),
                                    (B.WOOFER_MOTOR[-1][0] - 2.5, yb - motor_len)], 'y', c))
    a = yb
    for r, l in B.WOOFER_MOTOR:                                       # from the back
        parts.append(cylinder('W_motor', c, 'y', r, a - l, a))
        a -= l
    cone = parts.pop(1)
    ob = join(parts, 'Woofer')
    return [link(ob, COL['driver'], 'woofer'), cone]


def coax():
    """the SICA 5.5 C 1.5 CP in the head's seat, an outline to look at (its fit is the head build's business): SICA's mounting
    data (overall Ø148, frame 6.0 thick, total depth 73.5, motor Ø102 x 34 from 38.8 mm behind the flange front;
    analysis/driver_depths.json), the head's estimate for the cone (edge at r 42.5, 5 mm behind the flange front, 23 degrees;
    es_profile.CONE_EDGE / CONE_SLOPE); the surround's roll and the 1-inch tweeter's dome drawn to suit"""
    yf, c = es.DRIVER_FRONT_Y, (0.0, 0.0, L.Z4)
    m0 = yf + 38.8
    body = [lathe('X_frame', [(57.5, yf), (74.0, yf), (74.0, yf + 6.0), (56.0, yf + 6.0)], 'y', c),
            lathe('X_basket', [(56.0, yf + 6.0), (58.0, yf + 6.0), (53.0, m0), (51.0, m0)], 'y', c),
            cylinder('X_motor', c, 'y', 51.0, m0, m0 + 34.0),
            tube('X_tweeter_ring', c, 'y', 15.5, 12.5, yf + 15.0, yf + 19.0)]
    r_e, h_e = es.CONE_EDGE
    y_e = yf - h_e                                                    # the cone's edge: heights count forwards
    y_in = y_e + (r_e - 15.5) * es.CONE_SLOPE
    roll = [(57.5, yf + 0.5), (54.5, yf - 2.0), (50.0, yf - 3.0), (45.5, yf - 2.0), (r_e, y_e)]
    surround = lathe('X_surround', roll + [(r, y + 1.2) for r, y in reversed(roll)], 'y', c)
    cone = lathe('X_cone_', [(r_e, y_e), (15.5, y_in), (15.5, y_in + 1.5), (r_e, y_e + 1.5)], 'y', c)
    yd = y_in + 1.0                                                   # the dome's base
    dome = lathe('X_dome', [(0.0, yd - 12.5)] + [(12.5 * math.sin(math.radians(t)), yd - 12.5 * math.cos(math.radians(t)))
                                                 for t in range(10, 91, 10)] + [(0.0, yd)], 'y', c)
    return [link(join(body, 'Coax'), COL['driver'], 'coax'), link(join([surround, cone, dome], 'Coax_cone'), COL['cone'], 'coax')]


def radiator(side):
    """the passive radiator on a side panel: s = +1 on the right (outer face at x = +W/2), -1 on the left"""
    s = 1.0 if side == 'right' else -1.0
    xo = s * B.W / 2                                                  # outer face
    xi = s * B.IW / 2                                                 # inner face
    c = (0.0, B.RADIATOR_Y, B.radiator_z())
    xs = lambda d: xo + s * (d - B.RAD_INSET)                         # noqa: E731  d > 0 outwards from the flange's back, in its recess
    frame = tube('R_frame', c, 'x', B.RAD_FRAME_D / 2, 93.5, min(xs(0), xs(bg.RAD_FLANGE_T)), max(xs(0), xs(bg.RAD_FLANGE_T)))
    inside_depth = B.RAD_BEHIND_OUTER - B.T
    basket = lathe('R_basket', [(0.0, xi), (B.RAD_BASKET_D / 2, xi), (70.0, xi - s * inside_depth), (0.0, xi - s * inside_depth)], 'x', c)
    mass = cylinder('R_mass', c, 'x', 20.0, min(xi - s * inside_depth, xi - s * (inside_depth + B.RAD_MASS_DEPTH)),
                    max(xi - s * inside_depth, xi - s * (inside_depth + B.RAD_MASS_DEPTH)))
    dia = cylinder('R_diaphragm_' + side, c, 'x', 85.0, min(xs(B.RAD_SURROUND_H - 3.0), xs(B.RAD_SURROUND_H)), max(xs(B.RAD_SURROUND_H - 3.0), xs(B.RAD_SURROUND_H)))
    sur = tube('R_surround', c, 'x', 95.0, 85.0, min(xs(bg.RAD_FLANGE_T), xs(B.RAD_SURROUND_H)), max(xs(bg.RAD_FLANGE_T), xs(B.RAD_SURROUND_H)))
    body = join([frame, basket, mass, sur], 'Radiator_' + side)
    return [link(body, COL['driver'], 'radiator'), link(dia, COL['cone'], 'radiator')]


def guards():
    out = []
    r_w = bg.WOOFER_FRAME_R + bg.WOOFER_ANCHOR_GAP + bg.FLANGE_D / 2
    wg, _ = bg.build_guard('BX_WooferGuard', bg.WOOFER_AZ, r_w)
    placed = bg.to_head(wg)
    bpy.data.objects.remove(wg)
    placed.name = 'Guard_woofer'
    out.append(link(placed, COL['guard'], 'guard'))
    r_r = bg.RAD_FRAME_R + bg.RAD_ANCHOR_GAP + bg.FLANGE_D / 2
    rg, _ = bg.build_guard('BX_RadiatorGuard', bg.RAD_AZ, r_r)
    zc, yc = B.radiator_z(), B.RADIATOR_Y
    # print frame: the arms at z = 0, the MDF face at z = MDF_Z; (x, y) in the panel's plane. Proper rotations (det +1).
    for side, M in (('left', Matrix(((0, 0, 1, -B.W / 2 - bg.MDF_Z), (1, 0, 0, yc), (0, 1, 0, zc), (0, 0, 0, 1)))),
                    ('right', Matrix(((0, 0, -1, B.W / 2 + bg.MDF_Z), (-1, 0, 0, yc), (0, 1, 0, zc), (0, 0, 0, 1))))):
        ob = bpy.data.objects.new('Guard_radiator_' + side, rg.data.copy())
        bpy.context.scene.collection.objects.link(ob)
        ob.data.transform(M)
        out.append(link(ob, COL['guard'], 'guard'))
    bpy.data.objects.remove(rg)
    return out


# ------------------------------------------------------------------ crossover, hot resistor, posts
KIND_COL = {'L': 'coil', 'C': 'cap', 'R': 'res'}                  # by the part's name: coils, capacitors, resistors


def boards():
    """the one board (box/print/XB_BoardX.stl, build_board.py) face up on the floor where box_layout.board_box() puts it, and each
    of its parts an outline prism standing on its face; measured on the meshes into REPORT: each part's outline in plan
    (board_parts, [x0, y0, x1, y1]), the board's bounds (board_bbox, [x0, x1, y0, y1, z0, z1]) and the centres of its lead holes at
    its underside (board_leads: so a board mirrored or turned against its parts finds no hole under a lead)"""
    bb, d = B.board_box(), LAY['boards']['X']
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, 'print', 'XB_BoardX.stl'))
    ob = (set(bpy.data.objects) - before).pop()
    ob.name = 'Board_X'
    # print frame -> box: the board prints face down (its face on the bed at z_p = 0) and mirrored (x_p = w - u), so
    # x = x0 + w - x_p, y = y0 + y_p, z = z_face - z_p (det +1)
    ob.data.transform(Matrix(((-1, 0, 0, bb['x0'] + d['w']), (0, 1, 0, bb['y0']), (0, 0, -1, bb['z_face']), (0, 0, 0, 1))))
    ob.matrix_world = Matrix.Identity(4)
    out = [link(ob, COL['board'], 'crossover')]
    REPORT['board_bbox'] = [round(c, 3) for c in bh.bbox(ob)]
    # each part: its outline (u from the board's left edge, v from its front edge) raised to its height off the face
    Mp = Matrix.Translation(Vector((bb['x0'], bb['y0'], bb['z_face'])))     # (u, v, h) -> (x0 + u, y0 + v, z_face + h)
    parts, leads = {}, {}
    for p in d['parts']:
        fp = p['footprint']
        rings = fp[0] if isinstance(fp[0][0][0], list) else fp
        part = prism_z('Part_X_%s' % p['id'], [list(map(tuple, r)) for r in rings], 0.0, float(p['height']), Mp)
        out.append(link(part, COL[KIND_COL[p['id'][0]]], 'crossover'))
        x0, x1, y0, y1, _, _ = bh.bbox(part)
        parts[p['id']] = [round(c, 3) for c in (x0, y0, x1, y1)]
        leads[p['id']] = [[round(c, 3) for c in hole_centre(ob, (bb['x0'] + u, bb['y0'] + v), LAY['lead_d'], bb['z_under'])]
                          for u, v in p['leads']]
    REPORT['board_parts'], REPORT['board_leads'] = parts, leads
    return out


def hot_resistor():
    """Rw's finned heat sink on the baffle's inner face (box_layout.heat_sink_box()): its base away from the baffle, its upright fins
    to it; and Rw on the base, its length across (rw_box())"""
    lo, hi = B.heat_sink_box()
    k = B.HEATSINK
    plate = block('HeatsinkPlate', (lo[0], hi[1] - k['base'], lo[2]), hi)
    pitch = (k['w'] - k['fin_t']) / (k['fins'] - 1)
    fins = [block('fin', (lo[0] + i * pitch, lo[1], lo[2]), (lo[0] + i * pitch + k['fin_t'], hi[1] - k['base'] + 0.5, hi[2])) for i in range(k['fins'])]
    r = block('Rw_HS50', *B.rw_box())
    return [link(join([plate] + fins, 'HeatsinkPlate'), COL['alu'], 'crossover'), link(r, COL['res'], 'crossover')]


def posts():
    out = []
    yb = B.Y0 + B.D
    for h in sorted((h for h in B.holes() if 'binding post' in h.what), key=lambda h: h.x):
        colour = COL['red'] if h.x < 0 else COL['black']            # red (+) on the right seen from behind: -x
        body = cylinder('post', (h.x, 0.0, h.z), 'y', 7.0, yb, yb + 28.0, 32)
        stud = cylinder('stud', (h.x, 0.0, h.z), 'y', 2.2, yb - B.POST_STUD, yb, 16)    # POST_INSIDE past the back's inner face
        nut = cylinder('nut', (h.x, 0.0, h.z), 'y', 4.5, yb - B.T - 4.0, yb - B.T, 6)
        out.append(link(join([body, stud, nut], 'Post_%s' % ('plus' if h.x < 0 else 'minus')), colour, 'posts'))
    return out


def head_parts():
    out = []
    for o in list(bpy.data.objects):
        if o.type != 'MESH':
            continue
        if o.name in HEAD_PARTS:
            o.hide_render = False
            o.hide_viewport = False
            o.hide_set(False)
            out.append(link(o, HEAD_PARTS[o.name], 'head'))
        else:
            bpy.data.objects.remove(o)
    # the inner cable guide: the same part under the top, turned half round about the cable hole's across-axis (det +1)
    g = bpy.data.objects['CH_CableGuide']
    gy, zm = B.L.CABLE_HOLE[1], B.ZT - B.T / 2
    inner = bpy.data.objects.new('CH_CableGuide_inner', g.data.copy())
    bpy.context.scene.collection.objects.link(inner)
    inner.data.transform(Matrix(((1, 0, 0, 0), (0, -1, 0, 2 * gy), (0, 0, -1, 2 * zm), (0, 0, 0, 1))))
    out.append(link(inner, HEAD_PARTS['CH_CableGuide'], 'head'))
    return out


# ------------------------------------------------------------------ checks
def gap(a, b):
    """0 if they overlap, else the smallest vertex-to-surface distance either way (mm)"""
    ba, bb_ = bh.part_bvh(a), bh.part_bvh(b)
    if ba.overlap(bb_):
        return 0.0
    da = min(bb_.find_nearest(a.matrix_world @ v.co)[3] for v in a.data.vertices)
    db = min(ba.find_nearest(b.matrix_world @ v.co)[3] for v in b.data.vertices)
    return round(min(da, db), 2)


def checks(objs):
    by = {o.name: o for o in objs}
    groups = {}
    for o in objs:
        groups.setdefault(o['group'], []).append(o)
    pairs = []
    braces_ = [by['Brace_upper'], by['Brace_lower']]
    cut_blocks_ = [o for o in objs if o.name.startswith('CutBlock_')]
    blocks_ = [o for o in objs if o.name.startswith('CornerBlock_')]
    xo = groups['crossover']
    inside_drivers = [by['Woofer'], by['Radiator_left'], by['Radiator_right']]
    for a in xo:
        for b_ in braces_ + inside_drivers + cut_blocks_:
            pairs.append((a, b_, 5.0))
    for a in inside_drivers:
        for b_ in braces_ + cut_blocks_:
            pairs.append((a, b_, 3.0))
    for a in blocks_:
        for b_ in [by['Brace_lower'], by['Post_plus'], by['Post_minus']]:
            pairs.append((a, b_, 20.0))
    pairs.append((by['Radiator_left'], by['Radiator_right'], 100.0))
    # the floor (spec 2026-12-26, 5.2-5.3): the board and its parts off the corner blocks and the floor (the grommets' room under
    # the feet's tabs) and off the binding posts' studs; Rw and its plate off the board and its parts; the plate off the blocks
    board_ = [o for o in xo if o.name.startswith(('Board_', 'Part_'))]
    for a in board_:
        for b_ in blocks_ + [by['MDF_bottom']]:
            pairs.append((a, b_, 2.0))
        for b_ in (by['Post_plus'], by['Post_minus']):
            pairs.append((a, b_, 10.0))
    for a in (by['HeatsinkPlate'], by['Rw_HS50']):
        for b_ in board_:
            pairs.append((a, b_, 7.5))
    for b_ in blocks_:
        pairs.append((by['HeatsinkPlate'], b_, 5.0))
    for a in groups['head']:
        if a.name == 'CH_CableGuide_inner':
            for b_ in xo + braces_:
                pairs.append((a, b_, 3.0))
            continue
        if a.name == 'CH_CableGuide':                                 # glued on the top: it touches the MDF by design
            continue
        # the sides too: over the corner cuts the head keeps what lies above them, FACE_GAP off the cut faces
        for b_ in [by['Guard_woofer'], by['W_cone'], by['MDF_top'], by['MDF_baffle'], by['MDF_side_left'], by['MDF_side_right']] + cut_blocks_:
            pairs.append((a, b_, 0.3))
    found, bad = [], []
    for a, b_, need in pairs:
        g = gap(a, b_)
        found.append(dict(a=a.name, b=b_.name, gap_mm=g, wanted_mm=need))
        if g < need:
            bad.append('%s - %s: %.1f mm (%g wanted)' % (a.name, b_.name, g, need))
    # board parts against each other and their board: separate solids, apart (the layout checked their outlines)
    tight = min((x['gap_mm'], x['a'], x['b']) for x in found)
    REPORT['clearances'] = found
    REPORT['tightest'] = dict(gap_mm=tight[0], a=tight[1], b=tight[2])
    return bad


def volumes(objs):
    by = {o.name: o for o in objs}
    braces_l = sum(bh.volume(by[n]) for n in ('Brace_upper', 'Brace_lower')) * 1e-6
    blocks_l = sum(bh.volume(o) for o in objs if o.name.startswith('CornerBlock_')) * 1e-6
    boards_l = sum(bh.volume(o) for o in objs if o.name.startswith('Board_')) * 1e-6
    parts_l = sum(bh.volume(o) for o in objs if o.name.startswith('Part_')) * 1e-6
    # the backing blocks as cut, plus the corner of the inside each cut takes (the cavity's corner past the plane): the air the cuts
    # and their blocks take, the ledger's 'corner cuts and backing blocks'
    cut_l = sum(bh.volume(o) for o in objs if o.name.startswith('CutBlock_')) * 1e-6
    for s in (-1, 1):
        cav = block('cavity', (-B.IW / 2, B.Y0 + B.TB, B.ZB + B.T), (B.IW / 2, B.Y0 + B.D - B.T, B.ZT - B.T))
        bh.boolean(cav, corner_cutter(s), 'INTERSECT')
        cut_l += bh.volume(cav) * 1e-6
        me = cav.data
        bpy.data.objects.remove(cav)
        bpy.data.meshes.remove(me)
    led = {i: v for i, v, _ in B.displacement_ledger()}
    REPORT['volumes_l'] = dict(braces_mesh=round(braces_l, 3), braces_ledger=round(led['two cross braces'], 3),
                               boards_mesh=round(boards_l, 3), boards_ledger=round(led['crossover board'], 3),
                               corner_blocks_mesh=round(blocks_l, 3), corner_blocks_ledger=round(led['corner blocks under the feet'], 3),
                               cut_blocks_mesh=round(cut_l, 4), cut_blocks_ledger=round(led['corner cuts and backing blocks'], 4),
                               parts_outline_prisms=round(parts_l, 3), parts_ledger=round(led['crossover parts'], 3),
                               net_air_ledger=round(B.net_air_l(), 3))
    bad = []
    if abs(braces_l - led['two cross braces']) > 0.01:
        bad.append('braces: mesh %.3f L, ledger %.3f L' % (braces_l, led['two cross braces']))
    if abs(blocks_l - led['corner blocks under the feet']) > 0.01:
        bad.append('corner blocks: mesh %.3f L, ledger %.3f L' % (blocks_l, led['corner blocks under the feet']))
    if abs(cut_l - led['corner cuts and backing blocks']) > 0.01:
        bad.append('backing blocks: mesh %.4f L, ledger %.4f L' % (cut_l, led['corner cuts and backing blocks']))
    if abs(boards_l - led['crossover board']) > 0.03:
        bad.append('board: mesh %.3f L, ledger %.3f L' % (boards_l, led['crossover board']))
    return bad


# ------------------------------------------------------------------ outputs
WIRE_COL = {'IN+': 'red', 'IN-': 'black', 'WOOF+': 'red', 'WOOF-': 'black', 'RW': 'alu'}      # the coax's cords: brown
WIRE_R = 1.35


def crossover_as_built(objs):
    """for the pictures and the GLB: the board and its parts as render_boards draws them (round coils and capacitors, values, joints)
    in place of the plain solids that checks() measured, and every wire that leaves the board on its modelled run (wire_runs.json,
    board_wiring.py); wires that share a run lie side by side, 4 mm off its line"""
    coll = bpy.data.collections.new('crossover_as_built')
    bpy.context.scene.collection.children.link(coll)
    rb.build('X', LAY['boards']['X'], coll, stubs=False)
    bb = B.board_box()
    place = Matrix.Translation(Vector((bb['x0'], bb['y0'], bb['z_face'])))
    out = rb.finished(coll)
    for o in out:
        o.matrix_world = place @ o.matrix_world
    runs = [(lab, pts) for rows in json.load(open(os.path.join(HERE, 'wire_runs.json'), encoding='utf-8')).values() for lab, pts in rows]
    shared = [lab for lab, pts in runs if len(pts) > 2]
    wires = bpy.data.collections.new('wires')
    bpy.context.scene.collection.children.link(wires)
    for lab, pts in runs:
        if lab in shared:
            a = 2 * math.pi * shared.index(lab) / len(shared)
            dx, dy = 4.0 * math.cos(a), 4.0 * math.sin(a)
            pts = [pts[0]] + [(x + dx, y + dy, z) for x, y, z in pts[1:-1]] + [pts[-1]]
        c = COL[WIRE_COL[lab]] if lab in WIRE_COL else (0.48, 0.29, 0.16, 1)
        rb.wire('Wire_' + lab, pts, WIRE_R, rb.mat('run_' + lab, c, 0.0, 0.4), wires)
    out += rb.finished(wires)
    for o in out:
        m = o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        link(o, tuple(m), 'crossover')
    keep = [o for o in objs if o.name != 'Board_X' and not o.name.startswith('Part_X_')]
    for o in objs:
        if o not in keep:
            bpy.data.objects.remove(o)
    return keep + out


def as_it_stands():
    """the head's frame -> the speaker on its floor: turned back TILT_DEG about the line through the back bolts, z up from the floor"""
    yb = max(y for _, y in B.feet_xy())
    return (Matrix.Translation(Vector((0.0, yb, 0.0))) @ Matrix.Rotation(-math.radians(B.TILT_DEG), 4, 'X') @
            Matrix.Translation(Vector((0.0, -yb, B.stand_h() - B.ZB))))


def export_glb(objs, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        mat = bpy.data.materials.new('m_' + o.name)
        mat.use_nodes = True
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = tuple(o.color)
        mat.diffuse_color = tuple(o.color)
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.matrix_world = Matrix.Scale(0.001, 4) @ o.matrix_world
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_normals=False,
                              export_texcoords=False, export_materials='EXPORT', export_cameras=False, export_lights=False,
                              export_extras=False, export_yup=True)
    for o in objs:
        o.matrix_world = Matrix.Scale(1000.0, 4) @ o.matrix_world


VIEW_MAX_TRIS = 150000                    # binary STL: 84 + 50 bytes a triangle, so about 7.5 MB, under GitHub's 10 MB


def export_view_stl(objs, path, max_tris=VIEW_MAX_TRIS):
    """the speaker's outside as one binary STL for GitHub's 3D viewer: copies of every evaluated part (those inside
    the box too: the viewer shows one colour, and the decimation keeps the file in budget), joined in world coordinates (mm,
    z up, the head's frame), and decimated to max_tris if larger; returns (triangles before, triangles written, bytes)"""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        o.select_set(False)
    dups = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(o.matrix_world)
        d = bpy.data.objects.new('view_' + o.name, me)
        bpy.context.scene.collection.objects.link(d)
        d.select_set(True)
        dups.append(d)
    bpy.context.view_layer.objects.active = dups[0]
    bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active

    def tris():
        return sum(len(p.vertices) - 2 for p in j.data.polygons)

    before = tris()
    if before > max_tris:
        m = j.modifiers.new('to_fit', 'DECIMATE')
        m.decimate_type, m.ratio, m.use_collapse_triangulate = 'COLLAPSE', 0.98 * max_tris / before, True
        bpy.ops.object.modifier_apply(modifier=m.name)
    tq = j.modifiers.new('triangles', 'TRIANGULATE')
    bpy.ops.object.modifier_apply(modifier=tq.name)
    written = tris()
    bpy.ops.wm.stl_export(filepath=path, ascii_format=False, export_selected_objects=True, apply_modifiers=True,
                          global_scale=1.0, use_scene_unit=False, forward_axis='Y', up_axis='Z')
    bpy.data.objects.remove(j)
    return before, written, os.path.getsize(path)


def render(objs):
    out = os.path.join(HERE, 'renders')
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    for _p in sc.render.bl_rna.properties:
        if _p.identifier.startswith('use_stamp'):
            setattr(sc.render, _p.identifier, False)
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity = 'STUDIO', 'OBJECT', True
    sc.render.image_settings.file_format = 'PNG'
    cam_d = bpy.data.cameras.new('a_cam')
    cam = bpy.data.objects.new('a_cam', cam_d)
    sc.collection.objects.link(cam)
    cam_d.type, cam_d.clip_start, cam_d.clip_end = 'ORTHO', 1.0, 20000.0
    sc.camera = cam
    stands = as_it_stands()
    middle = Vector((0.0, B.Y0 + B.D / 2, B.ZB + B.H / 2 + 115.0))

    def shoot(name, direction, scale, hide=(), at=middle, size=(1100, 1400)):
        mid = stands @ Vector(at)
        for o in sc.objects:
            if o.type == 'MESH':
                o.hide_render = o.name in hide
        dv = Vector(direction).normalized()
        cam.location = mid + dv * 5000.0
        cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
        cam_d.ortho_scale = scale
        sc.render.resolution_x, sc.render.resolution_y = size
        sc.render.filepath = os.path.join(out, 'assembly_%s.png' % name)
        bpy.ops.render.render(write_still=True)

    shoot('front_three_quarter', (0.75, -1.0, 0.45), 1380.0)
    shoot('rear_three_quarter', (-0.8, 1.0, 0.4), 1380.0)
    shoot('cutaway_left_side_off', (-1.0, -0.15, 0.12), 1300.0,
          hide={'MDF_side_left', 'Radiator_left', 'R_diaphragm_left', 'Guard_radiator_left'})
    bb = B.board_box()
    shoot('crossover_in_place', (-1.0, -0.1, 0.95), 400.0, at=((bb['x0'] + bb['x1']) / 2, B.Y0 + B.D / 2, bb['z_face'] + 20.0), size=(1500, 1100),
          hide={'MDF_side_left', 'Radiator_left', 'R_diaphragm_left', 'Guard_radiator_left', 'Brace_lower', 'Brace_upper', 'MDF_top', 'Woofer', 'W_cone',
                'Radiator_right', 'R_diaphragm_right', 'CH_Head', 'CH_Tail', 'CH_Ring', 'CH_Guard', 'CH_CableGuide', 'CH_CableGuide_inner', 'Coax', 'Coax_cone'})
    # the hatch open: the lid and its screws drawn out of the right side, the crossover behind it
    out_ = stands.to_3x3() @ Vector((1.0, 0.0, 0.0))
    moved = [(o, d) for o in sc.objects if o.name.startswith('Hatch_') for d in [
        0.0 if o.name == 'Hatch_foam' else 150.0 if o.name == 'Hatch_lid' else 215.0]]
    for o, d in moved:
        o.matrix_world = Matrix.Translation(out_ * d) @ o.matrix_world
    shoot('hatch_open', (1.0, -0.62, 0.42), 560.0, at=(B.W / 2 + 60.0, B.Y0 + B.D / 2, B.ZB + 150.0), size=(1500, 1100),
          hide={'Guard_radiator_right'})
    for o, d in moved:
        o.matrix_world = Matrix.Translation(out_ * -d) @ o.matrix_world


def main():
    objs = head_parts()
    pan = panels()
    objs += list(pan.values())
    objs += braces()
    objs += hatch()
    objs += cut_blocks()
    objs += feet()
    objs += woofer()
    objs += coax()
    for side in ('left', 'right'):
        objs += radiator(side)
    objs += guards()
    objs += boards()
    objs += hot_resistor()
    objs += posts()
    bad = checks(objs) + volumes(objs) + hatch_checks(objs)
    nm = {o.name: bh.nonmanifold(o) for o in objs if o['group'] in ('box',)}
    REPORT['box_panels_nonmanifold'] = nm
    if any(nm.values()):
        bad.append('panels not closed: %s' % {k: v for k, v in nm.items() if v})
    REPORT['parts'] = sorted(o.name for o in objs)
    REPORT['note'] = ('build_box.py: the whole speaker in the head\'s frame (mm). Clearances: 0 = touching or overlapping. Volumes: '
                      'the braces and the board measured on their meshes against box_layout\'s ledger; the board parts as outline '
                      'prisms (a coil\'s round body counts as its full prism, so more than the ledger\'s own sizes).')
    REPORT['problems'] = bad
    with open(os.path.join(HERE, 'assembly_report.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(REPORT, fh, indent=1)
    plain = objs
    stands = as_it_stands()
    for o in plain:
        o.matrix_world = stands @ o.matrix_world
    before, written, size = export_view_stl(objs, os.path.join(HERE, 'assembly.stl'))
    REPORT['view_stl'] = dict(triangles_before=before, triangles=written, bytes=size,
                              note='assembly.stl for GitHub\'s 3D viewer (.stl only, up to 10 MB): the outside, decimated')
    if size >= 10_000_000:
        bad.append('assembly.stl is %d bytes: GitHub shows .stl files only up to 10 MB' % size)
    with open(os.path.join(HERE, 'assembly_report.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(REPORT, fh, indent=1)
    solids = [o for o in plain if o.name == 'Board_X' or o.name.startswith('Part_X_')]
    for o in solids:
        o.matrix_world = stands.inverted() @ o.matrix_world
    kept = [o for o in plain if o not in solids]
    drawn = crossover_as_built(plain)[len(kept):]
    for o in drawn:
        o.matrix_world = stands @ o.matrix_world
    objs = kept + drawn
    render(objs)
    export_glb(objs, os.path.join(HERE, 'assembly.glb'))
    print('ASSEMBLY', json.dumps({k: REPORT[k] for k in ('tightest', 'volumes_l', 'problems')}))
    if bad:
        raise RuntimeError('assembly: ' + '; '.join(bad))


main()
