"""bem_skin.py - the outside of the head as one closed skin, for the boundary-element run (analysis/head_bem.py).

Run in Blender on the built head:  "$B" -b closed_head.blend --python analysis/bem_skin.py
Writes ../analysis/head_bem/skins/*.stl (head coordinates, mm; not kept in git, rebuilt from the head):
  head.stl        head, tail and ring, the bubble's air filled, and the coax's front (the driver plug) in the opening;
  head_box.stl    the same standing on the woofer box (box/box_layout.py) with its two upper front corners cut
                  (layout.corner_cut), the head's 1.5 mm pads closed;
  sica_a.stl,     the same driver plug flush in two likely 8 L test boxes of SICA's (SICA gives no front size), the driver
  sica_b.stl      in the upper half as usual: 190 x 280 x 150 and 230 x 330 x 105 mm.

Why a skin: the sound outside sees only the outside. The bubble's air is filled with the build's own air solids (the same
revolves as bubble_volume), so the cable pipes and the seam's screw holes, sealed in use, open into nothing; then all is
voxel-remeshed into one closed surface (VOXEL mm; the petals' 5 mm edge survives) and only the outer shell is kept.
The studs' holes through the base plate are filled too (stud_plugs): a stud, its washers and nut fill them in use, and the round
one (Ø6.4 since the Q head's pads) survived the voxels as a blind hole so narrow that gmsh pinched it shut, leaving an unclosed
mesh (2026-12-25).
Left out: the driver protector (it comes off, and is mostly open), the magnets' and screws' small pockets (under VOXEL).

The driver plug: SICA's drawing gives the flange (Ø148 x 6.0, a 0.5 mm layer on its front), the cut-out Ø113 and the
motor, not the cone's shape. Its front is es_profile's estimate (the cone's edge at r 42.5, 5 mm behind the flange front,
23 degrees, owner), a 25 mm dome, the tweeter's housing to r 18, a double-roll surround to r 57.5 and the frame's top
from r 57.5 at the flange front. The same plug sits in the head and in SICA's boxes, so where it is wrong it is wrong in
both, and the head's gain (head over box) hardly sees it.
"""
import json
import math
import os
import sys

import bpy
import bmesh

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'box'))
import build_closed_head as bch          # noqa: E402  (main() is guarded; only its functions and constants are used)
import es_profile as es                  # noqa: E402
import layout                            # noqa: E402
import box_layout as BL                  # noqa: E402

OUT = os.path.join(HERE, '..', 'analysis', 'head_bem', 'skins')
VOXEL = 2.5                              # mm
PARTS = ('CH_Head', 'CH_Tail', 'CH_Ring')
TAN23 = math.tan(math.radians(23.0))
# the driver's front, (r, h): h towards the listener from the flange front, mm (see the top)
cone = lambda r: es.CONE_EDGE[1] - (es.CONE_EDGE[0] - r) * TAN23
DRIVER_FRONT = ([(0.0, -10.5), (4.0, -11.0), (8.0, -12.4), (12.5, -15.5), (18.0, cone(18.0))] +
                [(r, cone(r)) for r in (24.5, 30.5, 36.5)] + [es.CONE_EDGE] +
                [(45.0, -3.2), (47.5, -2.6), (50.0, -3.6), (52.5, -2.4), (55.0, -1.8), (57.5, -2.5), (58.0, 0.0)])
PLUG_BACK = 30.0                         # the plug runs this far behind the flange front, past the cone's deepest point (15.5)
SICA_BOXES = {'sica_a': (190.0, 280.0, 150.0), 'sica_b': (230.0, 330.0, 105.0)}     # front width, height, depth: 8 L each


def plug_profile(flange_r, back):
    """closed (y, r, kind) profile of the driver plug: its front, the flange's front out to flange_r, then back to the axis"""
    y = lambda h: es.DRIVER_FRONT_Y - h
    prof = [(y(DRIVER_FRONT[0][1]), 0.0, 'ax')] + [(y(h), r, 'p') for r, h in DRIVER_FRONT[1:]]
    prof += [(y(0.0), flange_r, 'p'), (y(-back), flange_r, 'p'), (y(-back), 0.0, 'ax')]
    return prof


