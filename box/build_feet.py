"""The printed feet: a pedestal of PETG on two bean gel pads, bolted to the box's underside; four parts, one per corner.
Design: docs/superpowers/specs/2026-12-25-printed-feet-design.md (owner's choice 2026-12-25: printed feet, the pedestal, on the bean
pads), amended by docs/superpowers/specs/2026-12-26-crossover-on-the-floor-design.md, 5.5 and 8.2 (owner, 2026-12-26: "four outrigger
feet", "let's go for A"): the square top, the beans 20 past the side faces, so a left foot is the mirror image of a right one, and the
corner's letters cut into the top face. Every number is box/box_layout.py's (FEET, foot_h(), pin_offset_y(), foot_top_outline(),
foot_pocket_outlines(), TILT_DEG) or the bean's in head/layout.py.

Run headless from box/:  blender -b ../head/closed_head.blend --python-exit-code 3 --python build_feet.py
(run as build_guards.py is; nothing of the head's model is used). Writes feet_report.json, print/BX_FootFrontLeft.stl,
print/BX_FootFrontRight.stl, print/BX_FootBackLeft.stl, print/BX_FootBackRight.stl and renders/feet.png; saves no .blend; raises on
any failed check. build_box.py imports it for build_foot() and build_pads() and places their results on the box.

Every part is built where it prints: the top face on the bed (z = 0), the bolt's axis on the z axis, z rising in print, which is
towards the floor in use; +y towards the box's back; x the box's x mirrored (build_box.placed() turns the part over about y). So the
foot's own frame (box_layout: +x outboard, towards the nearer side face) maps to print x = +x on a left foot and -x on a right one
(to_print()). The bottom face, the pads' face, is the plane z(y) = h - y tan(TILT_DEG), h = foot_h(front): higher in print at the box's
front edge (y < 0), where the foot is taller. The pockets, the counterbore and its seat open upwards; the pin hole's roof is a 90 degree
cone (no bridge); the letters' roofs, 0.6 above the bed, print as short bridges a stroke wide (ruling R1, crossover-on-the-floor plan).
Prior art checked: IsoAcoustics GAIA, Sorbothane pads and a printable isolation pad on CGTrader (the spec's survey: none is a
printed foot on gel to copy); the guards' builder (build_guards.py: print_checks, export, cyl, rings, its renders' look), the head's
helpers (build_closed_head.py: hull_object, new_object, boolean, nonmanifold, volume) and the head's bean (layout.py: bean_outline,
grow_outline, through box_layout.foot_pocket_outlines()), reused as they are; Blender's mathutils.geometry.convex_hull_2d for the
bottom outline; Blender's own text object in its built-in font for the letters, turned over as render_boards.label(flip=True) does."""
import json
import math
import os
import sys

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
KINDS = ('front_left', 'front_right', 'back_left', 'back_right')
NAMES = {'front_left': 'BX_FootFrontLeft', 'front_right': 'BX_FootFrontRight',
         'back_left': 'BX_FootBackLeft', 'back_right': 'BX_FootBackRight'}
PAD_NAMES = {'front_left': 'BX_FootPadsFrontLeft', 'front_right': 'BX_FootPadsFrontRight',
             'back_left': 'BX_FootPadsBackLeft', 'back_right': 'BX_FootPadsBackRight'}
LETTERS = {'front_left': 'FL', 'front_right': 'FR', 'back_left': 'BL', 'back_right': 'BR'}   # spec 8.2: read while fitting
LETTER_H = 8.0                       # the letters' height (capitals without descenders: the height of their outline)
LETTER_DEPTH = 0.6                   # cut into the top face (spec 8.2)
LETTER_FROM_AXIS = 18.0              # their centre from the bolt's axis along y, on the side away from the pin, centred across
TOP_N = 96                           # points round the counterbore; the holes take cyl()'s 48
OUT = 3.0                            # how far a cutter runs out past the face it opens on
APEX_R = 0.05                        # the pin hole's cone ends in a ring this small (as the guards' socket roof), at the apex's height
                                     # less APEX_R, so the cone keeps 90 degrees and its apex lies at pin_in_foot + the hole's radius
