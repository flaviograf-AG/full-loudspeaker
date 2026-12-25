"""The printed feet: a pedestal of PETG on two bean gel pads, bolted to the box's underside; two back feet and two taller front ones.
Design: docs/superpowers/specs/2026-12-25-printed-feet-design.md (owner's choice 2026-12-25: printed feet, the pedestal, on the bean
pads); every number is box/box_layout.py's (FEET, foot_h(), TILT_DEG) or the bean's in head/layout.py.

Run headless from box/:  blender -b ../head/closed_head.blend --python-exit-code 3 --python build_feet.py
(run as build_guards.py is; nothing of the head's model is used). Writes feet_report.json, print/BX_FootBack.stl,
print/BX_FootFront.stl and renders/feet.png; saves no .blend; raises on any failed check. build_box.py imports it for build_foot()
and build_pads() and places their results on the box.

Every part is built where it prints: the top face on the bed (z = 0), the bolt's axis on the z axis, z rising in print, which is
towards the floor in use; +y towards the box's back; x the box's x mirrored (the foot is symmetric across x). The bottom face, the
pads' face, is the plane z(y) = h - y tan(TILT_DEG), h = foot_h(front): higher in print at the box's front edge (y < 0), where the
foot is taller. The pockets, the counterbore and its seat open upwards; the pin hole's roof is a 90 degree cone (no bridge).
Prior art checked: IsoAcoustics GAIA, Sorbothane pads and a printable isolation pad on CGTrader (the spec's survey: none is a
printed foot on gel to copy); the guards' builder (build_guards.py: print_checks, export, cyl, rings, its renders' look), the head's
helpers (build_closed_head.py: hull_object, new_object, boolean, nonmanifold, volume) and the head's bean (layout.py: bean_outline,
grow_outline), reused as they are; Blender's mathutils.geometry.convex_hull_2d for the bottom outline."""
import json
import math
import os
import sys
from math import cos, pi, sin

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import convex_hull_2d

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'head'))
import box_layout as B                                                # noqa: E402
import build_closed_head as bh                                        # noqa: E402
import build_guards as bg                                             # noqa: E402
import layout as L                                                    # noqa: E402

F = B.FEET
TAN = math.tan(math.radians(B.TILT_DEG))
NAMES = {'back': 'BX_FootBack', 'front': 'BX_FootFront'}
PAD_NAMES = {'back': 'BX_FootPadsBack', 'front': 'BX_FootPadsFront'}
TOP_N = 96                           # points round the top circle and the counterbore; the holes take cyl()'s 48
OUT = 3.0                            # how far a cutter runs out past the face it opens on
APEX_R = 0.05                        # the pin hole's cone ends in a ring this small (as the guards' socket roof), at the apex's height
                                     # less APEX_R, so the cone keeps 90 degrees and its apex lies at pin_in_foot + the hole's radius
REPORT = {}


def is_front(kind: str) -> bool:
    if kind not in NAMES:
        raise ValueError("a foot is 'back' or 'front', not %r" % kind)
    return kind == 'front'


def bottom_z(kind: str, y):
    """the bottom face's z at y, in the print frame"""
    return B.foot_h(is_front(kind)) - y * TAN


def pocket_outlines(grow: float = 0.0) -> list:
    """the two beans' outlines as (n, 2) arrays in the bottom face's (x, y), centred on the axis, counter-clockwise, [back, front]:
    the back bean's straight side at y = +(pad_gap_ends / 2 + BEAN_W), the front bean mirrored, their hollow sides facing; grown by
    grow as L.grow_outline (PAD_CLEAR: the pockets; PAD_CLEAR + FEET['wall']: the bottom outline)"""
    bean = L.bean_outline()                                            # straight side on y = 0, hollow side towards +y
    if grow:
        bean = L.grow_outline(bean, grow)
    half = F['pad_gap_ends'] / 2 + L.BEAN_W
    back = np.c_[bean[:, 0], half - bean[:, 1]][::-1]                  # mirrored, so reversed to stay counter-clockwise
    front = np.c_[bean[:, 0], bean[:, 1] - half]
    return [back, front]


