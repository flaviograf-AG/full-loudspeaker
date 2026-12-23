# Forked from printed-transmission-line-speaker/analysis/export_seat_test.py @ 7afe734 (MIT); the slice follows the seat (Task 10).
"""export_seat_test.py - the driver seat cut out of the head as a small ring, to try the inserts and the real driver
before the head is printed.

Run headless, from the project folder (reads the .blend, writes print/CH_SeatTest.stl, changes nothing else):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b closed_head.blend --python analysis/export_seat_test.py

The piece is the head's own geometry between the waveguide's first millimetres and 4 mm below the insert holes, out to
a radius of 100 mm: the seat, the ledge, the seam wall and the three keys for the ring. It prints the way the head does:
waveguide side up, no supports. The ring that goes on it is print/CH_Ring.stl, written by export_stl.py.

Prior art checked: Blender's own boolean (EXACT) and STL exporter.
"""
import bpy, bmesh, os, json
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys                                                       # noqa: E402
sys.path.insert(0, HERE)
from shells import orient_shells                                  # noqa: E402  (normals that keep hollows hollow)
REP = json.load(open(os.path.join(HERE, 'closed_head_report.json')))
Z4 = REP['params']['Z4']
# out to r 100, from in front of the ring to 4 mm behind the insert holes' ends (the SICA 5.5 sits 8 mm deeper than the
# 6.5 that TL v2's -98 was set for: its holes end at Y_SEAT + 14 = -94.5)
R, Y0 = 100.0, -135.0
Y1 = REP['params']['Y_SEAT'] + REP['head_info']['seat']['hole_depth'] + 4.0
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=180, radius1=R, radius2=R, depth=Y1 - Y0,
                      matrix=Matrix.Translation((0, (Y0 + Y1) / 2, Z4)) @ Matrix.Rotation(1.5707963267948966, 4, 'X'))
me = bpy.data.meshes.new('cutter'); bm.to_mesh(me); bm.free()
cut = bpy.data.objects.new('cutter', me); bpy.context.scene.collection.objects.link(cut)
ob = bpy.data.objects['CH_Head'].copy(); ob.data = ob.data.copy(); ob.name = 'CH_SeatTest'; bpy.context.scene.collection.objects.link(ob)
m = ob.modifiers.new('b', 'BOOLEAN'); m.operation = 'INTERSECT'; m.object = cut; m.solver = 'EXACT'
for o in bpy.context.scene.objects:
    o.select_set(False)
ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='b')
bm = bmesh.new(); bm.from_mesh(ob.data)
for v in bm.verts:
    v.co = Vector((v.co.x, v.co.z - Z4, Y1 - v.co.y))
orient_shells(bm)
bad = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume() / 1000.0
h = max(v.co.z for v in bm.verts); lo = min(v.co.z for v in bm.verts)
seen, shells = set(), 0
for v in bm.verts:
    if v.index not in seen:
        shells += 1; stack = [v]
        while stack:
            w = stack.pop()
            if w.index in seen:
                continue
            seen.add(w.index); stack += [e.other_vert(w) for e in w.link_edges]
bm.to_mesh(ob.data); bm.free()
path = os.path.join(HERE, 'print', 'CH_SeatTest.stl')
bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0, ascii_format=False, forward_axis='Y',
                      up_axis='Z', use_scene_unit=False, apply_modifiers=False)
print('SEAT %s  dia %.0f x %.1f mm (from z %.2f)  %.0f cm3  open edges %d  shells %d  %.2f MB' % (os.path.basename(path), 2 * R, h, lo, vol, bad, shells, os.path.getsize(path) / 1e6))
if bad or shells != 1:
    raise RuntimeError('seat test piece is not one closed shell')
# picture
from mathutils import Euler
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.show_cavity = True
for _p in sc.render.bl_rna.properties:                 # no per-run metadata in the PNGs (ruling T7-q4): the date, times and the
    if _p.identifier.startswith('use_stamp'):          # .blend's path changed from run to run and clone to clone; a re-render of
        setattr(sc.render, _p.identifier, False)       # the same model is the same file
sc.world = bpy.data.worlds.new('w'); sc.world.color = (1, 1, 1); sc.display.shading.background_type = 'WORLD'; sc.view_settings.view_transform = 'Standard'
for o in sc.objects:
    o.hide_render = o is not ob
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = 'ORTHO'; cd.ortho_scale = 260; cd.clip_end = 5000
d = Vector((0.3, 1, -0.9)).normalized(); cam.location = Vector((0, 0, 15)) - d * 1000; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y = 1000, 700; sc.render.filepath = os.path.join(HERE, 'docs', 'images', 'seat_test.png'); bpy.ops.render.render(write_still=True)
