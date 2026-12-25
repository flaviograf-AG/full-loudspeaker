# Forked from printed-transmission-line-speaker/analysis/audit_shape.py @ 7afe734 (MIT). Since plan Task 8 (2026-12-19) it audits
# the closed head: parts CH_Head and CH_Tail, a plug in the driver opening, seeds in the bulb and the tail. Since the head revision of
# 2026-12-22 the tail's spigot sits in the head's socket (layout.Y_SEAM); its Task 5's cable pipes are plugged (rods along their bores).
"""Shape audit of closed_head.blend: holes, and walls that are too thin or too thick.

Run:  blender -b closed_head.blend --python analysis/audit_shape.py
It calls analysis/audit_shape_flood.py in the system Python (scipy) for the leak test, writes
closed_head_shape_audit.json and the pictures renders/30_* to 32_* (red: thinner than THIN, orange: thinner
than THIN_NOTE, blue: thicker than THICK, magenta: a slit narrower than GAP_MIN inside one part).

Prior art checked:
- Wall thickness: the per-face ray test of Blender's 3D-Print Toolbox ("Thickness": a ray from each face along
  its inward normal to the next surface). Copied, not installed: the add-on is not part of Blender 5.3 and the
  method is a few lines. The same ray along the outward normal finds slits inside one part.
- Holes: leak tracking as CFD meshers do it (flood the outside; a leak is the flood reaching a point that must be
  inside). The flood is scipy.ndimage.label (connected components), on a 1 mm voxel grid made by ray parity.
- Open mesh edges: already counted by build_closed_head.py (non-manifold edges per part).
"""
import bpy, bmesh, json, math, os, sys, tempfile
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import build_closed_head as T                                    # noqa: E402  (parameters and helpers only)
sys.path.insert(0, os.path.join(HERE, 'analysis'))
from flood_run import run_flood                                  # noqa: E402  (final review 2026-12-19)

REPORT = json.load(open(os.path.join(HERE, 'closed_head_report.json')))   # the build's: where the cable pipes are
PARTS = ('CH_Head', 'CH_Tail')
PICTURE_PARTS = PARTS + ('CH_Ring',)   # the ring is checked with the build (check_ring); here it is only shown
THIN, THIN_NOTE, THICK, GAP_MIN = 1.6, 2.2, 12.0, 1.0      # mm
# voids sealed on purpose, by the Y they lie in: the O-ring's groove on the tail's spigot, closed by the head's socket and, in the
# voxels, by the plug over the O-ring's band (head revision, Task 3); the four magnets' pockets, printed into the head (Q head, plan
# Task 5), from their roofs to their backs (the build's magnets block)
GROOVE_Y = (T.layout.ORING_Y - T.layout.ORING['groove_w'] / 2, T.layout.ORING_Y + T.layout.ORING['groove_w'] / 2)
MAG_Y = (min(p['roof_y'] for p in REPORT['magnets']['pockets']), max(p['back_y'] for p in REPORT['magnets']['pockets']))
KNOWN_VOIDS = dict(oring_groove=dict(y=[GROOVE_Y[0] - 1.0, GROOVE_Y[1] + 1.0]), magnet_pocket=dict(y=[MAG_Y[0] - 1.0, MAG_Y[1] + 1.0]))
VOX = 1.0                                                  # voxel edge (mm)
OUT = os.path.join(HERE, 'renders')
CACHE = os.path.join(tempfile.gettempdir(), 'closed_head_shape_audit')
os.makedirs(CACHE, exist_ok=True)


# ---------------------------------------------------------------- thickness and slits, per face
def orientation(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bad = 0
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) != 2:
            continue
        def walk(f):
            vs = [v.index for v in f.verts]
            i, j = vs.index(e.verts[0].index), vs.index(e.verts[1].index)
            return 1 if (i + 1) % len(vs) == j else -1
        bad += walk(lf[0]) == walk(lf[1])
    shells, seen = 0, set()
    for f in bm.faces:
        if f.index in seen:
            continue
        shells += 1; stack = [f]; seen.add(f.index)
        while stack:
            for e in stack.pop().edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
    before = [f.normal.copy() for f in bm.faces]
    T.shells.orient_shells(bm); bm.normal_update()      # the build's own orientation: hollows face inward
    flips = sum(1 for f, n in zip(bm.faces, before) if f.normal.dot(n) < 0)
    vol = bm.calc_volume(signed=True)
    # self-intersection: triangle pairs that cross without sharing a vertex (T-junctions left by booleans show here too)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.faces.ensure_lookup_table()
    bvh = BVHTree.FromBMesh(bm, epsilon=0.0)
    # pairs that share a vertex position only touch there (bars meeting at the cage's apex leave coincident vertices)
    def touch(i, j):                                 # a corner of one within 0.01 mm of a corner of the other
        return min((p.co - q.co).length for p in bm.faces[i].verts for q in bm.faces[j].verts) < 0.01
    cross = [(i, j) for i, j in bvh.overlap(bvh) if i < j and not touch(i, j)]
    big = [(i, j) for i, j in cross if min(bm.faces[i].calc_area(), bm.faces[j].calc_area()) > 0.5]
    bm.free()
    return dict(orientation=dict(shells=shells, inconsistent_edges=bad, recalc_flips=flips, signed_volume_cm3=round(vol / 1000.0, 1),
                                 crossing_triangle_pairs=len(cross), crossing_pairs_both_over_0_5mm2=len(big)))