def lifted_prisms(name, outlines, kind, dz0, dz1):
    """one object: a prism on each outline from z(y) + dz0 to z(y) + dz1, its ends parallel to the bottom face"""
    bm = bmesh.new()
    for xy in outlines:
        rings = [[bm.verts.new((float(x), float(y), bottom_z(kind, y) + dz)) for x, y in xy] for dz in (dz0, dz1)]
        n = len(xy)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
        bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[1])))
    return bh.new_object(name, bm)


def build_foot(kind: str):
    """a foot in its print frame, named BX_FootBack or BX_FootFront: the hull of the top circle and the bottom outline, less the
    pockets, the counterbore, the bolt's hole and the pin's hole"""
    name, h = NAMES[kind], B.foot_h(is_front(kind))
    r = F['top_d'] / 2
    top = [(r * cos(2 * pi * k / TOP_N), r * sin(2 * pi * k / TOP_N), 0.0) for k in range(TOP_N)]
    pts = np.vstack(pocket_outlines(L.PAD_CLEAR + F['wall']))
    rim = [(float(pts[i, 0]), float(pts[i, 1]), float(bottom_z(kind, pts[i, 1]))) for i in convex_hull_2d([tuple(p) for p in pts])]
    foot = bh.hull_object(name, top + rim)
    bh.boolean(foot, lifted_prisms(name + '_pockets', pocket_outlines(L.PAD_CLEAR), kind, -F['pocket'], OUT), 'DIFFERENCE')
    seat = h - F['cbore_depth']
    bh.boolean(foot, bg.cyl(name + '_cbore', (0.0, 0.0), F['cbore_d'] / 2, seat, h + OUT, n=TOP_N), 'DIFFERENCE')
    bh.boolean(foot, bg.cyl(name + '_hole', (0.0, 0.0), F['hole_d'] / 2, -OUT, seat + 1.0), 'DIFFERENCE')
    pr, pd = F['pin_hole_foot_d'] / 2, F['pin_in_foot']
    bh.boolean(foot, bg.rings(name + '_pin', (0.0, F['pin_offset']), [(-OUT, pr), (pd, pr), (pd + pr - APEX_R, APEX_R)]), 'DIFFERENCE')
    return foot


def build_pads(kind: str):
    """the foot's two beans, PAD_T thick, their tops on the pockets' floors, in the foot's print frame (for the assembly)"""
    return lifted_prisms(PAD_NAMES[kind], pocket_outlines(), kind, -F['pocket'], -F['pocket'] + L.PAD_T)


def print_checks(ob):
    """build_guards' checks, with two changes for the foot:
    - its count of points that start in the air is kept as starts_in_air_raw (and their places as starts_in_air_raw_at) and narrowed
      to the points whose faces all face down (ruling R1, Task 2): the pockets' floors lean with the bottom face, so each floor's low
      corner has every neighbour higher although it lies on the floor's own face, which faces up and prints on plastic. problems()
      wants the raw count to be 2 (as built: the front pocket's two end tips, its floor's lowest points), so the narrowing can drop
      those two and nothing else;
    - the body's flare is checked too: its faces start on the bed, and build_guards' check passes over every face that touches the
      bed (to leave out the bed face itself). Its flattest is flattest_side_deg, and flattest_face_deg takes the lower of the two"""
    p = bg.print_checks(ob)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
    z0 = min(v.co.z for v in bm.verts)
    lows = [v for v in bm.verts if v.co.z > z0 + 0.05 and v.link_edges and all(e.other_vert(v).co.z > v.co.z + 1e-4 for e in v.link_edges)]
    air = [v for v in lows if all(f.normal.z < 0.0 for f in v.link_faces)]
    side = [math.degrees(math.acos(min(1.0, -f.normal.z))) for f in bm.faces       # facing down and touching the bed, but more
            if -0.999 < f.normal.z < -1e-4 and min(v.co.z for v in f.verts) <= z0 + 0.05 and f.calc_area() > 0.01]   # than 2.6 deg off flat
    flare = round(min(side), 1) if side else 90.0
    p.update(starts_in_air_raw=p['starts_in_air'], starts_in_air_raw_at=p['starts_in_air_at'], starts_in_air=len(air),
             starts_in_air_at=[[round(v.co.x, 1), round(v.co.y, 1), round(v.co.z, 2)] for v in air[:6]],
             flattest_side_deg=flare, flattest_face_deg=min(p['flattest_face_deg'], flare))
    bm.free()
    return p