STARTS_IN_AIR_RAW = 2                # print_checks: the front pocket floor's two end tips (calibrated on the four parts, as on the two)
REPORT = {}


def _kind(kind: str) -> str:
    if kind not in KINDS:
        raise ValueError('a foot is one of %s, not %r' % (', '.join(KINDS), kind))
    return kind


def is_front(kind: str) -> bool:
    return _kind(kind).startswith('front')


def is_left(kind: str) -> bool:
    return _kind(kind).endswith('_left')


def to_print(xy, kind: str) -> np.ndarray:
    """an outline in the foot's own frame (box_layout: +x outboard) as (n, 2) in the print frame: as it is on a left foot; on a right
    one x negated and the points reversed, so that it stays counter-clockwise"""
    xy = np.asarray(xy, float)
    return xy.copy() if is_left(kind) else np.c_[-xy[:, 0], xy[:, 1]][::-1]


def top_x(kind: str) -> tuple:
    """the top face's extent along the print's x: box_layout.foot_top_x(), mirrored on a right foot"""
    lo, hi = B.foot_top_x(is_front(kind))
    return (lo, hi) if is_left(kind) else (-hi, -lo)


def bottom_z(kind: str, y):
    """the bottom face's z at y, in the print frame"""
    return B.foot_h(is_front(kind)) - y * TAN


def pockets(kind: str, grow: float = 0.0) -> list:
    """the two beans' outlines, grown by grow, in the kind's print frame, [back, front] (box_layout.foot_pocket_outlines)"""
    return [to_print(o, kind) for o in B.foot_pocket_outlines(grow)]


def letters_y(kind: str) -> float:
    """the letters' centre along y: LETTER_FROM_AXIS from the axis, on the side away from the pin"""
    return -math.copysign(LETTER_FROM_AXIS, B.pin_offset_y(is_front(kind)))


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


def letters(kind: str):
    """the corner's letters as a cutter in the print frame: a text object in Blender's built-in font (no font file, so every machine
    gives the same mesh), converted to a mesh, scaled to LETTER_H tall and centred at (0, letters_y()), from OUT below the bed to
    LETTER_DEPTH above it. Turned over about y, as render_boards.label(flip=True) turns its labels, so that they read right seen from
    outside the top face (from -z in print)"""
    return bg.text_solid(NAMES[_kind(kind)] + '_letters', LETTERS[kind], LETTER_H, LETTER_DEPTH, OUT, 0.0, letters_y(kind))


def build_foot(kind: str):
    """a foot in its print frame, named NAMES[kind]: the hull of the top square and the bottom outline, less the pockets, the
    counterbore, the bolt's hole, the pin's hole and the corner's letters"""
    front = is_front(kind)
    name, h = NAMES[kind], B.foot_h(front)
    top = [(float(x), float(y), 0.0) for x, y in to_print(B.foot_top_outline(front), kind)]
    pts = np.vstack(pockets(kind, L.PAD_CLEAR + F['wall']))
    rim = [(float(pts[i, 0]), float(pts[i, 1]), float(bottom_z(kind, pts[i, 1]))) for i in convex_hull_2d([tuple(p) for p in pts])]
    foot = bh.hull_object(name, top + rim)
    bh.boolean(foot, lifted_prisms(name + '_pockets', pockets(kind, L.PAD_CLEAR), kind, -F['pocket'], OUT), 'DIFFERENCE')
    seat = h - B.foot_cbore(front)
    bh.boolean(foot, bg.cyl(name + '_cbore', (0.0, 0.0), F['cbore_d'] / 2, seat, h + OUT, n=TOP_N), 'DIFFERENCE')
    bh.boolean(foot, bg.cyl(name + '_hole', (0.0, 0.0), F['hole_d'] / 2, -OUT, seat + 1.0), 'DIFFERENCE')
    pr, pd = F['pin_hole_foot_d'] / 2, F['pin_in_foot']
    bh.boolean(foot, bg.rings(name + '_pin', (0.0, B.pin_offset_y(front)), [(-OUT, pr), (pd, pr), (pd + pr - APEX_R, APEX_R)]),
               'DIFFERENCE')
    bh.boolean(foot, letters(kind), 'DIFFERENCE')
    return foot


