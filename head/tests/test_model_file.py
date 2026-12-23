"""Checks on closed_head.glb (analysis/export_model.py): the head alone as one 3D file to look at (owner, 2026-12-23)."""
import json, os, struct
import pytest

HEAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB = os.path.join(HEAD, 'closed_head.glb')
PARTS = ['CH_CableGuide', 'CH_Guard', 'CH_Head', 'CH_Ring', 'CH_Tail']     # the cable guide since 2026-12-23


def _gltf():
    """the glTF JSON chunk of the .glb (glTF 2.0 binary container: a 12-byte header, then the JSON chunk)"""
    if not os.path.exists(GLB):
        pytest.fail('closed_head.glb is missing: run analysis/export_model.py after the build')
    data = open(GLB, 'rb').read()
    magic, version, length = struct.unpack_from('<4sII', data, 0)
    assert (magic, version, length) == (b'glTF', 2, len(data))
    n, kind = struct.unpack_from('<I4s', data, 12)
    assert kind == b'JSON'
    return json.loads(data[20:20 + n].decode('utf-8')), len(data)


def test_model_file_holds_the_assembled_head(report):
    g, size = _gltf()
    nodes = {nd['name']: nd for nd in g['nodes'] if 'mesh' in nd}
    assert sorted(nodes) == PARTS
    assert size < 15e6                                          # no normals: about 11 MB (37 with them)
    for name, nd in nodes.items():
        assert nd['scale'] == pytest.approx([0.001] * 3)        # millimetres in the mesh, metres in the scene
        prims = g['meshes'][nd['mesh']]['primitives']
        assert all('NORMAL' not in p['attributes'] for p in prims)
        acc = [g['accessors'][p['attributes']['POSITION']] for p in prims]
        lo = [min(a['min'][i] for a in acc) for i in range(3)]
        hi = [max(a['max'][i] for a in acc) for i in range(3)]
        # glTF is Y up: (x, y, z) in the model is (x, z, -y) in the file. Each part as the build left it (the report's bbox)
        x0, x1, y0, y1, z0, z1 = report['parts'][name]['bbox']
        assert lo == pytest.approx([x0, z0, -y1], abs=2e-3) and hi == pytest.approx([x1, z1, -y0], abs=2e-3)
        mat = g['materials'][prims[0]['material']]
        assert len(mat['pbrMetallicRoughness']['baseColorFactor']) == 4    # one plain colour per part