def area_normal(faces):
    n = sum((f.normal * f.calc_area() for f in faces), Vector())
    return n.normalized()


def fit_plane(vs):
    """least-squares z = a + b x + c y through the points"""
    A = np.array([[1.0, v.x, v.y] for v in vs]); z = np.array([v.z for v in vs])
    return np.linalg.lstsq(A, z, rcond=None)[0]


def circle_fit(ps):
    """least-squares circle (Kasa) through the points in plan, as build_guards' templates check their bores: (cx, cy, r)"""
    s = np.linalg.lstsq(np.array([[p.x, p.y, 1.0] for p in ps]), np.array([-(p.x ** 2 + p.y ** 2) for p in ps]), rcond=None)[0]
    cx, cy = -s[0] / 2, -s[1] / 2
    return float(cx), float(cy), math.sqrt(cx * cx + cy * cy - s[2])


def seg_dist(p, a, b):
    """distance in plan from the point p to the segment ab"""
    d = (b - a).to_2d()
    t = max(0.0, min(1.0, (p - a.to_2d()).dot(d) / d.length_squared)) if d.length_squared > 1e-12 else 0.0
    return (a.to_2d() + d * t - p).length


def measure(foot, kind):
    """the foot's report, measured on its mesh (the design's numbers only to pick the faces and to hold the bolt's parts)"""
    front = is_front(kind)
    bm = bmesh.new(); bm.from_mesh(foot.data); bm.normal_update()
    rad = lambda v: math.hypot(v.co.x, v.co.y)
    top = [f for f in bm.faces if f.normal.z < -0.999 and max(v.co.z for v in f.verts) < 1e-3]
    seat = [f for f in bm.faces if f.normal.z > 1.0 - 1e-6 and all(rad(v) < F['cbore_d'] / 2 + 1e-3 for v in f.verts)]
    zs = [v.co.z for f in seat for v in f.verts]
    if not top or not zs or max(zs) - min(zs) > 1e-3:
        raise RuntimeError('%s: no top face on the bed or no flat seat in the counterbore' % foot.name)
    seat_z = sum(zs) / len(zs)
    up = [f for f in bm.faces if f.normal.z > 0.99 and f not in seat]  # the bottom face and the pockets' floors, all parallel
    n_up = area_normal(up)
    off = {f: n_up.dot(f.calc_center_median()) for f in up}
    far = max(off.values())
    face = [f for f in up if far - off[f] < 0.1]                       # the bottom face; the floors lie a pocket's depth further in
    floors = [f for f in up if far - off[f] >= 0.1]
    a, b, c = (float(q) for q in fit_plane({v.co.copy().freeze() for f in face for v in f.verts}))
    zf = lambda x, y: a + b * x + c * y
    floor_vs = {v.co.copy().freeze() for f in floors for v in f.verts}
    depth = [zf(v.x, v.y) - v.z for v in floor_vs]
    axis = Vector((0.0, 0.0))
    nearest = min(seg_dist(axis, e.verts[0].co, e.verts[1].co) for f in floors for e in f.edges)
    n_face, n_top = area_normal(face), area_normal(top)
    tilt = math.degrees(math.acos(max(-1.0, min(1.0, -n_top.dot(n_face)))))
    # the pin's hole: the vertices within 1 mm of its nominal rim, on the bed and above; its opening on the bed fitted with a circle
    # (the top face's triangles add points on the hole's edges, between its corners, so a plain mean would be off)
    pin = [v.co.copy() for v in bm.verts if math.hypot(v.co.x, v.co.y - F['pin_offset']) < F['pin_hole_foot_d'] / 2 + 1.0
           and v.co.z < F['pin_in_foot'] + F['pin_hole_foot_d']]
    cx, cy, pr = circle_fit([p for p in pin if abs(p.z) < 1e-3])
    wall = [p for p in pin if math.hypot(p.x - cx, p.y - cy) > pr / 2]
    pin_depth = max(p.z for p in wall)
    tip = [p for p in pin if math.hypot(p.x - cx, p.y - cy) <= pr / 2]
    cone = 2 * math.degrees(math.atan2(pr - sum(math.hypot(p.x - cx, p.y - cy) for p in tip) / len(tip),
                                       max(p.z for p in tip) - pin_depth))
    top_r = max(rad(v) for f in top for v in f.verts)
    bm.free()
    bb = bh.bbox(foot)
    bolt_l = F['bolt_front_l'] if front else F['bolt_back_l']
    head_top = seat_z + F['washer_t'] + F['bolt_head_h']               # the bolt head's top face, on its washer on the seat
    return dict(h_axis_mm=round(a, 3), top_d=round(2 * top_r, 2),
                outline_mm=[round(bb[1] - bb[0], 2), round(bb[3] - bb[2], 2)],
                pocket_depth_mm=round(sum(depth) / len(depth), 3),
                pocket_wall_mm=round(nearest - F['cbore_d'] / 2, 3),
                bolt_head_inside_mm=round(a - F['bolt_head_d'] / 2 * math.hypot(b, c) - head_top, 3),
                seat_z=round(seat_z, 3), tilt_deg=round(tilt, 3),
                bottom_z_front_edge=round(zf(0.0, -30.0), 3), bottom_z_back_edge=round(zf(0.0, 30.0), 3),
                bolt_l=bolt_l, bolt_past_foot_mm=round(bolt_l - F['washer_t'] - seat_z, 3),
                pin=dict(offset=round(cy, 2), hole_d=round(2 * pr, 2), depth=round(pin_depth, 2),   # offset signed: +y is the box's back
                         tip='cone %g deg' % round(cone)))