def rays(ob):
    """per triangle (the mesh triangulated first, as the 3D-Print Toolbox does: a twisted quad's centre is not on the
    surface the rays see, and reads as a wall of 0.0 mm): thickness along the inward normal and the nearest surface of
    the same part along the outward normal. Returns per-triangle centres, areas, values, and the source face index."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for i, f in enumerate(bm.faces):
        f.index = i
    src = {}
    res = bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for t, f in res['face_map'].items():
        src[t] = f.index
    bm.faces.ensure_lookup_table(); bm.normal_update()
    tris = list(bm.faces)
    bvh = BVHTree.FromBMesh(bm, epsilon=0.0)
    n = len(tris)
    C = np.zeros((n, 3)); A = np.zeros(n); F = np.zeros(n, np.int64)
    th = np.full(n, np.inf); gp = np.full(n, np.inf)
    thd = np.zeros(n); gpd = np.zeros(n)             # cosine between this face's normal and the one the ray meets
    for i, f in enumerate(tris):
        c = f.calc_center_median(); nrm = f.normal.copy()
        C[i] = c; A[i] = f.calc_area(); F[i] = src.get(f, f.index)
        if A[i] < 1e-4 or nrm.length < 0.5:
            continue                                       # slivers carry no usable normal
        h = bvh.ray_cast(c - nrm * 1e-3, -nrm, 80.0)
        if h[0] is not None:
            th[i] = h[3] + 1e-3; thd[i] = nrm.dot(h[1])
        h = bvh.ray_cast(c + nrm * 1e-3, nrm, GAP_MIN)
        if h[0] is not None:
            gp[i] = h[3] + 1e-3; gpd[i] = nrm.dot(h[1])
    bm.free()
    return C, A, F, th, gp, thd, gpd


def clusters(C, A, mask, vals, cell=6.0):
    """flagged faces grouped by touching 6 mm cells: area, centre, value range, box"""
    idx = np.nonzero(mask)[0]
    cells = {}
    for i in idx:
        cells.setdefault(tuple(np.floor(C[i] / cell).astype(int)), []).append(i)
    seen, out = set(), []
    for start in cells:
        if start in seen:
            continue
        stack, members = [start], []
        seen.add(start)
        while stack:
            k = stack.pop(); members += cells[k]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        q = (k[0] + dx, k[1] + dy, k[2] + dz)
                        if q in cells and q not in seen:
                            seen.add(q); stack.append(q)
        m = np.array(members)
        w = A[m].astype(float)
        out.append(dict(area_mm2=round(float(w.sum()), 1), faces=len(m),
                        centre=[round(float(v), 1) for v in (C[m] * w[:, None]).sum(0) / max(w.sum(), 1e-9)],
                        lo=[round(float(v), 1) for v in C[m].min(0)], hi=[round(float(v), 1) for v in C[m].max(0)],
                        min=round(float(vals[m].min()), 2), max=round(float(vals[m].max()), 2)))
    out.sort(key=lambda d: -d['area_mm2'])
    return out


# ---------------------------------------------------------------- voxel grid by ray parity along Y
def voxel_grid(obs, bvhs):
    lo = np.floor(np.min([np.array(o.bound_box).min(0) for o in obs], 0)) - 3.0
    hi = np.ceil(np.max([np.array(o.bound_box).max(0) for o in obs], 0)) + 3.0
    shape = tuple(int(v) for v in np.ceil((hi - lo) / VOX))
    xs = lo[0] + (np.arange(shape[0]) + 0.5) * VOX + 0.0137     # off the symmetry plane and off round numbers
    ys = lo[1] + (np.arange(shape[1]) + 0.5) * VOX              # at .5: never on the seam, where head and tail touch
    zs = lo[2] + (np.arange(shape[2]) + 0.5) * VOX + 0.0071
    assert not np.any(np.abs(ys - T.layout.Y_SEAM) < 0.05), 'a sample row falls on the seam'
    solid = np.zeros(shape, bool)
    odd = 0
    d = Vector((0.0, 1.0, 0.0))
    for ob, bvh in zip(obs, bvhs):
        b0, b1 = np.array(ob.bound_box).min(0), np.array(ob.bound_box).max(0)
        ii = np.nonzero((xs >= b0[0]) & (xs <= b1[0]))[0]
        kk = np.nonzero((zs >= b0[2]) & (zs <= b1[2]))[0]
        for i in ii:
            for k in kk:
                o = Vector((xs[i], b0[1] - 2.0, zs[k]))
                hits = []
                while True:
                    h = bvh.ray_cast(o, d, 5000.0)
                    if h[0] is None:
                        break
                    hits.append(h[0].y); o = h[0] + d * 1e-4
                if len(hits) % 2:
                    odd += 1
                    hits = hits[:-1]
                for ya, yb in zip(hits[0::2], hits[1::2]):
                    j0 = int(math.ceil((ya - lo[1]) / VOX - 0.5)); j1 = int(math.ceil((yb - lo[1]) / VOX - 0.5))
                    if j1 > j0:
                        solid[i, j0:j1, k] = True
    return solid, lo, xs, ys, zs, odd


def plug(solid, lo, xs, ys, zs, kind, fill=True, **p):
    """close an intended opening so the flood tests the rest: a Y-axis disc, a Y-axis ring (r0 to r1 round x, z), a box, or a rod
    (every voxel within r of the segment a-b). With fill=False a disc or ring is opened instead: a joint that only touches"""
    assert fill or kind in ('disc', 'ring')
    if kind == 'rod':
        a, b, r = p['a'], p['b'], p['r']
        lo_, hi_ = np.minimum(a, b) - r - 1.0, np.maximum(a, b) + r + 1.0
        ii = np.nonzero((xs >= lo_[0]) & (xs <= hi_[0]))[0]; jj = np.nonzero((ys >= lo_[1]) & (ys <= hi_[1]))[0]
        kk = np.nonzero((zs >= lo_[2]) & (zs <= hi_[2]))[0]
        X, Y, Z = np.meshgrid(xs[ii], ys[jj], zs[kk], indexing='ij')
        Q = np.stack([X, Y, Z], -1) - a
        ab = b - a
        t = np.clip((Q @ ab) / ab.dot(ab), 0.0, 1.0)
        d = np.linalg.norm(Q - t[..., None] * ab, axis=-1)
        sub = solid[np.ix_(ii, jj, kk)]
        sub |= d <= r
        solid[np.ix_(ii, jj, kk)] = sub
        return
    jy = (ys >= p['y0']) & (ys <= p['y1'])
    if kind in ('disc', 'ring'):
        X, Z = np.meshgrid(xs, zs, indexing='ij')
        d2 = (X - p['x']) ** 2 + (Z - p['z']) ** 2
        m = d2 <= p['r'] ** 2 if kind == 'disc' else (d2 >= p['r0'] ** 2) & (d2 <= p['r1'] ** 2)
        if fill:
            solid[:, jy, :] |= m[:, None, :]
        else:
            solid[:, jy, :] &= ~m[:, None, :]
    else:
        ix = (xs >= p['x0']) & (xs <= p['x1']); iz = (zs >= p['z0']) & (zs <= p['z1'])
        solid[np.ix_(ix, jy, iz)] = True


def plugs(solid, lo, xs, ys, zs):
    """the intended openings closed, and the joints that do not seal opened, before the flood (also used by the negative check)"""
    plug(solid, lo, xs, ys, zs, 'disc', x=0.0, z=T.Z4, r=T.RECESS_R + 1.0, y0=T.Y_SEAT - 4.0, y1=T.Y_SEAT - 1.0)   # driver
    # the O-ring: the 0.2 mm gap between spigot and socket is sealed only where the ring lies, over the groove's length (ruling
    # T3-c4). Ahead of it the gap belongs to the bubble, behind it to the outside, through the screws' holes and through the seam
    plug(solid, lo, xs, ys, zs, 'ring', x=0.0, z=T.Z4, r0=T.SPIGOT_R_OUT - 0.1, r1=T.SOCKET_R + 0.1, y0=GROOVE_Y[0], y1=GROOVE_Y[1])
    # the seam: head and tail only touch there (no seal). In the row just ahead of it the joint is opened from the spigot's outside
    # out past the bubble's, so the gap behind the ring vents all round (in 1 mm voxels a 0.2 mm gap is broken into pieces, which
    # the touching faces would otherwise close into sealed pockets). The spigot stays solid: a way from the bubble into the gap leaks
    plug(solid, lo, xs, ys, zs, 'ring', fill=False, x=0.0, z=T.Z4, r0=T.SPIGOT_R_OUT + 0.05,
         r1=T.bubble.outer_r(T.layout.Y_SEAM) + 2.0, y0=T.layout.Y_SEAM - 1.0, y1=T.layout.Y_SEAM)
    # the cable pipes (head revision, Task 5): sealed with glue round the cables. A rod along each bore, from 1 mm past its inner end
    # to 1 mm past its mouth, round its long side and a voxel more
    for c in REPORT['cable']['pipe_list']:
        foot, axis = np.array(c['foot_xyz']), np.array(c['axis'])
        plug(solid, lo, xs, ys, zs, 'rod', a=foot + axis * (c['bore_t'][0] - 1.0), b=foot + axis * (c['bore_t'][1] + 1.0),
             r=c['bore_l_mm'] / 2 + VOX)


def to_index(lo, p):
    return [int((p[i] - lo[i] - (0.0137, 0.0, 0.0071)[i]) / VOX) for i in range(3)]


# ---------------------------------------------------------------- pictures
def colour_faces(ob, th, gp):
    me = ob.data
    col = me.color_attributes.new('audit', 'BYTE_COLOR', 'CORNER')
    cols = np.tile(np.array([0.72, 0.72, 0.72, 1.0], np.float32), (len(me.polygons), 1))
    cols[th > THICK] = (0.15, 0.35, 0.95, 1.0)
    cols[th < THIN_NOTE] = (1.0, 0.55, 0.0, 1.0)
    cols[th < THIN] = (0.95, 0.05, 0.05, 1.0)
    cols[gp < GAP_MIN] = (0.9, 0.0, 0.9, 1.0)
    tot = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get('loop_total', tot)
    loop_face = np.repeat(np.arange(len(me.polygons)), tot)
    col.data.foreach_set('color', cols[loop_face].ravel())
    me.color_attributes.active_color = col


def render(name, direction, target, scale):
    sc = bpy.context.scene
    cam = sc.camera
    d = Vector(direction).normalized()
    cam.location = Vector(target) + d * 4000.0
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = scale
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)


def main():
    obs = [bpy.data.objects[n] for n in PARTS]
    bvhs = [T.part_bvh(o) for o in obs]
    report = dict(thresholds_mm=dict(thin=THIN, thin_note=THIN_NOTE, thick=THICK, slit=GAP_MIN), parts={})
    per = {}
    for ob in obs:
        C, A, F, th, gp, thd, gpd = rays(ob)
        # a reading counts only where the two surfaces face each other (normals within ~25 degrees of opposite): a
        # wall or a slit. Near an edge or in a corner the ray meets a face at an angle and the short distance means
        # nothing; wedges in between (25 to 60 degrees) are listed as sharp crevices.
        facing_t, facing_g = thd < -0.9, gpd < -0.9
        crev = (gp < GAP_MIN) & (gpd >= -0.9) & (gpd < -0.5)
        th = np.where(facing_t | (th >= THIN_NOTE), th, np.inf)
        gp_all, gp = gp, np.where(facing_g, gp, np.inf)
        nf = len(ob.data.polygons)                         # per source face: its worst triangle, for the pictures
        fth = np.full(nf, np.inf); fgp = np.full(nf, np.inf)
        np.minimum.at(fth, F, th); np.minimum.at(fgp, F, gp)
        per[ob.name] = (fth, fgp)
        ok = np.isfinite(th)
        hist = {}
        for a_, b_ in ((0, THIN), (THIN, THIN_NOTE), (THIN_NOTE, 4), (4, 7), (7, THICK), (THICK, 1e9)):
            hist['%g-%g' % (a_, b_ if b_ < 1e8 else 999)] = round(float(A[ok & (th >= a_) & (th < b_)].sum()) / 100.0, 1)   # cm2
        report['parts'][ob.name] = dict(
            triangles=len(A), long_inward_rays=int(((~ok) & (A >= 1e-4)).sum()),   # past 80 mm: lengthwise in a plate, or a thick block
            area_cm2_by_thickness_mm=hist,
            median_thickness_mm=round(float(np.median(th[ok])), 2),
            thin=clusters(C, A, ok & (th < THIN), th),
            thin_note=clusters(C, A, ok & (th >= THIN) & (th < THIN_NOTE), th)[:15],
            thick=clusters(C, A, ok & (th > THICK), th)[:15],
            slits=clusters(C, A, gp < GAP_MIN, gp),
            sharp_crevices=clusters(C, A, crev, gp_all)[:15])
        r = report['parts'][ob.name]
        print('SHAPE %s median %.2f  thin %d clusters (%.0f mm2)  thin-note %d  thick %d (%.0f cm2)  slits %d (%.0f mm2)  crevices %d (%.0f mm2)  inward rays past 80 mm %d'
              % (ob.name, r['median_thickness_mm'], len(r['thin']), sum(c['area_mm2'] for c in r['thin']), len(r['thin_note']),
                 len(r['thick']), sum(c['area_mm2'] for c in r['thick']) / 100, len(r['slits']),
                 sum(c['area_mm2'] for c in r['slits']), len(r['sharp_crevices']), sum(c['area_mm2'] for c in r['sharp_crevices']), r['long_inward_rays']))
        # orientation from the mesh itself, not from rays: one closed shell, every edge walked once each way by its two
        # faces, positive signed volume, and nothing for Blender's own recalculation to flip. (A ray-parity test from
        # points 0.02 mm off each face was tried first and misread faces lying along an axis; dropped 2026-12-08.)
        r.update(orientation(ob))
        print('SHAPE %s orientation %s' % (ob.name, json.dumps(r['orientation'])))

    # ---- holes: voxels, plugs for the intended openings, flood in the system Python
    solid, lo, xs, ys, zs, odd = voxel_grid(obs, bvhs)
    plugs(solid, lo, xs, ys, zs)
    seeds = {'bulb': (0.37, 30.0, T.Z4), 'tail': (0.37, 160.0, T.Z4)}
    grid = os.path.join(CACHE, 'solid.npy')
    np.save(grid, np.packbits(solid, axis=None))
    meta = dict(shape=list(solid.shape), lo=lo.tolist(), vox=VOX, odd_columns=odd,
                seeds={k: to_index(lo, v) for k, v in seeds.items()},
                seed_mm={k: list(v) for k, v in seeds.items()},
                known_voids=KNOWN_VOIDS)
    json.dump(meta, open(os.path.join(CACHE, 'meta.json'), 'w'))
    res_path = os.path.join(CACHE, 'flood.json')
    flood = os.path.join(HERE, 'analysis', 'audit_shape_flood.py')
    r, report['holes'] = run_flood(['python', flood, CACHE], res_path)      # stops on a crash; never reads an old result
    for pk in report['holes']['sealed_pockets']:                         # name each sealed pocket after the void it lies in
        pk['name'] = next((k for k, v in KNOWN_VOIDS.items() if v['y'][0] <= pk['lo_mm'][1] and pk['hi_mm'][1] <= v['y'][1]), None)
    print(r.stdout[-3000:]); print(r.stderr[-2000:])
    json.dump(report, open(os.path.join(HERE, 'closed_head_shape_audit.json'), 'w'), indent=1)

    # ---- pictures
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    for _p in sc.render.bl_rna.properties:                 # no per-run metadata in the PNGs (ruling T7-q4): the date, times and the
        if _p.identifier.startswith('use_stamp'):          # .blend's path changed from run to run and clone to clone; a re-render of
            setattr(sc.render, _p.identifier, False)       # the same model is the same file
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'VERTEX'
    sc.render.resolution_x = sc.render.resolution_y = 1000
    for o in sc.objects:
        o.hide_render = o.name not in PICTURE_PARTS
    for ob in obs:
        colour_faces(ob, *per[ob.name])
    cd = bpy.data.cameras.new('audit_cam'); cd.type = 'ORTHO'; cd.clip_start = 1.0; cd.clip_end = 20000.0
    cam = bpy.data.objects.new('audit_cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    ctr = (0.0, 85.0, T.Z4)
    render('30_shape_audit_front_left', (-1.0, -1.1, 0.5), ctr, 1000.0)
    render('31_shape_audit_rear_right', (1.0, 1.1, 0.4), ctr, 1000.0)
    render('32_shape_audit_below', (0.4, -0.3, -1.0), ctr, 1000.0)
    print('SHAPE saved', os.path.join(HERE, 'closed_head_shape_audit.json'))


main()
