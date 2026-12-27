"""render_boards.py - the crossover board (one since 2026-12-26, spec 5.2) with its parts, leads, joints and wires, rendered
from the parts side (from above, as it lies on the floor) and from the solder side (from below), the board's front edge (towards
the baffle) at the bottom of both pictures: renders/board_X_parts.png and board_X_solder.png.

Run headless from box/:  blender -b --python render_boards.py
Reads board_layout.json (parts, holes, joints and their runs: board_layout.py) and analysis/parts_bom.json (each part's
size); imports print/XB_Board*.stl (the board as printed, build_board.py). The parts are plain solids at their shops'
sizes: coils as copper cylinders (an H-core's iron discs, an air coil's bobbin), capacitors as sleeved cylinders, the
20 W resistors as ceramic blocks raised RESISTOR_RAISE on their leads; the runs under the board as wires sleeved in the
colour of their joint on the wiring sheet (B10), each joint's name under it where the sheets put it; a solder dome
at every lead and wire hole and at every tap (a run soldered onto another of its joint); the wires that leave through
the holes, in their colours: over the back edge towards the posts and the back wall, Rw's pair over the front edge towards
its plate on the baffle; each foot's grommet at the end of its tube (box_layout.board_foot_tube: 12 on the corner blocks,
50 on the floor). The colours tell kinds apart; they are not the parts' real colours. Every colour, size
and name comes from board_layout.json.
Prior art checked: build_board.py's and build_box.py's Blender set-up (STL import, the print frame, no PNG metadata),
reused. No outside model library was looked for the parts: plain solids at the shops' sizes are all these pictures need,
since they show where each part sits and how it is wired, not what it looks like.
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
import box_layout as B                                                # noqa: E402

LAY = json.load(open(os.path.join(HERE, 'board_layout.json'), encoding='utf-8'))
BOM = {p['part']: p for p in json.load(open(os.path.join(HERE, '..', 'analysis', 'parts_bom.json'), encoding='utf-8'))['parts']}
PLATE_T = LAY['plate_t']
RAISE = LAY['resistor_raise']
Z_RUN = -PLATE_T - 1.2                         # the runs, just under the board's back
_KIND = {j['kind']: j['colour'] for d_ in LAY['boards'].values() for j in d_['joints']}
WIRE_COL = {'IN+': _KIND['plus'], 'IN-': _KIND['gnd'], 'WOOF+': _KIND['plus'], 'WOOF-': _KIND['gnd'], 'RW': '#8a8a8a',
            'W+': '#7a4b2a', 'W-': '#7a4b2a', 'T+': '#7a4b2a', 'T-': '#7a4b2a'}     # as board_wiring.HOLE_TEXT
FONTS = ['C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
         '/Library/Fonts/Arial Bold.ttf']


def hex_rgb(h):
    h = h.lstrip('#')
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb) + (1.0,)


_MATS = {}


def mat(name, col, metal=0.0, rough=0.5):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = hex_rgb(col) if isinstance(col, str) else col
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = rough
    _MATS[name] = m
    return m


def obj(name, bm, material, coll):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(material)
    coll.objects.link(o)
    return o


def cylinder(name, r, h, m, material, coll, seg=48):
    """a cylinder r x h along its local z, centred, placed by matrix m"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=h, matrix=m)
    return obj(name, bm, material, coll)


def cuboid(name, size, centre, material, coll):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector(centre)) @ Matrix.Diagonal(Vector(size + (1.0,))))
    return obj(name, bm, material, coll)


def sphere(name, r, centre, material, coll):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r, matrix=Matrix.Translation(Vector(centre)))
    return obj(name, bm, material, coll)


def wire(name, pts, r, material, coll):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1.0)
    o = bpy.data.objects.new(name, cu)
    o.data.materials.append(material)
    coll.objects.link(o)
    return o


def label(text, at, size, material, coll, flip=False):
    cu = bpy.data.curves.new('lbl', 'FONT')
    cu.body = text
    cu.size = size
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    for f in FONTS:
        if os.path.exists(f):
            cu.font = bpy.data.fonts.load(f, check_existing=True)
            break
    o = bpy.data.objects.new('lbl', cu)
    o.location = at
    o.visible_shadow = False                      # no ghost of the text on a shiny part
    if flip:
        o.rotation_euler = (0.0, math.pi, 0.0)
    o.data.materials.append(material)
    coll.objects.link(o)
    return o