def cuboid(name, x0, x1, y0, y1, z0, z1, planes=()):
    """a box, less what lies outside each of planes [(n, d)] (n @ p > d cut off; each cut closed with a face)"""
    bm = bmesh.new()
    v = [bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([v[i] for i in f])
    for n, d in planes:
        cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=tuple(float(c) * d for c in n),
                                     plane_no=tuple(float(c) for c in n), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in cut['geom_cut'] if isinstance(e, bmesh.types.BMEdge)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bch.new_object(name, bm)


def woofer_box():
    """the MDF box's outside (box/box_layout.py) with its two upper front corner cuts (layout.corner_cut, spec section 6); each cut
    takes a corner of 80 x 80 x 80 mm legs (85 333 mm3), checked by the volume (to 100 mm3: Blender's single-precision points
    leave a few mm3 on 72 L)"""
    ob = cuboid('bem_box', -BL.W / 2, BL.W / 2, layout.BAFFLE_Y, layout.BAFFLE_Y + BL.D, BL.ZT - BL.H, BL.ZT,
                planes=[layout.corner_cut(s, BL.W) for s in (-1, 1)])
    bm = bmesh.new(); bm.from_mesh(ob.data); vol = bm.calc_volume(signed=False); bm.free()
    want = BL.W * BL.D * BL.H - 2 * layout.CORNER_CUT ** 3 / 6.0
    assert abs(vol - want) < 100.0, (vol, want)
    return ob


def air_fillers():
    """the bubble's air and the tail's, as bubble_volume builds them (each reaching 0.5 mm into the wall). The bubble's starts
    inside the driver plug (PLUG_BACK - 1 behind the flange front), not at the seat: the air in front of the cone is outside air"""
    pts = bch.head_inner_outline()
    y0, y1 = es.DRIVER_FRONT_Y + PLUG_BACK - 1.0, bch.SOCKET_Y0 - 0.3
    rr_ = lambda yy: float(bch.np.interp(yy, [q[0] for q in pts], [q[1] for q in pts]))
    prof = ([(y0, 0.0, 'ax'), (y0, rr_(y0), 'in')] + [(yy, rr, 'in') for (yy, rr) in pts if y0 < yy < y1] +
            [(y1, rr_(y1), 'in'), (y1, 0.0, 'ax')])
    rho = lambda yy, rr, kind, th: rr if kind == 'ax' else min(rr + 0.5, bch.hit_plane(th, layout.FLOOR_IN_DROP + 0.5))
    air = bch.revolve_mesh('bem_air', prof, layout.Z4, -1.0, rho)
    ty0, y_in = bch.SOCKET_Y0 - 1.0, bch.bubble.tip()['inner_end_y']
    ys = [float(v) for v in bch.np.arange(math.ceil(ty0), y_in, bch.TAIL_STEP)]
    tprof = ([(ty0, 0.0, 'ax'), (ty0, bch.tail_inner_r(ty0), 'in')] + [(yy, bch.tail_inner_r(yy), 'in') for yy in ys if ty0 < yy < y_in] +
             [(y_in + 0.5 * math.sqrt(2.0), 0.0, 'ax')])
    tair = bch.revolve_mesh('bem_tail_air', tprof, layout.Z4, -1.0, lambda yy, rr, kind, th: rr if kind == 'ax' else rr + 0.5)
    for ob in (air, tair):
        bch.drop_loose(ob)
    return [air, tair]


def copy_of(name):
    src = bpy.data.objects[name]
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg))
    me.transform(src.matrix_world)
    ob = bpy.data.objects.new('bem_' + name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def skin(name, obs):
    """join, voxel-remesh, keep the outer shell (the largest bounding box), write the STL; returns (faces, area mm2, bounds)"""
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs:
        ob.hide_set(False); ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = 'bem_' + name
    ob.data.remesh_voxel_size = VOXEL
    ob.data.remesh_voxel_adaptivity = 0.0
    bpy.ops.object.voxel_remesh()
    bm = bmesh.new(); bm.from_mesh(ob.data)
    seen, shells = set(), []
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
        co = [v.co for g in sh for v in g.verts]
        box = [max(c[i] for c in co) - min(c[i] for c in co) for i in range(3)]
        shells.append((box[0] * box[1] * box[2], sh))
    shells.sort(key=lambda s: -s[0])
    drop = [f for _, sh in shells[1:] for f in sh]
    bmesh.ops.delete(bm, geom=drop, context='FACES')
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    area = sum(f.calc_area() for f in bm.faces)
    n = len(bm.faces)
    bm.free()
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    path = os.path.join(OUT, name + '.stl')
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, ascii_format=False, apply_modifiers=True, global_scale=1.0)
    xs = [v.co for v in ob.data.vertices]
    lo = [round(min(c[i] for c in xs), 1) for i in range(3)]
    hi = [round(max(c[i] for c in xs), 1) for i in range(3)]
    print('BEM_SKIN %s: %d triangles, %.3f m2, shells dropped %d, bounds %s .. %s' % (name, n, area / 1e6, len(shells) - 1, lo, hi), flush=True)
    bpy.data.objects.remove(ob)
    return n, area, (lo, hi)


