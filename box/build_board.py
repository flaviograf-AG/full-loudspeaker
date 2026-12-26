"""The printed crossover board (one since 2026-12-26, spec 5.2) and the grommet test tab, from box/board_layout.json
(board_layout.py).

Run headless from box/:  blender -b --python build_board.py
Writes print/XB_BoardX.stl, print/XB_GrommetTest.stl, board_report.json and renders/board_X_face.png, board_X_back.png;
raises on a failed check (a mesh not closed, a mark not cut to its depth, bounds other than the board's and its tallest foot).

The board prints face down: its face (the side with the markings and the parts, up once it lies on the floor of the bottom
compartment) on the bed at z = 0, the plate up to PLATE_T, the rim and the feet rising from its back. Seen from above the bed
the board is mirrored (x = w - u), so that its face reads right once fitted. Marks are cut MARK_DEPTH into the face: on the
bed they are gaps in the first layers, bridged above (strokes 0.7-1.05 mm wide), crisp and without supports.
Foot (owner's M3 x 6.6 grommets: OD 6, top flange 2, groove 1.6 at Ø3.8, lower flange 3): a tube OD 12 / ID 8 standing off
the board's back, closed by a 1.6 mm tab with a Ø3.8 hole that the grommet's groove snaps into. The tube is
box_layout.board_foot_tube() long: 12 on the four feet over the corner blocks, 50 on the two at mid-length that stand on the
floor (board_layout.json's feet_on). The screw (an M3 x 14 pan head + M3 washer since the owner's inserts of 2026-12-26:
box_layout.BOARD_SCREW) goes in from the face, through the board's Ø8 hole and the tube, through the grommet into an M3 insert
in the block or the floor; only rubber touches the board's tab. The tab is printed as
a bridge over the tube's bore.
Prior art checked: the head's and the guards' Blender helpers (head/build_closed_head.py: booleans with the MANIFOLD
solver and a fall-back, closed-mesh checks); mathutils.geometry.tessellate_polygon for outlines with holes.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'head'))
import build_closed_head as bh                                        # noqa: E402
sys.path.insert(0, HERE)
import box_layout as B                                                # noqa: E402

LAY = json.load(open(os.path.join(HERE, 'board_layout.json'), encoding='utf-8'))
PLATE_T, MARK = LAY['plate_t'], LAY['mark_depth']
RIM_W, RIM_H = LAY['rim']['w'], LAY['rim']['h']
FOOT, GROM = LAY['foot'], LAY['grommet']
TAB_T = GROM['groove']                     # the tab sits in the grommet's groove
TAB_HOLE = GROM['groove_d']
ACCESS_D = FOOT['tube_id']                 # the hole through the board above each foot
EPS = 0.1                                  # overlap of solids that are joined, so that no faces lie on each other
REPORT = {}


def prism(name, polys, z0, z1, mirror_w=None):
    """closed solid: each [outer, hole, ...] outline (board u, v) extruded from z0 to z1; mirror_w: x = w - u"""
    bm = bmesh.new()
    for rings in polys:
        rings = [[(mirror_w - u if mirror_w is not None else u, v) for u, v in r] for r in rings]
        flat = [Vector((u, v, 0.0)) for r in rings for (u, v) in r]
        tris = tessellate_polygon([[Vector((u, v, 0.0)) for (u, v) in r] for r in rings])
        lo = [bm.verts.new((p.x, p.y, z0)) for p in flat]
        hi = [bm.verts.new((p.x, p.y, z1)) for p in flat]
        for a, b, c in tris:
            for f in ((lo[a], lo[c], lo[b]), (hi[a], hi[b], hi[c])):
                try:
                    bm.faces.new(f)
                except ValueError:
                    pass
        k = 0
        for r in rings:
            n = len(r)
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((lo[k + i], lo[k + j], hi[k + j], hi[k + i]))
            k += n
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bh.new_object(name, bm)


def circle(c, r, n=48):
    return [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def rect(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def join(objs, name):
    """one object holding several closed shells (a boolean's tool may have many)"""
    bm = bmesh.new()
    for o in objs:
        bm.from_mesh(o.data)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    return bh.new_object(name, bm)


def build_board(key, d):
    w, h = d['w'], d['h']
    plate = prism('XB_Board' + key, [[rect(0, 0, w, h)]], 0.0, PLATE_T, w)
    rim = prism('rim', [[rect(0, 0, w, h), list(reversed(rect(RIM_W, RIM_W, w - RIM_W, h - RIM_W)))]],
                PLATE_T - EPS, PLATE_T + RIM_H, w)
    bh.boolean(plate, rim, 'UNION')
    tubes = [B.board_foot_tube(on) for on in d['feet_on']]      # between the board's back and the tab, each foot
    for i, (f, tube_h) in enumerate(zip(d['feet'], tubes)):
        tube = prism('tube%d' % i, [[circle(f, FOOT['tube_od'] / 2), list(reversed(circle(f, FOOT['tube_id'] / 2)))]],
                     PLATE_T - EPS, PLATE_T + tube_h + EPS, w)
        bh.boolean(plate, tube, 'UNION')
        tab = prism('tab%d' % i, [[circle(f, FOOT['tube_od'] / 2), list(reversed(circle(f, TAB_HOLE / 2, 32)))]],
                    PLATE_T + tube_h, PLATE_T + tube_h + TAB_T, w)
        bh.boolean(plate, tab, 'UNION')
    # through the plate: the feet's access holes, the lead and wire holes, the cable-tie slots
    holes = [prism('acc%d' % i, [[circle(f, ACCESS_D / 2)]], -1.0, PLATE_T + EPS, w) for i, f in enumerate(d['feet'])]
    n_lead = n_slot = 0
    for p in d['parts']:
        for q in p['leads']:
            holes.append(prism('lead', [[circle(q, LAY['lead_d'] / 2, 16)]], -1.0, PLATE_T + 1.0, w)); n_lead += 1
        for s in p['slots']:
            holes.append(prism('slot', s, -1.0, PLATE_T + 1.0, w)); n_slot += 1
    for wv in d['wires']:
        holes.append(prism('wire', [[circle((wv['u'], wv['v']), LAY['wire_d'] / 2, 24)]], -1.0, PLATE_T + 1.0, w))
    cut = join(holes, 'through')
    bh.boolean(plate, cut, 'DIFFERENCE')
    # the marks, cut into the face: outlines, values, wire labels, title and notes
    marks = []
    for p in d['parts']:
        marks.append(prism('groove', p['groove'], -1.0, MARK, w))
        marks.append(prism('text', p['text_poly'], -1.0, MARK, w))
    for wv in d['wires']:
        marks.append(prism('wtext', wv['text_poly'], -1.0, MARK, w))
    for m in d['marks']:
        marks.append(prism('mark', m['poly'], -1.0, MARK, w))
    area = 0.0
    for p in d['parts']:
        area += poly_area(p['groove']) + poly_area(p['text_poly'])
    for wv in d['wires']:
        area += poly_area(wv['text_poly'])
    for m in d['marks']:
        area += poly_area(m['poly'])
    cutter = join(marks, 'marks')
    before = bh.volume(plate)
    bh.boolean(plate, cutter, 'DIFFERENCE')
    removed = before - bh.volume(plate)
    nm = bh.nonmanifold(plate)
    bb = bh.bbox(plate)
    vol = bh.volume(plate)
    REPORT[key] = dict(size_mm=[round(bb[1] - bb[0], 2), round(bb[3] - bb[2], 2), round(bb[5] - bb[4], 2)],
                       volume_cm3=round(vol / 1000, 1), mass_g_petg=round(vol * bh.PETG * 1000, 0), nonmanifold=nm,
                       marks_area_mm2=round(area, 1), marks_removed_cm3=round(removed / 1000, 3),
                       marks_share=round(removed / (area * MARK), 3), lead_holes=n_lead, tie_slots=n_slot,
                       wire_holes=len(d['wires']), feet=len(d['feet']), foot_tubes_mm=tubes,
                       parts=[p['id'] for p in d['parts']])
    if nm != 0:
        raise RuntimeError('board %s: %d edges not closed' % (key, nm))
    if not 0.97 < removed / (area * MARK) < 1.03:
        raise RuntimeError('board %s: the marks took %.3f of their volume' % (key, removed / (area * MARK)))
    if abs(bb[4]) > 1e-6 or abs(bb[5] - (PLATE_T + max(tubes) + TAB_T)) > 1e-3 or abs(bb[1] - bb[0] - w) > 1e-3 or \
            abs(bb[3] - bb[2] - h) > 1e-3:
        raise RuntimeError('board %s: bounds %s' % (key, bb))
    return plate


def poly_area(polys):
    """area of [[outer, hole...], ...] (shoelace; holes subtracted)"""
    def a(r):
        return abs(sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r)))) / 2
    return sum(a(rs[0]) - sum(a(x) for x in rs[1:]) for rs in polys)