def joint_colours(d):
    return {j['name']: j['colour'] for j in d['joints']}


HOP, HOP_R = 2.6, 3.5          # a crossing: the second joint lifts 2.6 mm off the first, over 3.5 mm each side


def hopped(run, hops):
    """a run's points at Z_RUN, every 0.5 mm, lifted in a smooth bump over each crossing it makes as the second joint"""
    pts = []
    for a, c in zip(run[:-1], run[1:]):
        n = max(1, int(math.dist(a, c) / 0.5))
        pts += [(a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n) for i in range(n)]
    pts.append(tuple(run[-1]))
    out = []
    for q in pts:
        lift = sum(HOP * max(0.0, 1.0 - (math.dist(q, h_) / HOP_R) ** 2) for h_ in hops)
        out.append((q[0], q[1], Z_RUN - lift))
    return out


def build(b, d, coll, stubs=True):
    """the board in the display frame: x = u, y = v, the face at z = 0 facing +z (the parts up), its back at -PLATE_T"""
    w, h = d['w'], d['h']
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, 'print', 'XB_Board%s.stl' % b))
    board = (set(bpy.data.objects) - before).pop()
    # print frame (x = w - u, y = v, z = depth from the face) -> display frame: x = w - x_p, y = y_p, z = -z_p (det +1)
    board.data.transform(Matrix(((-1, 0, 0, w), (0, 1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1))))
    for c in board.users_collection:
        c.objects.unlink(board)
    coll.objects.link(board)
    board.data.materials.clear()
    board.data.materials.append(mat('petg', '#d9d6cf', 0.0, 0.45))
    copper, iron = mat('copper', (0.86, 0.42, 0.20, 1), 1.0, 0.45), mat('iron', (0.30, 0.31, 0.33, 1), 0.8, 0.45)
    bobbin, tin = mat('bobbin', '#1c1c1c', 0.0, 0.5), mat('tin', (0.80, 0.80, 0.82, 1), 1.0, 0.22)
    ecap, film = mat('ecap', '#26344a', 0.0, 0.35), mat('film', '#d9b54a', 0.0, 0.4)
    ceramic, steel = mat('ceramic', '#efede6', 0.0, 0.85), mat('steel', (0.62, 0.63, 0.65, 1), 1.0, 0.3)
    rubber, ink_d, ink_l = mat('rubber', '#111111', 0.0, 0.7), mat('ink_d', '#202020', 0.0, 0.6), mat('ink_l', '#f2f2f2', 0.0, 0.6)
    for p in d['parts']:
        fam = BOM[p['part']]['family']
        s = BOM[p['part']]['items'][0]['size']
        cu_, cv_ = p['centre']
        holes = [tuple(q) for q in p['leads']]
        axis = p['axis']
        rot = {'n': Matrix.Identity(4), 'u': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'v': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
        if fam.endswith('coil'):
            r, L = s['d'] / 2, s['h']
            zc = L / 2 if axis == 'n' else r
            mtx = Matrix.Translation((cu_, cv_, zc)) @ rot
            cylinder(p['id'], r * 0.97, L * (0.86 if fam == 'iron_coil' else 0.9), mtx, copper, coll)
            ends = (iron, r, 3.0) if fam == 'iron_coil' else (bobbin, r * 1.02, 1.6)
            for sgn in (-1, 1):
                cylinder(p['id'] + '_end', ends[1], ends[2], mtx @ Matrix.Translation((0, 0, sgn * (L / 2 - ends[2] / 2))), ends[0],
                         coll)
            cylinder(p['id'] + '_bore', r * (0.14 if fam == 'iron_coil' else 0.36), L + 0.2, mtx, bobbin, coll, 24)
            top = L if axis == 'n' else 2 * r
            starts = []
            clamp = lambda x, c, half: max(min(x, c + half), c - half)
            for q in holes:                       # the winding's tails leave its bottom edge nearest each hole
                if axis == 'n':
                    a = math.atan2(q[1] - cv_, q[0] - cu_)
                    starts.append((cu_ + r * 0.9 * math.cos(a), cv_ + r * 0.9 * math.sin(a), 2.0))
                elif axis == 'u':                 # lying along u: its length along u, its round side along v
                    starts.append((clamp(q[0], cu_, L / 2 - ends[2] - 1.0), clamp(q[1], cv_, r * 0.45), 2.0))
                else:
                    starts.append((clamp(q[0], cu_, r * 0.45), clamp(q[1], cv_, L / 2 - ends[2] - 1.0), 2.0))
            for k, (a, q) in enumerate(zip(starts, holes)):
                wire('%s_lead%d' % (p['id'], k), [a, (q[0], q[1], 1.2), (q[0], q[1], -PLATE_T - 2.0)], 0.7, copper, coll)
            tcol = ink_d if fam == 'iron_coil' or axis != 'n' else ink_l   # light text on an air coil's black bobbin
            lab_at = (cu_, cv_ - r * 0.62) if axis == 'n' else (cu_, cv_)    # a standing coil's text clear of its bore
        elif fam in ('bipolar', 'film'):
            r, L = s['d'] / 2, s['h']
            mtx = Matrix.Translation((cu_, cv_, r)) @ rot
            cylinder(p['id'], r, L - 1.0, mtx, ecap if fam == 'bipolar' else film, coll)
            for sgn in (-1, 1):
                cylinder(p['id'] + '_end', r * 0.9, 1.0, mtx @ Matrix.Translation((0, 0, sgn * (L / 2 - 0.5))), tin, coll, 32)
            ends = [((cu_ - L / 2, cv_, r), (cu_ + L / 2, cv_, r))] if axis == 'u' else [((cu_, cv_ - L / 2, r), (cu_, cv_ + L / 2, r))]
            top, tcol, lab_at = 2 * r, (ink_l if fam == 'bipolar' else ink_d), (cu_, cv_)
            for k, a in enumerate(ends[0]):
                q = min(holes, key=lambda h_: math.dist(h_, a[:2]))
                wire('%s_lead%d' % (p['id'], k), [a, (q[0], q[1], r), (q[0], q[1], -PLATE_T - 2.0)], 0.4, tin, coll)
        else:                                     # a 20 W ceramic resistor, raised on its leads
            L, W, H = s['l'], s['w'], s['h']
            size = (L, W, H) if axis == 'u' else (W, L, H)
            cuboid(p['id'], size, (cu_, cv_, RAISE + H / 2), ceramic, coll)
            zl = RAISE + H / 2
            ends = [(cu_ - L / 2, cv_, zl), (cu_ + L / 2, cv_, zl)] if axis == 'u' else [(cu_, cv_ - L / 2, zl), (cu_, cv_ + L / 2, zl)]
            top, tcol, lab_at = RAISE + H, ink_d, (cu_, cv_)
            for k, a in enumerate(ends):
                q = min(holes, key=lambda h_: math.dist(h_, a[:2]))
                wire('%s_lead%d' % (p['id'], k), [a, (q[0], q[1], zl), (q[0], q[1], -PLATE_T - 2.0)], 0.4, tin, coll)
        val = BOM[p['part']]['items'][0]['value']
        unit = {'mH': 'mH', 'uF': '\u00b5F', 'ohm': '\u03a9'}[BOM[p['part']]['unit']]
        label('%s  %g %s' % (p['id'], val, unit), (lab_at[0], lab_at[1], top + 0.15), 3.6, tcol, coll)
    # the feet: the grommet in each foot's tab, its washer and pan-head screw down the foot's tube on the grommet's top
    for f, on in zip(d['feet'], d['feet_on']):
        tube = B.board_foot_tube(on)
        z_tab = -PLATE_T - tube - LAY['grommet']['groove']
        z_top = -PLATE_T - tube + LAY['grommet']['top']                            # the grommet's upper flange, in the tube
        cylinder('washer', 3.5, 0.5, Matrix.Translation((f[0], f[1], z_top + 0.25)), steel, coll, 32)
        cylinder('screw', 2.8, 2.0, Matrix.Translation((f[0], f[1], z_top + 1.5)), steel, coll, 32)
        cylinder('grommet', LAY['grommet']['od'] / 2, LAY['grommet']['lower'],
                 Matrix.Translation((f[0], f[1], z_tab - LAY['grommet']['lower'] / 2)), rubber, coll, 32)
        cylinder('screw_tip', 1.5, 3.0, Matrix.Translation((f[0], f[1], z_tab - LAY['grommet']['lower'] - 1.5)), steel, coll, 16)
    # the runs under the board, sleeved in their joint's colour; a solder dome at every hole
    cols = joint_colours(d)
    for j in d['joints']:
        sleeve = mat('sleeve_' + cols[j['name']], cols[j['name']], 0.0, 0.45)
        hops = [(x['u'], x['v']) for x in d['crossings'] if x['b'] == j['name']]
        for k, run in enumerate(j['runs']):
            wire('%s_run%d' % (j['name'], k), hopped(run, hops), 0.9, sleeve, coll)
        for pt in j['points']:
            sphere('solder', 1.9 if pt['what'].endswith('hole') else 1.6, (pt['u'], pt['v'], Z_RUN), tin, coll)
        for t in j['taps']:
            sphere('tap', 1.7, (t[0], t[1], Z_RUN - 0.3), tin, coll)
    # the names, read from below: each joint's on a white tag where the sheets put it, each wire hole's beside it
    tag, ink = mat('tag', '#ffffff', 0.0, 0.6), mat('ink_under', '#111111', 0.0, 0.5)
    under = Z_RUN - 2.2
    under_only = []                               # shown in the solder side's pictures only
    for j in d['joints']:
        (u, v), anchor = j['label_at'], j['label_lead']
        under_only.append(cuboid('tag_' + j['name'], (len(j['name']) * 2.7 + 3.0, 6.0, 0.4), (u, v, under + 0.25), tag, coll))
        under_only.append(label(j['name'], (u, v, under), 4.0, ink, coll, flip=True))
        if anchor:                                # a leader from the tag to the joint it names
            under_only.append(wire('leader_' + j['name'], [(u, v, under + 0.6), (anchor[0], anchor[1], Z_RUN - 0.4)], 0.25, ink,
                                   coll))
    for wv in d['wires']:                         # on its wire, just past the edge it leaves over
        v_tag = out_v(wv, h, 13.0)
        under_only.append(cuboid('tag_' + wv['label'], (len(wv['label']) * 2.5 + 2.6, 5.5, 0.4), (wv['u'], v_tag, under + 0.25),
                                 tag, coll))
        under_only.append(label(wv['label'], (wv['u'], v_tag, under), 3.6, ink, coll, flip=True))
    for o in under_only:
        o['solder_side_only'] = True
    # the wires through their holes: soldered under the board, out on the face side and away over the nearer edge (the back
    # edge towards the posts and the back wall; Rw's pair over the front edge towards its plate)
    for wv in d['wires'] if stubs else ():        # (not in the whole speaker, which draws each wire's whole run)
        ins = mat('ins_' + WIRE_COL[wv['label']], WIRE_COL[wv['label']], 0.0, 0.4)
        u, v = wv['u'], wv['v']
        s_ = 1.0 if wv['v'] > h / 2 else -1.0
        wire('wire_' + wv['label'], [(u, v, Z_RUN), (u, v, 2.0), (u, v + s_ * 3.0, 6.0), (u, out_v(wv, h, 10.0), 9.0),
                                     (u, out_v(wv, h, 28.0), 9.0)], 1.35, ins, coll)
    return board


def out_v(wv, h, past):
    """v `past` mm beyond the edge a wire leaves over: the back edge for a hole in the back half, else the front edge"""
    return h + past if wv['v'] > h / 2 else -past


def scene_setup():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    for _p in sc.render.bl_rna.properties:       # no metadata in the PNGs (as the other renders)
        if _p.identifier.startswith('use_stamp'):
            setattr(sc.render, _p.identifier, False)
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in
                                                        sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    world = bpy.data.worlds.new('w')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.82, 0.83, 0.85, 1.0)
    bg.inputs['Strength'].default_value = 0.7
    cam_d = bpy.data.cameras.new('cam')
    cam_d.lens = 60.0
    cam_d.clip_start, cam_d.clip_end = 5.0, 20000.0
    cam = bpy.data.objects.new('cam', cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun_d = bpy.data.lights.new('sun', 'SUN')
    sun_d.energy = 3.2
    sun_d.angle = math.radians(8.0)
    sun = bpy.data.objects.new('sun', sun_d)
    sc.collection.objects.link(sun)
    return sc, cam, sun


TILT = math.radians(12.0)
FRAME_U, FRAME_V = 24.0, 64.0        # mm round the board in the pictures: the feet's edges, the wires and their tags past both edges


def shoot(sc, cam, sun, d, side, path):
    """the parts side from above as on the wiring sheets (u to the right); the solder side from below, turned over left to
    right like the sheets' right-hand view (u to the left); both with the board's front edge at the bottom of the picture,
    the camera a little behind the board's middle (TILT), so that the tall coils lean towards the front in the picture and
    leave the back strip's holes and names in sight"""
    w, h = d['w'], d['h']
    target = Vector((w / 2, h / 2, 0.0))
    nz = 1.0 if side == 'parts' else -1.0
    z = Vector((0.0, math.sin(TILT), nz * math.cos(TILT)))       # from the target to the camera
    y = Vector((0.0, 1.0, 0.0))
    y = (y - y.dot(z) * z).normalized()
    x = y.cross(z)
    fw, fh = w + FRAME_U, h + FRAME_V                            # the frame, portrait: the longer side takes the lens' angle
    half_fov = math.atan(cam.data.sensor_width / 2 / cam.data.lens)
    dist = (max(fw, fh) / 2) / math.tan(half_fov) * 1.05
    cam.matrix_world = Matrix.Translation(target + z * dist) @ Matrix((x, y, z)).transposed().to_4x4()
    sun.rotation_euler = (Vector((-0.45, -0.35, nz)).normalized() * -1).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_y = 1600
    sc.render.resolution_x = int(round(1600 * fw / fh))
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc, cam, sun = scene_setup()
    out = os.path.join(HERE, 'renders')
    os.makedirs(out, exist_ok=True)
    for b, d in LAY['boards'].items():
        coll = bpy.data.collections.new('board_' + b)
        sc.collection.children.link(coll)
        build(b, d, coll)
    for b, d in LAY['boards'].items():
        for c in sc.collection.children:
            c.hide_render = c.name != 'board_' + b
        for side in ('parts', 'solder'):
            for o in bpy.data.objects:
                if o.get('solder_side_only'):
                    o.hide_render = side != 'solder'
            shoot(sc, cam, sun, d, side, os.path.join(out, 'board_%s_%s.png' % (b, side)))
    for b in LAY['boards']:
        export_board(bpy.data.collections['board_' + b], os.path.join(HERE, 'board_%s.glb' % b))
    print('RENDERED', sorted(f for f in os.listdir(out) if f.endswith(('_parts.png', '_solder.png'))))


def finished(coll):
    """what a 3D file or the whole speaker takes from build()'s collection: the wires and names as plain meshes, without the solder
    side's tags; returns the mesh objects"""
    out = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in list(coll.objects):
        if o.get('solder_side_only'):
            bpy.data.objects.remove(o)
            continue
        if o.type != 'MESH':
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            m = bpy.data.objects.new(o.name, me)
            m.matrix_world = o.matrix_world.copy()
            coll.objects.link(m)
            bpy.data.objects.remove(o)
            o = m
        out.append(o)
    return out


def export_board(coll, path):
    """the board with its parts, joints and names as one GLB in metres, to turn on the screen beside sheet B10"""
    objs = finished(coll)
    for o in bpy.data.objects:
        o.select_set(o in objs)
    for o in objs:
        o.matrix_world = Matrix.Scale(0.001, 4) @ o.matrix_world
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_texcoords=False,
                              export_materials='EXPORT', export_cameras=False, export_lights=False, export_extras=False, export_yup=True)


if __name__ == '__main__':
    main()
