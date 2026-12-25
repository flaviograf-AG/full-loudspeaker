# Copied from printed-transmission-line-speaker/ornament.py @ 7afe734 (MIT). TL v2's ring and name for its base (ring, name, on_roof,
# flat_ends and their constants) were taken out in the head revision's final review (2026-12-22): this head has no base and nothing
# called them; name() read ornament_letters.json, which is not in this repository.
"""ornament.py - the engraved ornament: a Greek key (meander) as a stripe along the spine. build_closed_head.py calls it; on its
own it does nothing.

Everything here makes cutting tools: closed solids that follow the part's outside, 1 mm above it and the groove's depth below
it. The build subtracts them. They only touch the outside; the wall behind a groove keeps 5 of its 6 mm.

How the pattern is drawn: on a grid of steps. One key is four steps long and two high,
      level 3  ________________      the two border lines run along levels -1 and 3,
      level 2   __________           so the band is four steps and one line wide.
      level 1  |   ______|
      level 0  |  |_________|...     lines are LINE steps wide, the plastic between them a little wider
      level -1 ________________

Prior art checked: greek-meander (PyPI) draws flat SVG and PNG pictures only; the Fretwork add-on projects patterns onto
curved surfaces but is a commercial product without a meander; Blender's Shrinkwrap and Curve modifiers follow a surface but
leave no closed solid of even depth. So the few lines of geometry are written here; the triangulation is Blender's
delaunay_2d_cdt, the cutting Blender's boolean. Depth and width of the grooves: published rules for a 0.4 mm nozzle
(strokes 0.5 mm or more, shallow cuts in upright walls, whose upper edge sags otherwise).
"""
import math
from math import radians
import numpy as np
import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

LINE = 0.48                      # width of a line, in steps
OVER = 1.0                       # the tools reach this far above the surface (mm)
# stripe
STEP = 4.0                       # mm; fitted to each piece so that it holds whole keys
STRIPE_DEPTH, STRIPE_DRAFT = 1.0, 0.35     # the groove's floor is this much narrower on each side
STRIPE_STEP_2D = 2.0             # points along the outlines at least this close (mm), so that the tool follows the curve
# No ledges: in print the upper edge of a groove would be a ceiling in the air, and the slicer put support trees against the
# visible side for it (slice of 2026-12-14). Below such an edge the groove's wall slopes, at least STEEP from a flat ceiling where
# the line is wide enough for it. Only the inside of the groove changes, not its outline.
STEEP = radians(42.0)            # the slicer supports what is flatter than 30
STRIPE_LEAN = 1.1                # mm at most, so that a floor of 0.3 mm is left


# ============================== flat drawing ==============================
def key_path(n):
    """centre line of n keys, in steps: one unbroken line from (0, 0) to (4 n, 0)"""
    p = [(0, 0)]
    for i in range(n):
        x = 4 * i
        p += [(x, 2), (x + 3, 2), (x + 3, 1), (x + 1, 1), (x + 1, 0), (x + 4, 0)]
    return p


def stroke(path, w, closed=False):
    """outline of a line of width w along a path, corners mitred: [ring] for an open path, [ring, ring] for a closed one"""
    P = [Vector(p) for p in path]
    n, left, right = len(P), [], []
    for i, p in enumerate(P):
        d1 = (p - P[i - 1]).normalized() if i > 0 or closed else None
        d2 = (P[(i + 1) % n] - p).normalized() if i < n - 1 or closed else None
        d1, d2 = d1 or d2, d2 or d1
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
        m = (n1 + n2).normalized()
        k = w / 2 / max(0.2, m.dot(n1))
        left.append(p + m * k); right.append(p - m * k)
    if not closed:
        return [left + right[::-1]]
    return sorted([left, right], key=lambda r: -abs(ring_area(r)))


def ring_area(r):
    return sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) / 2


def divided(ring, step):
    """the same outline with a point at least every step mm"""
    out = []
    for i, p in enumerate(ring):
        q = ring[(i + 1) % len(ring)]
        k = max(1, int(math.ceil((q - p).length / step)))
        out += [p.lerp(q, j / k) for j in range(k)]
    return out


