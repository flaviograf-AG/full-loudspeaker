"""export_model.py - the head alone as one 3D file to look at: the head, the tail, the ring and the protector as assembled, and the
top cable guide where it lies on the box top (2026-12-23).

Run headless, from the project folder, after the build (reads the .blend, writes <its name>.glb beside it: closed_head.glb
for closed_head.blend; changes nothing else):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b closed_head.blend --python analysis/export_model.py

glTF 2.0, binary (.glb): Windows 3D Viewer, most browsers' model viewers and Blender open it. In metres, Y up (glTF's
convention: the exporter turns the model's Z up into Y up), one plain colour per part. No normals are stored, so viewers
shade it in flat facets: 11 MB instead of 37 with them (owner, 2026-12-23: "I need a 3d model of the head alone too").

Prior art checked: Blender's own glTF exporter (bpy.ops.export_scene.gltf) does the writing; only the choice of parts, their
colours and the scale are here. glTF (ISO/IEC 12113) over 3MF, for which Blender ships no exporter, and over STL, which carries
no colours and no parts (the print files are STL already).
"""
import bpy, os

PARTS = {'CH_Head': (0.80, 0.80, 0.84, 1.0), 'CH_Tail': (0.72, 0.76, 0.84, 1.0), 'CH_Ring': (0.45, 0.47, 0.55, 1.0),
         'CH_Guard': (0.70, 0.55, 0.30, 1.0), 'CH_CableGuide': (0.35, 0.36, 0.40, 1.0)}   # the top cable guide, on the box top
out = os.path.splitext(bpy.data.filepath)[0] + '.glb'
for ob in bpy.data.objects:
    ob.select_set(False)
for name, colour in PARTS.items():
    ob = bpy.data.objects[name]
    ob.hide_viewport = False; ob.hide_render = False; ob.hide_set(False)     # the test pieces and the protector are hidden
    ob.select_set(True)
    ob.scale = (0.001, 0.001, 0.001)                                          # millimetres in the model, metres in glTF
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = colour
    mat.diffuse_color = colour
    ob.data.materials.clear()
    ob.data.materials.append(mat)
if sorted(o.name for o in bpy.context.selected_objects) != sorted(PARTS):
    raise RuntimeError('export_model: selected %s' % sorted(o.name for o in bpy.context.selected_objects))
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True, export_normals=False,
                          export_texcoords=False, export_materials='EXPORT', export_cameras=False, export_lights=False,
                          export_extras=False, export_yup=True)
print('MODEL', out, os.path.getsize(out))
