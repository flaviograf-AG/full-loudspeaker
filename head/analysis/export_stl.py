# Forked from printed-transmission-line-speaker/analysis/export_stl.py @ 7afe734 (MIT); the closed head's parts (plan Task 10).
"""export_stl.py - write the parts of closed_head.blend as STL files, already turned the way they print.

Run headless, from the project folder (reads the .blend and closed_head_report.json, writes print/*.stl, changes nothing else):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b closed_head.blend --python analysis/export_stl.py

In each file Z is up as printed, the part stands on Z = 0 and is centred on X = Y = 0, units are millimetres:
  CH_Head.stl          on its seam face (Y 110), waveguide up (nose up); supports under the front contact face only. It holds
                       the ribs' snap-off support inside (CH_HeadPrint: the head joined to CH_HeadSupport, 2026-12-23): after
                       printing, snip its 30 tabs and lift it out through the joint opening
  CH_Tail.stl          the tail, tip up, standing on its spigot's front end: model Y = spigot y0 + z' (82 since ruling T3-c9),
                       taken from the report's tail block; supports under its seam face only, outside the part
  CH_Ring.stl          the ring round the driver, on its back (pockets and key slots down, ES curve up)
  CH_Guard.stl         the driver protector, on its front face (feet and their pockets up)
  CH_GuardPlugs.stl    four plugs that close the protector's feet behind their magnets, on their flat end
  CH_MagnetTest.stl    a piece of the head round one printed-in magnet pocket (nose up, as the head prints), one of the
                       protector's feet and one plug, on one bed: to try the print pause and the magnets before the head
  CH_DrillGuide.stl    the drilling guide, upside down (the frame's top on the bed)
  CH_CableGuide.stl    the cable guide, on its lip as it lies on the box top: print two (one goes inside, turned over)
  CH_FootTest.stl      a piece of the head round a front foot: its hole, its pad's land under the plate and the scoop
  CH_PadTest.stl       the head's floor round the bean's pocket and round a corner oval's, side by side (nose up, as the head
                       prints): to try the real gel pads in their pockets before the head
  CH_SeamTest.stl      the seam's two rings side by side, the head's ring on its seam face (socket, lead-in, countersinks), the
                       tail's on its spigot's end (spigot, O-ring groove, insert bosses), to try the O-ring, the screws and the
                       inserts first
CH_SeatTest.stl is written by export_seat_test.py. The parts are the ones the report names (its parts and test pieces, and the
guard's plugs and magnet test piece); one without a print direction here stops the export, as in print_check.py.

Prior art checked: Blender's own STL exporter (bpy.ops.wm.stl_export) does the writing; only the turning is here.
"""
import bpy, bmesh, os, json
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys                                                       # noqa: E402
sys.path.insert(0, HERE)
from shells import orient_shells                                  # noqa: E402  (normals that keep hollows hollow)
REP = json.load(open(os.path.join(HERE, 'closed_head_report.json')))
OUT = os.path.join(HERE, 'print')
os.makedirs(OUT, exist_ok=True)
# model (x, y, z) -> print (x', y', z'): the model's Y axis is the print direction
UP_MINUS_Y = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))     # head: z' = -y
UP_PLUS_Y = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))      # tail, guard: z' = +y
UP_MINUS_Z = Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))    # drilling guide: z' = -z (turned over about X)
AS_IS = Matrix.Identity(3)                                  # cable guide: as it lies on the box top
TURN = {'CH_Head': UP_MINUS_Y, 'CH_Tail': UP_PLUS_Y, 'CH_Ring': UP_MINUS_Y, 'CH_Guard': UP_PLUS_Y, 'CH_GuardPlugs': UP_PLUS_Y,
        'CH_MagnetTest': UP_MINUS_Y, 'CH_DrillGuide': UP_MINUS_Z, 'CH_CableGuide': AS_IS, 'CH_FootTest': UP_MINUS_Y,
        'CH_PadTest': UP_MINUS_Y, 'CH_SeamTest': UP_MINUS_Y}
# where each part meets the bed, in its print z' before the shift; the lowest point of the part unless the report fixes it
BED_Z = {'CH_Tail': REP['tail']['spigot']['y0']}            # z' = +y: the spigot's front end
NAMES = list(REP['parts']) + ['CH_GuardPlugs', 'CH_MagnetTest'] + list(REP['test_pieces'])
SOURCE = {'CH_Head': REP['rib_support']['print_object']['name']}   # what prints: the head with the ribs' snap-off support
if [n for n in NAMES if n not in TURN]:
    raise RuntimeError('export_stl: no print direction for %s' % [n for n in NAMES if n not in TURN])

for name in NAMES:
    R = TURN[name]
    bm = bmesh.new()
    bm.from_mesh(bpy.data.objects[SOURCE.get(name, name)].data)
    # triangles first, as the STL holds them: recalc_face_normals (in orient_shells) takes its lead from n-gons' normals, and on
    # CH_FootTest's non-planar n-gons (the scoop's cut, 220 of them) it turned the whole piece inside out (Task 7, -77.16 cm3)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts:
        v.co = R @ v.co
    lo = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), min(v.co.z for v in bm.verts)))
    hi = Vector((max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts), max(v.co.z for v in bm.verts)))
    bed = BED_Z.get(name, lo.z)
    if abs(lo.z - bed) > 1e-3:                                    # the part's lowest point is not on its bed: below it, or off it
        raise RuntimeError('export_stl: %s is not on its bed (lo.z\' %.3f vs bed %.3f)' % (name, lo.z, bed))
    shift = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, bed))
    for v in bm.verts:
        v.co -= shift
    orient_shells(bm)
    me = bpy.data.meshes.new('export_' + name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('export_' + name, me); bpy.context.scene.collection.objects.link(ob)
    for o in bpy.context.scene.objects:
        o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    path = os.path.join(OUT, name + '.stl')
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0, ascii_format=False,
                          forward_axis='Y', up_axis='Z', use_scene_unit=False, apply_modifiers=False)
    size = hi - lo
    print('STL %s  %.1f x %.1f x %.1f mm (X x Y x height)  %.1f MB' % (path, size.x, size.y, size.z, os.path.getsize(path) / 1e6))
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
