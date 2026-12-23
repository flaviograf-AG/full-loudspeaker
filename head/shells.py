"""Face orientation that knows about hollows (runs inside Blender: bmesh and mathutils only).

bmesh.ops.recalc_face_normals turns every closed shell outward on its own. A hollow buried in the plastic (the lowest
magnet pocket, closed by its print film) then faces outward too, and is written to the STL as a solid lump that
slicers merge into the part (final review, 2026-12-19). orient_shells() runs that recalculation, then gives every shell
the side it should face: inward where it lies inside an odd number of the others (ray parity, voted over three
directions), outward elsewhere, read from the sign of the shell's own enclosed volume (an open shell, which encloses
nothing, keeps the recalculation's side). The recalculation alone is not
enough: on the drilling guide of 2026-12-23 (one shell) it turned the whole part inside out (+223.57 cm3 became
-223.57).

Prior art checked: Blender's "Recalculate Outside" (the same recalc, same limit), trimesh's fix_normals (orients each
body on its own as well, no nesting; it too inverts a body whose volume comes out negative), the even-odd rule of
point-in-polygon tests: the last two are used here, on the shells bmesh already finds.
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


def shell_volume(shell):
    """the volume a closed shell's faces enclose, signed: positive when they face outward (each face fanned from its first
    corner, a tetrahedron per triangle to the shell's own first corner). In Python's double floats and about a corner of the shell:
    mathutils' cross and dot work in single precision, and about the world's origin, 400 to 600 mm away, a 2 mm part's sign could
    come out wrong (final review 2026-12-23, M2)"""
    o = shell[0].verts[0].co
    rel = lambda co: (co.x - o.x, co.y - o.y, co.z - o.z)
    v = 0.0
    for f in shell:
        a = rel(f.verts[0].co)
        for i in range(1, len(f.verts) - 1):
            b, c = rel(f.verts[i].co), rel(f.verts[i + 1].co)
            v += (a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0]))
    return v / 6.0


def is_closed(shell):
    """every edge of the shell between exactly two faces"""
    return all(len(e.link_faces) == 2 for f in shell for e in f.edges)


def orient_shells(bm):
    """outward normals for every outer shell, inward for every shell inside another; returns how many face inward"""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.faces.index_update(); bm.verts.index_update()
    shells = face_shells(bm)
    turned = 0
    for k, shell in enumerate(shells):
        inside = len(shells) > 1 and _inside_others(shells, k)
        if is_closed(shell):
            flip = (shell_volume(shell) < 0.0) != inside
        else:                              # an open shell encloses nothing: recalc's side, turned in where it lies inside another
            flip = inside
        if flip:
            bmesh.ops.reverse_faces(bm, faces=shell)
        turned += inside
    return turned


def _inside_others(shells, k):
    """whether shell k lies inside an odd number of the other shells, by ray parity voted over DIRS"""
    shell = shells[k]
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
    return sum(_crossings(tree, p, d) % 2 for d in DIRS) >= 2