def stud_plugs():
    """each stud's hole through the base plate (the build's own hole_mesh, layout.STUD_HOLES), filled from the floor to the plate's top"""
    return [bch.hole_mesh('bem_stud_' + layout.stud_key(x, y), x, y, layout.FLOOR_Z, layout.FLOOR_Z + layout.PLATE_T) for x, y in layout.STUDS]


def head_parts():
    return ([copy_of(n) for n in PARTS] + air_fillers() + stud_plugs() +
            [bch.revolve_mesh('bem_plug', plug_profile(es.LEDGE_R0, PLUG_BACK), layout.Z4, -1.0)])


def sica_box(name, bw, bh, bd):
    """the test box with the hole in front of the cone (r 58.5, to past the cone's deepest point), driver centre bw / 2 + 5 below
    the top"""
    top = layout.Z4 + bw / 2 + 5.0
    box = cuboid('bem_' + name, -bw / 2, bw / 2, es.DRIVER_FRONT_Y, es.DRIVER_FRONT_Y + bd, top - bh, top)
    y0, y1 = es.DRIVER_FRONT_Y - 1.0, es.DRIVER_FRONT_Y + 20.0
    hole = bch.revolve_mesh('bem_hole', [(y0, 0.0, 'ax'), (y0, 58.5, 'p'), (y1, 58.5, 'p'), (y1, 0.0, 'ax')], layout.Z4, -1.0)
    bch.drop_loose(hole)
    bch.boolean(box, hole, 'DIFFERENCE')
    return box


def main():
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(z4=layout.Z4, driver_front_y=es.DRIVER_FRONT_Y, baffle_y=layout.BAFFLE_Y, woofer_z=layout.WOOFER_Z, box_w=BL.W,
                   box_d=BL.D, box_h=BL.H, box_top_z=BL.ZT, corner_cut_mm=layout.CORNER_CUT, sica_boxes=SICA_BOXES, voxel_mm=VOXEL,
                   driver_front_rh=DRIVER_FRONT,
                   note='head coordinates, mm: X across, Y towards the back (the listener at -Y), Z up; the coax on the axis X 0, Z z4'),
              open(os.path.join(OUT, 'frame.json'), 'w'), indent=1)
    skin('head', head_parts())
    ob = head_parts() + [woofer_box()]
    skin('head_box', ob)
    for name, (bw, bh, bd) in SICA_BOXES.items():
        skin(name, [sica_box(name, bw, bh, bd), bch.revolve_mesh('bem_plug', plug_profile(74.0, PLUG_BACK), layout.Z4, -1.0)])


main()