def problems(f, front):
    """test_foot's checks, before anything is written"""
    want_outline = [L.BEAN_L + 2 * (L.PAD_CLEAR + F['wall']), 2 * (F['pad_gap_ends'] / 2 + L.BEAN_W + L.PAD_CLEAR + F['wall'])]
    p, out = f['parts'], []
    if abs(f['h_axis_mm'] - B.foot_h(front)) > 0.01:
        out.append('height %.3f on the axis, %.3f wanted' % (f['h_axis_mm'], B.foot_h(front)))
    if f['top_d'] != F['top_d'] or any(abs(g - w) > 0.1 for g, w in zip(f['outline_mm'], want_outline)):
        out.append('top Ø%g and outline %s, Ø%g and %s wanted' % (f['top_d'], f['outline_mm'], F['top_d'], want_outline))
    if abs(f['pocket_depth_mm'] - F['pocket']) > 0.01:
        out.append('pockets %.3f deep, %g wanted' % (f['pocket_depth_mm'], F['pocket']))
    if f['pocket_wall_mm'] < 1.5 - 0.01:
        out.append('%.3f mm of plastic between the counterbore and a pocket (1.5 wanted)' % f['pocket_wall_mm'])
    if f['bolt_head_inside_mm'] < 1.0:
        out.append('the bolt head comes %.3f inside the bottom face (1.0 wanted)' % f['bolt_head_inside_mm'])
    if abs(f['tilt_deg'] - B.TILT_DEG) > 0.01 or not f['bottom_z_front_edge'] > f['bottom_z_back_edge']:
        out.append('the bottom face leans %.3f deg, z %.3f at the front edge and %.3f at the back (%g deg, higher at the front, '
                   'wanted)' % (f['tilt_deg'], f['bottom_z_front_edge'], f['bottom_z_back_edge'], B.TILT_DEG))
    if abs(f['bolt_past_foot_mm'] - B.bolt_past_foot(front)) > 0.01:
        out.append('the bolt %.3f past the foot, %.3f wanted' % (f['bolt_past_foot_mm'], B.bolt_past_foot(front)))
    hole = {k: v for k, v in f['pin'].items() if k != 'offset'}
    if abs(f['pin']['offset'] - F['pin_offset']) > 0.05 or hole != dict(hole_d=F['pin_hole_foot_d'], depth=F['pin_in_foot'], tip='cone 90 deg'):
        out.append('pin hole %s (offset +%g, towards the box\'s back, wanted)' % (f['pin'], F['pin_offset']))
    if p['nonmanifold'] or p['starts_in_air'] or p['flattest_face_deg'] < 44.5:
        out.append('does not print cleanly: %s' % p)
    if p['starts_in_air_raw'] != 2:
        out.append('%d points start in the air before ruling R1\'s narrowing, at %s (2 wanted: the low corners of a pocket\'s floor)' % (
            p['starts_in_air_raw'], p['starts_in_air_raw_at']))
    return out