def build_pads(kind: str):
    """the foot's two beans, PAD_T thick, their tops on the pockets' floors, in the foot's print frame (for the assembly)"""
    return lifted_prisms(PAD_NAMES[_kind(kind)], pockets(kind), kind, -F['pocket'], -F['pocket'] + L.PAD_T)


def print_checks(ob):
    """build_guards' checks, the letters' roofs left out (ruling R1 of the crossover-on-the-floor plan: engraved=LETTER_DEPTH, and
    reported as engraved_roofs), with two changes for the foot:
    - its count of points that start in the air is kept as starts_in_air_raw (and their places as starts_in_air_raw_at) and narrowed
      to the points whose faces all face down (ruling R1 of the printed-feet plan, Task 2): the pockets' floors lean with the bottom
      face, so each floor's low corner has every neighbour higher although it lies on the floor's own face, which faces up and prints
      on plastic. problems() wants the raw count to be STARTS_IN_AIR_RAW (as built: the front pocket's two end tips, its floor's
      lowest points), so the narrowing can drop those two and nothing else;
    - the body's flare is checked too: its faces start on the bed, and build_guards' check passes over every face that touches the
      bed (to leave out the bed face itself). Its flattest is flattest_side_deg, and flattest_face_deg takes the lower of the two"""
    p = bg.print_checks(ob, engraved=LETTER_DEPTH)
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
    beans_x = (min(v.x for v in floor_vs) + max(v.x for v in floor_vs)) / 2   # the beans' waist: their outline is symmetric about it
    axis = Vector((0.0, 0.0))
    nearest = min(seg_dist(axis, e.verts[0].co, e.verts[1].co) for f in floors for e in f.edges)
    n_face, n_top = area_normal(face), area_normal(top)
    tilt = math.degrees(math.acos(max(-1.0, min(1.0, -n_top.dot(n_face)))))
    # the top face: its extent, and its corners' radius fitted with a circle through each corner's arc (picked by the design's
    # straight edges, top_side / 2 - top_r from the axis)
    top_vs = {v for f in top for v in f.verts}
    tx, ty = [v.co.x for v in top_vs], [v.co.y for v in top_vs]
    edge = F['top_side'] / 2 - F['top_r'] - 1e-3
    lo, hi = top_x(kind)
    corner_r = [circle_fit([v.co for v in top_vs if (v.co.x >= hi - F['top_r'] - 1e-3 if sx > 0 else v.co.x <= lo + F['top_r'] + 1e-3)
                            and sy * v.co.y >= edge])[2] for sx in (-1, 1) for sy in (-1, 1)]
    # the pin's hole: the vertices within 1 mm of its nominal rim, on the bed and above; its opening on the bed fitted with a circle
    # (the top face's triangles add points on the hole's edges, between its corners, so a plain mean would be off)
    pin_y = B.pin_offset_y(front)
    pin = [v.co.copy() for v in bm.verts if math.hypot(v.co.x, v.co.y - pin_y) < F['pin_hole_foot_d'] / 2 + 1.0
           and v.co.z < F['pin_in_foot'] + F['pin_hole_foot_d']]
    cx, cy, pr = circle_fit([p for p in pin if abs(p.z) < 1e-3])
    wall = [p for p in pin if math.hypot(p.x - cx, p.y - cy) > pr / 2]
    pin_depth = max(p.z for p in wall)
    tip = [p for p in pin if math.hypot(p.x - cx, p.y - cy) <= pr / 2]
    cone = 2 * math.degrees(math.atan2(pr - sum(math.hypot(p.x - cx, p.y - cy) for p in tip) / len(tip),
                                       max(p.z for p in tip) - pin_depth))
    # the letters: the roofs of their cut, flat faces facing down just above the bed (nothing else faces straight down under 2 mm)
    roofs = {v.co.copy().freeze() for f in bm.faces if f.normal.z < -0.999 and min(v.co.z for v in f.verts) > 0.05
             and max(v.co.z for v in f.verts) < 2.0 for v in f.verts}
    if not roofs:
        raise RuntimeError('%s: no letters in the top face' % foot.name)
    lx, ly = [v.x for v in roofs], [v.y for v in roofs]
    bm.free()
    bb = bh.bbox(foot)
    bolt_l = F['bolt_front_l'] if front else F['bolt_back_l']
    head_top = seat_z + F['washer_t'] + B.foot_head_h(front)               # the bolt head's top face, on its washer on the seat
    return dict(h_axis_mm=round(a, 3), top_mm=[round(max(tx) - min(tx), 2), round(max(ty) - min(ty), 2)], top_x_mm=[round(min(tx), 2), round(max(tx), 2)],
                top_r_mm=round(sum(corner_r) / len(corner_r), 2),
                outline_mm=[round(bb[1] - bb[0], 2), round(bb[3] - bb[2], 2)],
                bbox_mm=[round(q, 3) for q in bb],                     # print frame: x0, x1, y0, y1, z0, z1
                beans_x_mm=round(beans_x, 3),                          # print x: + on a left foot, - on a right one (outboard on the box)
                pocket_depth_mm=round(sum(depth) / len(depth), 3),
                pocket_wall_mm=round(nearest - F['cbore_d'] / 2, 3),
                bolt_head_inside_mm=round(a - F['bolt_head_d'] / 2 * math.hypot(b, c) - head_top, 3),
                seat_z=round(seat_z, 3), tilt_deg=round(tilt, 3),
                bottom_z_front_edge=round(zf(0.0, -30.0), 3), bottom_z_back_edge=round(zf(0.0, 30.0), 3),
                bolt_l=bolt_l, bolt_past_foot_mm=round(bolt_l - F['washer_t'] - seat_z, 3),
                pin=dict(offset=round(cy, 2), hole_d=round(2 * pr, 2), depth=round(pin_depth, 2),   # offset signed: +y is the box's back
                         tip='cone %g deg' % round(cone)),
                letters=LETTERS[kind], letters_depth_mm=round(sum(v.z for v in roofs) / len(roofs), 3),
                letters_at_mm=[round((min(lx) + max(lx)) / 2, 3) + 0.0, round((min(ly) + max(ly)) / 2, 3) + 0.0],   # no -0.0
                letters_size_mm=[round(max(lx) - min(lx), 3), round(max(ly) - min(ly), 3)])