def inside(c, rings):
    k = 0
    for r in rings:
        for i in range(len(r)):
            a, b = r[i - 1], r[i]
            if (a.y > c.y) != (b.y > c.y) and c.x < (b.x - a.x) * (c.y - a.y) / (b.y - a.y) + a.x:
                k += 1
    return k % 2 == 1


# ============================== drawing -> cutting tool ==============================
def moved(n1, n2, d1, d2):
    """how far a corner moves when its two edges move by d1 and d2 along their normals n1 and n2"""
    det = n1.x * n2.y - n1.y * n2.x
    if abs(det) < 0.05:                            # nearly straight on
        return (n1 + n2).normalized() * (d1 + d2) / 2
    return Vector(((d1 * n2.y - d2 * n1.y) / det, (d2 * n1.x - d1 * n2.x) / det))


def cutter(polys, place, depth, draft, lean, step=STRIPE_STEP_2D):
    """closed solid over the flat outlines polys (each: outer ring, then holes). place(p, h) puts the point p of the drawing at
    the height h above the part's outside. The walls lean inwards by draft from OVER above the surface down to the floor. lean(p)
    points up in print, along the drawing: below an edge that faces it the wall leans by that length instead, from the surface
    down. Returns (bmesh, area of the drawing, [points of the groove's floor])."""
    skin = 0.02                                    # the slope starts this far above the surface, not exactly in it
    inset = draft * (OVER - skin) / (OVER + depth)
    bm, area, floor = bmesh.new(), 0.0, []
    for rings in polys:
        rr = []
        for k, r in enumerate(rings):
            r = [Vector(p) for p in r]
            if (ring_area(r) > 0) != (k == 0):     # outer ring anticlockwise, holes clockwise: the plastic is always on the right
                r.reverse()
            rr.append(divided(r, step))
            area += ring_area(r)
        pts, edges, rim, low = [], [], [], []
        for r in rr:
            b, n = len(pts), len(r)
            for i, p in enumerate(r):
                up, sides = lean(p), []
                for a, c in ((r[i - 1], p), (p, r[(i + 1) % n])):
                    d = (c - a).normalized()
                    sides.append(Vector((-d.y, d.x)))                  # inwards, into the groove
                rim.append(p + moved(*sides, inset, inset))
                low.append(p + moved(*sides, *(max(draft, inset - s.dot(up)) for s in sides)))
                pts.append(p); edges.append((b + i, b + (i + 1) % n))
        vs, _, tris, orig, _, _ = delaunay_2d_cdt(pts, edges, [], 1, 1e-6)
        if len(vs) != len(pts):
            raise RuntimeError('ornament: an outline touches or crosses itself (%d points became %d)' % (len(pts), len(vs)))
        top = [bm.verts.new(place(p, OVER)) for p in pts]
        mid = [bm.verts.new(place(p, skin)) for p in rim]
        bot = [bm.verts.new(place(p, -depth)) for p in low]
        floor += [v.co.copy() for v in bot]
        for t in tris:
            t = [orig[i][0] for i in t]
            if inside((pts[t[0]] + pts[t[1]] + pts[t[2]]) / 3, rr):
                if ring_area([low[i] for i in t]) < -1e-4:
                    raise RuntimeError('ornament: a line is too narrow for its slope near %s' % (tuple(pts[t[0]]),))
                bm.faces.new([top[i] for i in t]); bm.faces.new([bot[i] for i in reversed(t)])
        for a, b in edges:
            bm.faces.new((top[b], top[a], mid[a], mid[b])); bm.faces.new((mid[b], mid[a], bot[a], bot[b]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if any(not e.is_manifold for e in bm.edges):
        raise RuntimeError('ornament: the cutting tool is not closed')
    return bm, area, floor


# ============================== stripe ==============================
def spine(bvh, rays):
    """the part's outline in the plane x = 0, where the rays [(from, towards)] meet it: lengths along it every 0.5 mm,
    points (y, z) and outward normals, both smoothed over a few mm so that the mesh's facets do not show in the stripe"""
    P, way = [], []
    for o, d in rays:
        h = bvh.ray_cast(Vector(o), Vector(d), 2000.0)
        if h[0] is None:
            raise RuntimeError('ornament: no surface at %s' % (o,))
        P.append((h[0].y, h[0].z)); way.append((d[1], d[2]))
    P = np.array(P)
    jump = np.hypot(*np.diff(P, axis=0).T).max()
    if jump > 4.0:
        raise RuntimeError('ornament: the stripe jumps %.1f mm, something stands in its way' % jump)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    t = np.arange(0, s[-1], 0.5)
    Q = np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
    g = np.exp(-0.5 * (np.arange(-24, 25) * 0.5 / 3.0) ** 2); g /= g.sum()
    pad = np.r_[2 * Q[0] - Q[24:0:-1], Q, 2 * Q[-1] - Q[-2:-26:-1]]
    Z = np.c_[np.convolve(pad[:, 0], g, 'valid'), np.convolve(pad[:, 1], g, 'valid')]
    T = np.gradient(Z, axis=0); T /= np.hypot(T[:, 0], T[:, 1])[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]
    if np.dot(N[len(N) // 2], way[len(way) // 2]) > 0:       # outwards is against the rays
        N = -N
    return t, Z, N


def stripe_fit(length):
    """whole keys for a stripe this long along the spine, and the step they then stand at (mm): a step of room at either end,
    between the keys and the frame. Over STEP the grooves' lean can fold a line's floor on a 45-degree slope (2026-12-17)"""
    w = LINE * STEP
    keys = int(round(((length - w) / STEP - 2) / 4))
    return keys, (length - w) / (4 * keys + 2)


def stripe(bvh, rays, up):
    """tool for one piece of the stripe: whole keys in a closed frame. up: which way along the model's Y the part prints"""
    t, Z, N = spine(bvh, rays)
    w, length = LINE * STEP, t[-1]
    keys, u = stripe_fit(length)
    steps = 4 * keys + 2                           # a step of room at either end, between keys and frame

    def place(p, h):
        n = Vector((0.0, np.interp(p[0], t, N[:, 0]), np.interp(p[0], t, N[:, 1]))).normalized()
        q = Vector((p[1], np.interp(p[0], t, Z[:, 0]), np.interp(p[0], t, Z[:, 1])))
        hit = bvh.ray_cast(q + n * 8.0, -n, 30.0)
        if hit[0] is None:
            raise RuntimeError('ornament: the stripe leaves the surface at %s' % (tuple(q),))
        return hit[0] + n * h

    def lean(p):                                   # the surface itself leans back by b from upright (below 0: it overhangs)
        b = math.asin(max(-1.0, min(1.0, up * float(np.interp(p[0], t, N[:, 0])))))
        along = up * float(np.interp(p[0] + 1.0, t, Z[:, 0]) - np.interp(p[0] - 1.0, t, Z[:, 0]))
        return Vector((math.copysign(min(STRIPE_LEAN, STRIPE_DEPTH * math.tan(min(1.4, max(0.0, STEEP - b)))), along), 0.0))

    def at(x, level):
        return (w / 2 + x * u, (level - 1) * STEP)

    frame = stroke([at(0, -1), at(steps, -1), at(steps, 3), at(0, 3)], w, True)
    end = key_path(keys)[-1]
    keys_line = stroke([at(x + 1, lv) for x, lv in key_path(keys) + [(end[0], 2)]], w)      # closes with an upright, as it began
    bm, area, floor = cutter([frame, keys_line], place, STRIPE_DEPTH, STRIPE_DRAFT, lean)
    return bm, dict(keys=keys, length_mm=round(float(length), 1), width_mm=round(4 * STEP + w, 1), step_mm=round(float(u), 3),
                    from_yz=[round(float(c), 1) for c in Z[0]], to_yz=[round(float(c), 1) for c in Z[-1]],
                    area_mm2=area, depth_mm=STRIPE_DEPTH), floor