def render(feet, pads):
    """renders/feet.png: above, both feet as they stand, seen three-quarter from below (from the box's front and right) with their
    pads in, the back foot on the left and the front foot on the right; below them the same two upside down, as they lie on the bed,
    showing their top faces with the steel pin glued in, towards the box's back. The workbench look of the guards' pictures"""
    out = os.path.join(HERE, 'renders'); os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    for _p in sc.render.bl_rna.properties:             # no metadata in the PNGs (as the guards' renders)
        if _p.identifier.startswith('use_stamp'):
            setattr(sc.render, _p.identifier, False)
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'
    sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
    for o in sc.objects:
        o.hide_render = True
    pin = bg.cyl('f_pin', (0.0, F['pin_offset']), F['pin_d'] / 2, -(F['pin_l'] - F['pin_in_foot']), F['pin_in_foot'])
    pin.hide_render = True
    for i, kind in enumerate(('back', 'front')):
        x0 = (i - 0.5) * 150.0
        stand = Matrix(((-1, 0, 0, x0), (0, 1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))   # turned over about y: z up, the box's own x
        bed = Matrix.Translation(Vector((x0, 0.0, -170.0)))
        for M, parts in ((stand, ((feet[kind], (0.95, 0.5, 0.1, 1)), (pads[kind], (0.55, 0.78, 0.92, 1)))),
                         (bed, ((feet[kind], (0.95, 0.5, 0.1, 1)), (pin, (0.62, 0.63, 0.66, 1))))):
            for ob, col in parts:
                bg.place(ob, M, 'f_%s_%s' % (kind, ob.name), col).hide_render = False
    cam_d = bpy.data.cameras.new('f_cam'); cam = bpy.data.objects.new('f_cam', cam_d); sc.collection.objects.link(cam)
    cam_d.type = 'ORTHO'; cam_d.clip_start = 1.0; cam_d.clip_end = 20000.0; sc.camera = cam
    d = Vector((0.55, -0.8, -0.55)).normalized()                       # from the box's front, its right side and below
    target = Vector((0.0, 0.0, -85.0))
    cam.location = target + d * 4000.0
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam_d.ortho_scale = 340.0
    sc.render.resolution_x, sc.render.resolution_y = 1000, 1000; sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(out, 'feet.png')
    bpy.ops.render.render(write_still=True)


def main():
    feet, pads = {}, {}
    for kind in ('back', 'front'):
        feet[kind], pads[kind] = build_foot(kind), build_pads(kind)
        f = measure(feet[kind], kind)
        f['parts'] = print_checks(feet[kind])
        bad = problems(f, is_front(kind))
        if bad:
            raise RuntimeError('%s: %s' % (feet[kind].name, '; '.join(bad)))
        REPORT[kind] = f
    REPORT.update(core_d=F['core_d'], torque_nm=F['torque_nm'])
    os.makedirs(os.path.join(HERE, 'print'), exist_ok=True)
    for ob in feet.values():
        bg.export(ob, os.path.join(HERE, 'print', ob.name + '.stl'))
    render(feet, pads)
    with open(os.path.join(HERE, 'feet_report.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(REPORT, fh, indent=1)
    print('FEET', json.dumps({k: {q: REPORT[k][q] for q in ('h_axis_mm', 'pocket_wall_mm', 'bolt_head_inside_mm', 'tilt_deg')}
                              for k in ('back', 'front')}))
    print('PARTS', json.dumps({k: REPORT[k]['parts'] for k in ('back', 'front')}))


if __name__ == '__main__':
    main()