def problems(f, kind):
    """test_foot's checks, before anything is written"""
    front, left = is_front(kind), is_left(kind)
    want_outline = [L.BEAN_L + 2 * (L.PAD_CLEAR + F['wall']), 2 * (F['pad_gap_ends'] / 2 + L.BEAN_W + L.PAD_CLEAR + F['wall'])]
    p, out = f['parts'], []
    if abs(f['h_axis_mm'] - B.foot_h(front)) > 0.01:
        out.append('height %.3f on the axis, %.3f wanted' % (f['h_axis_mm'], B.foot_h(front)))
    if (f['top_x_mm'] != list(top_x(kind)) or f['top_mm'][1] != F['top_side'] or abs(f['top_r_mm'] - F['top_r']) > 0.05
            or any(abs(g - w) > 0.1 for g, w in zip(f['outline_mm'], want_outline))):
        out.append('top %s from %s R%g and outline %s, %s across, %g deep, R%g and %s wanted' % (
            f['top_mm'], f['top_x_mm'], f['top_r_mm'], f['outline_mm'], top_x(kind), F['top_side'], F['top_r'], want_outline))
    beans_x = B.pad_offset() if left else -B.pad_offset()
    if abs(f['beans_x_mm'] - beans_x) > 0.05:
        out.append('the beans\' waist at print x %.3f, %.3f wanted (outboard on the box)' % (f['beans_x_mm'], beans_x))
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
    if abs(f['pin']['offset'] - B.pin_offset_y(front)) > 0.05 or hole != dict(hole_d=F['pin_hole_foot_d'], depth=F['pin_in_foot'], tip='cone 90 deg'):
        out.append('pin hole %s (offset %+g, +y towards the box\'s back, wanted)' % (f['pin'], B.pin_offset_y(front)))
    if (f['letters'] != LETTERS[kind] or abs(f['letters_depth_mm'] - LETTER_DEPTH) > 0.02
            or abs(f['letters_size_mm'][1] - LETTER_H) > 0.05
            or any(abs(g - w) > 0.05 for g, w in zip(f['letters_at_mm'], (0.0, letters_y(kind))))):
        out.append('letters %r %.3f deep, %s tall and wide at %s (%r %g deep, %g tall at (0, %g) wanted)' % (
            f['letters'], f['letters_depth_mm'], f['letters_size_mm'], f['letters_at_mm'], LETTERS[kind], LETTER_DEPTH, LETTER_H,
            letters_y(kind)))
    if not p['engraved_roofs'] or any(abs(z - f['letters_depth_mm']) > 0.02 for z in p['engraved_roofs_z']):
        out.append('the faces left out of the flattest face (ruling R1) lie at %s above the bed, only the letters\' roofs at %.3f '
                   'wanted' % (p['engraved_roofs_z'], f['letters_depth_mm']))
    if p['nonmanifold'] or p['starts_in_air'] or p['flattest_face_deg'] < 44.5:
        out.append('does not print cleanly: %s' % p)
    if p['starts_in_air_raw'] != STARTS_IN_AIR_RAW:
        out.append('%d points start in the air before the narrowing, at %s (%d wanted: the low corners of a pocket\'s floor)' % (
            p['starts_in_air_raw'], p['starts_in_air_raw_at'], STARTS_IN_AIR_RAW))
    return out