def build_test_tab():
    """a strip with three tabs 1.6 thick and holes Ø3.6 / 3.8 / 4.0 on tubes like the feet's: snap a grommet into each,
    use the board's 3.8 if it holds without tearing, else set GROMMET groove_d to the one that does"""
    parts = []
    base = prism('XB_GrommetTest', [[rect(0, 0, 48, 16)]], 0.0, 2.0)
    for i, dh in enumerate((3.6, 3.8, 4.0)):
        c = (8 + 16 * i, 8)
        tube = prism('tt%d' % i, [[circle(c, FOOT['tube_od'] / 2), list(reversed(circle(c, FOOT['tube_id'] / 2)))]], 2.0 - EPS, 8.0 + EPS)
        bh.boolean(base, tube, 'UNION')
        tab = prism('tb%d' % i, [[circle(c, FOOT['tube_od'] / 2), list(reversed(circle(c, dh / 2, 32)))]], 8.0, 8.0 + TAB_T)
        bh.boolean(base, tab, 'UNION')
        parts.append(prism('ta%d' % i, [[circle(c, ACCESS_D / 2)]], -1.0, 2.0 + EPS))
    bh.boolean(base, join(parts, 'tt_access'), 'DIFFERENCE')
    nm = bh.nonmanifold(base)
    REPORT['test_tab'] = dict(holes_mm=[3.6, 3.8, 4.0], tab_t=TAB_T, nonmanifold=nm, volume_cm3=round(bh.volume(base) / 1000, 2))
    if nm:
        raise RuntimeError('test tab not closed')
    return base


