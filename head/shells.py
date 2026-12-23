"""Face orientation that knows about hollows (runs inside Blender: bmesh and mathutils only).

bmesh.ops.recalc_face_normals turns every closed shell outward on its own. A hollow buried in the plastic (the lowest
magnet pocket, closed by its print film) then faces outward too, and is written to the STL as a solid lump that
slicers merge into the part (final review, 2026-12-19). orient_shells() runs that recalculation, then turns inward
every shell that lies inside an odd number of the others (ray parity, voted over three directions).

Prior art checked: Blender's "Recalculate Outside" (the same recalc, same limit), trimesh's fix_normals (orients each
body on its own as well, no nesting), the even-odd rule of point-in-polygon tests: the last is used here, on the
shells bmesh already finds.
"""
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DIRS = (Vector((0.5773, 0.5774, 0.5775)), Vector((-0.2673, 0.5345, 0.8018)), Vector((0.8729, -0.2182, 0.4364)))


def face_shells(bm):
    """the faces' connected pieces (across shared edges), as lists of faces"""
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        seen.add(f.index)
        stack, shell = [f], []
        while stack:
            g = stack.pop()
            shell.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        out.append(shell)
    return out


def _crossings(tree, p, d):
    n, o = 0, p.copy()
    for _ in range(10000):
        loc, _, _, _ = tree.ray_cast(o, d)
        if loc is None:
            return n
        n += 1
        o = loc + d * 1e-4
    raise RuntimeError('orient_shells: ray did not leave the mesh')


def orient_shells(bm):
    """outward normals for every outer shell, inward for every shell inside another; returns how many were turned in"""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.faces.index_update(); bm.verts.index_update()
    shells = face_shells(bm)
    if len(shells) < 2:
        return 0
    turned = 0
    for k, shell in enumerate(shells):
        others = [f for j, s in enumerate(shells) if j != k for f in s]
        vidx, verts, polys = {}, [], []
        for f in others:
            poly = []
            for v in f.verts:
                if v.index not in vidx:
                    vidx[v.index] = len(verts)
                    verts.append(v.co.copy())
                poly.append(vidx[v.index])
            polys.append(poly)
        tree = BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0)
        p = shell[0].calc_center_median()
        if sum(_crossings(tree, p, d) % 2 for d in DIRS) >= 2:
            bmesh.ops.reverse_faces(bm, faces=shell)
            turned += 1
    return turned