ROW = ('front_left', 'back_left', 'back_right', 'front_right')   # the render's order, left to right: the left feet on the left
PITCH = 130.0                        # the render: feet this far apart across the picture
TOPS_V = -150.0                      # the render: the top faces' row this far under the standing one, up the picture
TOPS_TIP = -30.0                     # the render: the top faces tipped this far (degrees) from square to the camera


def render(feet, pads):
    """renders/feet.png, the four feet, each labelled with its corner and its letters, the left feet on the left. Above, as they
    stand under the box, seen three-quarter from below, from the box's front and right, with their pads in: each foot's beans reach
    outboard, past its own side. Below, the same four turned over, their top faces square to the camera so that the corner's
    letters read as they do in the hand, with the steel pin glued in (seen end on). The workbench look of the guards' pictures, on
    white (the labels are dark)"""
    out = os.path.join(HERE, 'renders'); os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    for _p in sc.render.bl_rna.properties:             # no metadata in the PNGs (as the guards' renders)
        if _p.identifier.startswith('use_stamp'):
            setattr(sc.render, _p.identifier, False)
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'
    sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_valley_factor = 2.5   # darkens the letters' 0.6 mm cut, which shading
                                                                       # alone hides
    sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new('f_world'); sc.world.color = (1.0, 1.0, 1.0)
    for o in sc.objects:
        o.hide_render = True
    d = Vector((0.55, -0.8, -0.55)).normalized()                       # from the box's front, its right side and below
    q = (-d).to_track_quat('-Z', 'Y')
    across, upward = q @ Vector((1.0, 0.0, 0.0)), q @ Vector((0.0, 1.0, 0.0))   # the picture's right and up, in the scene

    def text(body, at, size):
        cu = bpy.data.curves.new('f_label', 'FONT')
        cu.font = bpy.data.fonts.load('<builtin>', check_existing=True)
        cu.body, cu.size, cu.align_x, cu.align_y = body, size, 'CENTER', 'CENTER'
        ob = bpy.data.objects.new('f_label', cu); sc.collection.objects.link(ob)
        ob.location, ob.rotation_euler, ob.color = at, q.to_euler(), (0.1, 0.1, 0.12, 1)   # square to the camera
        return ob

    pins = {front: bg.cyl('f_pin_%s' % front, (0.0, B.pin_offset_y(front)), F['pin_d'] / 2, -(F['pin_l'] - F['pin_in_foot']),
                          F['pin_in_foot']) for front in (True, False)}
    for o in pins.values():
        o.hide_render = True
    # the top faces' turn: print -x to the picture's right, +y up, the top face (-z) towards the camera (a proper rotation, as the
    # print frame's (-x, y, -z) and the camera's (right, up, back) are both right-handed); then tipped TOPS_TIP back about the
    # picture's horizontal, so that the letters' walls catch the light and the pin shows its length
    tops = Matrix.Rotation(math.radians(TOPS_TIP), 4, across) @ Matrix((-across, upward, -d)).transposed().to_4x4()
    for i, kind in enumerate(ROW):
        at = across * (i - 1.5) * PITCH
        stand = Matrix(((-1, 0, 0, at.x), (0, 1, 0, at.y), (0, 0, -1, at.z), (0, 0, 0, 1)))   # as build_box.placed(): the box's x
        top = Matrix.Translation(at + upward * TOPS_V) @ tops
        for M, parts in ((stand, ((feet[kind], (0.95, 0.5, 0.1, 1)), (pads[kind], (0.55, 0.78, 0.92, 1)))),
                         (top, ((feet[kind], (0.95, 0.5, 0.1, 1)), (pins[is_front(kind)], (0.62, 0.63, 0.66, 1))))):
            for ob, col in parts:
                bg.place(ob, M, 'f_%s_%s' % (kind, ob.name), col).hide_render = False
        label = '%s, %s' % (kind.replace('_', ' '), LETTERS[kind])
        text(label, at - upward * 78.0, 10.0)
        text(label, at + upward * (TOPS_V - 68.0), 10.0)
    text('as they stand, seen from below: the beans reach past each side', upward * 60.0, 11.0)
    text('turned over: the top faces, the corner\'s letters, the turn-stop pin', upward * (TOPS_V + 50.0), 11.0)
    cam_d = bpy.data.cameras.new('f_cam'); cam = bpy.data.objects.new('f_cam', cam_d); sc.collection.objects.link(cam)
    cam_d.type = 'ORTHO'; cam_d.clip_start = 1.0; cam_d.clip_end = 20000.0; sc.camera = cam
    mid = (60.0 + TOPS_V - 78.0) / 2                                   # up the picture, between the top caption and the last labels
    cam.location = upward * mid + d * 4000.0
    cam.rotation_euler = q.to_euler()
    cam_d.ortho_scale = 560.0
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(out, 'feet.png')
    bpy.ops.render.render(write_still=True)


def main():
    feet, pads = {}, {}
    for kind in KINDS:
        feet[kind], pads[kind] = build_foot(kind), build_pads(kind)
        f = measure(feet[kind], kind)
        f['parts'] = print_checks(feet[kind])
        bad = problems(f, kind)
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
    print('FEET', json.dumps({k: {q: REPORT[k][q] for q in ('h_axis_mm', 'beans_x_mm', 'pocket_wall_mm', 'letters_depth_mm')}
                              for k in KINDS}))
    print('PARTS', json.dumps({k: REPORT[k]['parts'] for k in KINDS}))


if __name__ == '__main__':
    main()