def export(ob, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0, ascii_format=False,
                          forward_axis='Y', up_axis='Z', use_scene_unit=False, apply_modifiers=False)


def render(boards):
    out = os.path.join(HERE, 'renders')
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    for _p in sc.render.bl_rna.properties:             # no metadata in the PNGs (as the head's renders)
        if _p.identifier.startswith('use_stamp'):
            setattr(sc.render, _p.identifier, False)
    sh = sc.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'OBJECT'
    sh.show_cavity = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False                 # a dark grey ground, whatever the .blend it runs in says
    if sc.world is None:
        sc.world = bpy.data.worlds.new('b_world')
    sc.world.color = (0.043, 0.043, 0.043)
    cam_d = bpy.data.cameras.new('b_cam')
    cam = bpy.data.objects.new('b_cam', cam_d)
    sc.collection.objects.link(cam)
    cam_d.type = 'ORTHO'
    cam_d.clip_start, cam_d.clip_end = 1.0, 5000.0
    sc.camera = cam
    for key, ob in boards.items():
        for o in sc.objects:
            o.hide_render = o is not ob
        ob.color = (0.86, 0.86, 0.82, 1)
        verts = [ob.matrix_world @ v.co for v in ob.data.vertices]
        # the face from straight below the bed; the back from above, tilted 30 degrees towards the front so that the feet show
        # and the front rim (8 high) hides nothing past 7.6 mm in (Rz's pair's holes are 8 in).
        # Both with the image's up along +y (the board's front edge, v = 0, at the bottom): from below, the image's right is
        # -x = +u and the marks read right; from above it is +x = -u, the board turned over left to right as on the sheets
        for name, tilt in (('face', 180.0), ('back', 30.0)):
            t = math.radians(tilt)
            zc = Vector((0.0, -math.sin(t), math.cos(t)))              # from the board to the camera
            yc = Vector((0.0, 1.0, 0.0))
            yc = (yc - yc.dot(zc) * zc).normalized()
            xc = yc.cross(zc)
            xs, ys = [c.dot(xc) for c in verts], [c.dot(yc) for c in verts]
            ext_x, ext_y = max(xs) - min(xs), max(ys) - min(ys)
            tgt = xc * (max(xs) + min(xs)) / 2 + yc * (max(ys) + min(ys)) / 2
            cam.matrix_world = Matrix.Translation(tgt + zc * 1000.0) @ Matrix((xc, yc, zc)).transposed().to_4x4()
            cam_d.ortho_scale = max(ext_x, ext_y) * 1.08
            sc.render.resolution_x, sc.render.resolution_y = 1400, int(round(1400 * ext_y / ext_x))
            sc.render.filepath = os.path.join(out, 'board_%s_%s.png' % (key, name))
            bpy.ops.render.render(write_still=True)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    os.makedirs(os.path.join(HERE, 'print'), exist_ok=True)
    boards = {}
    for key, d in LAY['boards'].items():
        ob = build_board(key, d)
        boards[key] = ob
        export(ob, os.path.join(HERE, 'print', 'XB_Board%s.stl' % key))
    tt = build_test_tab()
    export(tt, os.path.join(HERE, 'print', 'XB_GrommetTest.stl'))
    render(boards)
    REPORT['note'] = ('The printed crossover board (build_board.py from board_layout.json). Face down on the bed; sizes are the '
                      'print\'s bounds (x, y, z), z up to the tab of the tallest foot. foot_tubes_mm: each foot\'s tube, in '
                      'board_layout.json\'s order. PETG mass from the volume.')
    REPORT['bool_log'] = [list(r) for r in bh.BOOL_LOG if r[-1] != 'ok']
    with open(os.path.join(HERE, 'board_report.json'), 'w', encoding='utf-8') as fh:
        json.dump(REPORT, fh, indent=1)
    print('BOARD REPORT', json.dumps({k: v for k, v in REPORT.items() if k in ('X', 'test_tab')}))


main()
